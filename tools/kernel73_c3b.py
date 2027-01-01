#!/usr/bin/env python3
"""C3b: evidence-based adaptation of the hobot sub-directories exposed by the
C3 full-tree build (148 errors, mostly OUTSIDE the C2 first-8-target set).
Every mapping cites a v7.3 definition or the official 4.14 source.
Writes report/c3b_patches.json.
"""
import json, os, re, glob

K = "bsp/linux-7.3"
O = "bsp/kernel-4.14"
root = os.path.join(K, "drivers/soc/hobot")
log = []

EVIDENCE = [
    {"issue": "27x 'invalid use of undefined type struct platform_device'",
     "fix": "include <linux/platform_device.h> where missing",
     "evidence": "official bifspi/cpu_cal files omit it; 7.3 no longer pulls it transitively"},
    {"issue": "class_create(THIS_MODULE, name)", "fix": "class_create(name)",
     "evidence": "v7.3 include/linux/device/class.h:226"},
    {"issue": "devm_ioremap_nocache / ioremap_nocache", "fix": "devm_ioremap / ioremap",
     "evidence": "v7.3 include/linux/io.h:65; no *_nocache in 7.3"},
    {"issue": "del_timer_sync", "fix": "timer_delete_sync",
     "evidence": "v7.3 include/linux/timer.h:166"},
    {"issue": "vm_flags read-only", "fix": "vm_flags_set()",
     "evidence": "v7.3 include/linux/mm.h:1038"},
    {"issue": "linux/of_gpio.h removed (4 files)", "fix": "drop include if no of_gpio_* call",
     "evidence": "v7.3 has no include/linux/of_gpio.h (404)"},
    {"issue": "class_attribute show/store signature", "fix": "const struct class *, const struct class_attribute *",
     "evidence": "v7.3 include/linux/device/class.h:167-173"},
    {"issue": "kernel_neon_begin/end need state arg", "fix": "compat inline wrappers passing NULL",
     "evidence": "v7.3 arch/arm64/include/asm/neon.h:16-17; arch/arm64/kernel/fpsimd.c:1890"},
    {"issue": "NETLINK_DIAG removed", "fix": "#define NETLINK_DIAG 23",
     "evidence": "official 4.14 include/uapi/linux/netlink.h:32"},
    {"issue": "fb_class not declared", "fix": "extern struct class *fb_class (compile bridge)",
     "evidence": "v7.3 drivers/video/fbdev/core/fbmem.c:31 defines it; fb.h has no extern"},
    {"issue": "kernel_read_file / READING_KEXEC_IMAGE", "fix": "include kernel_read_file.h + new signature",
     "evidence": "v7.3 include/linux/kernel_read_file.h:9-42, fs/kernel_read_file.c:35"},
    {"issue": "panic_notifier_list", "fix": "include <linux/panic_notifier.h>",
     "evidence": "v7.3 include/linux/panic_notifier.h:8"},
    {"issue": "linux/dma-contiguous.h removed", "fix": "drop (cma.h already included)",
     "evidence": "v7.3 has no linux/dma-contiguous.h; official file also includes <linux/cma.h>"},
    {"issue": "governor.h removed", "fix": "drop (unused include)",
     "evidence": "v7.3 has no devfreq/governor.h; official devfreq-qos.c only includes it"},
    {"issue": "vmalloc/vfree implicit", "fix": "include <linux/vmalloc.h>",
     "evidence": "v7.3 include/linux/vmalloc.h:151,214"},
    {"issue": "devm_pinctrl_get implicit", "fix": "include <linux/pinctrl/consumer.h>",
     "evidence": "v7.3 include/linux/pinctrl/consumer.h"},
]

def ed(rel, fn, note, base=K):
    p = os.path.join(base, rel)
    if not os.path.isfile(p):
        log.append({"file": rel, "op": note, "applied": False}); return
    s = open(p, errors='replace').read(); s2 = fn(s)
    if s2 != s:
        open(p, 'w').write(s2); log.append({"file": rel, "op": note, "applied": True})
    else: log.append({"file": rel, "op": note, "applied": False})

