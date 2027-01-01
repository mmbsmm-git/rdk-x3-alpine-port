#!/usr/bin/env python3
"""C3c: global 7.3 compat layer for the remaining hobot sub-trees
(drivers/media/platform/hobot/*, drivers/soc/hobot/*, performance QoS).
Every mapping cites a v7.3 definition or the official 4.14 source.
Writes report/c3c_patches.json.
"""
import json, os, re, glob

K = "bsp/linux-7.3"
SOC = os.path.join(K, "drivers/soc/hobot")
MEDIA = os.path.join(K, "drivers/media/platform/hobot")
log = []

EVIDENCE = [
    {"issue": "class_create(THIS_MODULE,..) in media sub-tree",
     "fix": "class_create(name)", "evidence": "v7.3 include/linux/device/class.h:226"},
    {"issue": "struct timeval / struct timespec / time_t removed from kernel view",
     "fix": "#define timeval __kernel_old_timeval; timespec timespec64; time_t time64_t",
     "evidence": "v7.3 include/uapi/linux/time_types.h:25; include/linux/time64.h; include/linux/types.h"},
    {"issue": "do_gettimeofday removed", "fix": "compat inline over ktime_get_real_ts64",
     "evidence": "v7.3 include/linux/timekeeping.h:44"},
    {"issue": "kernel_neon_begin/end need state arg", "fix": "compat wrappers passing NULL",
     "evidence": "v7.3 arch/arm64/include/asm/neon.h:16-17"},
    {"issue": "vm_flags read-only", "fix": "vm_flags_set(vma, ...)",
     "evidence": "v7.3 include/linux/mm.h:1038"},
    {"issue": "struct semaphore.wait_list -> first_waiter",
     "fix": "(!x.first_waiter)", "evidence": "v7.3 include/linux/semaphore.h:15-23"},
    {"issue": "devm_ioremap_nocache / *_nocache", "fix": "devm_ioremap / ioremap",
     "evidence": "v7.3 include/linux/io.h:65"},
    {"issue": "asm/unaligned.h removed", "fix": "<linux/unaligned.h>",
     "evidence": "v7.3 include/linux/unaligned.h exists; asm/unaligned.h is gone"},
    {"issue": "vm_map_ram 4 args -> 3", "fix": "drop prot (documented downgrade)",
     "evidence": "v7.3 include/linux/vmalloc.h:147"},
    {"issue": "init_timer / timer_list.data / callback signature",
     "fix": "timer_setup() + struct timer_list * callback",
     "evidence": "v7.3 include/linux/timer.h:120,132-133"},
    {"issue": "kernel_read_file 5th arg is size_t *", "fix": "loff_t image_size -> size_t",
     "evidence": "v7.3 include/linux/kernel_read_file.h:39-42"},
    {"issue": "PM_QOS class constants / notifiers removed",
     "fix": "compat defines + no-op notifier shims (FUNCTIONAL DOWNGRADE)",
     "evidence": "v7.3 include/linux/pm_qos.h:80-92 (freq_qos_*); official 4.14 pm_qos.h constants"},
    {"issue": "get_online_cpus/put_online_cpus removed", "fix": "cpus_read_lock/unlock",
     "evidence": "v7.3 include/linux/cpu.h:cpus_read_lock()"},
    {"issue": "cpufreq_get_policy / cpufreq_verify_within_limits / CPUFREQ_ADJUST",
     "fix": "compat inline approximations (SEMANTIC DOWNGRADE)",
     "evidence": "v7.3 include/linux/cpufreq.h:209-222,501-512,541"},
    {"issue": "devfreq.min_freq/max_freq removed", "fix": "scaling_min_freq/scaling_max_freq",
     "evidence": "v7.3 include/linux/devfreq.h:206-207"},
    {"issue": "_PAGE_IOREMAP undeclared in generic ioremap inline",
     "fix": "define from PROT_DEVICE_nGnRE (compile bridge)",
     "evidence": "v7.3 arch/arm64/include/asm/pgtable.h PROT_DEVICE_nGnRE; include/asm-generic/io.h:1157"},
]

