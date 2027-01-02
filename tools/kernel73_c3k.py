#!/usr/bin/env python3
"""C3k: fix two C3j regressions + the ips platform_device header.
  1. C3j's generic `(TYPE *)data` regex also hit IRQ handlers (void *data),
     producing timer_container_of(..., t, ...) where no `t` exists.
  2. C3j inserted <linux/pinctrl/consumer.h> after the last #include in
     hobot_mipi_host.c, which is inside `#ifdef CONFIG_HOBOT_DIAG`; move it
     to the top of the include block.
  3. ips/hobot_dev_ips.c needs <linux/platform_device.h> in 7.3 (4.14 got it
     transitively); errors were masked earlier by the of_gpio.h fatal error.
"""
import json, os, re

K = "bsp/linux-7.3"
log = []
EVIDENCE = [
    {"issue": "'t' undeclared in mipi_host_irq_func / mipi_dev_irq_func",
     "fix": "restore (TYPE *)data in IRQ handlers (C3j regex over-matched)",
     "evidence": "official hobot_mipi_host.c:2136-2138, hobot_mipi_dev.c:1361-1363 "
                 "IRQ handlers take (int this_irq, void *data)"},
    {"issue": "pinctrl_* still implicit despite C3j include",
     "fix": "move <linux/pinctrl/consumer.h> out of CONFIG_HOBOT_DIAG ifdef",
     "evidence": "official hobot_mipi_host.c:31-33 wraps the last include in "
                 "#ifdef CONFIG_HOBOT_DIAG; v7.3 consumer.h:45,136 declares these"},
    {"issue": "ips: platform_get_resource/platform_driver undefined",
     "fix": "include <linux/platform_device.h>",
     "evidence": "v7.3 include/linux/platform_device.h; official hobot_dev_ips.c "
                 "has no explicit include (4.14 transitive)"},
]

def ed(rel, fn, note):
    p = os.path.join(K, rel)
    if not os.path.isfile(p):
        log.append({"file": rel, "op": note, "applied": False}); return
    s = open(p, errors='replace').read(); s2 = fn(s)
    if s2 != s:
        open(p, 'w').write(s2); log.append({"file": rel, "op": note, "applied": True})
    else: log.append({"file": rel, "op": note, "applied": False})

# ---- 1. restore IRQ handler bodies ----
def irq(s):
    s = s.replace("mipi_hdev_t *hdev = timer_container_of(hdev, t, diag_timer);\n\tif (!hdev)",
                  "mipi_hdev_t *hdev = (mipi_hdev_t *)data;\n\tif (!hdev)")
    s = s.replace("mipi_ddev_t *ddev = timer_container_of(ddev, t, diag_timer);\n\tif (!ddev)",
                  "mipi_ddev_t *ddev = (mipi_ddev_t *)data;\n\tif (!ddev)")
    return s
for f in ["hobot_mipi_host.c", "hobot_mipi_dev.c"]:
    ed("drivers/media/platform/hobot/mipi/" + f, irq, "restore IRQ handler (TYPE *)data")

# ---- 2. move pinctrl include to top of include block ----
H = "drivers/media/platform/hobot/mipi/hobot_mipi_host.c"
def pin(s):
    hdr = "#include <linux/pinctrl/consumer.h>\n"
    if hdr not in s: return s
    s = s.replace(hdr, "", 1)
    L = s.splitlines(keepends=True)
    i = next((j for j,l in enumerate(L) if l.startswith('#include')), 0)
    L.insert(i+1, hdr)
    return ''.join(L)
ed(H, pin, "move pinctrl/consumer.h above CONFIG_HOBOT_DIAG ifdef")

# ---- 3. ips platform_device.h ----
I = "drivers/media/platform/hobot/ips/hobot_dev_ips.c"
def pd(s):
    if "#include <linux/platform_device.h>" in s: return s
    L = s.splitlines(keepends=True)
    i = next((j for j,l in enumerate(L) if l.startswith('#include')), 0)
    L.insert(i+1, "#include <linux/platform_device.h>\n")
    return ''.join(L)
ed(I, pd, "include linux/platform_device.h")

rep = {"stage": "C3k: C3j regression fixes + ips platform_device header",
       "evidence": EVIDENCE, "operations": log, "functional_downgrades": [],
       "caveat": "compile-level only"}
json.dump(rep, open("report/c3k_patches.json", 'w'), indent=2)
print(json.dumps({"operations": len(log), "applied": sum(1 for x in log if x.get('applied'))}, indent=2))
