#!/usr/bin/env python3
"""C3 report: full-tree error inventory after hobot BSP port."""
import json, os, re, collections

LOG = "report/kernel73_c3_build.log"
K = "bsp/linux-7.3"
CATS = [
    ("missing_header", r"No such file or directory|fatal error:"),
    ("undeclared_or_implicit", r"undeclared|implicit declaration|was not declared|no member named|has no member|incomplete type|unknown type name|invalid use of undefined"),
    ("type_or_signature_change", r"incompatible|too (many|few) arguments|conflicting types|assignment to|passing argument|dereferencing pointer|invalid type argument|expected .* but argument"),
    ("dts_error", r"FATAL ERROR|Syntax error|Error:.*dts|dtc:|Unable to parse"),
    ("symbol_or_linkage", r"undefined reference|undefined symbol|redefinition|duplicate|modpost"),
]
def main():
    s = open(LOG, errors='replace').read(); L = s.splitlines()
    errs = [l for l in L if re.search(r'(fatal error:|\berror:|FATAL ERROR|Syntax error|undefined reference|No rule to make target|unknown statement|dtc:)', l)]
    cat = collections.Counter(); per = collections.Counter(); samples = collections.defaultdict(list)
    for l in errs:
        c = next((n for n,p in CATS if re.search(p,l,re.I)), 'other')
        cat[c] += 1
        m = re.match(r'([^:\s]+\.(?:c|h|dts|dtsi))[: ]', l)
        per[os.path.basename(m.group(1)) if m else 'build-system'] += 1
        if len(samples[c]) < 20: samples[c].append(l.strip()[:230])
    arts = [l for l in L if l.startswith('FOUND ') or l.startswith('MISS ') or l.startswith('DTB ')]
    build = next((l for l in L if l.startswith('BUILD_EXIT=')), '?')
    olddef = next((l for l in L if l.startswith('OLDDEFCONFIG_EXIT=')), '?')
    objs = []
    for base, _, fs in os.walk(K):
        if 'hobot' in base:
            objs += [os.path.relpath(os.path.join(base,f),K) for f in fs if f.endswith('.o')]
    rep = {"stage": "C3: full-tree Linux 7.3 build with ported hobot BSP",
           "olddefconfig": olddef, "build": build,
           "compile_error_lines": len(errs), "categories": dict(cat),
           "category_samples": dict(samples), "errors_per_file": dict(per.most_common(30)),
           "hobot_objects": len(objs), "artefacts": arts}
    json.dump(rep, open("report/c3_build_result.json", 'w'), indent=2)
    with open("report/C3_KERNEL73.md", 'w') as f:
        f.write("# C 阶段 3：Linux 7.3 全树编译（含已移植 hobot BSP 与官方 DTS）\n\n")
        f.write(f"- olddefconfig：`{olddef}`\n- 构建：`{build}`\n- 编译错误：**{len(errs)}**\n")
        f.write(f"- 分类：{dict(cat)}\n- hobot `.o`：**{len(objs)}**\n\n")
        f.write("## 产物\n\n```\n" + '\n'.join(arts) + "\n```\n\n")
        for c,n in cat.most_common():
            f.write(f"### {c} × {n}\n\n```\n" + '\n'.join(samples[c]) + '\n```\n\n')
        f.write("> 全树编译比 C2 的 8 个代表性目录更严格，会暴露未纳入第一批的 hobot 子目录差异。\n")
        f.write("> 无真机验证；dts binding 兼容性未确认。\n")
        f.write("\n原始日志 `report/kernel73_c3_build.log`，明细 `report/c3_dts_wiring.json`、`report/c3_build_result.json`。\n")
    print(json.dumps({k:v for k,v in rep.items() if k not in ('category_samples','errors_per_file')}, indent=2)[:3500])

if __name__ == '__main__':
    main()
