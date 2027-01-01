#!/usr/bin/env python3
"""Reusable C2 iteration report: usage: hobot_iter_report.py <tag> [prev_tag]
Writes report/ITER_<tag>.md and report/<tag>_build_result.json.
"""
import json, os, re, collections, sys

TAG = sys.argv[1] if len(sys.argv) > 1 else 'c2e'
PREV = sys.argv[2] if len(sys.argv) > 2 else 'c2b'
CATS = [
    ("missing_header", r"No such file or directory|fatal error:"),
    ("undeclared_or_implicit", r"undeclared|implicit declaration|was not declared|no member named|has no member|incomplete type|unknown type name|invalid use of undefined"),
    ("type_or_signature_change", r"incompatible|too (many|few) arguments|conflicting types|assignment to|passing argument|dereferencing pointer|invalid type argument|expected .* but argument"),
    ("symbol_or_linkage", r"undefined reference|undefined symbol|redefinition|duplicate|modpost"),
]
def scan(tag):
    p = f'report/hobot_{tag}_build.log'
    if not os.path.exists(p): return None
    L = open(p, errors='replace').read().splitlines()
    errs = [l for l in L if re.search(r'(fatal error:|\berror:|undefined reference|No rule to make target|unknown statement|syntax error)', l)]
    cat = collections.Counter(); per = collections.Counter(); samples = collections.defaultdict(list)
    for l in errs:
        c = next((n for n, q in CATS if re.search(q, l, re.I)), 'other')
        cat[c] += 1
        m = re.match(r'([^:\s]+\.(?:c|h))[: ]', l)
        per[os.path.basename(m.group(1)) if m else 'build-system'] += 1
        if len(samples[c]) < 12: samples[c].append(l.strip()[:230])
    objs = set()
    for base, _, fs in os.walk('bsp/linux-7.3'):
        if 'hobot' in base:
            objs |= {os.path.relpath(os.path.join(base, f), 'bsp/linux-7.3') for f in fs if f.endswith('.o')}
    fatals = sum(1 for l in errs if 'fatal error' in l or 'No such file or directory' in l)
    return {"errors": len(errs), "fatal_or_missing_header": fatals,
            "categories": dict(cat), "samples": dict(samples),
            "per_file": dict(per.most_common(20)), "objects": sorted(objs),
            "targets": [l for l in L if l.startswith('TARGET_EXIT=')]}

def main():
    cur, prev = scan(TAG), scan(PREV)
    assert cur, f'log for {TAG} missing'
    out = {"stage": f"C2 iteration {TAG} (baseline {PREV})",
           TAG: {k:v for k,v in cur.items() if k != 'samples'}}
    if prev: out[PREV] = {k:v for k,v in prev.items() if k != 'samples'}
    json.dump(out, open(f'report/{TAG}_build_result.json', 'w'), indent=2)
    with open(f'report/ITER_{TAG}.md', 'w') as f:
        f.write(f"# C 阶段 2 迭代：{TAG}\n\n")
        if prev:
            f.write(f"| 指标 | {PREV} | {TAG} |\n|---|---|---|\n")
            f.write(f"| 编译错误 | {prev['errors']} | {cur['errors']} |\n")
            f.write(f"| fatal/缺头 | {prev['fatal_or_missing_header']} | {cur['fatal_or_missing_header']} |\n")
            f.write(f"| `.o` | {len(prev['objects'])} | {len(cur['objects'])} |\n\n")
        f.write(f"- 分类：{dict(cur['categories'])}\n- 目标：{cur['targets']}\n\n")
        f.write("错误总数不是单调指标：修掉 fatal 后编译器会继续深入，暴露下游错误；\n")
        f.write("`fatal/缺头`、`.o` 数量与逐目录错误分布才是真实进展指标。\n\n")
        f.write("## 剩余错误样例\n\n")
        for k, n in cur['categories'].items():
            f.write(f"### {k} × {n}\n\n```\n" + '\n'.join(cur['samples'].get(k, [])) + '\n```\n\n')
        f.write("> 编译级适配；UABI / 运行时语义 / 真机均未验证。\n")
        f.write(f"\n明细 `report/{TAG}_build_result.json`，原始日志 `report/hobot_{TAG}_build.log`。\n")
    print(json.dumps({TAG: out[TAG]}, indent=2)[:2600])

if __name__ == '__main__':
    main()
