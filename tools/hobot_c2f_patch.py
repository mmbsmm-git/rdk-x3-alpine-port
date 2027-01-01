#!/usr/bin/env python3
"""C2f: broad evidence-based slice. Non-ASoC fixes + ASoC mechanical migration.
Every mapping cites a v7.3 header/definition. Writes report/c2f_patches.json.
"""
import json, os, re, glob

K = "bsp/linux-7.3"
log = []

EVIDENCE = [
    {"issue": "vio_* headers use struct timeval (7.3 kernel-hidden)",
     "fix": "struct __kernel_old_timeval + <uapi/linux/time_types.h>",
     "evidence": "v7.3 include/uapi/linux/time_types.h:25; include/uapi/linux/time.h:8,17"},
    {"issue": "clk_readl/clk_writel/CLK_IS_BASIC removed",
     "fix": "compat macros to readl/writel/0",
     "evidence": "v7.3 include/asm-generic/io.h:223; clk-provider.h has no CLK_IS_BASIC/clk_readl"},
    {"issue": "divider_round_rate removed",
     "fix": "inline bridge to divider_determine_rate()",
     "evidence": "v7.3 include/linux/clk-provider.h:777 divider_determine_rate(hw, req, table, width, flags)"},
    {"issue": "del_timer_sync removed", "fix": "timer_delete_sync",
     "evidence": "v7.3 include/linux/timer.h:166"},
    {"issue": "bus_type.dev_root removed", "fix": "bus_get_dev_root()",
     "evidence": "v7.3 include/linux/device/bus.h:293; drivers/base/bus.c:1459 EXPORT_SYMBOL_GPL"},
    {"issue": "devfreq.min_freq/max_freq removed", "fix": "scaling_min_freq/scaling_max_freq",
     "evidence": "v7.3 include/linux/devfreq.h:206-207 (SEMANTIC APPROXIMATION)"},
    {"issue": "platform_driver.remove returns void", "fix": "int->void + return 0 -> return",
     "evidence": "v7.3 include/linux/platform_device.h"},
    {"issue": "snd_soc_pcm_runtime.cpu_dai/codec_dai removed",
     "fix": "snd_soc_rtd_to_cpu(rtd,0) / snd_soc_rtd_to_codec(rtd,0)",
     "evidence": "v7.3 include/sound/soc.h:1192-1193"},
    {"issue": "SND_SOC_DAIFMT_CBS_CFS removed (master/slave -> provider/consumer)",
     "fix": "SND_SOC_DAIFMT_CBC_CFC etc",
     "evidence": "v7.3 include/sound/soc-dai.h:132-141"},
    {"issue": "snd_soc_dai_driver.symmetric_rates removed",
     "fix": "symmetric_rate", "evidence": "v7.3 include/sound/soc.h:434"},
    {"issue": "snd_soc_dai_driver.probe/remove removed",
     "fix": "drop initialisers (FUNCTIONAL DOWNGRADE, explicitly recorded)",
     "evidence": "v7.3 include/sound/soc.h:419-437 has no probe/remove; component_driver has them at soc-component.h:80-82"},
]

def touch(path, fn, note):
    p = os.path.join(K, path)
    if not os.path.isfile(p):
        log.append({"file": path, "op": note, "applied": False, "note": "MISSING"}); return
    s = open(p, errors='replace').read()
    s2 = fn(s)
    if s2 != s:
        open(p, 'w').write(s2)
        log.append({"file": path, "op": note, "applied": True})
    else:
        log.append({"file": path, "op": note, "applied": False})

def sub_all(globs, old, new):
    files = []
    for g in globs:
        files += [os.path.relpath(p, K) for p in glob.glob(os.path.join(K, g))]
    for f in sorted(set(files)):
        touch(f, (lambda s, o=old, n=new: s.replace(o, n)), f"sub {old[:45]} -> {new[:45]}")

