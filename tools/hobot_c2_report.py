#!/usr/bin/env python3
"""C2 report from the real compile log."""
import json, os, re, collections

LOG = "report/hobot_c2_build.log"
MD = "report/C2_HOBOT.md"
OUT = "report/c2_build_result.json"
K = "bsp/linux-7.3"

CATS = [
    ("missing_header", r"No such file or directory|fatal error:"),
    ("undeclared_or_implicit", r"undeclared|implicit declaration|was not declared|no member named|has no member|incomplete type|unknown type name|invalid use of undefined"),
    ("type_or_signature_change", r"incompatible|too (many|few) arguments|conflicting types|assignment to|passing argument|dereferencing pointer|invalid type argument|expected .* but argument"),
    ("kconfig_parse", r"unknown statement|syntax error|warning: ignoring unsupported|multi-line strings|recursive dependency"),
    ("symbol_or_linkage", r"undefined reference|undefined symbol|redefinition|duplicate"),
]

def main():
    s = open(LOG, errors='replace').read(); L = s.splitlines()
    errs = [l for l in L if re.search(r'(fatal error:|\berror:|unknown statement|syntax error|undefined reference|No rule to make target)', l)]
    cat = collections.Counter(); per = collections.Counter(); samples = collections.defaultdict(list)
    for l in errs:
        c = next((n for n, p in CATS if re.search(p, l, re.I)), 'other')
        cat[c] += 1
        m = re.match(r'([^:\s]+\.(?:c|h|Kconfig))[: ]', l)
        f = os.path.basename(m.group(1)) if m else 'build-system'
        per[f] += 1
        if len(samples[c]) < 20: samples[c].append(l.strip()[:230])
    objs = []
    for base, _, fs in os.walk(K):
        if 'hobot' in base:
            for f in fs:
                if f.endswith('.o'): objs.append(os.path.relpath(os.path.join(base, f), K))
    objs.sort()
    olddef = next((l for l in L if l.startswith('OLDDEFCONFIG_EXIT=')), '?')
    targets = [l for l in L if l.startswith('TARGET_EXIT=')]
    rep = {"stage": "C2 step1: official hobot BSP Kconfig wiring + representative compile",
           "olddefconfig": olddef, "targets": targets,
           "compile_error_lines": len(errs), "categories": dict(cat),
           "category_samples": dict(samples), "errors_per_file": dict(per.most_common(30)),
           "built_objects": len(objs), "object_sample": objs[:20]}
    json.dump(rep, open(OUT, 'w'), indent=2)
    with open(MD, 'w') as f:
        f.write("# C 阶段 2（第一步）：官方 hobot 驱动接入 Alpine 7.3 内核\n\n")
        f.write("`hobot_c2_wire.py` 把官方 4.14.87 的 9 个 hobot 子目录原样搬入 7.3 树，\n")
        f.write("只做 Kconfig/Makefile 接线、`---help---`→`help`、以及 `ARCH_HOBOT` 兼容符号。\n\n")
        f.write(f"- olddefconfig：`{olddef}`\n- 编译错误行：**{len(errs)}**\n- 分类：{dict(cat)}\n")
        f.write(f"- 产出的 `.o`：**{len(objs)}** 个\n- 各目标：{targets}\n\n")
        for c, n in cat.most_common():
            f.write(f"### {c} × {n}\n\n```\n" + '\n'.join(samples[c]) + '\n```\n\n')
        f.write("> 这只是 C2 的接线与代表性目录编译。全部 445 个官方 `.c` 尚未逐个适配，\n")
        f.write("> 且无真机验证；接线中的 `ARCH_HOBOT` 是 4.14 BSP 架构符号的兼容 shim。\n")
        f.write("\n明细 `report/c2_wiring.json`、`report/c2_build_result.json`，原始日志 `report/hobot_c2_build.log`。\n")
    print(json.dumps({k: v for k, v in rep.items() if k not in ('category_samples','errors_per_file','object_sample')}, indent=2))
    print("TOP FILES:", per.most_common(12))

if __name__ == '__main__':
    main()
