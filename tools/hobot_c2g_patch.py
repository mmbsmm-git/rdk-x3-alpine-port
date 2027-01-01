#!/usr/bin/env python3
"""C2g: fix the incomplete clk wrappers (C2c/C2e matched 'static const' but the
official files use plain 'const struct clk_ops'), containerise the BPU timer,
fix ipu/cpudai leftovers, and migrate snd_soc_dai_link to 7.3 component arrays.
Every mapping cites a v7.3 definition. Writes report/c2g_patches.json.
"""
import json, os, re, glob

K = "bsp/linux-7.3"
log = []

EVIDENCE = [
    {"issue": "C2c/C2e determine_rate wrappers never inserted",
     "fix": "insert before 'const struct clk_ops <name>_ops = {' (official form)",
     "evidence": "official 4.14 clk files use 'const struct clk_ops'; v7.3 clk-provider.h:71,563"},
    {"issue": "DEVFREQ_NAME_LEN removed", "fix": "#define DEVFREQ_NAME_LEN 16",
     "evidence": "official 4.14 include/linux/devfreq.h:20 (#define DEVFREQ_NAME_LEN 16); 7.3 has none"},
    {"issue": "strncpy implicit", "fix": "#include <linux/string.h>",
     "evidence": "v7.3 include/linux/string.h"},
    {"issue": "init_timer / timer_list.data / callback signature",
     "fix": "timer_setup() + timer_container_of() container with embedded bpu ptr",
     "evidence": "v7.3 include/linux/timer.h:120 (timer_setup), :132-133 (timer_container_of)"},
    {"issue": "struct semaphore.wait_list removed",
     "fix": "->first_waiter (SEMANTIC APPROXIMATION)",
     "evidence": "v7.3 include/linux/semaphore.h:15-23 (first_waiter replaces wait_list)"},
    {"issue": "struct timeval in ipu", "fix": "struct __kernel_old_timeval",
     "evidence": "v7.3 include/uapi/linux/time_types.h:25"},
    {"issue": "snd_soc_dai_link.cpu_of_node / platform_of_node / cpu_dai_name removed",
     "fix": "cpus[0]/platforms[0] arrays + num_* fields",
     "evidence": "v7.3 include/sound/soc.h:645-661 (snd_soc_dai_link_component), :723-743 (cpus/codecs/platforms, num_*)"},
    {"issue": "snd_soc_of_get_dai_name 2 -> 3 args",
     "fix": "add index 0", "evidence": "v7.3 include/sound/soc.h:1370-1371"},
]

def ed(path, fn, note):
    p = os.path.join(K, path)
    if not os.path.isfile(p):
        log.append({"file": path, "op": note, "applied": False}); return
    s = open(p, errors='replace').read(); s2 = fn(s)
    if s2 != s:
        open(p, 'w').write(s2); log.append({"file": path, "op": note, "applied": True})
    else: log.append({"file": path, "op": note, "applied": False})

def sub(path, old, new):
    ed(path, (lambda s, o=old, n=new: s.replace(o, n)), f"sub {old[:45]}")

# ---- 1. clk determine_rate wrappers (real insertion) ----
CLK = [
    ("drivers/clk/hobot/laintpll.c", "laintpll_round_rate", "laintpll", "laintpll_clk_ops"),
    ("drivers/clk/hobot/fracpll.c", "fracpll_round_rate", "fracpll", "fracpll_clk_ops"),
    ("drivers/clk/hobot/div-gate.c", "div_gate_clk_round_rate", "div_gate_clk", "div_gate_clk_ops"),
    ("drivers/clk/hobot/endiv.c", "endiv_clk_round_rate", "endiv_clk", "endiv_clk_ops"),
    ("drivers/clk/hobot/cpu-clk-x3.c", "cpuclk_round_rate", "cpuclk", "cpuclk_ops"),
    ("drivers/clk/hobot/cnn-clk-x3.c", "cnnclk_round_rate", "cnnclk", "cnnclk_ops"),
    ("drivers/clk/hobot/dmc-clk.c", "dmc_round_rate", "dmc", "dmc_clk_ops"),
]
for path, fn, pref, opsname in CLK:
    def f(s, fn=fn, pref=pref, opsname=opsname):
        if pref + "_determine_rate" in s and f"static int {pref}_determine_rate" in s:
            return s
        wrap = (f"/* C2g: 7.3 clk_ops.determine_rate() replaces round_rate().\n"
                f" * Bridge via clk_rate_request (v7.3 clk-provider.h:71,563).\n"
                f" * SEMANTIC APPROXIMATION: parent-rate selection needs review. */\n"
                f"static int {pref}_determine_rate(struct clk_hw *hw,\n"
                f"\t\t\t\tstruct clk_rate_request *req)\n"
                f"{{\n\treq->rate = {fn}(hw, req->rate, &req->best_parent_rate);\n"
                f"\treturn 0;\n}}\n\n")
        marker = f"const struct clk_ops {opsname} = {{"
        return s.replace(marker, wrap + marker, 1) if marker in s else s
    ed(path, f, f"insert {pref}_determine_rate wrapper")
    if path.endswith('dmc-clk.c'):
        sub(path, ".round_rate = dmc_round_rate,", ".determine_rate = &dmc_determine_rate,")

