#!/usr/bin/env python3
"""C3i: fix OUR OWN C2 wiring error that caused the 37 vmlinux undefined refs.
Official 4.14 drivers/media/platform/Makefile:94 is `obj-y += hobot/` (always
built-in). C2 wiring wrote `obj-$(CONFIG_HOBOT_VIO) += hobot/`; with the official
defconfig's CONFIG_HOBOT_VIO=m the directory became obj-m in 7.3 Kbuild, so its
internal `obj-y += common_api/` / `mipi/` never entered vmlinux, while IAR
(CONFIG_HOBOT_IAR=y, builtin) references their exported symbols.
"""
import json, os, re

K = "bsp/linux-7.3"
log = []
EVIDENCE = [
    {"issue": "37 undefined refs (IAR builtin -> trans_frame/frame_manager_*/mipi_dphy_*)",
     "fix": "restore official `obj-y += hobot/` in drivers/media/platform/Makefile",
     "evidence": "official D-Robotics/kernel drivers/media/platform/Makefile:94 "
                 "`obj-y += hobot/`; official defconfig CONFIG_HOBOT_VIO=m, "
                 "CONFIG_HOBOT_IAR=y; v7.3 scripts/Makefile.build:62-78 "
                 "(obj-y dir/ -> built-in.a, obj-m dir/ -> modules.order); "
                 "C2 wiring used obj-$(CONFIG_HOBOT_VIO) by mistake"},
]
MP = os.path.join(K, "drivers/media/platform/Makefile")
s = open(MP, errors='replace').read()
s2 = re.sub(r'obj-\$\(CONFIG_HOBOT_VIO\)\s*\+=\s*hobot/', 'obj-y += hobot/', s)
if s2 != s:
    open(MP, 'w').write(s2)
    log.append({"file": "drivers/media/platform/Makefile",
                "op": "obj-$(CONFIG_HOBOT_VIO) += hobot/ -> obj-y += hobot/ (official)",
                "applied": True})
else:
    log.append({"file": "drivers/media/platform/Makefile", "op": "official obj-y line",
                "applied": False})

rep = {"stage": "C3i: restore official media/hobot built-in wiring",
       "evidence": EVIDENCE, "operations": log, "functional_downgrades": [],
       "caveat": "compile/link-level only; no hardware validation"}
json.dump(rep, open("report/c3i_patches.json", 'w'), indent=2)
print(json.dumps({"operations": len(log), "applied": sum(1 for x in log if x.get('applied'))}, indent=2))
