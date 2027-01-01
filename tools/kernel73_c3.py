#!/usr/bin/env python3
"""C3: wire the official 4.14.87 hobot DTS sub-tree into Linux 7.3 and copy
the three hobot dt-bindings headers the DTS files include.
Evidence: v7.3 arch/arm64/boot/dts/Makefile uses 'subdir-y += <vendor>';
official include/dts include <dt-bindings/soc/hobot,boot-mode.h> etc.
"""
import json, os, shutil

O = "bsp/kernel-4.14"
K = "bsp/linux-7.3"
log = []

BINDINGS = [
    "include/dt-bindings/clk/hobot-clk.h",
    "include/dt-bindings/pinctrl/hobot-xj3.h",
    "include/dt-bindings/soc/hobot,boot-mode.h",
]
for p in BINDINGS:
    src, dst = os.path.join(O, p), os.path.join(K, p)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.isfile(src):
        shutil.copy2(src, dst)
        log.append({"file": p, "op": "copy official dt-bindings header", "applied": True,
                    "bytes": os.path.getsize(dst)})
    else:
        log.append({"file": p, "op": "MISSING in official tree", "applied": False})

# dts Makefile wiring (7.3 uses subdir-y)
mk = os.path.join(K, "arch/arm64/boot/dts/Makefile")
s = open(mk).read()
if "subdir-y += hobot" not in s:
    open(mk, 'a').write("\n# C3: official 4.14.87 D-Robotics hobot DTS\nsubdir-y += hobot\n")
    log.append({"file": "arch/arm64/boot/dts/Makefile", "op": "subdir-y += hobot", "applied": True})
else:
    log.append({"file": "arch/arm64/boot/dts/Makefile", "op": "already wired", "applied": False})

# official dts/hobot/Makefile references many DTBs NOT present in the vendored
# 22-file subset. Trim to those that exist, keeping the CONFIG_* gating.
dmk = os.path.join(K, "arch/arm64/boot/dts/hobot/Makefile")
if os.path.isfile(dmk):
    s = open(dmk).read()
    keep, drop = [], []
    out = []
    for line in s.splitlines(keepends=True):
        if 'dtb-$(CONFIG_' in line and '.dtb' in line:
            name = line.split('+=')[1].strip() if '+=' in line else ''
            if name and os.path.isfile(os.path.join(K, "arch/arm64/boot/dts/hobot", name.replace('.dtb', '.dts'))):
                out.append(line); keep.append(name)
            else:
                drop.append(name)
        else:
            out.append(line)
    open(dmk, 'w').writelines(out)
    log.append({"file": "arch/arm64/boot/dts/hobot/Makefile",
                "op": "trim dtb-y to vendored dts files",
                "kept": keep, "dropped": len(drop), "applied": True})

rep = {"stage": "C3: official hobot DTS -> Linux 7.3 wiring",
       "evidence": [
           "v7.3 arch/arm64/boot/dts/Makefile:2-42 subdir-y += <vendor>",
           "official dts include <dt-bindings/soc/hobot,boot-mode.h>",
           "official 4.14 arch/arm64/boot/dts/hobot/Makefile dtb-$(CONFIG_HOBOT_XJ3)"],
       "operations": log,
       "caveat": "dts compiled by 7.3 dtc; binding/runtime compatibility unverified on hardware"}
json.dump(rep, open("report/c3_dts_wiring.json", 'w'), indent=2)
print(json.dumps(rep, indent=2))
