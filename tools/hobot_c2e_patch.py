#!/usr/bin/env python3
"""C2e: four verified slices of the remaining 269 errors.
 - Fix the C2d timeval bridge with the REAL 7.3 kernel-visible type.
 - class_create() at the remaining call sites (names from official sources).
 - Generalise the clk determine_rate wrapper to the other 5 clk files.
 - send_sig_info -> do_send_sig_info(..., PIDTYPE_PID) + kernel_siginfo_t.
All mappings cite v7.3 headers. Writes report/c2e_patches.json.
"""
import json, os, re

K = "bsp/linux-7.3"
log = []

EVIDENCE = [
    {"issue": "C2d bridge used uapi/linux/time.h (timeval hidden by __KERNEL__)",
     "fix": "#define timeval __kernel_old_timeval via <uapi/linux/time_types.h>",
     "evidence": "v7.3 include/uapi/linux/time_types.h:24-29 struct __kernel_old_timeval; "
                 "include/uapi/linux/time.h:8,17 timeval is !__KERNEL__ only"},
    {"issue": "class_create(THIS_MODULE, ...) remaining sites",
     "fix": "class_create(name)", "evidence": "v7.3 include/linux/device/class.h:226; "
                                              "official bif_dev_sd.c uses \"x2_sd\", hobot_dev_ipu.c uses X3_IPU_NAME"},
    {"issue": "clk_ops.round_rate in 5 more clk files",
     "fix": "per-file determine_rate wrapper (like C2c laintpll)",
     "evidence": "v7.3 include/linux/clk-provider.h:71-78,563; clk_hw_round_rate still exported"},
    {"issue": "send_sig_info / struct siginfo removed",
     "fix": "do_send_sig_info(..., PIDTYPE_PID) + kernel_siginfo_t",
     "evidence": "v7.3 include/linux/signal.h:282; include/linux/signal_types.h:12-14"},
]

def edit(path, fn):
    p = os.path.join(K, path)
    if not os.path.isfile(p):
        log.append({"file": path, "op": "MISSING", "applied": False}); return
    s = open(p, errors='replace').read()
    s2, info = fn(s)
    if s2 != s:
        open(p, 'w').write(s2)
        log.append({"file": path, **info, "applied": True})
    else:
        log.append({"file": path, **info, "applied": False})

def sub(path, old, new, expect=None):
    edit(path, (lambda s, o=old, n=new, e=expect:
                (s.replace(o, n), {"pattern": o[:70], "occurrences": s.count(o),
                                   "matches_expected": (e is None or s.count(o) == e)})))

