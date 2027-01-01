#!/usr/bin/env python3
"""C3g: fix the 37 vmlinux link errors (undefined references from IAR to
common_api/mipi symbols). Two real causes, both evidenced:
  1. official common_api/Makefile wraps obj-y in `ifneq ($(KERNELRELEASE),)`;
     v7.3 Makefile:382 reads KERNELRELEASE from include/config/kernel.release
     (empty on a fresh tree), so the Kbuild branch was skipped -> no
     vio_framemgr.o -> trans_frame/peek_frame/frame_manager_* missing.
  2. official defconfig sets CONFIG_HOBOT_MIPI_{CSI,HOST,DEV,PHY}=y, but the
     7.3 defconfig merge dropped them -> mipi_dphy_set_* / iar_register_*
     missing. mipi/Kconfig defines exactly these symbols.
"""
import json, os, re

K = "bsp/linux-7.3"
log = []
EVIDENCE = [
    {"issue": "37 undefined references at vmlinux link (IAR -> common_api/mipi)",
     "fix": "unwrap common_api/Makefile Kbuild branch + set official MIPI symbols",
     "evidence": "official D-Robotics/kernel drivers/media/platform/hobot/common_api/Makefile "
                 "`ifneq ($(KERNELRELEASE),) obj-y += hobot_common_api.o`; "
                 "v7.3 Makefile:382 KERNELRELEASE from include/config/kernel.release; "
                 "official xj3_perf_ubuntu_defconfig CONFIG_HOBOT_MIPI_CSI/HOST/DEV/PHY=y; "
                 "official mipi/Kconfig HOBOT_MIPI_HOST/DEV/PHY"},
]

# ---- 1. common_api Makefile ----
CM = os.path.join(K, "drivers/media/platform/hobot/common_api/Makefile")
s = open(CM, errors='replace').read()
if "hobot_common_api-objs" in s and "ifneq ($(KERNELRELEASE),)" in s:
    # keep only the lines inside the Kbuild branch, dropping the external-module
    # else branch (which belongs to the official standalone testbench build)
    L = s.splitlines(keepends=True)
    out, in_kb = [], False
    for l in L:
        if l.startswith("ifneq ($(KERNELRELEASE),)"):
            in_kb = True; continue
        if in_kb and l.startswith("else"):
            in_kb = False; continue
        if in_kb and l.startswith("endif"):
            in_kb = False; continue
        if in_kb or (not in_kb and l.startswith(("#", "\n", "ccflags", "subdir"))):
            out.append(l)
    open(CM, 'w').write(''.join(out))
    log.append({"file": "drivers/media/platform/hobot/common_api/Makefile",
                "op": "unwrap Kbuild branch (7.3 KERNELRELEASE empty on fresh tree)",
                "applied": True})
else:
    log.append({"file": "drivers/media/platform/hobot/common_api/Makefile",
                "op": "unwrap Kbuild branch", "applied": False})

# ---- 2. .config: official MIPI symbols (built-in, matching official defconfig) ----
CFG = os.path.join(K, ".config")
want = {"CONFIG_HOBOT_MIPI_CSI": "y", "CONFIG_HOBOT_MIPI_HOST": "y",
        "CONFIG_HOBOT_MIPI_DEV": "y", "CONFIG_HOBOT_MIPI_PHY": "y"}
s = open(CFG, errors='replace').read() if os.path.isfile(CFG) else ""
added = []
for k, v in want.items():
    if re.search(rf'^{k}=|^# {k} is not set', s, re.M):
        s = re.sub(rf'^{k}=.*$|^# {k} is not set$', f'{k}={v}', s, flags=re.M)
    else:
        s += f"\n{k}={v}\n"
    added.append(k)
open(CFG, 'w').write(s)
log.append({"file": "bsp/linux-7.3/.config", "op": "set " + ",".join(added), "applied": True})

rep = {"stage": "C3g: link closure for IAR display driver",
       "evidence": EVIDENCE, "operations": log, "functional_downgrades": [],
       "caveat": "compile/link-level only; no hardware validation"}
json.dump(rep, open("report/c3g_patches.json", 'w'), indent=2)
print(json.dumps({"operations": len(log), "applied": sum(1 for x in log if x.get('applied'))}, indent=2))
