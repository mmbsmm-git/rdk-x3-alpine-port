#!/usr/bin/env python3
"""Close the 6 missing SONAMEs with OFFICIAL packages only.

* hobot-dnn (D-Robotics) provides libhbrt_bernoulli_aarch64.so and
  libcnn_intf.so.1 -> installed to /usr/lib/hbbpu (isolated glibc side).
* Ubuntu jammy arm64 FFmpeg 4.4 packages provide libav{codec,format,util}58/56
  and libswresample3 -> installed to /opt/glibc/lib/ffmpeg.

Instead of copying the whole 121-package apt closure, we compute the REAL
readelf -d (NEEDED) reachability closure over the unpacked official debs, so
only libraries actually required are shipped. Every file is traceable to its
source .deb URL in report/deps/fill_report.json.
"""
import json, os, re, shutil, subprocess, sys

PORTS = "http://ports.ubuntu.com/ubuntu-ports"
ARCHIVE = "http://archive.d-robotics.cc/ubuntu-rdk"
OUT = "out"
WORK = "bsp/fill"
FFMPEG_DIR = "opt/glibc/lib/ffmpeg"
HBBPU_DIR = "usr/lib/hbbpu"
ROOTS = ["libavformat.so.58", "libavcodec.so.58", "libavutil.so.56", "libswresample.so.3"]
# Provided by the existing isolated glibc runtime (keep the NEWER 2.35-0ubuntu3.20).
BASE = set("""ld-linux-aarch64.so.1 libc.so.6 libm.so.6 libpthread.so.0 libdl.so.2
librt.so.1 libresolv.so.2 libnss_dns.so.2 libnss_files.so.2 libutil.so.1
libgcc_s.so.1 libstdc++.so.6 libz.so.1 libcjson.so.1 libjsoncpp.so.25
libcjson.so.1.7.15 libstdc++.so.6.0.30 libz.so.1.2.11""".split())


def curl(url, dest):
    subprocess.run(["curl", "-fsSL", "--retry", "4", "--retry-delay", "2",
                    "-m", "900", "-o", dest, url], check=True)


def needed(path):
    d = subprocess.run(["readelf", "-dW", path], capture_output=True, text=True).stdout
    return re.findall(r"\(NEEDED\)\s+Shared library: \[([^\]]+)\]", d)


