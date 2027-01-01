#!/usr/bin/env python3
"""C3f: port the official 4.14 top-level `-march=armv8-a+crc` flag into the
7.3 tree. The official cpu_cal ARM STL test assembly (a53_stl_core_p010_n001.S)
uses crc32*/crc32c* instructions; 7.3's default armv8-a does not enable them.
Source: official D-Robotics/kernel Makefile:855.
"""
import json, os

K = "bsp/linux-7.3"
log = []
EVIDENCE = [
    {"issue": "78 assembler errors: 'selected processor does not support crc32b/crc32cx ...'",
     "fix": "add -march=armv8-a+crc to KBUILD_CPPFLAGS (exact official flag)",
     "evidence": "official D-Robotics/kernel Makefile:855 "
                 "`KBUILD_CPPFLAGS += $(ARCH_CPPFLAGS) $(KCPPFLAGS) -march=armv8-a+crc`; "
                 "official a53_stl_core_p010_n001.S:97+ uses crc32b/crc32h/crc32w/crc32x/"
                 "crc32cb/crc32ch/crc32cw/crc32cx"},
]
p = os.path.join(K, "Makefile")
s = open(p, errors='replace').read()
if "-march=armv8-a+crc" in s:
    log.append({"file": "bsp/linux-7.3/Makefile", "op": "crc flag", "applied": False})
else:
    # v7.3 Makefile:1231 uses `KBUILD_CPPFLAGS += $(KCPPFLAGS)` (the 4.14
    # ARCH_CPPFLAGS variable is gone). Append the official flag there.
    marker = "KBUILD_CPPFLAGS += $(KCPPFLAGS)"
    assert marker in s, "KBUILD_CPPFLAGS line not found in 7.3 Makefile"
    s = s.replace(marker, marker + " -march=armv8-a+crc", 1)
    open(p, 'w').write(s)
    log.append({"file": "bsp/linux-7.3/Makefile", "op": "KBUILD_CPPFLAGS += -march=armv8-a+crc",
                "applied": True})

rep = {"stage": "C3f: official ARM CRC ISA flag port", "evidence": EVIDENCE,
       "operations": log, "functional_downgrades": [],
       "caveat": "compile-level only"}
json.dump(rep, open("report/c3f_patches.json", 'w'), indent=2)
print(json.dumps({"operations": len(log), "applied": sum(1 for x in log if x.get('applied'))}, indent=2))
