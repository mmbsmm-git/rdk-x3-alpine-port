#!/usr/bin/env python3
"""C2d: fix the proc_ops breakage introduced in C2c (missing '= {'), and
adapt the bpu directory using VERIFIED v7.3 facts:
  - v7.3 include/uapi/linux/time.h:17 still defines struct timeval; the 4.14
    bpu.h only includes <linux/time.h>, which in 7.3 has no timeval.
    -> include the UAPI header, preserving the UABI layout exactly.
  - FC_SIZE/BPU_PRIO_NUM/FC_PRIO come from official hw_io.h, gated on
    CONFIG_HOBOT_XJ3 (official xj3_perf_ubuntu_defconfig has =y). 7.3 has no
    such Kconfig symbol -> explicit compat shim, like ARCH_HOBOT.
  - do_gettimeofday removed -> bridge via ktime_get_real_ts64()
    (v7.3 include/linux/timekeeping.h:44) keeping struct timeval semantics.
  - vmalloc/vfree implicit -> include linux/vmalloc.h (:151,:214).
"""
import json, os, re, shutil

O = "bsp/kernel-4.14"
K = "bsp/linux-7.3"
log = []

EVIDENCE = [
    {"issue": "C2c proc_ops structs lost '= {' (my bug)",
     "fix": "restore from official source, re-convert correctly",
     "evidence": "v7.3 include/linux/proc_fs.h:35-51 struct proc_ops"},
    {"issue": "struct timeval incomplete in 7.3 kernel headers",
     "fix": "#include <uapi/linux/time.h> (UABI layout unchanged)",
     "evidence": "v7.3 include/uapi/linux/time.h:17 struct timeval; include/linux/time.h has none"},
    {"issue": "FC_SIZE/BPU_PRIO_NUM/FC_PRIO undeclared",
     "fix": "config HOBOT_XJ3 shim (official defconfig =y)",
     "evidence": "4.14 hw_io.h:15-35 gates on CONFIG_X2_BPU/X3_BPU then CONFIG_HOBOT_XJ3; "
                 "official xj3_perf_ubuntu_defconfig has CONFIG_HOBOT_XJ3=y"},
    {"issue": "do_gettimeofday removed",
     "fix": "compat bridge via ktime_get_real_ts64()",
     "evidence": "v7.3 include/linux/timekeeping.h:44"},
    {"issue": "vmalloc/vfree implicit", "fix": "include linux/vmalloc.h",
     "evidence": "v7.3 include/linux/vmalloc.h:151,214"},
]

# 1. repair proc_ops
for f in ["drivers/soc/hobot/bif_lite/bif_dev_spi.c",
          "drivers/soc/hobot/bif_lite/bif_dev_sd.c"]:
    src, dst = os.path.join(O, f), os.path.join(K, f)
    shutil.copy2(src, dst)
    s = open(dst).read()
    def conv(m):
        body = m.group(2)
        lines = [l for l in body.splitlines() if '.owner' not in l and 'THIS_MODULE' not in l]
        lines = [re.sub(r'(\.)(open|read|write|llseek|release|poll|unlocked_ioctl|mmap)\b',
                        lambda x: '.proc_' + ('lseek' if x.group(2) == 'llseek' else
                                              'ioctl' if x.group(2) == 'unlocked_ioctl' else x.group(2)),
                        l) for l in lines]
        return ("static const struct proc_ops " + m.group(1) + " = {" +
                '\n'.join(lines) + "\n};")
    s2, n = re.subn(r'static const struct file_operations (\w*proc_ops\w*) = \{(.*?)\n\};',
                    conv, s, flags=re.S)
    open(dst, 'w').write(s2)
    # class_create + remove callback
    s2 = s2.replace('class_create(THIS_MODULE, "x2_bif")', 'class_create("x2_bif")')
    m = re.search(r'(static int (bif_lite_remove)\s*\([^)]*\)\s*\{)(.*?)\n\}', s2, re.S)
    if m:
        s2 = s2[:m.start()] + m.group(1).replace('static int', 'static void') + \
             m.group(3).replace('return 0;', 'return;') + '\n}' + s2[m.end():]
    open(dst, 'w').write(s2)
    log.append({"file": f, "op": "restore + correct proc_ops conversion",
                "proc_ops_structs": n, "applied": True})

# 2. BPU compat header (auto-included like the ION bridge)
COMPAT = r'''/* SPDX-License-Identifier: GPL-2.0 */
/* C2d bridge for the official 4.14.87 BPU driver on Linux 7.3. */
#ifndef _BPU_73_COMPAT_H
#define _BPU_73_COMPAT_H
#include <uapi/linux/time.h>   /* v7.3: struct timeval lives here, not linux/time.h */
#include <linux/vmalloc.h>
#include <linux/timekeeping.h>

/* v7.3 removed do_gettimeofday(); ktime_get_real_ts64() is the real replacement
 * (include/linux/timekeeping.h:44). Keeps the official struct timeval UABI. */
static inline void do_gettimeofday(struct timeval *tv)
{
	struct timespec64 ts;

	ktime_get_real_ts64(&ts);
	tv->tv_sec = ts.tv_sec;
	tv->tv_usec = ts.tv_nsec / 1000;
}
#endif
'''
bd = os.path.join(K, "drivers/soc/hobot/bpu")
open(os.path.join(bd, "bpu_73_compat.h"), 'w').write(COMPAT)
mk = os.path.join(bd, "Makefile")
s = open(mk).read()
if "bpu_73_compat.h" not in s:
    s += "\n# C2d compile bridge (see report/C2D_HOBOT.md)\nccflags-y += -include $(src)/bpu_73_compat.h\n"
    open(mk, 'w').write(s)
log.append({"file": "drivers/soc/hobot/bpu/Makefile", "op": "ccflags-y compat header", "applied": True})

# 3. HOBOT_XJ3 Kconfig shim (symbol name from official defconfig)
shim = os.path.join(K, "arch/arm64/Kconfig")
s = open(shim).read()
if "config HOBOT_XJ3" not in s:
    s += ("\n# C2d compat shim: official xj3_perf_ubuntu_defconfig sets\n"
          "# CONFIG_HOBOT_XJ3=y; official hw_io.h gates FC_SIZE etc. on it.\n"
          "config HOBOT_XJ3\n\tbool\n\tdefault y if ARM64\n")
    open(shim, 'w').write(s)
    log.append({"file": "arch/arm64/Kconfig", "op": "config HOBOT_XJ3 shim", "applied": True})
cfg = os.path.join(K, ".config")
s = open(cfg).read()
if "CONFIG_HOBOT_XJ3=y" not in s:
    s += "CONFIG_HOBOT_XJ3=y\n"
    open(cfg, 'w').write(s)
    log.append({"file": ".config", "op": "CONFIG_HOBOT_XJ3=y", "applied": True})

rep = {"stage": "C2d: repair C2c regression + BPU evidence-based adaptations",
       "evidence": EVIDENCE, "operations": log,
       "caveat": "compat bridge is compile-level; BPU UABI/ioctl and runtime semantics unverified"}
json.dump(rep, open("report/c2d_patches.json", 'w'), indent=2)
print(json.dumps(rep, indent=2))
