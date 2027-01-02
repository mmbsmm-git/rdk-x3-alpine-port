#!/usr/bin/env python3
"""C3j: adapt the official mipi/ and ips/ sub-trees that only entered the build
after C3i restored `obj-y += hobot/`. Each mapping cites v7.3 or official sources.
"""
import json, os, re

K = "bsp/linux-7.3"
M = os.path.join(K, "drivers/media/platform/hobot/mipi")
I = os.path.join(K, "drivers/media/platform/hobot/ips")
log = []
EVIDENCE = [
    {"issue": "mipi/ips missing headers", "fix": "seq_file.h / pinctrl/consumer.h; drop of_gpio.h",
     "evidence": "v7.3 include/linux/seq_file.h (seq_printf/single_open/seq_read/seq_lseek/"
                 "single_release); include/linux/pinctrl/consumer.h (devm_pinctrl_get/"
                 "pinctrl_lookup_state/pinctrl_select_state); of_gpio.h removed in 7.3"},
    {"issue": "init_timer / timer_list.data / callback(unsigned long data)",
     "fix": "timer_setup() + struct timer_list * callback + timer_container_of()",
     "evidence": "v7.3 include/linux/timer.h:121 timer_setup, :133 timer_container_of; "
                 "official 4.14 hobot_mipi_host.c:3850-3855, hobot_mipi_dev.c:2653-2658"},
    {"issue": "send_sig_info argument 2 incompatible (struct siginfo *)",
     "fix": "struct kernel_siginfo",
     "evidence": "v7.3 kernel/signal.c:1296 do_send_sig_info(..., struct kernel_siginfo *); "
                 "include/linux/signal.h:26 kernel_siginfo"},
]

def ed(rel, fn, note):
    p = os.path.join(K, rel)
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
        i = max((j for j,l in enumerate(L[:60]) if l.startswith('#include')), default=0)
        L.insert(i+1, f"#include {hdr}\n")
        return ''.join(L)
    ed(rel, f, f"include {hdr}")

# ---- headers ----
add_inc("drivers/media/platform/hobot/mipi/hobot_mipi_dphy.c", "<linux/seq_file.h>")
add_inc("drivers/media/platform/hobot/mipi/hobot_mipi_host.c", "<linux/pinctrl/consumer.h>")
ed("drivers/media/platform/hobot/ips/hobot_dev_ips.c",
   lambda s: s.replace("#include <linux/of_gpio.h>\n", ""),
   "drop removed linux/of_gpio.h")

# ---- timer containerisation (mipi host + dev) ----
def timer(s):
    # callback signature (C3c may have already converted it)
    s = re.sub(r'(static void (\w+_timer_func))\s*\(\s*unsigned long \w+\s*\)',
               r'\1(struct timer_list *t)', s)
    # body: (TYPE *)data -> timer_container_of(var, t, diag_timer)
    s = re.sub(r'(\w+_t \*(\w+)) = \(\w+_t \*\)data;',
               r'\1 = timer_container_of(\2, t, diag_timer);', s)
    # init_timer(&X->diag_timer); ... X->diag_timer.function = FN;
    # -> timer_setup(&X->diag_timer, FN, 0), KEEP the official .expires block
    # (only the init/.data/.function lines are 4.14-only).
    while True:
        m = re.search(r'init_timer\(&([\w\->]+)\);', s)
        if not m: break
        expr = m.group(1)
        fm = re.search(re.escape(expr) + r'\.function\s*=\s*(\w+);', s[m.end():])
        if not fm: break
        fn = fm.group(1)
        s = s[:m.start()] + f"timer_setup(&{expr}, {fn}, 0);" + s[m.end():]
        # delete the .function and .data lines for this timer
        s = re.sub(r'^\s*' + re.escape(expr) + r'\.function\s*=.*\n', '', s, flags=re.M)
        s = re.sub(r'^\s*' + re.escape(expr) + r'\.data\s*=.*\n', '', s, flags=re.M)
    return s
for f in ["hobot_mipi_host.c", "hobot_mipi_dev.c"]:
    ed("drivers/media/platform/hobot/mipi/" + f, timer, "timer_setup + timer_container_of")

# ---- kernel_siginfo ----
ed("drivers/media/platform/hobot/mipi/hobot_mipi_host.c",
   lambda s: s.replace("struct siginfo info;", "struct kernel_siginfo info;")
              .replace("sizeof(struct siginfo)", "sizeof(struct kernel_siginfo)"),
   "struct siginfo -> kernel_siginfo")

rep = {"stage": "C3j: mipi/ + ips/ 7.3 API adaptations",
       "evidence": EVIDENCE, "operations": log, "functional_downgrades": [],
       "caveat": "compile-level only; timer/pinctrl runtime semantics unverified"}
json.dump(rep, open("report/c3j_patches.json", 'w'), indent=2)
print(json.dumps({"operations": len(log), "applied": sum(1 for x in log if x.get('applied'))}, indent=2))