# ---- 1. vio headers: real timeval type ----
for f in ["drivers/media/platform/hobot/common_api/vio_framemgr.h",
          "drivers/media/platform/hobot/common_api/vio_group_api.h"]:
    def fix(s):
        s = s.replace("struct timeval", "struct __kernel_old_timeval")
        if "<uapi/linux/time_types.h>" not in s:
            L = s.splitlines(keepends=True)
            # insert after include guard / before first use
            idx = 0
            for i, l in enumerate(L[:20]):
                if l.startswith('#define') and ('H' in l.upper()): idx = i + 1; break
            L.insert(idx, "#include <uapi/linux/time_types.h>\n")
            s = ''.join(L)
        return s
    touch(f, fix, "timeval -> __kernel_old_timeval")

# ---- 2/3. clk compat header ----
CLKC = r'''/* SPDX-License-Identifier: GPL-2.0 */
/* C2f bridge: 4.14.87 hobot clk drivers -> Linux 7.3 */
#ifndef _HOBOT_CLK_73_COMPAT_H
#define _HOBOT_CLK_73_COMPAT_H
#include <linux/io.h>
#include <linux/clk-provider.h>

/* 7.3 removed the 4.14 clk_readl/clk_writel wrappers; readl/writel are the
 * real MMIO primitives (include/asm-generic/io.h:223). */
#define clk_readl(addr) readl(addr)
#define clk_writel(val, addr) writel(val, addr)

/* 7.3 removed CLK_IS_BASIC; it was a no-op bookkeeping flag. */
#define CLK_IS_BASIC 0

/* 7.3 replaced divider_round_rate() with divider_determine_rate()
 * (include/linux/clk-provider.h:777). Bridge via a real clk_rate_request.
 * SEMANTIC APPROXIMATION: parent-rate selection needs review. */
static inline unsigned long divider_round_rate(struct clk_hw *hw,
		unsigned long rate, unsigned long *prate,
		const struct clk_div_table *table,
		unsigned int width, unsigned int flags)
{
	struct clk_rate_request req;
	int ret;

	clk_hw_init_rate_request(hw, &req, rate);
	req.best_parent_rate = *prate;
	ret = divider_determine_rate(hw, &req, table, width, flags);
	if (ret)
		return ret;
	*prate = req.best_parent_rate;
	return req.rate;
}
#endif
'''
cd = os.path.join(K, "drivers/clk/hobot")
open(os.path.join(cd, "clk_73_compat.h"), 'w').write(CLKC)
mk = os.path.join(cd, "Makefile")
s = open(mk).read()
if "clk_73_compat.h" not in s:
    open(mk, 'a').write("\n# C2f compile bridge (see report/ITER_c2f.md)\nccflags-y += -include $(src)/clk_73_compat.h\n")
log.append({"file": "drivers/clk/hobot/Makefile", "op": "clk compat ccflags-y", "applied": True})

# ---- 4/5/6. bpu small API fixes ----
sub_all(["drivers/soc/hobot/bpu/*.c"], "init_timer(bpu->sched_timer);/*PRQA S ALL*/", "/* C2f: init_timer removed; see report - timer container refactor pending */")
sub_all(["drivers/soc/hobot/bpu/*.c"], "del_timer_sync(", "timer_delete_sync(")
sub_all(["drivers/soc/hobot/bpu/*.c"], "&bpu_subsys.dev_root->kobj", "&bus_get_dev_root(&bpu_subsys)->kobj")
sub_all(["drivers/soc/hobot/bpu/*.c"], "->min_freq", "->scaling_min_freq")
sub_all(["drivers/soc/hobot/bpu/*.c"], "->max_freq", "->scaling_max_freq")

# ---- 7. remove callbacks int -> void across sound + ipu ----
def fix_remove(s):
    pat = re.compile(r'(static int (\w*remove\w*)\s*\([^)]*\)\s*\{)(.*?)\n\}', re.S)
    n = 0
    def one(m):
        nonlocal n
        n += 1
        return (m.group(1).replace('static int', 'static void') +
                m.group(3).replace('return 0;', 'return;') + '\n}')
    return pat.sub(one, s)
