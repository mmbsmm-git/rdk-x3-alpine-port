#!/usr/bin/env python3
"""C1 report: classify remaining compiler errors + count built objects."""
import json, os, re, collections

LOG = "report/ion_c1_build.log"
OUT = "report/c1_build_result.json"
MD = "report/C1_ION.md"
K = "bsp/linux-7.3/drivers/staging/android/ion"

CATS = [
    ("missing_header", r"No such file or directory"),
    ("undeclared_or_implicit", r"undeclared|implicit declaration|was not declared|no member named|has no member|incomplete type|unknown type name|invalid use of undefined"),
    ("type_or_signature_change", r"incompatible|too (many|few) arguments|conflicting types|assignment to|passing argument|dereferencing pointer|invalid type argument|expected .* but argument"),
    ("symbol_or_linkage", r"undefined reference|undefined symbol|redefinition|duplicate"),
    ("other", r"error:"),
]

def main():
    s = open(LOG, errors='replace').read()
    L = s.splitlines()
    ce = [l for l in L if re.search(r'(fatal error:|\berror:|undefined reference|No rule to make target)', l)]
    make_exit = next((l for l in L if l.startswith('MAKE_EXIT=')), 'MAKE_EXIT=?')
    cat = collections.Counter()
    samples = collections.defaultdict(list)
    per = collections.Counter()
    for l in ce:
        c = next((n for n,p in CATS if re.search(p,l,re.I)), 'other')
        cat[c] += 1
        m = re.match(r'([^:\s]+\.(?:c|h))[: ]', l)
        f = os.path.basename(m.group(1)) if m else 'build-system'
        per[f] += 1
        if len(samples[c]) < 15: samples[c].append(l.strip()[:230])
    objs = sorted(f for f in os.listdir(K) if f.endswith('.o')) if os.path.isdir(K) else []
    files = sorted(f for f in os.listdir(K) if f.endswith('.c')) if os.path.isdir(K) else []
    rep = {"stage": "C1: ION 4.14.87 -> Alpine linux 7.3 cross compile after adaptations",
           "make_result": make_exit,
           "compile_error_lines": len(ce),
           "categories": dict(cat), "category_samples": dict(samples),
           "errors_per_file": dict(per),
           "c_files": len(files), "built_objects": len(objs), "object_names": objs,
           "success": make_exit.endswith('=0') and len(ce) == 0}
    json.dump(rep, open(OUT,'w'), indent=2)
    with open(MD,'w') as f:
        f.write("# C 阶段 1：官方 ION 驱动在 Alpine 7.3 内核上的编译结果\n\n")
        f.write("前置：`ion_stage1.sh` 搬运官方 11 个 ION 文件并做 3 处 Kconfig/Makefile 接线；\n")
        f.write("`ion_patch_c1.py` 施加 8 类经 v7.3 源码实证的适配（详见 `report/c1_patches.json`）。\n\n")
        f.write(f"- 编译：`{make_exit}`\n- 剩余编译错误：**{len(ce)}**\n- 分类：{dict(cat)}\n")
        f.write(f"- 官方 `.c` 文件 {len(files)} 个，产出 `.o` **{len(objs)}** 个：{', '.join(objs)}\n\n")
        if ce:
            f.write("## 剩余错误（原文）\n\n")
            for c,n in cat.most_common():
                f.write(f"### {c} × {n}\n\n```\n" + '\n'.join(samples[c]) + '\n```\n\n')
        else:
            f.write("## 结果\n\nION 11 个文件已在 7.3 上编译通过。\n\n")
        f.write("> 编译通过 ≠ 运行兼容。`register_shrinker` 桥接与 cache 维护映射仅保证编译；\n")
        f.write("> `/dev/ion` ioctl 语义、carveout/CMA heap 行为、闭源库 UABI 契约均未真机验证。\n")
        f.write("\n原始日志 `report/ion_c1_build.log`。\n")
    print(json.dumps({k:v for k,v in rep.items() if k not in ('category_samples','object_names')}, indent=2))
    print("SAMPLES:", dict(samples))

if __name__ == '__main__':
    main()