def add_inc(rel, hdr):
    def f(s):
        if hdr in s: return s
        L = s.splitlines(keepends=True)
        idx = max((i for i,l in enumerate(L[:80]) if l.startswith('#include')), default=0)
        L.insert(idx+1, f"#include {hdr}\n")
        return ''.join(L)
    ed(rel, f, f"include {hdr}")

def batch(globs, fn, note):
    for g in globs:
        for p in glob.glob(os.path.join(K, g)):
            ed(os.path.relpath(p, K), fn, note)

# ---- 1. mechanical, evidence-proven replacements across ALL hobot .c ----
batch(["drivers/soc/hobot/**/*.c"],
      lambda s: re.sub(r'class_create\(\s*THIS_MODULE\s*,\s*', 'class_create(', s),
      "class_create(THIS_MODULE,..) -> class_create(..)")
batch(["drivers/soc/hobot/**/*.c"],
      lambda s: s.replace("devm_ioremap_nocache", "devm_ioremap").replace("ioremap_nocache", "ioremap"),
      "*_nocache -> ioremap")
batch(["drivers/soc/hobot/**/*.c"],
      lambda s: s.replace("del_timer_sync(", "timer_delete_sync("),
      "del_timer_sync -> timer_delete_sync")
batch(["drivers/soc/hobot/**/*.c"],
      lambda s: s.replace("pvma->vm_flags |= VM_IO;", "vm_flags_set(pvma, pvma->vm_flags | VM_IO);")
                 .replace("pvma->vm_flags |= VM_LOCKED;", "vm_flags_set(pvma, pvma->vm_flags | VM_LOCKED);")
                 .replace("vma->vm_flags |= VM_IO;", "vm_flags_set(vma, vma->vm_flags | VM_IO);")
                 .replace("vma->vm_flags |= VM_LOCKED;", "vm_flags_set(vma, vma->vm_flags | VM_LOCKED);"),
      "vm_flags -> vm_flags_set")

# ---- 2. missing includes ----
for f in ["drivers/soc/hobot/bifspi/hobot_bifspi.c",
          "drivers/soc/hobot/cpu_cal/hobot_cpu_cal_cdev.c"]:
    add_inc(f, "<linux/platform_device.h>")
add_inc("drivers/soc/hobot/bifspi/hobot_bifspi.c", "<linux/pinctrl/consumer.h>")
add_inc("drivers/soc/hobot/ddr_monitor/hobot_ddr_monitor.c", "<linux/vmalloc.h>")
add_inc("drivers/soc/hobot/ddr_monitor/hobot_ddr_ecc.c", "<linux/panic_notifier.h>")
add_inc("drivers/soc/hobot/cr5_service/cr5_service.c", "<linux/kernel_read_file.h>")

# ---- 3. removed headers ----
def drop_ofgpio(s):
    if "#include <linux/of_gpio.h>" in s and not re.search(r'\b(of_get_named_gpio|of_get_gpio|of_gpio_)\b', s):
        return s.replace("#include <linux/of_gpio.h>",
                         "/* C3b: 7.3 removed linux/of_gpio.h (no of_gpio_* calls here) */")
    return s
batch(["drivers/soc/hobot/**/*.c"], drop_ofgpio, "drop stale of_gpio.h")
ed("drivers/soc/hobot/performance/devfreq-qos.c",
   lambda s: s.replace("#include <governor.h>", "/* C3b: 7.3 has no devfreq/governor.h */"),
   "drop governor.h")
ed("drivers/soc/hobot/ddr_monitor/hobot_ddr_mpu.c",
   lambda s: s.replace("#include <linux/dma-contiguous.h>", "/* C3b: 7.3 removed dma-contiguous.h; cma.h used */"),
   "drop dma-contiguous.h")

# ---- 4. socinfo class_attribute signature (30 errors) ----
def socinfo(s):
    s = s.replace("struct class *class,", "const struct class *class,")
    s = s.replace("struct class *class, struct class_attribute *attr,",
                  "const struct class *class, const struct class_attribute *attr,")
    s = re.sub(r'(ssize_t \w+\(const struct class \*class,\s*)struct class_attribute \*attr,',
               r'\1const struct class_attribute *attr,', s)
    return s
ed("drivers/soc/hobot/socinfo/socinfo.c", socinfo, "class_attribute callbacks const-qualified")