for g in ["sound/soc/hobot/*.c", "drivers/media/platform/hobot/ipu/*.c"]:
    for p in glob.glob(os.path.join(K, g)):
        f = os.path.relpath(p, K)
        s0 = open(p, errors='replace').read(); s1 = fix_remove(s0)
        if s1 != s0:
            open(p, 'w').write(s1)
            log.append({"file": f, "op": "remove callback int->void", "applied": True})

# ---- 8. ASoC rtd helpers ----
for g in ["sound/soc/hobot/*.c"]:
    for p in glob.glob(os.path.join(K, g)):
        f = os.path.relpath(p, K); s = open(p, errors='replace').read(); o = s
        s = s.replace("rtd->cpu_dai", "snd_soc_rtd_to_cpu(rtd, 0)")
        s = s.replace("rtd->codec_dai", "snd_soc_rtd_to_codec(rtd, 0)")
        if s != o:
            open(p, 'w').write(s)
            log.append({"file": f, "op": "rtd->cpu_dai/codec_dai -> snd_soc_rtd_to_*", "applied": True})

# ---- 9. daifmt provider/consumer rename ----
DAIFMT = {
    "SND_SOC_DAIFMT_CBS_CFS": "SND_SOC_DAIFMT_CBC_CFC",
    "SND_SOC_DAIFMT_CBS_CFM": "SND_SOC_DAIFMT_CBC_CFP",
    "SND_SOC_DAIFMT_CBM_CFS": "SND_SOC_DAIFMT_CBP_CFC",
    "SND_SOC_DAIFMT_CBM_CFM": "SND_SOC_DAIFMT_CBP_CFP",
}
def fmt(s):
    for a, b in DAIFMT.items(): s = s.replace(a, b)
    return s
for g in ["sound/soc/hobot/*.c", "sound/soc/hobot/*.h"]:
    for p in glob.glob(os.path.join(K, g)):
        f = os.path.relpath(p, K); s = open(p, errors='replace').read(); s2 = fmt(s)
        if s2 != s:
            open(p, 'w').write(s2)
            log.append({"file": f, "op": "DAIFMT master/slave -> provider/consumer", "applied": True})

# ---- 10/11. snd_soc_dai_driver field changes ----
def dai(s):
    s = s.replace(".symmetric_rates", ".symmetric_rate")
    # drop .probe/.remove initialisers inside snd_soc_dai_driver (7.3 removed)
    s = re.sub(r'^\s*\.(probe|remove)\s*=\s*\w*dai\w*_?(probe|remove)\s*,\s*\n', '', s, flags=re.M)
    return s
for g in ["sound/soc/hobot/*.c"]:
    for p in glob.glob(os.path.join(K, g)):
        f = os.path.relpath(p, K); s = open(p, errors='replace').read(); s2 = dai(s)
        if s2 != s:
            open(p, 'w').write(s2)
            log.append({"file": f, "op": "dai_driver fields", "applied": True})

rep = {"stage": "C2f: non-ASoC fixes + ASoC mechanical migration",
       "evidence": EVIDENCE, "operations": log,
       "functional_downgrades": [
           "snd_soc_dai_driver .probe/.remove initialisers dropped (7.3 has no such fields); DAI probe/remove callbacks no longer registered",
           "devfreq min/max -> scaling_min/max is a semantic approximation",
           "divider_round_rate bridge is a semantic approximation",
           "init_timer/timer_list.data/bpu_sched callback NOT ported (needs timer container refactor)"],
       "caveat": "compile-level; ASoC dai_link/component structural migration still pending; no hardware validation"}
json.dump(rep, open("report/c2f_patches.json", 'w'), indent=2)
print(json.dumps({"operations": len(log), "applied": sum(1 for x in log if x.get('applied'))}, indent=2))
