# C 阶段 4：Linux 7.3 内核产物包（可集成进 Alpine 镜像）

- 内核：**7.3.11**（Alpine `linux-lts` 对应的 `linux-7.3.tar.xz` 源码树）
- BSP：官方 `D-Robotics/kernel` 4.14.87 的 hobot 子目录，经 C1/C2/C3 全链移植
- C3 全树：`BUILD_EXIT=0`、0 编译错误、159 个 hobot `.o`、`Image` 40.9 MB
- 本轮：`MODULES_EXIT=124`、`MODINSTALL_EXIT=2`
- 模块：`0` 个 `.ko`，release 目录 `['7.3.0']`
- dtb：8 个（hobot-j3-dvb.dtb, hobot-x3-cm.dtb, hobot-x3-dvb.dtb, hobot-x3-pi.dtb, hobot-x3-pi_v2_1.dtb, hobot-x3-sdb.dtb, hobot-x3-sdb_v4.dtb, hobot-xj3-cvb.dtb）

## 产物
| 文件 | 大小 |
|---|---|
| `kernel73-boot.tar.xz` | 9828604 |
| `kernel73-modules.tar.gz` | 199 |

`boot/` 含 `Image`、`System.map-7.3.11`、`config-7.3.11`、`hobot/*.dtb`；
`kernel73-modules.tar.gz` 解到 rootfs 即 `lib/modules/<release>/`。

## 已验证 / 未验证
已验证：7.3 生成 Image、8 个官方 dts 被 7.3 dtc 编译、全树 0 错误、159 个 hobot 目标文件。

**未验证（必须真机）**：7.3 能否引导 X3；dtb binding 兼容性；`/dev/ion` ioctl 语义与闭源库
`BACKEND_ION_*` 契约；`/dev/ipu_s0` 等专有 UAPI 节点；官方 `boot.cmd` 的
`mtdparts=hr_nand.0:...` 参数对板载 NAND 的影响。

仅面向 TF 卡，不含任何 eMMC / U-Boot 刷写逻辑。
