#!/usr/bin/env python3
"""Static boot-chain self check (no board needed).

Verifies that the official boot.cmd's imagefile/fdtfile/prefix facts line up
with the files actually shipped in /boot, and that no eMMC/NAND flashing
logic slipped into the delivered boot assets. Facts come from the vendored
official files themselves; no hardware parameters are invented.
"""
import json, os, re, sys

R = sys.argv[1] if len(sys.argv) > 1 else "build/rootfs"
report = {"root": R, "checks": {}, "warnings": [], "errors": []}


def read(p):
    try:
        return open(p, errors="replace").read()
    except OSError:
        return ""


cmd = read(os.path.join(R, "boot/boot.cmd")) or read(os.path.join(R, "boot/boot.scr"))
report["boot_cmd_bytes"] = len(cmd)
image = re.search(r'imagefile\s*=\s*"([^"]+)"', cmd)
fdt = re.search(r'fdtfile\s*=\s*([^\s;]+)', cmd)
bootargs = re.search(r'setenv\s+bootargs\s+"([^"]+)"', cmd)
report["official_boot_facts"] = {"imagefile": image.group(1) if image else None,
                                  "fdtfile": fdt.group(1) if fdt else None,
                                  "bootargs": bootargs.group(1) if bootargs else None}

p = os.path.join(R, "boot")
img_ok = os.path.isfile(os.path.join(p, image.group(1))) if image else False
report["checks"]["kernel_image_present"] = img_ok
if image and not img_ok: report["errors"].append("imagefile missing under /boot")

dtbs = sorted(f for d, _, fs in os.walk(p) for f in fs if f.endswith(".dtb"))
report["checks"]["dtb_count"] = len(dtbs)
report["checks"]["dtbs"] = dtbs
if fdt and "${" not in fdt.group(1):
    report["checks"]["fdtfile_directly_present"] = os.path.exists(os.path.join(p, fdt.group(1)))
else:
    report["checks"]["fdtfile_is_uboot_variable"] = True
    report["warnings"].append("fdtfile comes from U-Boot environment (prefix/fdtfile/devnum/devplist); confirm on board")

if bootargs:
    ba = bootargs.group(1)
    report["checks"]["console_baud"] = "921600" if "921600" in ba else None
    report["checks"]["rootfstype_ext4"] = "rootfstype=ext4" in ba
    if "mtdparts=" in ba:
        report["warnings"].append("bootargs contains mtdparts=hr_nand.0:... (kernel cmdline only, no flashing); confirm effect on on-board NAND")
    if "video=hobot:x3sdb-hdmi" not in ba:
        report["errors"].append("unexpected video= parameter")
    if "console=ttyS0,921600" not in ba:
        report["errors"].append("serial console mismatch")

# Safety: no flashing/miniboot payloads in delivered boot assets.
bad = []
for d, _, fs in os.walk(R):
    for f in fs:
        low = f.lower()
        if any(k in low for k in ("miniboot", "disk_nand", "nandwrite", "uboot.img", "u-boot.img", "flash_erase")):
            bad.append(os.path.join(d, f))
report["checks"]["flashing_payloads"] = bad
if bad: report["errors"].append("eMMC/NAND flashing payload present: " + ", ".join(bad[:5]))

out = sys.argv[2] if len(sys.argv) > 2 else None
text = json.dumps(report, indent=2)
print(text)
if out: open(out, "w").write(text + "\n")
if report["errors"]: sys.exit(1)
