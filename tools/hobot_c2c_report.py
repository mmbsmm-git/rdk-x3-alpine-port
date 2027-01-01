#!/usr/bin/env python3
"""Compare the C2b baseline with the C2c-adapted compile."""
import json, os, re, collections

CATS = [
    ("missing_header", r"No such file or directory|fatal error:"),
    ("undeclared_or_implicit", r"undeclared|implicit declaration|was not declared|no member named|has no member|incomplete type|unknown type name|invalid use of undefined"),
    ("type_or_signature_change", r"incompatible|too (many|few) arguments|conflicting types|assignment to|passing argument|dereferencing pointer|invalid type argument|expected .* but argument"),
    ("symbol_or_linkage", r"undefined reference|undefined symbol|redefinition|duplicate|modpost"),
]
def scan(path):
    if not os.path.exists(path): return None
    L = open(path, errors='replace').read().splitlines()
    errs = [l for l in L if re.search(r'(fatal error:|\berror:|undefined reference|No rule to make target|unknown statement|syntax error)', l)]
    cat = collections.Counter(); per = collections.Counter(); samples = collections.defaultdict(list)
    for l in errs:
        c = next((n for n,p in CATS if re.search(p,l,re.I)), 'other')
        cat[c] += 1
        m = re.match(r'([^:\s]+\.(?:c|h))[: ]', l)
        per[os.path.basename(m.group(1)) if m else 'build-system'] += 1
        if len(samples[c]) < 15: samples[c].append(l.strip()[:230])
    objs = set()
    for base, _, fs in os.walk('bsp/linux-7.3'):
        if 'hobot' in base:
            objs |= {os.path.relpath(os.path.join(base,f),'bsp/linux-7.3') for f in fs if f.endswith('.o')}
    return {"errors": len(errs), "categories": dict(cat), "samples": dict(samples),
            "per_file": dict(per.most_common(25)), "objects": sorted(objs),
            "targets": [l for l in L if l.startswith('TARGET_EXIT=')]}

def main():
    b = scan('report/hobot_c2b_build.log')
    c = scan('report/hobot_c2c_build.log')
    assert b and c, 'both logs required'
    rep = {"stage": "C2c batch1: C2b baseline vs adapted compile",
           "c2b": {k:v for k,v in b.items() if k != 'samples'},
           "c2c": {k:v for k,v in c.items() if k != 'samples'},
           "error_reduction": b['errors'] - c['errors'],
           "c2c_category_samples": c['samples']}
    json.dump(rep, open('report/c2c_build_result.json','w'), indent=2)
    with open('report/C2C_HOBOT.md','w') as f:
        f.write("# C 阶段 2（第三步）：第一批证据驱动适配后的编译对比\n\n")
        f.write(f"- C2b 基线：**{b['errors']}** 条错误，{len(b['objects'])} 个 `.o`\n")
        f.write(f"- C2c 适配后：**{c['errors']}** 条错误，{len(c['objects'])} 个 `.o`\n")
        f.write(f"- **净减少 {b['errors']-c['errors']} 条**（{dict(b['categories'])} → {dict(c['categories'])}）\n\n")
        f.write(f"C2c 各目标：{c['targets']}\n\n")
        f.write("## 适配后剩余错误（原文）\n\n")
        for k,n in c['categories'].items():
            f.write(f"### {k} × {n}\n\n```\n" + '\n'.join(c['samples'].get(k,[])) + '\n```\n\n')
        f.write("> 本批只处理了证据确凿的一小片；`clk determine_rate` 桥是语义近似，\n")
        f.write("> `snd_soc_platform_driver`、`kernel_siginfo`、`hw_resource.wait_list` 等仍未适配。无真机验证。\n")
        f.write("\n明细 `report/c2c_patches.json`、`report/c2c_build_result.json`，原始日志 `report/hobot_c2c_build.log`。\n")
    print(json.dumps({k:v for k,v in rep.items() if k!='c2c_category_samples'}, indent=2)[:3500])

if __name__ == '__main__':
    main()
