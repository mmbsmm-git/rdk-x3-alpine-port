#!/usr/bin/env python3
"""C2b report: real error inventory after enabling official CONFIG_* symbols."""
import json, os, re, collections

LOG = "report/hobot_c2b_build.log"
MD = "report/C2B_HOBOT.md"
OUT = "report/c2b_build_result.json"
K = "bsp/linux-7.3"

CATS = [
    ("missing_header", r"No such file or directory|fatal error:"),
    ("undeclared_or_implicit", r"undeclared|implicit declaration|was not declared|no member named|has no member|incomplete type|unknown type name|invalid use of undefined"),
    ("type_or_signature_change", r"incompatible|too (many|few) arguments|conflicting types|assignment to|passing argument|dereferencing pointer|invalid type argument|expected .* but argument"),
    ("symbol_or_linkage", r"undefined reference|undefined symbol|redefinition|duplicate|modpost"),
    ("kconfig_or_build", r"No rule to make target|unknown statement|syntax error|Error \d+|warning:.*symbol"),
]

def main():
    s = open(LOG, errors='replace').read(); L = s.splitlines()
    errs = [l for l in L if re.search(r'(fatal error:|\berror:|undefined reference|No rule to make target|unknown statement|syntax error)', l)]
    warn = [l for l in L if 'warning:' in l and 'symbol' in l]
    cat = collections.Counter(); per = collections.Counter(); samples = collections.defaultdict(list)
    for l in errs:
        c = next((n for n,p in CATS if re.search(p,l,re.I)), 'other')
        cat[c] += 1
        m = re.match(r'([^:\s]+\.(?:c|h))[: ]', l)
        f = os.path.basename(m.group(1)) if m else 'build-system'
        per[f] += 1
        if len(samples[c]) < 20: samples[c].append(l.strip()[:230])
    objs = []
    for base, _, fs in os.walk(K):
        if 'hobot' in base:
            for f in fs:
                if f.endswith('.o'): objs.append(os.path.relpath(os.path.join(base,f),K))
    objs.sort()
    olddef = next((l for l in L if l.startswith('OLDDEFCONFIG_EXIT=')), '?')
    targets = [l for l in L if l.startswith('TARGET_EXIT=')]
    rep = {"stage": "C2b: official hobot CONFIG_* merged + real compile",
           "olddefconfig": olddef, "unknown_symbol_warnings": len(warn),
           "targets": targets, "compile_error_lines": len(errs),
           "categories": dict(cat), "category_samples": dict(samples),
           "errors_per_file": dict(per.most_common(30)),
           "built_objects": len(objs), "object_sample": objs[:25]}
    json.dump(rep, open(OUT,'w'), indent=2)
    with open(MD,'w') as f:
        f.write("# C 阶段 2（第二步）：启用官方 CONFIG 后的真实编译\n\n")
        f.write("第一步的 0 错误是假象——Alpine 配置没启用任何 hobot CONFIG，Kbuild 什么都没编。\n")
        f.write("这里合并官方 `xj3_perf_ubuntu_defconfig` 的 141 个相关符号，由 7.3 的 olddefconfig 裁决，再真编译。\n\n")
        f.write(f"- olddefconfig：`{olddef}`\n- 7.3 不认识的符号警告：**{len(warn)}**\n")
        f.write(f"- 编译错误行：**{len(errs)}**\n- 分类：{dict(cat)}\n- 产出 `.o`：**{len(objs)}** 个\n")
        f.write(f"- 目标结果：{targets}\n\n")
        for c,n in cat.most_common():
            f.write(f"### {c} × {n}\n\n```\n" + '\n'.join(samples[c]) + '\n```\n\n')
        f.write("> 编译错误来自官方 4.14.87 驱动与 7.3 内核 API 的真实差异；\n")
        f.write("> 与 ION 一样需要逐目录迭代适配。无真机验证。\n")
        f.write("\n原始日志 `report/hobot_c2b_build.log`，明细 `report/c2b_build_result.json`。\n")
    print(json.dumps({k:v for k,v in rep.items() if k not in ('category_samples','errors_per_file','object_sample')}, indent=2))
    print("TOP FILES:", per.most_common(12))

if __name__ == '__main__':
    main()
