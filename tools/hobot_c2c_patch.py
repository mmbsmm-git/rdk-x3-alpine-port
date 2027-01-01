#!/usr/bin/env python3
"""C2c batch 1: evidence-based adaptations for the FIRST slice of the 200
errors found in C2b. Every mapping cites a real v7.3 header/signature.
Official C sources are otherwise untouched. Writes report/c2c_patches.json.
"""
import json, os, re, shutil

O = "bsp/kernel-4.14"
K = "bsp/linux-7.3"
REPORT = "report/c2c_patches.json"
log = []

EVIDENCE = [
    {"issue": "uapi/hobot/bpu.h missing", "fix": "copy official 4.14.87 include/uapi/hobot/bpu.h verbatim",
     "evidence": "D-Robotics/kernel main: include/uapi/hobot/bpu.h; 7.3 has no hobot UAPI dir"},
    {"issue": "readl/writel/readl_relaxed implicit", "fix": "#include <linux/io.h>",
     "evidence": "v7.3 include/asm-generic/io.h:223,351 (readl, readl_relaxed); linux/io.h includes it"},
    {"issue": "clk_ops.round_rate removed", "fix": ".determine_rate wrapper over existing round_rate",
     "evidence": "v7.3 include/linux/clk-provider.h:71-78 (clk_rate_request.rate/best_parent_rate), :563 determine_rate signature"},
    {"issue": "proc_create takes struct proc_ops", "fix": "file_operations -> proc_ops with proc_* field names, drop .owner",
     "evidence": "v7.3 include/linux/proc_fs.h:35-51, :116"},
    {"issue": "class_create(owner,name)", "fix": "class_create(name)",
     "evidence": "v7.3 include/linux/device/class.h:226"},
    {"issue": "platform_driver.remove returns void", "fix": "static void + return;",
     "evidence": "v7.3 include/linux/platform_device.h (void (*remove)(struct platform_device *))"},
    {"issue": "linux/of_gpio.h removed", "fix": "drop include where no of_gpio_* call",
     "evidence": "v7.3 has no include/linux/of_gpio.h (404); gpio/consumer.h has no of_get_named_gpio"},
    {"issue": "struct timespec removed in-kernel", "fix": "struct timespec64 + linux/time64.h",
     "evidence": "v7.3 include/sound/pcm.h:1287 snd_pcm_gettime(runtime, struct timespec64 *); include/linux/time64.h"},
    {"issue": "__kernel_time_t / struct timeval / do_gettimeofday", "fix": "time64_t / timespec64 / ktime_get_real_ts64",
     "evidence": "v7.3 include/linux/timekeeping.h:44 ktime_get_real_ts64(struct timespec64 *); no do_gettimeofday"},
    {"issue": "vm_flags read-only", "fix": "vm_flags_set(vma, ...)",
     "evidence": "v7.3 include/linux/mm.h:1038"},
    {"issue": "devm_ioremap_nocache removed", "fix": "devm_ioremap",
     "evidence": "v7.3 include/linux/io.h:65"},
    {"issue": "vmalloc/vfree implicit", "fix": "#include <linux/vmalloc.h>",
     "evidence": "v7.3 include/linux/vmalloc.h:151,214"},
]

def sub(path, old, new, expect=None, regex=False):
    p = os.path.join(K, path)
    if not os.path.isfile(p):
        log.append({"file": path, "op": "MISSING", "applied": False}); return
    s = open(p, errors='replace').read()
    n = len(re.findall(old, s)) if regex else s.count(old)
    s2 = re.sub(old, new, s) if regex else s.replace(old, new)
    if s2 != s: open(p, 'w').write(s2)
    log.append({"file": path, "pattern": old[:80], "replacement": new[:80],
                "occurrences": n, "applied": n > 0,
                "expected": expect, "matches_expected": (expect is None or n == expect)})

def add_include(path, hdr):
    p = os.path.join(K, path)
    s = open(p, errors='replace').read()
    if hdr in s:
        log.append({"file": path, "op": "include", "header": hdr, "applied": False}); return
    # after the last #include line of the leading include block
    lines = s.splitlines(keepends=True)
    idx = max((i for i, l in enumerate(lines[:120]) if l.startswith('#include')), default=0)
    lines.insert(idx + 1, f'#include {hdr}\n')
    open(p, 'w').writelines(lines)
    log.append({"file": path, "op": "include", "header": hdr, "applied": True})