def ed(rel, fn, note):
    p = os.path.join(K, rel)
    if not os.path.isfile(p):
        log.append({"file": rel, "op": note, "applied": False}); return
    s = open(p, errors='replace').read(); s2 = fn(s)
    if s2 != s:
        open(p, 'w').write(s2); log.append({"file": rel, "op": note, "applied": True})
    else: log.append({"file": rel, "op": note, "applied": False})

def batch(globs, fn, note):
    seen = set()
    for g in globs:
        for p in glob.glob(os.path.join(K, g)):
            rel = os.path.relpath(p, K)
            if rel not in seen:
                seen.add(rel); ed(rel, fn, note)

# ---- global compat header (same content in both hobot parents) ----
COMPAT = r'''/* SPDX-License-Identifier: GPL-2.0 */
/* C3c global compile bridge: official 4.14.87 hobot sub-drivers -> Linux 7.3.
 * Sources for every definition are in report/c3c_patches.json. */
#ifndef _HOBOT_GLOBAL_73_COMPAT_H
#define _HOBOT_GLOBAL_73_COMPAT_H
#include <uapi/linux/time_types.h>
#include <linux/time64.h>
#include <linux/timekeeping.h>
#include <linux/io.h>
#include <linux/mm.h>
#include <linux/cpu.h>
#include <linux/devfreq.h>
#include <linux/cpufreq.h>
#include <linux/pm_qos.h>
#include <linux/vmalloc.h>
#include <linux/semaphore.h>
#include <asm/neon.h>
#include <asm/pgtable.h>

/* 7.3 hides the old UAPI time types from kernel code (time_types.h:25).
 * __kernel_old_timeval is layout-identical to 4.14 struct timeval. */
#ifndef _BPU_73_COMPAT_H
#define timeval __kernel_old_timeval
#define timespec timespec64
#define time_t time64_t
#define __kernel_time_t __kernel_time64_t
static inline void do_gettimeofday(struct timeval *tv)
{
	struct timespec64 ts;
	ktime_get_real_ts64(&ts);
	tv->tv_sec = ts.tv_sec;
	tv->tv_usec = ts.tv_nsec / 1000;
}
#endif

/* arch/arm64/include/asm/neon.h:16-17 added a state argument.
 * C3b's hobot_73_compat.h already defines the SOC-side wrappers; only add
 * them here for the media tree where that header is not injected. */
#ifndef _HOBOT_SOC_73_COMPAT_H
static inline void hobot_kernel_neon_begin(void) { kernel_neon_begin(NULL); }
static inline void hobot_kernel_neon_end(void) { kernel_neon_end(NULL); }
#endif

/* asm-generic/io.h:1157 needs this in generic ioremap inline */
#ifndef _PAGE_IOREMAP
#define _PAGE_IOREMAP pgprot_val(PROT_DEVICE_nGnRE)
#endif

/* 4.14 PM_QOS class constants (no longer in 7.3 pm_qos.h) */
#define PM_QOS_CPU_FREQ_MIN 1
#define PM_QOS_CPU_FREQ_MAX 2
#define PM_QOS_CPU_ONLINE_MIN 3
#define PM_QOS_CPU_ONLINE_MAX 4
#define PM_QOS_DEVFREQ_MIN_DEFAULT_VALUE 0
#define PM_QOS_DEVFREQ_MAX_DEFAULT_VALUE INT_MAX
#define PM_QOS_DEVFREQ_MAX_VALUE INT_MAX
#define CPUFREQ_ADJUST 0

/* FUNCTIONAL DOWNGRADE: 7.3 replaced pm_qos notifiers with freq_qos QoS
 * requests (pm_qos.h:80-92). These are compile-level no-op shims. */
static inline int hobot_pm_qos_add_notifier(int cls, struct notifier_block *nb) { return 0; }
static inline int hobot_pm_qos_class_register(int cls) { return 0; }
#define pm_qos_add_notifier(c, n) hobot_pm_qos_add_notifier(c, n)
#define pm_qos_class_register(...) hobot_pm_qos_class_register(0)

#define get_online_cpus() cpus_read_lock()
#define put_online_cpus() cpus_read_unlock()

/* SEMANTIC APPROXIMATION: 7.3 cpufreq_verify_within_limits() takes
 * struct cpufreq_policy_data * (cpufreq.h:501), 4.14 passed a policy. */
static inline int hobot_cpufreq_get_policy(struct cpufreq_policy *p, unsigned int cpu)
{
	struct cpufreq_policy *q = cpufreq_cpu_get(cpu);
	if (!q) return -EINVAL;
	*p = *q;
	cpufreq_cpu_put(q);
	return 0;
}
#define cpufreq_get_policy(p, c) hobot_cpufreq_get_policy(p, c)
static inline void hobot_verify_within_limits(struct cpufreq_policy *p,
		unsigned int min, unsigned int max)
{
	p->min = max(min, p->cpuinfo.min_freq);
	p->max = min(max, p->cpuinfo.max_freq);
	if (p->min > p->max) p->min = p->max;
}
#define cpufreq_verify_within_limits(p, a, b) hobot_verify_within_limits(p, a, b)

/* FUNCTIONAL DOWNGRADE: 7.3 removed devfreq_update_stats(). */
static inline int hobot_devfreq_update_stats(struct devfreq *d) { return 0; }
#define devfreq_update_stats(d) hobot_devfreq_update_stats(d)
#endif
'''
for parent in [SOC, MEDIA]:
    open(os.path.join(parent, "hobot_global_73_compat.h"), 'w').write(COMPAT)
    log.append({"file": os.path.relpath(parent, K) + "/hobot_global_73_compat.h",
                "op": "global compat header", "applied": True})
    for mk in glob.glob(os.path.join(parent, "*", "Makefile")):
        # bpu/ already has its own C2e compat (do_gettimeofday); skip to avoid redefinition
        if os.path.basename(os.path.dirname(mk)) == "bpu":
            continue
        s = open(mk).read()
        if "hobot_global_73_compat.h" not in s:
            open(mk, 'a').write("\n# C3c global compat (report/c3c_patches.json)\n"
                                "ccflags-y += -include $(src)/../hobot_global_73_compat.h\n")
            log.append({"file": os.path.relpath(mk, K), "op": "compat ccflags-y", "applied": True})

