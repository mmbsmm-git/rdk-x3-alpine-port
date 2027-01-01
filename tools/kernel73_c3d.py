#!/usr/bin/env python3
"""C3d: fix the remaining C3c regressions and the IAR (display overlay) driver,
which is on the core display path. All mappings cite v7.3 or official sources.
"""
import json, os, re, glob

K = "bsp/linux-7.3"
log = []

EVIDENCE = [
    {"issue": "devfreq_get_devfreq_by_phandle 4.14(dev,index) -> 7.3(dev,name,index)",
     "fix": "add \"devfreq\" as phandle_name (official 4.14 devfreq.c:851 uses \"devfreq\")",
     "evidence": "v7.3 include/linux/devfreq.h:279-280; official 4.14 drivers/devfreq/devfreq.c:851"},
    {"issue": "iar: struct platform_device undefined / gpio_* / pinctrl_select_state",
     "fix": "include platform_device.h + pinctrl/consumer.h; compat no-op legacy GPIO shims",
     "evidence": "v7.3 include/linux/platform_device.h; include/linux/pinctrl/consumer.h; "
                 "7.3 removed legacy gpio_request/gpio_direction_output/gpio_free"},
    {"issue": "DEFINE_TIMER 4 args -> 2", "fix": "DEFINE_TIMER(name, func) + timer_list callback",
     "evidence": "v7.3 include/linux/timer.h:64-70"},
    {"issue": "K&R implicit-int parameters", "fix": "explicit int type",
     "evidence": "-Werror=implicit-int; official 4.14 iar_output_stream_on(layer_no)"},
    {"issue": "return with value in void remove callbacks", "fix": "bare return",
     "evidence": "v7.3 include/linux/platform_device.h remove returns void"},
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
        i = max((j for j,l in enumerate(L[:80]) if l.startswith('#include')), default=0)
        L.insert(i+1, f"#include {hdr}\n")
        return ''.join(L)
    ed(rel, f, f"include {hdr}")

# ---- 1. devfreq-qos.c 7.3 phandle signature ----
ed("drivers/soc/hobot/performance/devfreq-qos.c",
   lambda s: s.replace("devfreq_get_devfreq_by_phandle(&pdev->dev, 0)",
                       'devfreq_get_devfreq_by_phandle(&pdev->dev, "devfreq", 0)'),
   "devfreq_get_devfreq_by_phandle(dev, \"devfreq\", index)")

# ---- 2. iar includes ----
IAR = "drivers/soc/hobot/iar/hobot_iar.c"
add_inc(IAR, "<linux/platform_device.h>")
add_inc(IAR, "<linux/pinctrl/consumer.h>")
add_inc(IAR, "<linux/of_gpio.h>") if False else None  # of_gpio.h removed in 7.3

# ---- 3. legacy GPIO compat shims in the SOC compat header ----
CB = os.path.join(K, "drivers/soc/hobot/hobot_73_compat.h")
s = open(CB).read()
if "hobot_gpio_request" not in s:
    s = s.rstrip()
    assert s.endswith("#endif"), "unexpected compat header tail"
    s = s[:-len("#endif")] + r'''
/* FUNCTIONAL DOWNGRADE: 7.3 removed legacy gpio_request/gpio_free/
 * gpio_direction_output (replaced by the gpiod consumer API). Compile-only
 * no-op shims so the official IAR display driver builds; GPIO behaviour
 * must be re-validated on hardware. */
static inline int hobot_gpio_request(unsigned gpio, const char *label) { return 0; }
static inline void hobot_gpio_free(unsigned gpio) {}
static inline int hobot_gpio_direction_output(unsigned gpio, int value) { return 0; }
#define gpio_request(g, l) hobot_gpio_request(g, l)
#define gpio_free(g) hobot_gpio_free(g)
#define gpio_direction_output(g, v) hobot_gpio_direction_output(g, v)
#endif
''')
    open(CB, 'w').write(s)
    log.append({"file": "drivers/soc/hobot/hobot_73_compat.h", "op": "legacy GPIO shims", "applied": True})

# ---- 4. DEFINE_TIMER + timer callback signature ----
def iar_timer(s):
    s = s.replace("static DEFINE_TIMER(iartimer, iar_timer, 0, 0);",
                  "static DEFINE_TIMER(iartimer, iar_timer);")
    s = re.sub(r'(static void iar_timer)\s*\(\s*unsigned long \w+\s*\)',
               r'\1(struct timer_list *t)', s)
    return s
ed(IAR, iar_timer, "DEFINE_TIMER 4->2 args + callback signature")

# ---- 5. K&R implicit-int params ----
def kr(s):
    return (s.replace("int iar_output_stream_on(layer_no)",
                      "int iar_output_stream_on(int layer_no)")
             .replace("int iar_output_stream_off(layer_no)",
                      "int iar_output_stream_off(int layer_no)"))
ed(IAR, kr, "K&R implicit-int -> explicit int")

# ---- 6. any leftover return-with-value inside void callbacks ----
GLOBS = ["drivers/soc/hobot/**/*.c", "drivers/media/platform/hobot/**/*.c"]
def bare(s):
    return re.sub(r'(static void (\w*remove\w*)\s*\([^)]*\)\s*\{)(.*?)\n\}',
                  lambda m: m.group(1) + re.sub(r'\breturn\s+[^;]+;', 'return;', m.group(3)) + '\n}',
                  s, flags=re.S)
for g in GLOBS:
    for p in glob.glob(os.path.join(K, g)):
        ed(os.path.relpath(p, K), bare, "void callback bare return")

rep = {"stage": "C3d: C3c regression fixes + IAR display driver portability",
       "evidence": EVIDENCE, "operations": log,
       "functional_downgrades": [
           "legacy GPIO operations in IAR are no-op compile shims",
           "devfreq-qos phandle name sourced from official 4.14 devfreq.c"],
       "caveat": "compile-level only; display/GPIO runtime must be validated on hardware"}
json.dump(rep, open("report/c3d_patches.json", 'w'), indent=2)
print(json.dumps({"operations": len(log), "applied": sum(1 for x in log if x.get('applied'))}, indent=2))