def main():
    # 1. official UAPI header (verbatim file, not an invented API)
    src = os.path.join(O, "include/uapi/hobot/bpu.h")
    dst = os.path.join(K, "include/uapi/hobot/bpu.h")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.isfile(src):
        shutil.copy2(src, dst)
        log.append({"file": "include/uapi/hobot/bpu.h", "op": "copy verbatim from official 4.14.87",
                    "applied": True, "bytes": os.path.getsize(dst)})

    # 2. clk: io.h + determine_rate wrapper
    for f in ["drivers/clk/hobot/laintpll.c", "drivers/clk/hobot/fracpll.c",
              "drivers/clk/hobot/common.c", "drivers/clk/hobot/clk-gate.c"]:
        if os.path.isfile(os.path.join(K, f)): add_include(f, "<linux/io.h>")
    p = os.path.join(K, "drivers/clk/hobot/laintpll.c")
    if os.path.isfile(p):
        s = open(p).read()
        if "laintpll_determine_rate" not in s:
            marker = "static const struct clk_ops"
            wrap = ("/* C2c: 7.3 clk_ops has determine_rate(), not round_rate().\n"
                    " * Bridge via a real clk_rate_request (v7.3 clk-provider.h:71,563).\n"
                    " * SEMANTIC APPROXIMATION: parent-rate selection needs review. */\n"
                    "static int laintpll_determine_rate(struct clk_hw *hw,\n"
                    "\t\t\t\tstruct clk_rate_request *req)\n"
                    "{\n"
                    "\treq->rate = laintpll_round_rate(hw, req->rate,\n"
                    "\t\t\t\t\t&req->best_parent_rate);\n"
                    "\treturn 0;\n"
                    "}\n\n")
            s = s.replace(marker, wrap + marker, 1)
            open(p, 'w').write(s)
            log.append({"file": "drivers/clk/hobot/laintpll.c", "op": "determine_rate wrapper", "applied": True})
    sub("drivers/clk/hobot/laintpll.c", ".round_rate = &laintpll_round_rate,",
        ".determine_rate = &laintpll_determine_rate,", 1)

    # 3. bif_lite: proc_ops / class_create / remove signature
    for f in ["drivers/soc/hobot/bif_lite/bif_dev_spi.c",
              "drivers/soc/hobot/bif_lite/bif_dev_sd.c"]:
        p = os.path.join(K, f)
        if not os.path.isfile(p): continue
        s = open(p).read()
        # only structs whose name contains _proc_ops (passed to proc_create)
        def conv(m):
            body = m.group(2)
            body = re.sub(r'\s*\.owner\s*=\s*THIS_MODULE,', '', body)
            for a, b in [('.open', '.proc_open'), ('.read', '.proc_read'),
                         ('.write', '.proc_write'), ('.llseek', '.proc_lseek'),
                         ('.release', '.proc_release'), ('.poll', '.proc_poll'),
                         ('.unlocked_ioctl', '.proc_ioctl'), ('.mmap', '.proc_mmap')]:
                body = body.replace(a, b)
            return "static const struct proc_ops " + m.group(1) + body + "};"
        s2, n = re.subn(r'static const struct file_operations (\w*proc_ops\w*) = \{(.*?)\n\};',
                        conv, s, flags=re.S)
        if n: open(p, 'w').write(s2)
        log.append({"file": f, "op": "file_operations -> proc_ops", "structures": n, "applied": n > 0})
    for f in ["drivers/soc/hobot/bif_lite/bif_dev_spi.c",
              "drivers/soc/hobot/bif_lite/bif_dev_sd.c"]:
        sub(f, 'class_create(THIS_MODULE, "x2_bif")', 'class_create("x2_bif")', None)
    # remove callback: int -> void (exact function-scope edit)
    for f in ["drivers/soc/hobot/bif_lite/bif_dev_spi.c",
              "drivers/soc/hobot/bif_lite/bif_dev_sd.c"]:
        p = os.path.join(K, f)
        if not os.path.isfile(p): continue
        s = open(p).read()
        m = re.search(r'(static int (bif_lite_remove)\s*\([^)]*\)\s*\{)(.*?)\n\}', s, re.S)
        if m:
            body = m.group(3).replace('return 0;', 'return;')
            s = s[:m.start()] + m.group(1).replace('static int', 'static void') + body + '\n}' + s[m.end():]
            open(p, 'w').write(s)
            log.append({"file": f, "op": "remove callback int->void", "applied": True})

    # 4. sound: stale of_gpio.h include + timespec
    for f in ["sound/soc/hobot/hobot-cpudai.c", "sound/soc/hobot/hobot_codec.c",
              "sound/soc/hobot/dummy-cpudai.c"]:
        p = os.path.join(K, f)
        if not os.path.isfile(p): continue
        s = open(p).read()
        uses_ofgpio = bool(re.search(r'\b(of_get_named_gpio|of_get_gpio|of_gpio_|gpio_to_desc|devm_gpiod_get)\b', s))
        if "#include <linux/of_gpio.h>" in s and not uses_ofgpio:
            s = s.replace("#include <linux/of_gpio.h>",
                          "/* C2c: 7.3 removed linux/of_gpio.h; no of_gpio_* call in this file */")
            open(p, 'w').write(s)
            log.append({"file": f, "op": "drop stale of_gpio.h", "applied": True})
        elif uses_ofgpio:
            log.append({"file": f, "op": "of_gpio.h kept: file uses legacy GPIO calls -> needs real gpiod port", "applied": False})
    sub("sound/soc/hobot/hobot-i2s-dma.c", "struct timespec", "struct timespec64", None)
    add_include("sound/soc/hobot/hobot-i2s-dma.c", "<linux/time64.h>")

    # 5. VIO common headers + ipu
    for f in ["drivers/media/platform/hobot/common_api/vio_framemgr.h",
              "drivers/media/platform/hobot/common_api/vio_group_api.h"]:
        sub(f, "struct timespec", "struct timespec64", None)
        p = os.path.join(K, f)
        if os.path.isfile(p):
            s = open(p).read()
            if "<linux/time64.h>" not in s:
                lines = s.splitlines(keepends=True)
                lines.insert(0, "/* C2c: 7.3 removed in-kernel struct timespec */\n#include <linux/time64.h>\n")
                open(p, 'w').writelines(lines)
                log.append({"file": f, "op": "include time64.h", "applied": True})
    ip = "drivers/media/platform/hobot/ipu/hobot_dev_ipu.c"
    for hdr in ["<linux/vmalloc.h>", "<linux/timekeeping.h>", "<linux/time64.h>", "<linux/io.h>"]:
        add_include(ip, hdr)
    sub(ip, "__kernel_time_t", "time64_t", None)
    sub(ip, "struct timeval tmp_tv;", "struct timespec64 tmp_tv;", None)
    sub(ip, "do_gettimeofday(&tmp_tv);", "ktime_get_real_ts64(&tmp_tv);", None)
    sub(ip, "vma->vm_flags |= VM_IO | VM_PFNMAP | VM_DONTEXPAND | VM_DONTDUMP;",
        "vm_flags_set(vma, vma->vm_flags | VM_IO | VM_PFNMAP |\n\t\t\t\tVM_DONTEXPAND | VM_DONTDUMP);", None)
    sub(ip, "devm_ioremap_nocache", "devm_ioremap", None)

    rep = {"stage": "C2c batch 1: first evidence-based slice of C2b errors",
           "evidence": EVIDENCE, "operations": log,
           "caveat": "adaptations verified against v7.3 headers; some are semantic approximations (clk determine_rate) and need review"}
    os.makedirs("report", exist_ok=True)
    json.dump(rep, open(REPORT, 'w'), indent=2)
    print(json.dumps({"operations": len(log), "applied": sum(1 for x in log if x.get('applied'))}, indent=2))
    for x in log:
        if x.get('applied') is False and 'MISSING' not in str(x.get('op')):
            print("NOT APPLIED:", x)

if __name__ == "__main__":
    main()