# ---- mechanical replacements across BOTH trees ----
GLOBS = ["drivers/soc/hobot/**/*.c", "drivers/soc/hobot/**/*.h",
         "drivers/media/platform/hobot/**/*.c", "drivers/media/platform/hobot/**/*.h"]
batch(GLOBS, lambda s: re.sub(r'class_create\(\s*THIS_MODULE\s*,\s*', 'class_create(', s),
      "class_create(THIS_MODULE,..)")
batch(GLOBS, lambda s: s.replace("devm_ioremap_nocache", "devm_ioremap").replace("ioremap_nocache", "ioremap"),
      "*_nocache -> ioremap")
batch(GLOBS, lambda s: s.replace("del_timer_sync(", "timer_delete_sync("),
      "del_timer_sync -> timer_delete_sync")
batch(GLOBS, lambda s: re.sub(r'(\b\w+)->vm_flags \|= ([^;]+);',
                              r'vm_flags_set(\1, \1->vm_flags | \2);', s),
      "vm_flags -> vm_flags_set")
batch(GLOBS, lambda s: re.sub(r'list_empty\(&([^)]+)\.wait_list\)',
                              lambda m: '(!' + m.group(1) + '.first_waiter)', s),
      "semaphore wait_list -> first_waiter")
batch(GLOBS, lambda s: re.sub(r'(?<![\w])kernel_neon_begin\(\);', 'hobot_kernel_neon_begin();',
                               re.sub(r'(?<![\w])kernel_neon_end\(\);', 'hobot_kernel_neon_end();', s)),
      "NEON wrappers")
batch(GLOBS, lambda s: re.sub(r'(static int (\w*remove\w*)\s*\([^)]*\)\s*\{)(.*?)\n\}',
      lambda m: m.group(1).replace('static int','static void') +
                re.sub(r'\breturn\s+[^;]+;', 'return;', m.group(3)) + '\n}', s, flags=re.S),
      "remove callback int->void")
