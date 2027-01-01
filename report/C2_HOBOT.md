# C 阶段 2（第一步）：官方 hobot 驱动接入 Alpine 7.3 内核

`hobot_c2_wire.py` 把官方 4.14.87 的 9 个 hobot 子目录原样搬入 7.3 树，
只做 Kconfig/Makefile 接线、`---help---`→`help`、以及 `ARCH_HOBOT` 兼容符号。

- olddefconfig：`OLDDEFCONFIG_EXIT=0`
- 编译错误行：**0**
- 分类：{}
- 产出的 `.o`：**0** 个
- 各目标：['TARGET_EXIT=0 dir=drivers/soc/hobot/bpu', 'TARGET_EXIT=0 dir=drivers/media/platform/hobot/vpu', 'TARGET_EXIT=0 dir=drivers/media/platform/hobot/jpg', 'TARGET_EXIT=0 dir=drivers/clk/hobot', 'TARGET_EXIT=0 dir=drivers/net/ethernet/hobot', 'TARGET_EXIT=0 dir=sound/soc/hobot']

> 这只是 C2 的接线与代表性目录编译。全部 445 个官方 `.c` 尚未逐个适配，
> 且无真机验证；接线中的 `ARCH_HOBOT` 是 4.14 BSP 架构符号的兼容 shim。

明细 `report/c2_wiring.json`、`report/c2_build_result.json`，原始日志 `report/hobot_c2_build.log`。
