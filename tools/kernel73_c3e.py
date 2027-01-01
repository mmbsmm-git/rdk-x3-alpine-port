#!/usr/bin/env python3
"""C3e: final 8 errors. Real ports where 7.3 has an equivalent API; the
sched_logger hook is ported from the official 4.14 arch/arm64/kernel/process.c
into the 7.3 generic scheduler. Sources in report/c3e_patches.json.
"""
import json, os, re

K = "bsp/linux-7.3"
log = []

EVIDENCE = [
    {"issue": "gpio_direction_output macro clashed with 7.3 legacy GPIO inline",
     "fix": "drop no-op shims, include <linux/gpio/legacy.h> (REAL 7.3 API)",
     "evidence": "v7.3 include/linux/gpio/legacy.h:57 defines gpio_direction_output; "
                 "drivers/gpio/Kconfig:6 GPIOLIB_LEGACY def_bool y"},
    {"issue": "of_property_read_bool(..., 0) stray arg from C3c greedy regex",
     "fix": "restore 2-arg call; devfreq_get_devfreq_by_phandle(dev,\"devfreq\",0)",
     "evidence": "v7.3 include/linux/of.h:316 (2 args); include/linux/devfreq.h:279-280 (3 args)"},
    {"issue": "getnstimeofday removed",
     "fix": "compat inline over ktime_get_real_ts64(struct timespec64 *)",
     "evidence": "v7.3 include/linux/timekeeping.h:44; official 4.14 get_time_sub() uses struct timespec"},
    {"issue": "register_sched_logger / unregister_sched_logger missing (official 4.14 hook)",
     "fix": "REAL PORT: hook into 7.3 kernel/sched/core.c context_switch() with static key, "
            "declare in include/linux/sched/debug.h, EXPORT_SYMBOL_GPL",
     "evidence": "official 4.14 arch/arm64/kernel/process.c:62-83 (DEFINE_STATIC_KEY_FALSE, "
                 "log_cb, EXPORT_SYMBOL_GPL) and :383-388 (call site in __switch_to); "
                 "v7.3 kernel/sched/core.c:5474 context_switch(); "
                 "official 4.14 include/linux/sched/debug.h:54-55 declarations"},
]

def ed(rel, fn, note):
    p = os.path.join(K, rel)
    if not os.path.isfile(p):
        log.append({"file": rel, "op": note, "applied": False}); return
    s = open(p, errors='replace').read(); s2 = fn(s)
    if s2 != s:
        open(p, 'w').write(s2); log.append({"file": rel, "op": note, "applied": True})
    else: log.append({"file": rel, "op": note, "applied": False})

# ---- 1. replace GPIO no-op shims with the real 7.3 legacy API ----
CB = "drivers/soc/hobot/hobot_73_compat.h"
def gpio(s):
    s = re.sub(r'/\* FUNCTIONAL DOWNGRADE: 7\.3 removed legacy gpio_.*?#define gpio_direction_output\(g, v\) hobot_gpio_direction_output\(g, v\)\n',
               '', s, flags=re.S)
    if "#include <linux/gpio/legacy.h>" not in s:
        s = s.replace("#include <linux/device/class.h>",
                      "#include <linux/device/class.h>\n#include <linux/gpio/legacy.h>")
    return s
ed(CB, gpio, "GPIO shims -> real 7.3 linux/gpio/legacy.h")

# ---- 2. devfreq-qos argument fixes ----
DQ = "drivers/soc/hobot/performance/devfreq-qos.c"
def dq(s):
    s = s.replace('of_property_read_bool(pdev->dev.of_node, "devfreq-qos,type-min", 0)',
                  'of_property_read_bool(pdev->dev.of_node, "devfreq-qos,type-min")')
    s = re.sub(r'devfreq_get_devfreq_by_phandle\(&pdev->dev,\s*0\)',
               'devfreq_get_devfreq_by_phandle(&pdev->dev, "devfreq", 0)', s)
    return s
