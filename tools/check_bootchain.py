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
fdt = re.search(r'(?:setenv\s+)?fdtfile\s*[= ]\s*"?([^\s;"]+)', cmd)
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

# boot.cmd interpolates ${rootfs_args} / ${flash_partitions}, so verify the
# WHOLE script rather than only the literal setenv bootargs string.
report["checks"]["console_baud"] = "921600" if "921600" in cmd else None
report["checks"]["rootfstype_ext4"] = "rootfstype=ext4" in cmd
report["checks"]["video_hobot_x3sdb_hdmi"] = "video=hobot:x3sdb-hdmi" in cmd
report["checks"]["serial_console"] = "console=ttyS0,921600" in cmd
if "mtdparts=" in cmd:
    report["warnings"].append("bootargs contains mtdparts=hr_nand.0:... (kernel cmdline only, no flashing); confirm effect on on-board NAND")
for k in ("rootfstype_ext4", "video_hobot_x3sdb_hdmi", "serial_console"):
    if not report["checks"][k]: report["errors"].append("boot.cmd missing expected fact: " + k)
if bootargs and "${" in bootargs.group(1):
    report["warnings"].append("bootargs uses U-Boot variables (rootfs_args/flash_partitions); resolve from board environment")

# Safety: detect flashing PAYLOADS / scripts, not ordinary system utilities.
# Alpine's /usr/sbin/nandwrite and /usr/sbin/flash_erase are generic mtd tools;
# their mere presence is not flashing logic. What must never be shipped:
# miniboot firmware, disk_nand images, U-Boot images, or scripts that invoke them.
BAD_NAMES = ("miniboot", "disk_nand", "uboot.img", "u-boot.img", "emmc_burn", "flashall")
bad = []
for d, _, fs in os.walk(R):
    for f in fs:
        low = f.lower()
        if any(k in low for k in BAD_NAMES):
            bad.append(os.path.join(d, f))
for script_dir in ("etc/init.d", "etc/local.d", "etc/profile.d", "usr/local/bin", "usr/local/sbin"):
    q = os.path.join(R, script_dir)
    if not os.path.isdir(q): continue
    for f in os.listdir(q):
        text = read(os.path.join(q, f))
        if re.search(r'\b(nandwrite|flash_erase|mmcblk0boot|disk_nand|miniboot)\b', text):
            bad.append(os.path.join(q, f) + " (references flashing command)")
report["checks"]["flashing_payloads"] = bad
if bad: report["errors"].append("eMMC/NAND flashing payload present: " + ", ".join(bad[:5]))

out = sys.argv[2] if len(sys.argv) > 2 else None
text = json.dumps(report, indent=2)
print(text)
if out: open(out, "w").write(text + "\n")
if report["errors"]: sys.exit(1)