# ---- 5. cr5 kernel_read_file new signature ----
def cr5(s):
    return s.replace("kernel_read_file(fp, &image_data, &image_size,\n\t\t\t\t\tINT_MAX, READING_KEXEC_IMAGE);",
                     "kernel_read_file(fp, 0, &image_data, INT_MAX,\n\t\t\t\t\t&image_size, READING_KEXEC_IMAGE);")
ed("drivers/soc/hobot/cr5_service/cr5_service.c", cr5,
   "kernel_read_file: 7.3 offset + buf_size/file_size order")

# ---- 6. shared compat header for NEON / NETLINK_DIAG / fb_class ----
COMPAT = r'''/* SPDX-License-Identifier: GPL-2.0 */
/* C3b compile bridge for official 4.14.87 hobot sub-drivers on Linux 7.3.
 * Every definition here has a concrete source; see report/c3b_patches.json. */
#ifndef _HOBOT_SOC_73_COMPAT_H
#define _HOBOT_SOC_73_COMPAT_H
#include <linux/device/class.h>

/* official 4.14 include/uapi/linux/netlink.h:32 (custom protocol 23) */
#ifndef NETLINK_DIAG
#define NETLINK_DIAG 23
#endif

/* v7.3 drivers/video/fbdev/core/fbmem.c:31 defines struct class *fb_class
 * but include/linux/fb.h no longer declares it. COMPILE BRIDGE ONLY:
 * the symbol is not EXPORT_SYMBOL'd in 7.3, so module load needs review. */
extern struct class *fb_class;

/* v7.3 arch/arm64/include/asm/neon.h:16-17 added a state argument.
 * NULL means non-preemptible context (see fpsimd.c:1895); SEMANTIC APPROXIMATION. */
#include <asm/neon.h>
static inline void hobot_kernel_neon_begin(void) { kernel_neon_begin(NULL); }
static inline void hobot_kernel_neon_end(void) { kernel_neon_end(NULL); }
#endif
'''
open(os.path.join(root, "hobot_73_compat.h"), 'w').write(COMPAT)
# inject into the directories that need it
DIRS = ["diag", "iar", "bifspi", "bifsd", "bif_sio", "ddr_monitor", "cr5_service",
        "cpu_cal", "socinfo", "performance", "debug", "vcam", "bif_base", "sscg"]
for d in DIRS:
    mk = os.path.join(root, d, "Makefile")
    if not os.path.isfile(mk): continue
    s = open(mk).read()
    if "hobot_73_compat.h" not in s:
        open(mk, 'a').write("\n# C3b compile bridge (report/c3b_patches.json)\nccflags-y += -include $(src)/../hobot_73_compat.h\n")
        log.append({"file": f"drivers/soc/hobot/{d}/Makefile", "op": "compat ccflags-y", "applied": True})
# NEON calls
ed("drivers/soc/hobot/iar/hobot_rotation_neon64.c",
   lambda s: s.replace("kernel_neon_begin();", "hobot_kernel_neon_begin();")
              .replace("kernel_neon_end();", "hobot_kernel_neon_end();"),
   "NEON begin/end -> compat wrappers")

# ---- 7. remove callbacks int -> void (remaining dirs) ----
def fix_remove(s):
    return re.sub(r'(static int (\w*remove\w*)\s*\([^)]*\)\s*\{)(.*?)\n\}',
                  lambda m: m.group(1).replace('static int','static void') +
                            m.group(3).replace('return 0;','return;') + '\n}', s, flags=re.S)
batch(["drivers/soc/hobot/**/*.c"], fix_remove, "remove callback int->void")

rep = {"stage": "C3b: adapt hobot sub-directories exposed by full-tree build",
       "evidence": EVIDENCE, "operations": log,
       "functional_downgrades": [
           "kernel_neon wrappers pass NULL (non-preemptible assumption)",
           "fb_class extern is a compile bridge; module symbol resolution unverified",
           "socinfo callback bodies still use non-const local usage (compiles)"],
       "caveat": "timer/PM_QOS porting deferred to next batch; no hardware validation"}
json.dump(rep, open("report/c3b_patches.json", 'w'), indent=2)
print(json.dumps({"operations": len(log), "applied": sum(1 for x in log if x.get('applied'))}, indent=2))