ed(DQ, dq, "of_property_read_bool 2 args + devfreq phandle 3 args")

# ---- 3. getnstimeofday compat in the global header ----
for parent in ["drivers/soc/hobot", "drivers/media/platform/hobot"]:
    GH = os.path.join(K, parent, "hobot_global_73_compat.h")
    if not os.path.isfile(GH): continue
    s = open(GH).read()
    if "hobot_getnstimeofday" not in s:
        s = s.replace("static inline void do_gettimeofday(struct timeval *tv)",
'''/* official 4.14 getnstimeofday() is gone; 7.3 uses the timespec64 API */
static inline void hobot_getnstimeofday(struct timespec64 *ts) { ktime_get_real_ts64(ts); }
#define getnstimeofday(ts) hobot_getnstimeofday(ts)
static inline void do_gettimeofday(struct timeval *tv)''')
        open(GH, 'w').write(s)
        log.append({"file": os.path.relpath(GH, K), "op": "getnstimeofday compat", "applied": True})

# ---- 4. REAL PORT: sched_logger hook into the 7.3 generic scheduler ----
DBG = "include/linux/sched/debug.h"
def dbg(s):
    if "register_sched_logger" in s: return s
    return s.replace("#endif /* _LINUX_SCHED_DEBUG_H */",
'''/* C3e port of the official 4.14 hobot sched-logger hook
 * (arch/arm64/kernel/process.c:62-83, include/linux/sched/debug.h:54-55). */
extern int register_sched_logger(void *cb);
extern void unregister_sched_logger(void);

#endif /* _LINUX_SCHED_DEBUG_H */''')
ed(DBG, dbg, "declare sched_logger hooks")

CORE = "kernel/sched/core.c"
def core(s):
    if "register_sched_logger" in s: return s
    # static key + callback + exports, placed before context_switch()
    block = r'''
/* C3e: port of the official 4.14 CONFIG_SCHED_LOGGER hook. The official tree
 * placed it in arch/arm64/kernel/process.c::__switch_to() (lines 62-83,
 * 383-388); on 7.3 the equivalent generic site is context_switch(). */
DEFINE_STATIC_KEY_FALSE(hobot_sched_log);
static int (*hobot_log_cb)(struct task_struct *prev, struct task_struct *next);

int register_sched_logger(void *cb)
{
	if (!cb)
		return -EINVAL;
	hobot_log_cb = cb;
	static_branch_enable(&hobot_sched_log);
	return 0;
}
EXPORT_SYMBOL_GPL(register_sched_logger);

void unregister_sched_logger(void)
{
	static_branch_disable(&hobot_sched_log);
	hobot_log_cb = NULL;
}
EXPORT_SYMBOL_GPL(unregister_sched_logger);

'''
    marker = "/*\n * context_switch - switch to the new MM and the new thread's register state.\n */"
    assert marker in s, "context_switch marker missing"
    s = s.replace(marker, block + marker, 1)
    # call site, mirroring official (*log_cb)(prev, next) in __switch_to
    s = s.replace("\tprepare_task_switch(rq, prev, next);\n",
                  "\tprepare_task_switch(rq, prev, next);\n\n"
                  "\tif (static_branch_unlikely(&hobot_sched_log) && hobot_log_cb)\n"
                  "\t\t(*hobot_log_cb)(prev, next);\n", 1)
    return s
ed(CORE, core, "port sched_logger hook into 7.3 context_switch")

rep = {"stage": "C3e: final error closure (real 7.3 API ports)",
       "evidence": EVIDENCE, "operations": log,
       "functional_downgrades": [],
       "caveat": "compile-level only; sched_logger callback semantics need runtime check"}
json.dump(rep, open("report/c3e_patches.json", 'w'), indent=2)
print(json.dumps({"operations": len(log), "applied": sum(1 for x in log if x.get('applied'))}, indent=2))
