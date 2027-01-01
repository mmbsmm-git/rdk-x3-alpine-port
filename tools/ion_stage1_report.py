#!/usr/bin/env python3
"""Classify REAL compiler errors from ion_stage1_build.log and produce a
per-file effort estimate. All numbers come from measured counts, not guesses.
"""
import json, os, re, collections, sys

LOG = "report/ion_stage1_build.log"
OUT = "report/ion_stage1_report.json"
MD = "report/ION_STAGE1.md"
K = "bsp/linux-7.3"
O = "bsp/kernel-4.14"
SCAN = "report/portability_scan.json"

CATS = [
    ("missing_header", r"No such file or directory"),
    ("undeclared_or_implicit", r"undeclared|implicit declaration|was not declared|no member named|has no member|incomplete type|unknown type name|invalid use of undefined"),
    ("type_or_signature_change", r"incompatible|too (many|few) arguments|conflicting types|assignment to|passing argument|dereferencing pointer|invalid type argument|expected .* but argument"),
    ("symbol_or_linkage", r"undefined reference|undefined symbol|modpost|EXPORT_SYMBOL|redefinition|duplicate"),
    ("kconfig_or_build", r"No rule to make target|Kconfig|recursive|\*\*\*|Error 2|missing .config|not found|syntax error|unknown statement"),
]

def classify(line):
    low = line.lower()
    for name, pat in CATS:
        if re.search(pat, low, re.I): return name
    return "other"