# ---- 2. clk compat additions ----
p = os.path.join(K, "drivers/clk/hobot/clk_73_compat.h")
s = open(p).read()
if "DEVFREQ_NAME_LEN" not in s:
    s = s.replace("#include <linux/io.h>", "#include <linux/io.h>\n#include <linux/string.h>")
    s = s.replace("#define CLK_IS_BASIC 0",
                  "#define CLK_IS_BASIC 0\n\n/* official 4.14 include/linux/devfreq.h:20; 7.3 removed it */\n#define DEVFREQ_NAME_LEN 16")
    open(p, 'w').write(s)
    log.append({"file": "drivers/clk/hobot/clk_73_compat.h", "op": "string.h + DEVFREQ_NAME_LEN", "applied": True})

# ---- 3. ipu leftovers ----
ip = "drivers/media/platform/hobot/ipu/hobot_dev_ipu.c"
sub(ip, "struct timeval src_tv = {0, 0};", "struct __kernel_old_timeval src_tv = {0, 0};")
ed(ip, lambda s: s.replace("#include <linux/time64.h>", "#include <linux/time64.h>\n#include <uapi/linux/time_types.h>", 1), "include time_types.h")
sub(ip, "list_empty(&gtask->hw_resource.wait_list)", "(!gtask->hw_resource.first_waiter)")
sub(ip, "\treturn ret;\n}\n\n#ifdef CONFIG_OF", "\treturn;\n}\n\n#ifdef CONFIG_OF")

# ---- 4. cpudai leftover .probe/.remove ----
cp = "sound/soc/hobot/hobot-cpudai.c"
def drop_dai(s):
    return re.sub(r'^\s*\.(probe|remove)\s*=\s*\w*dai_(probe|remove)\s*,[^\n]*\n', '', s, flags=re.M)
ed(cp, drop_dai, "drop leftover dai_driver probe/remove")

# ---- 5. BPU timer container (real port) ----
bs = "drivers/soc/hobot/bpu/bpu_sched.c"
def timer_port(s):
    s = s.replace("static void bpu_sched_worker(unsigned long arg) /*PRQA S ALL*/\n{\n\tstruct bpu *bpu = (struct bpu *)arg;  /*PRQA S ALL*/",
                  "/* C2g: 7.3 timer callbacks take struct timer_list * (timer.h:120).\n"
                  " * Containerise so the bpu pointer is reachable via timer_container_of\n"
                  " * (timer.h:132-133); struct bpu.sched_timer still points at the timer. */\n"
                  "struct bpu_sched_timer {\n\tstruct timer_list timer;\n\tstruct bpu *bpu;\n};\n\n"
                  "static void bpu_sched_worker(struct timer_list *t)\n{\n"
                  "\tstruct bpu_sched_timer *sc = timer_container_of(sc, t, timer);\n"
                  "\tstruct bpu *bpu = sc->bpu;")
    s = s.replace("bpu->sched_timer = (struct timer_list *)kmalloc(sizeof(struct timer_list), GFP_KERNEL);/*PRQA S ALL*/",
                  "struct bpu_sched_timer *sc = kmalloc(sizeof(*sc), GFP_KERNEL);\n"
                  "\tbpu->sched_timer = sc ? &sc->timer : NULL;/*PRQA S ALL*/")
    s = s.replace("/* C2f: init_timer removed; see report - timer container refactor pending */",
                  "sc->bpu = bpu;\n\ttimer_setup(bpu->sched_timer, bpu_sched_worker, 0);")
    s = re.sub(r'^\s*bpu->sched_timer->data\s*=\s*\([^)]*\)bpu;.*\n', '', s, flags=re.M)
    return s
ed(bs, timer_port, "timer_setup + timer_container_of container")

# ---- 6. ASoC dai_link component arrays ----
def dai_link(s):
    # insert allocation right after the per-link pointer assignment
    alloc = ("\n\t\t\t/* C2g: 7.3 snd_soc_dai_link uses component arrays\n"
             "\t\t\t * (soc.h:645-661, 723-743) instead of single nodes. */\n"
             "\t\t\tlink->cpus = devm_kzalloc(dev, sizeof(*link->cpus), GFP_KERNEL);\n"
             "\t\t\tlink->num_cpus = 1;\n"
             "\t\t\tlink->platforms = devm_kzalloc(dev, sizeof(*link->platforms), GFP_KERNEL);\n"
             "\t\t\tlink->num_platforms = 1;\n")
    s = re.sub(r'(\n\s*link\s*=\s*links\s*\+\s*idx\s*;)', r'\1' + alloc.replace('\\', '\\\\'), s)
    s = s.replace("link->cpu_of_node", "link->cpus[0].of_node")
    s = s.replace("link->platform_of_node", "link->platforms[0].of_node")
    s = s.replace("link->cpu_dai_name", "link->cpus[0].dai_name")
    s = s.replace("snd_soc_of_get_dai_name(cpu, &link->cpus[0].dai_name)",
                  "snd_soc_of_get_dai_name(cpu, &link->cpus[0].dai_name, 0)")
    return s
for p in glob.glob(os.path.join(K, "sound/soc/hobot/hobot-snd-*.c")):
    ed(os.path.relpath(p, K), dai_link, "dai_link -> cpus/platforms arrays")

rep = {"stage": "C2g: clk wrappers, timer container, ipu/cpudai leftovers, ASoC dai_link arrays",
       "evidence": EVIDENCE, "operations": log,
       "functional_downgrades": [
           "semaphore.first_waiter substitution is a semantic approximation",
           "timer container refactor changes kfree target (still valid: sched_timer points at first member)"],
       "caveat": "compile-level; snd_soc_platform_driver/component migration still pending; no hardware validation"}
json.dump(rep, open("report/c2g_patches.json", 'w'), indent=2)
print(json.dumps({"operations": len(log), "applied": sum(1 for x in log if x.get('applied'))}, indent=2))