# ---- 1. REAL timeval bridge (replaces the ineffective C2d include) ----
COMPAT = r'''/* SPDX-License-Identifier: GPL-2.0 */
/* C2e bridge for the official 4.14.87 BPU driver on Linux 7.3.
 * v7.3 include/uapi/linux/time.h hides struct timeval behind !__KERNEL__;
 * include/uapi/linux/time_types.h:25 provides the layout-identical
 * struct __kernel_old_timeval (tv_sec/tv_usec), visible to kernel code.
 * Mapping it back to `struct timeval` keeps the official UABI layout. */
#ifndef _BPU_73_COMPAT_H
#define _BPU_73_COMPAT_H
#include <uapi/linux/time_types.h>
#include <linux/vmalloc.h>
#include <linux/timekeeping.h>
#define timeval __kernel_old_timeval

/* v7.3 removed do_gettimeofday(); ktime_get_real_ts64() is the real
 * replacement (include/linux/timekeeping.h:44). */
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
log.append({"file": "drivers/soc/hobot/bpu/bpu_73_compat.h",
            "op": "replace with __kernel_old_timeval bridge", "applied": True})

# ---- 2. class_create remaining call sites ----
sub("drivers/soc/hobot/bif_lite/bif_dev_sd.c",
    'class_create(THIS_MODULE, "x2_sd")', 'class_create("x2_sd")', 2)
sub("drivers/media/platform/hobot/ipu/hobot_dev_ipu.c",
    "class_create(THIS_MODULE, X3_IPU_NAME)", "class_create(X3_IPU_NAME)", 1)
# ipu remove callback int -> void
def fix_remove(s):
    m = re.search(r'(static int (\w*remove\w*)\s*\([^)]*\)\s*\{)(.*?)\n\}', s, re.S)
    if not m: return s, {"op": "remove callback", "note": "no int-returning remove found"}
    s2 = s[:m.start()] + m.group(1).replace('static int', 'static void') + \
         m.group(3).replace('return 0;', 'return;') + '\n}' + s[m.end():]
    return s2, {"op": "remove callback int->void", "function": m.group(2)}
edit("drivers/media/platform/hobot/ipu/hobot_dev_ipu.c", fix_remove)

# ---- 3. clk determine_rate wrappers for the other 5 files ----
CLK = [
    ("drivers/clk/hobot/fracpll.c", "fracpll_round_rate", "fracpll", ".round_rate = &fracpll_round_rate,"),
    ("drivers/clk/hobot/div-gate.c", "div_gate_clk_round_rate", "div_gate_clk", ".round_rate = &div_gate_clk_round_rate,"),
    ("drivers/clk/hobot/endiv.c", "endiv_clk_round_rate", "endiv_clk", ".round_rate = &endiv_clk_round_rate,"),
    ("drivers/clk/hobot/cpu-clk-x3.c", "cpuclk_round_rate", "cpuclk", ".round_rate = cpuclk_round_rate,"),
    ("drivers/clk/hobot/cnn-clk-x3.c", "cnnclk_round_rate", "cnnclk", ".round_rate = cnnclk_round_rate,"),
]
for path, fn, pref, opsline in CLK:
    def f(s, fn=fn, pref=pref, opsline=opsline):
        if pref + "_determine_rate" in s:
            return s, {"op": "determine_rate", "note": "already present"}
        wrap = (f"/* C2e: 7.3 clk_ops.determine_rate() replaces round_rate().\n"
                f" * Bridge via clk_rate_request (v7.3 clk-provider.h:71,563).\n"
                f" * SEMANTIC APPROXIMATION: parent-rate selection needs review. */\n"
                f"static int {pref}_determine_rate(struct clk_hw *hw,\n"
                f"\t\t\t\tstruct clk_rate_request *req)\n"
                f"{{\n"
                f"\treq->rate = {fn}(hw, req->rate, &req->best_parent_rate);\n"
                f"\treturn 0;\n"
                f"}}\n\n")
        s = s.replace("static const struct clk_ops", wrap + "static const struct clk_ops", 1)
        s = s.replace(opsline, f".determine_rate = &{pref}_determine_rate,")
        return s, {"op": "determine_rate wrapper", "function": fn,
                   "opsline_found": opsline in open(os.path.join(K, path)).read()}
    edit(path, f)

# ---- 4. signal ----
ip = "drivers/media/platform/hobot/ipu/hobot_dev_ipu.c"
sub(ip, "struct siginfo info;", "kernel_siginfo_t info;", 1)
sub(ip, "sizeof(struct siginfo)", "sizeof(kernel_siginfo_t)", 1)
sub(ip, "send_sig_info(SIGPOLL, &info, current_task)",
    "do_send_sig_info(SIGPOLL, &info, current_task, PIDTYPE_PID)", 1)
def add_inc(s):
    if "<linux/signal_types.h>" in s: return s, {"op": "include", "note": "already"}
    lines = s.splitlines(keepends=True)
    idx = max((i for i, l in enumerate(lines[:140]) if l.startswith('#include')), default=0)
    lines.insert(idx + 1, "#include <linux/signal_types.h>\n")
    return ''.join(lines), {"op": "include <linux/signal_types.h>"}
edit(ip, add_inc)

rep = {"stage": "C2e: timeval bridge fix + class_create + clk wrappers + signal",
       "evidence": EVIDENCE, "operations": log,
       "caveat": "compile-level; determine_rate wrappers are semantic approximations; UABI/runtime unverified"}
json.dump(rep, open("report/c2e_patches.json", 'w'), indent=2)
print(json.dumps({"operations": len(log), "applied": sum(1 for x in log if x.get('applied'))}, indent=2))
for x in log:
    if not x.get('applied'): print("NOT APPLIED:", x)
