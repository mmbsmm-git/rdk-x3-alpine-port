#!/usr/bin/env python3
"""C2b -> C2c -> C2d error-inventory comparison."""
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
        if len(samples[c]) < 12: samples[c].append(l.strip()[:230])
    objs = set()
    for base, _, fs in os.walk('bsp/linux-7.3'):
        if 'hobot' in base:
            objs |= {os.path.relpath(os.path.join(base,f),'bsp/linux-7.3') for f in fs if f.endswith('.o')}
    fatals = sum(1 for l in errs if 'fatal error' in l or 'No such file or directory' in l)
    return {"errors": len(errs), "fatal_or_missing_header": fatals,
            "categories": dict(cat), "samples": dict(samples),
            "per_file": dict(per.most_common(20)), "objects": sorted(objs),
            "targets": [l for l in L if l.startswith('TARGET_EXIT=')]}

def main():
    b, c, d = (scan(f'report/hobot_{x}_build.log') for x in ('c2b','c2c','c2d'))
    assert b and c and d, 'all three logs required'
    rep = {"stage": "C2d: C2b -> C2c -> C2d error inventory",
           "c2b": {k:v for k,v in b.items() if k!='samples'},
           "c2c": {k:v for k,v in c.items() if k!='samples'},
           "c2d": {k:v for k,v in d.items() if k!='samples'},
           "c2c_minus_c2d": c['errors'] - d['errors'],
           "c2d_category_samples": d['samples']}
    json.dump(rep, open('report/c2d_build_result.json','w'), indent=2)
    with open('report/C2D_HOBOT.md','w') as f:
        f.write("# C 阶段 2（第四步）：修正回归 + BPU 目录适配\n\n")
        f.write(f"| 阶段 | 编译错误 | 其中 fatal/缺头 | `.o` |\n|---|---|---|---|\n")
        f.write(f"| C2b 基线 | {b['errors']} | {b['fatal_or_missing_header']} | {len(b['objects'])} |\n")
        f.write(f"| C2c 首批适配 | {c['errors']} | {c['fatal_or_missing_header']} | {len(c['objects'])} |\n")
        f.write(f"| C2d 修正后 | {d['errors']} | {d['fatal_or_missing_header']} | {len(d['objects'])} |\n\n")
        f.write(f"C2c→C2d 净变化：**{c['errors']-d['errors']} 条**。\n")
        f.write(f"分类：{dict(d['categories'])}\n\n")
        f.write("错误总数不是单调指标：修掉一个 fatal 后编译器会继续深入，暴露原本被挡住的下游错误。\n")
        f.write("`fatal_or_missing_header` 与逐目录错误分布才是这批适配的真实进展指标。\n\n")
        f.write(f"目标结果：{d['targets']}\n\n")
        f.write("## C2d 剩余错误样例\n\n")
        for k,n in d['categories'].items():
            f.write(f"### {k} × {n}\n\n```\n" + '\n'.join(d['samples'].get(k,[])) + '\n```\n\n')
        f.write("> 编译桥与 shim 均为编译级；BPU UABI、`kfifo_in` 差异、`snd_soc_platform_driver` 等未适配。无真机验证。\n")
        f.write("\n明细 `report/c2d_patches.json`、`report/c2d_build_result.json`，原始日志 `report/hobot_c2d_build.log`。\n")
    print(json.dumps({k:v for k,v in rep.items() if k!='c2d_category_samples'}, indent=2)[:4200])

if __name__ == '__main__':
    main()