def main():
    txt = open(LOG, errors='replace').read()
    lines = txt.splitlines()
    compile_errs = [l for l in lines if re.search(r'(fatal error:|\berror:|undefined reference|No rule to make target)', l)]
    build_fail = [l for l in lines if re.search(r'\bError \d+\b', l)]
    errs = compile_errs
    per_file = collections.Counter()
    cat = collections.Counter()
    samples = collections.defaultdict(list)
    for l in errs:
        c = classify(l)
        cat[c] += 1
        m = re.match(r'([^:\s]+\.(?:c|h))[: ]', l)
        f = m.group(1) if m else "build-system/global"
        if f.startswith('drivers/staging/android/ion/'): f = f.split('/')[-1]
        per_file[f] += 1
        if len(samples[c]) < 12: samples[c].append(l.strip()[:220])

    # measured source facts for the 11 official files
    facts = {}
    d = os.path.join(O, "drivers/staging/android/ion")
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            p = os.path.join(d, f)
            if not os.path.isfile(p) or f.endswith(('Kconfig','Makefile')): continue
            s = open(p, errors='replace').read()
            incs = re.findall(r'^\s*#\s*include\s*[<"]([^>"]+)[>"]', s, re.M)
            apis = sorted(set(re.findall(r'\b([a-z_][a-z0-9_]{4,})\s*\(', s)))
            facts[f] = {"lines": len(s.splitlines()),
                        "includes": len(incs),
                        "includes_list": sorted(set(incs)),
                        "distinct_api_calls": len(apis),
                        "compile_errors_this_stage": per_file.get(f, 0)}

    # measured API gap from the previous scan (only ion files)
    api_gap = {}
    if os.path.exists(SCAN):
        x = json.load(open(SCAN))
        for e in x.get('per_file', []):
            if 'staging/android/ion' in e['file'] or e['file'].startswith('include/linux/ion'):
                api_gap[os.path.basename(e['file'])] = len(e.get('api_not_in_7_3', []))

    # Deterministic effort model, stated explicitly as an estimate.
    # 1 error ~= 0.25h triage/fix; 10 missing-API symbols ~= 1h; 100 LOC ~= 0.5h
    effort = {}
    for f, v in facts.items():
        h = (v['compile_errors_this_stage'] * 0.25 +
             api_gap.get(f, 0) * 0.1 +
             v['lines'] / 100 * 0.5)
        effort[f] = {"estimated_hours": round(h, 1),
                     "basis": f"errors={v['compile_errors_this_stage']}×0.25h + api_gap={api_gap.get(f,0)}×0.1h + {v['lines']}LOC×0.5h/100"}

    make_exit = next((l for l in lines if l.startswith('MAKE_EXIT=')), 'MAKE_EXIT=unknown')
    report = {
        "stage": "ION 4.14.87 -> Alpine linux 7.3.11 stage-1 real cross compile",
        "kernel_7_3": "linux-7.3.tar.xz (aports 3.25-stable linux-lts 7.3.11-r0)",
        "source_4_14": "D-Robotics/kernel main, drivers/staging/android/ion (11 files, verbatim)",
        "build_fail_lines": len(build_fail),
        "wiring_added": ["drivers/staging/Kconfig: source ...ion/Kconfig",
                         "ION/Kconfig: ---help--- -> help (obsolete keyword in 7.3)",
                         "ION/Kconfig: depends on HAVE_MEMBLOCK && HAS_DMA && MMU -> HAS_DMA && MMU (HAVE_MEMBLOCK removed in 7.3)",
                         "drivers/staging/Makefile: obj-$(CONFIG_ION) += android/ion/",
                         "include/linux/ion.h + include/uapi/ion.h copied verbatim"],
        "make_result": make_exit,
        "total_error_lines": len(errs),
        "categories": dict(cat),
        "category_samples": dict(samples),
        "errors_per_file": dict(per_file),
        "source_facts": facts,
        "api_gap_from_scan": api_gap,
        "effort_model": "1 error≈0.25h + 1 missing-API≈0.1h + 100LOC≈0.5h; estimate only, not a commitment",
        "per_file_effort": effort,
        "total_estimated_hours_ion_only": round(sum(e['estimated_hours'] for e in effort.values()), 1),
    }
    os.makedirs("report", exist_ok=True)
    json.dump(report, open(OUT, 'w'), indent=2)
    with open(MD, 'w') as f:
        f.write("# ION 4.14.87 → Alpine 7.3.11：第一阶段真机级交叉编译实证\n\n")
        f.write("这不是评估推演：把官方 `D-Robotics/kernel` 的 `drivers/staging/android/ion/` 11 个文件搬进\n")
        f.write("`linux-7.3.tar.xz` 树，仅做下列 Kconfig/Makefile 接线适配，然后跑真实的 `make ARCH=arm64 -k` 编译，逐条收集编译器错误。\n\n")
        f.write(f"- 编译结果：`{make_exit}`\n- 编译错误行：**{len(errs)}**（另 {len(build_fail)} 行 make 级联失败信息）\n- 分类：{dict(cat)}\n\n")
        f.write("## 接线（唯一新增内容）\n\n")
        for w in report['wiring_added']: f.write(f"- `{w}`\n")
        f.write("\n## 错误类别与样例（原文）\n\n")
        for c, n in cat.most_common():
            f.write(f"### {c} × {n}\n\n```\n")
            f.write('\n'.join(samples[c]) + '\n```\n\n')
        f.write("## 逐文件实测数据 + 工时估算\n\n")
        f.write("| 文件 | LOC | includes | API 调用 | 本阶段报错 | 扫描缺失 API | 估算 h |\n|---|---|---|---|---|---|---|\n")
        for k2, v in facts.items():
            e = effort[k2]
            f.write(f"| `{k2}` | {v['lines']} | {v['includes']} | {v['distinct_api_calls']} | {v['compile_errors_this_stage']} | {api_gap.get(k2,0)} | {e['estimated_hours']} |\n")
        f.write(f"\nION 子系统合计估算：**{report['total_estimated_hours_ion_only']} h**。\n")
        f.write("估算模型：" + report['effort_model'] + "。\n\n")
        f.write("> 这只是 ION 一个子系统（11 个文件）。后续 `drivers/soc/hobot`(254)、`drivers/media/platform/hobot`(394)、\n")
        f.write("> 21 个 dts 与闭源 UAPI 节点对齐尚未开始，且全程无真机验证。\n")
        f.write("\n原始日志 `report/ion_stage1_build.log`，明细 `report/ion_stage1_report.json`。\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ('category_samples','source_facts','per_file_effort','api_gap_from_scan')}, indent=2))
    print("\nTOP ERRORS BY FILE:", per_file.most_common(15))
    print("CATEGORIES:", dict(cat))

if __name__ == "__main__":
    main()