def main():
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(f"{OUT}/{FFMPEG_DIR}", exist_ok=True)
    os.makedirs(f"{OUT}/{HBBPU_DIR}", exist_ok=True)
    os.makedirs("report/deps", exist_ok=True)

    # ---------- 1. official D-Robotics hobot-dnn ----------
    idx = open("vendor/d-robotics/Packages", errors="replace").read().split("\n\n")
    c = []
    for b in idx:
        d = {}
        for line in b.splitlines():
            if ":" in line and not line.startswith((' ', '\t')):
                k, v = line.split(':', 1); d[k.strip()] = v.strip()
        if d.get('Package') == 'hobot-dnn': c.append(d)
    e = sorted(c, key=lambda x: x.get('Version', ''))[-1]
    url = f"{ARCHIVE}/{e['Filename']}"
    deb = f"{WORK}/hobot-dnn.deb"
    print("GET", url, flush=True); curl(url, deb)
    root = f"{WORK}/hobot-dnn"; os.makedirs(root, exist_ok=True)
    subprocess.run(["dpkg-deb", "-x", deb, root], check=True)
    hbbpu = {}
    for base, _, fs in os.walk(root + "/usr/lib/hbbpu"):
        for f in fs:
            if '.so' not in f: continue
            p = os.path.join(base, f)
            shutil.copy2(os.path.realpath(p), f"{OUT}/{HBBPU_DIR}/{f}")
            hbbpu[f] = {"url": url, "deb": os.path.basename(e['Filename']),
                        "version": e['Version'], "size": os.path.getsize(p)}
    print("hbbpu libs:", len(hbbpu), flush=True)

    # ---------- 2. Ubuntu FFmpeg apt closure (official indexes) ----------
    closure = json.load(open("report/deps/ffmpeg_closure.json"))
    soname2file, deb_of = {}, {}
    for i, p in enumerate(closure['packages']):
        name, fn = p['package'], p['filename']
        u = f"{PORTS}/{fn}"
        deb = f"{WORK}/{i:03d}-{name}.deb"
        try:
            curl(u, deb)
        except Exception as ex:
            print("skip", name, ex); continue
        dst = f"{WORK}/unpack/{name}"
        os.makedirs(dst, exist_ok=True)
        subprocess.run(["dpkg-deb", "-x", deb, dst], check=True)
        for base, _, fs in os.walk(dst):
            for f in fs:
                if '.so' not in f: continue
                full = os.path.join(base, f)
                soname2file.setdefault(f, os.path.realpath(full))
                deb_of.setdefault(f, {"package": name, "version": p['version'], "url": u})
        if i % 25 == 0: print(f"  unpacked {i+1}/{len(closure['packages'])}", flush=True)
    print("distinct SONAME files:", len(soname2file), flush=True)

    # ---------- 3. real readelf NEEDED closure from the 4 roots ----------
    available = dict(soname2file)
    # hbbpu libraries are also visible to libtestlib.so
    for n in hbbpu: available[n] = os.path.join(f"{OUT}/{HBBPU_DIR}", n)
    reached, missing, queue = {}, {}, list(ROOTS)
    while queue:
        n = queue.pop(0)
        if n in reached or n in BASE: continue
        p = available.get(n)
        if not p:
            missing[n] = True; continue
        reached[n] = p
        for d in needed(p):
            if d not in reached and d not in BASE: queue.append(d)
    print(f"readelf closure: {len(reached)} libs, unresolved {list(missing)}", flush=True)

    shipped = {}
    for n, p in reached.items():
        dst = f"{OUT}/{FFMPEG_DIR}/{n}"
        shutil.copy2(p, dst)
        shipped[n] = {**deb_of.get(n, {"url": "hobot-dnn"}),
                      "size": os.path.getsize(dst), "needed": needed(dst)}
    # also copy hbbpu libs into the report's provenance
    for n, meta in hbbpu.items():
        shipped[n] = {"package": "hobot-dnn", "version": meta['version'],
                      "url": meta['url'], "size": meta['size'],
                      "needed": needed(os.path.join(f"{OUT}/{HBBPU_DIR}", n))}

    # ---------- 4. verify both originally-broken ELFs now close ----------
    universe = BASE | set(reached) | set(hbbpu)
    # add BSP musl/glibc-side SONAMEs that libtestlib.so already used
    bsp = set()
    for base, _, fs in os.walk("bsp/root/usr/lib"):
        for f in fs:
            if '.so' in f: bsp.add(f)
    universe |= bsp
    orig = {"usr/lib/libtestlib.so": ["libhbrt_bernoulli_aarch64.so", "libcnn_intf.so.1"],
            "usr/lib/libffmedia.so.1.1.2": ROOTS}
    still_missing = {}
    for elf, deps in orig.items():
        for d in deps:
            if d not in universe: still_missing.setdefault(elf, []).append(d)
    report = {
        "hobot_dnn": {"package": "hobot-dnn", "version": e['Version'], "url": url,
                      "install_dir": "/" + HBBPU_DIR, "files": len(hbbpu)},
        "ffmpeg": {"roots": ROOTS, "apt_packages_inspected": len(closure['packages']),
                   "distinct_sonames": len(soname2file),
                   "readelf_closure_libs": len(reached),
                   "install_dir": "/" + FFMPEG_DIR},
        "shipped_count": len(shipped),
        "shipped_bytes": sum(v['size'] for v in shipped.values()),
        "originally_missing_now_closed": not still_missing,
        "still_missing": still_missing,
        "provenance": shipped,
    }
    with open("report/deps/fill_report.json", "w") as f:
        json.dump(report, f, indent=2, sort_keys=True)
    print(json.dumps({k: v for k, v in report.items() if k != 'provenance'}, indent=2), flush=True)
    if still_missing:
        print("WARNING: still missing", still_missing, flush=True)

    # ---------- 5. stage runtime bundle into repo (20 MiB slices) ----------
    os.makedirs("vendor/deps", exist_ok=True)
    tar = "vendor/deps/deps-runtime.tar.zst"
    subprocess.run(["tar", "-C", OUT, "--zstd", "-cf", tar, FFMPEG_DIR, HBBPU_DIR], check=True)
    subprocess.run(f"sha256sum {tar} > report/deps/deps-runtime.sha256", shell=True, check=True)
    for old in os.listdir("vendor/deps"):
        if old.startswith("part-"): os.remove("vendor/deps/" + old)
    subprocess.run(["split", "-b", "20m", "-d", "-a", "3", tar, "vendor/deps/part-"], check=True)
    print("bundle:", os.path.getsize(tar), "bytes", flush=True)


if __name__ == "__main__":
    main()