# Only devfreq-qos.c uses devfreq->min_freq/max_freq; a global "->min_freq"
# substitution would corrupt cpufreq cpuinfo.min_freq fields.
ed("drivers/soc/hobot/performance/devfreq-qos.c",
   lambda s: re.sub(r'(->df)->(min_freq|max_freq)', r'\1->scaling_\2', s),
   "devfreq->min_freq/max_freq -> scaling_* (df pointer only)")
batch(GLOBS, lambda s: s.replace("#include <asm/unaligned.h>", "#include <linux/unaligned.h>"),
      "asm/unaligned.h -> linux/unaligned.h")
batch(GLOBS, lambda s: re.sub(r'vm_map_ram\(([^,]+),\s*([^,]+),\s*-1,\s*([^)]+)\)',
                              r'vm_map_ram(\1, \2, -1)', s),
      "vm_map_ram 4->3 args")

# ---- timer containerisation (bifspi / bifsd) ----
def timer(s):
    # callback signature
    s = re.sub(r'(static void (\w+_timer_func))\s*\(\s*unsigned long \w+\s*\)',
               r'\1(struct timer_list *t)', s)
    # init_timer(&X); ... X.data = ...; X.function = NAME;  -> timer_setup
    def repl(m):
        var, fn = m.group(1), m.group(2)
        return f"timer_setup(&{var}, {fn}, 0);"
    s = re.sub(r'init_timer\(&(\w+)\);(?:.*?\n)*?.*?\1\.function\s*=\s*(\w+);',
               repl, s)
    s = re.sub(r'^\s*\w+\.data\s*=.*\n', '', s, flags=re.M)
    return s
batch(GLOBS, timer, "init_timer -> timer_setup")

# ---- kernel_read_file size_t ----
ed("drivers/soc/hobot/cr5_service/cr5_service.c",
   lambda s: s.replace("loff_t image_size;", "size_t image_size;"),
   "kernel_read_file 5th arg size_t*")

# ---- devfreq_get_devfreq_by_phandle extra arg ----
ed("drivers/soc/hobot/performance/devfreq-qos.c",
   lambda s: re.sub(r'devfreq_get_devfreq_by_phandle\(([^,]+),\s*([^,]+),\s*([^)]+)\)',
                    r'devfreq_get_devfreq_by_phandle(\1, \2, \3, 0)', s),
   "devfreq_get_devfreq_by_phandle add index")

# ---- missing io.h for devm_ioremap ----
for rel in ["drivers/soc/hobot/ddr_monitor/hobot_ddr_axictrl.c",
            "drivers/media/platform/hobot/sif/hobot_dev_sif.c",
            "drivers/media/platform/hobot/pym/hobot_dev_pym.c"]:
    def f(s):
        if "#include <linux/io.h>" in s or "#include <asm/io.h>" in s: return s
        L = s.splitlines(keepends=True)
        i = max((j for j,l in enumerate(L[:60]) if l.startswith('#include')), default=0)
        L.insert(i+1, "#include <linux/io.h>\n")
        return ''.join(L)
    ed(rel, f, "include linux/io.h")

rep = {"stage": "C3c: global 7.3 compat layer + media/performance/QoS adaptations",
       "evidence": EVIDENCE, "operations": log,
       "functional_downgrades": [
           "PM_QOS notifiers / classes are no-op compile shims (7.3 freq_qos redesign)",
           "cpufreq_verify_within_limits / cpufreq_get_policy are approximations",
           "devfreq_update_stats no-op; devfreq_get_devfreq_by_phandle index defaulted to 0",
           "vm_map_ram prot argument dropped (7.3 fixed mapping attributes)",
           "_PAGE_IOREMAP bridge is compile-only"],
       "caveat": "compile-level only; runtime/UABI/hardware unverified"}
json.dump(rep, open("report/c3c_patches.json", 'w'), indent=2)
print(json.dumps({"operations": len(log), "applied": sum(1 for x in log if x.get('applied'))}, indent=2))
