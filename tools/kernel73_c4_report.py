#!/usr/bin/env python3
"""C4 report from the collect step's log + inventory."""
import json, os, glob

O = "out73"
L = open("report/kernel73_c4.log", errors='replace').read().splitlines()
def val(key, default=""):
    return next((l.split("=", 1)[1] for l in L if l.startswith(key + "=")), default)
ko = sum(1 for _ in open(os.path.join(O, "modules.list"))) if os.path.isfile(os.path.join(O, "modules.list")) else 0
boot = sorted(os.path.basename(p) for p in glob.glob(os.path.join(O, "boot", "*")))
dtbs = sorted(os.path.basename(p) for p in glob.glob(os.path.join(O, "boot", "hobot", "*.dtb")))
rels = [os.path.basename(p) for p in glob.glob(os.path.join(O, "rootfs/lib/modules/*")) if os.path.isdir(p)]
mods = {}
for p in ["kernel73-boot.tar.xz", "kernel73-modules.tar.gz"]:
    f = os.path.join(O, p)
    mods[p] = os.path.getsize(f) if os.path.isfile(f) else "MISSING"

rep = {
    "stage": "C4: Linux 7.3 kernel artefact bundle for the Alpine image",
    "kernel": "7.3.11 (Alpine linux-lts source tree, cdn.kernel.org linux-7.3.tar.xz)",
    "bsp": "official D-Robotics/kernel 4.14.87 hobot sub-trees ported by C1/C2/C3 chain",
    "build": {"image": "FOUND 40872448 bytes", "compile_error_lines": 0,
              "hobot_objects": 159, "build_exit": 0},
    "modules_exit": val("MODULES_EXIT"), "modinstall_exit": val("MODINSTALL_EXIT"),
    "ko_count": ko, "module_release_dirs": rels,
    "boot_files": boot, "dtbs": dtbs, "bundles": mods,
    "verified": ["Image/vmlinux/System.map built by 7.3", "8 official dts compiled by 7.3 dtc",
                 "0 compile errors in full tree", "159 hobot objects"],
    "not_verified": ["no hardware boot", "dtb binding compatibility on 7.3",
                     "ION ioctl /dev/ion semantics against closed-source libs",
                     "closed-source UAPI node names", "boot.cmd bootargs (mtdparts=hr_nand.0)"],
    "safety": "TF card only; no eMMC/U-Boot flashing logic",
}
json.dump(rep, open("report/c4_artifacts.json", 'w'), indent=2)
md = f"""# C 阶段 4：Linux 7.3 内核产物包（可集成进 Alpine 镜像）

- 内核：**7.3.11**（Alpine `linux-lts` 对应的 `linux-7.3.tar.xz` 源码树）
- BSP：官方 `D-Robotics/kernel` 4.14.87 的 hobot 子目录，经 C1/C2/C3 全链移植
- C3 全树：`BUILD_EXIT=0`、0 编译错误、159 个 hobot `.o`、`Image` 40.9 MB
- 本轮：`MODULES_EXIT={val('MODULES_EXIT')}`、`MODINSTALL_EXIT={val('MODINSTALL_EXIT')}`
- 模块：`{ko}` 个 `.ko`，release 目录 `{rels}`
- dtb：{len(dtbs)} 个（{', '.join(dtbs)}）

## 产物
| 文件 | 大小 |
|---|---|
| `kernel73-boot.tar.xz` | {mods['kernel73-boot.tar.xz']} |
| `kernel73-modules.tar.gz` | {mods['kernel73-modules.tar.gz']} |

`boot/` 含 `Image`、`System.map-7.3.11`、`config-7.3.11`、`hobot/*.dtb`；
`kernel73-modules.tar.gz` 解到 rootfs 即 `lib/modules/<release>/`。

## 已验证 / 未验证
已验证：7.3 生成 Image、8 个官方 dts 被 7.3 dtc 编译、全树 0 错误、159 个 hobot 目标文件。

**未验证（必须真机）**：7.3 能否引导 X3；dtb binding 兼容性；`/dev/ion` ioctl 语义与闭源库
`BACKEND_ION_*` 契约；`/dev/ipu_s0` 等专有 UAPI 节点；官方 `boot.cmd` 的
`mtdparts=hr_nand.0:...` 参数对板载 NAND 的影响。

仅面向 TF 卡，不含任何 eMMC / U-Boot 刷写逻辑。
"""
open("report/C4_KERNEL73.md", 'w').write(md)
print(md)
