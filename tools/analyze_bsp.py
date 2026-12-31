#!/usr/bin/env python3
"""Inventory the unpacked official D-Robotics BSP and analyze every ELF.

Outputs (all facts, zero guesses):
  report/filelist.txt        - every unpacked file with size
  report/elf_analysis.json   - per-ELF: needed libs, soname, rpath, interpreter,
                              GLIBC_*/GLIBCXX_* version requirements
  report/gpu_libs.md         - graphics/display/media ELF dependency matrix
  report/kernel_assets.md    - Image/dtb/modules/firmware/boot config facts
  report/BSP_INVENTORY.md    - summary + issue body
"""
import json
import os
import re
import subprocess
import sys

ROOT = "bsp/root"
REPORT = "report"
KEYWORDS = (
    "egl", "gles", "gbm", "drm", "vulkan", "glapi", "mali", "gpu", "ion",
    "hbmem", "hobot", "display", "multimedia", "vpu", "jpu", "ipu", "isp",
    "vio", "codec", "bpu", "dpu", "gdc", "ldc", "pyramid", "xj3", "sunrise",
    "weston", "wayland", "kms", "v4l2", "libg2d", "ge2d", "fbd", "hdmi",
)


def run(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=60).stdout
    except Exception:
        return ""


def magic(path):
    with open(path, "rb") as f:
        return f.read(4)


def analyze_elf(path):
    d = run(["readelf", "-dW", path])
    needed = re.findall(r"\(NEEDED\)\s+Shared library: \[([^\]]+)\]", d)
    soname = re.findall(r"\(SONAME\)\s+Library soname: \[([^\]]+)\]", d)
    rpath = re.findall(r"\((?:RPATH|RUNPATH)\)\s+Library (?:rpath|runpath): \[([^\]]+)\]", d)
    l = run(["readelf", "-lW", path])
    interp = re.findall(r"\[Requesting program interpreter: ([^\]]+)\]", l)
    v = run(["readelf", "-VW", path])
    glibc = sorted(set(re.findall(r"(GLIBC_[0-9.]+|GLIBCXX_[0-9.]+|GCC_[0-9.]+)", v)))
    h = run(["readelf", "-hW", path])
    machine = (re.search(r"Machine:\s+(.+)", h) or [None, ""])[1] if "Machine:" in h else ""
    cls = (re.search(r"Class:\s+(.+)", h) or [None, ""])[1] if "Class:" in h else ""
    return {
        "needed": needed, "soname": soname[0] if soname else None,
        "rpath": rpath, "interp": interp[0] if interp else None,
        "glibc_versions": glibc, "machine": machine.strip(), "class": cls.strip(),
    }


def fmt_size(n):
    return f"{n/1048576:.2f} MiB" if n >= 1048576 else f"{n/1024:.1f} KiB" if n >= 1024 else f"{n} B"


