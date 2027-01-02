# C 阶段 3：Linux 7.3 全树编译（含已移植 hobot BSP 与官方 DTS）

- olddefconfig：`OLDDEFCONFIG_EXIT=0`
- 构建：`BUILD_EXIT=2`
- 编译错误：**42**
- 分类：{'undeclared_or_implicit': 34, 'other': 8}
- hobot `.o`：**156**

## 产物

```
MISS bsp/linux-7.3/arch/arm64/boot/Image
MISS bsp/linux-7.3/vmlinux
MISS bsp/linux-7.3/System.map
FOUND bsp/linux-7.3/.config 331275
DTB bsp/linux-7.3/arch/arm64/boot/dts/hobot/hobot-j3-dvb.dtb 69781
DTB bsp/linux-7.3/arch/arm64/boot/dts/hobot/hobot-x3-cm.dtb 67163
DTB bsp/linux-7.3/arch/arm64/boot/dts/hobot/hobot-x3-dvb.dtb 72953
DTB bsp/linux-7.3/arch/arm64/boot/dts/hobot/hobot-x3-pi.dtb 66544
DTB bsp/linux-7.3/arch/arm64/boot/dts/hobot/hobot-x3-pi_v2_1.dtb 66933
DTB bsp/linux-7.3/arch/arm64/boot/dts/hobot/hobot-x3-sdb.dtb 67026
DTB bsp/linux-7.3/arch/arm64/boot/dts/hobot/hobot-x3-sdb_v4.dtb 66817
DTB bsp/linux-7.3/arch/arm64/boot/dts/hobot/hobot-xj3-cvb.dtb 69060
```

### undeclared_or_implicit × 34

```
drivers/media/platform/hobot/ips/hobot_dev_ips.c:572:19: error: implicit declaration of function ‘platform_get_resource’ [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/ips/hobot_dev_ips.c:581:44: error: invalid use of undefined type ‘struct platform_device’
drivers/media/platform/hobot/ips/hobot_dev_ips.c:589:20: error: implicit declaration of function ‘platform_get_irq’ [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/ips/hobot_dev_ips.c:604:20: error: invalid use of undefined type ‘struct platform_device’
drivers/media/platform/hobot/ips/hobot_dev_ips.c:611:32: error: invalid use of undefined type ‘struct platform_device’
drivers/media/platform/hobot/ips/hobot_dev_ips.c:615:9: error: implicit declaration of function ‘platform_set_drvdata’ [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/ips/hobot_dev_ips.c:654:15: error: variable ‘x3_ips_driver’ has initializer but incomplete type
drivers/media/platform/hobot/ips/hobot_dev_ips.c:655:10: error: ‘struct platform_driver’ has no member named ‘probe’
drivers/media/platform/hobot/ips/hobot_dev_ips.c:656:10: error: ‘struct platform_driver’ has no member named ‘remove’
drivers/media/platform/hobot/ips/hobot_dev_ips.c:657:10: error: ‘struct platform_driver’ has no member named ‘driver’
drivers/media/platform/hobot/ips/hobot_dev_ips.c:689:19: error: implicit declaration of function ‘platform_driver_register’ [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/ips/hobot_dev_ips.c:700:9: error: implicit declaration of function ‘platform_driver_unregister’; did you mean ‘driver_unregister’? [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/mipi/hobot_mipi_host.c:1623:31: error: implicit declaration of function ‘pinctrl_select_state’ [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/mipi/hobot_mipi_host.c:2139:54: error: ‘t’ undeclared (first use in this function); did you mean ‘tm’?
drivers/media/platform/hobot/mipi/hobot_mipi_host.c:4156:32: error: implicit declaration of function ‘devm_pinctrl_get’; did you mean ‘devm_clk_get’? [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/mipi/hobot_mipi_host.c:4160:39: error: implicit declaration of function ‘pinctrl_lookup_state’ [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/mipi/hobot_mipi_dev.c:1363:54: error: ‘t’ undeclared (first use in this function); did you mean ‘tm’?
drivers/media/platform/hobot/mipi/hobot_mipi_dev.c:1363:54: error: ‘t’ undeclared (first use in this function); did you mean ‘tm’?
drivers/media/platform/hobot/mipi/hobot_mipi_host.c:1623:31: error: implicit declaration of function ‘pinctrl_select_state’ [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/mipi/hobot_mipi_host.c:2139:54: error: ‘t’ undeclared (first use in this function); did you mean ‘tm’?
```

### other × 8

```
drivers/media/platform/hobot/ips/hobot_dev_ips.c:657:19: error: extra brace group at end of initializer
drivers/media/platform/hobot/ips/hobot_dev_ips.c:654:31: error: storage size of ‘x3_ips_driver’ isn’t known
././include/linux/compiler_types.h:610:27: error: expression in static assertion is not an integer
././include/linux/compiler_types.h:610:27: error: expression in static assertion is not an integer
././include/linux/compiler_types.h:610:27: error: expression in static assertion is not an integer
././include/linux/compiler_types.h:610:27: error: expression in static assertion is not an integer
drivers/media/platform/hobot/ips/hobot_dev_ips.c:657:19: error: extra brace group at end of initializer
drivers/media/platform/hobot/ips/hobot_dev_ips.c:654:31: error: storage size of ‘x3_ips_driver’ isn’t known
```

> 全树编译比 C2 的 8 个代表性目录更严格，会暴露未纳入第一批的 hobot 子目录差异。
> 无真机验证；dts binding 兼容性未确认。

原始日志 `report/kernel73_c3_build.log`，明细 `report/c3_dts_wiring.json`、`report/c3_build_result.json`。