def main():
    os.makedirs(REPORT, exist_ok=True)
    files, elfs, total = [], {}, 0
    for base, dirs, names in os.walk(ROOT):
        for n in names:
            p = os.path.join(base, n)
            rel = os.path.relpath(p, ROOT)
            if os.path.islink(p):
                files.append((rel, 0, "symlink"))
                continue
            sz = os.path.getsize(p)
            total += sz
            m = magic(p)
            kind = ("ELF" if m == b"\x7fELF" else
                    "dtb" if m == b"\xd0\x0d\xfe\xed" else
                    "lz4" if m == b"\x04\x22\x18\x4d" else
                    "zstd" if m == b"\x28\xb5\x2f\xfd" else
                    "gzip" if m[:2] == b"\x1f\x8b" else
                    "ar/deb" if m == b"!<ar" else "")
            files.append((rel, sz, kind or "file"))
            if kind == "ELF":
                elfs[rel] = analyze_elf(p)
    files.sort()
    with open(f"{REPORT}/filelist.txt", "w") as f:
        for rel, sz, kind in files:
            f.write(f"{sz:>12}  {kind:<9} {rel}\n")
    with open(f"{REPORT}/elf_analysis.json", "w") as f:
        json.dump(elfs, f, indent=1, sort_keys=True)

    # graphics / display / media subset
    gpu = {k: v for k, v in elfs.items() if any(w in k.lower() for w in KEYWORDS)}
    with open(f"{REPORT}/gpu_libs.md", "w") as f:
        f.write("# GPU / display / media ELF dependency matrix (from readelf -d/-l/-V)\n\n")
        f.write(f"ELF total: {len(elfs)}, keyword-matched: {len(gpu)}\n\n")
        for k in sorted(gpu):
            v = gpu[k]
            f.write(f"## `{k}`\n")
            f.write(f"- machine: {v['machine']} / {v['class']}\n")
            f.write(f"- interpreter: `{v['interp']}`\n")
            f.write(f"- soname: `{v['soname']}`\n")
            f.write(f"- NEEDED: {', '.join('`'+x+'`' for x in v['needed']) or '(none)'}\n")
            f.write(f"- RPATH/RUNPATH: {v['rpath'] or '(none)'}\n")
            f.write(f"- glibc symbol versions: {v['glibc_versions'] or '(none / musl-compatible)'}\n\n")
    glibc_dep = {k: v for k, v in elfs.items() if v["glibc_versions"] or (v["interp"] and "ld-linux" in v["interp"])}

    # kernel assets
    def sel(pred):
        return sorted((r, s) for r, s, _ in files if pred(r))
    images = sel(lambda r: re.search(r"(^|/)(Image|Image\.lz4|zImage|vmlinux|uImage)[^/]*$", r))
    dtbs = sel(lambda r: r.endswith((".dtb", ".dtbo", ".dtb.img", "dtb.img")))
    kos = sel(lambda r: r.endswith((".ko", ".ko.xz", ".ko.zst")))
    fw = sel(lambda r: "/firmware/" in r or r.startswith("lib/firmware"))
    boots = sel(lambda r: r.startswith("boot/") or "/boot/" in r)
    def s_if_small(r):
        try: return os.path.getsize(os.path.join(ROOT, r)) < 262144
        except OSError: return False
    cfgs = sel(lambda r: re.search(r"(config\.txt|cmdline|uEnv|boot\.scr|env\.txt|\.conf$|/config/|_defconfig$)", r) and s_if_small(r))
    with open(f"{REPORT}/kernel_assets.md", "w") as f:
        f.write("# Kernel / boot assets found in official .deb packages\n\n")
        for title, items in [("Kernel images", images), ("DTB / dtb.img", dtbs),
                             ("Kernel modules", kos), ("Firmware", fw),
                             ("Boot dir files", boots), ("Config/cmdline candidates", cfgs)]:
            f.write(f"## {title} ({len(items)})\n\n")
            for r, s in items[:400]:
                f.write(f"- `{r}` ({fmt_size(s)})\n")
            if len(items) > 400:
                f.write(f"- ... {len(items)-400} more (see filelist.txt)\n")
            f.write("\n")
        f.write("## CONFIG_* / cmdline / boot config file contents\n\n")
        for r, _ in cfgs[:40]:
            p = os.path.join(ROOT, r)
            try:
                txt = open(p, errors="replace").read(8192)
            except Exception:
                continue
            f.write(f"### `{r}`\n```\n{txt[:4096]}\n```\n\n")

    # udev rules + groups + service facts
    rules = [r for r, _, _ in files if "/udev/" in r or "rules.d" in r]
    with open(f"{REPORT}/board_configs.md", "w") as f:
        f.write("# Board-level configs (udev / modules-load / sysctl / groups)\n\n")
        for r in rules[:100]:
            f.write(f"- `{r}`\n")
        f.write("\n## Selected contents\n\n")
        for r in rules[:40]:
            p = os.path.join(ROOT, r)
            try: txt = open(p, errors="replace").read(8192)
            except Exception: continue
            f.write(f"### `{r}`\n```\n{txt[:4096]}\n```\n\n")

    with open(f"{REPORT}/BSP_INVENTORY.md", "w") as f:
        f.write("# RDK X3 official BSP inventory (analysis stage)\n\n")
        f.write(f"- unpacked files: {len(files)}, total {fmt_size(total)}\n")
        f.write(f"- ELF files: {len(elfs)}\n")
        f.write(f"- ELF requiring glibc symbol versions / ld-linux interpreter: {len(glibc_dep)}\n")
        f.write(f"- kernel images: {len(images)}, dtb: {len(dtbs)}, .ko: {len(kos)}, firmware: {len(fw)}\n")
        f.write(f"- udev/rules files: {len(rules)}\n\n")
        f.write("## ELF with glibc requirements (top 80)\n\n")
        for k in sorted(glibc_dep)[:80]:
            v = glibc_dep[k]
            f.write(f"- `{k}` interp={v['interp']} ver={','.join(v['glibc_versions'])}\n")
        f.write("\n## Kernel images\n\n")
        for r, s in images: f.write(f"- `{r}` {fmt_size(s)}\n")
        f.write("\n## DTBs\n\n")
        for r, s in dtbs[:60]: f.write(f"- `{r}` {fmt_size(s)}\n")
    print(json.dumps({"files": len(files), "elfs": len(elfs), "glibc": len(glibc_dep),
                      "images": len(images), "dtbs": len(dtbs), "kos": len(kos),
                      "firmware": len(fw), "bytes": total}, indent=2))


if __name__ == "__main__":
    main()
