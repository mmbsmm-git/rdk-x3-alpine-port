# C 阶段 3：Linux 7.3 全树编译（含已移植 hobot BSP 与官方 DTS）

- olddefconfig：`OLDDEFCONFIG_EXIT=0`
- 构建：`BUILD_EXIT=2`
- 编译错误：**32**
- 分类：{'missing_header': 2, 'undeclared_or_implicit': 28, 'type_or_signature_change': 2}
- hobot `.o`：**155**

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

### undeclared_or_implicit × 28

```
drivers/media/platform/hobot/mipi/hobot_mipi_host.c:1622:31: error: implicit declaration of function ‘pinctrl_select_state’ [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/mipi/hobot_mipi_host.c:1923:44: error: ‘data’ undeclared (first use in this function); did you mean ‘_data’?
drivers/media/platform/hobot/mipi/hobot_mipi_host.c:3850:17: error: implicit declaration of function ‘init_timer’; did you mean ‘exit_itimers’? [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/mipi/hobot_mipi_host.c:3853:33: error: ‘struct timer_list’ has no member named ‘data’
drivers/media/platform/hobot/mipi/hobot_mipi_host.c:4161:32: error: implicit declaration of function ‘devm_pinctrl_get’; did you mean ‘devm_clk_get’? [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/mipi/hobot_mipi_host.c:4165:39: error: implicit declaration of function ‘pinctrl_lookup_state’ [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/mipi/hobot_mipi_dphy.c:1793:9: error: implicit declaration of function ‘seq_printf’; did you mean ‘bstr_printf’? [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/mipi/hobot_mipi_dev.c:1319:44: error: ‘data’ undeclared (first use in this function); did you mean ‘_data’?
drivers/media/platform/hobot/mipi/hobot_mipi_dphy.c:1800:16: error: implicit declaration of function ‘single_open’; did you mean ‘simple_open’? [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/mipi/hobot_mipi_dphy.c:1882:27: error: ‘seq_read’ undeclared here (not in a function)
drivers/media/platform/hobot/mipi/hobot_mipi_dphy.c:1883:27: error: ‘seq_lseek’ undeclared here (not in a function)
drivers/media/platform/hobot/mipi/hobot_mipi_dev.c:2653:17: error: implicit declaration of function ‘init_timer’; did you mean ‘exit_itimers’? [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/mipi/hobot_mipi_dev.c:2656:33: error: ‘struct timer_list’ has no member named ‘data’
drivers/media/platform/hobot/mipi/hobot_mipi_dphy.c:1884:27: error: ‘single_release’ undeclared here (not in a function); did you mean ‘spin_release’?
drivers/media/platform/hobot/mipi/hobot_mipi_dev.c:1319:44: error: ‘data’ undeclared (first use in this function); did you mean ‘_data’?
drivers/media/platform/hobot/mipi/hobot_mipi_dev.c:2653:17: error: implicit declaration of function ‘init_timer’; did you mean ‘exit_itimers’? [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/mipi/hobot_mipi_dev.c:2656:33: error: ‘struct timer_list’ has no member named ‘data’
drivers/media/platform/hobot/mipi/hobot_mipi_host.c:1622:31: error: implicit declaration of function ‘pinctrl_select_state’ [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/mipi/hobot_mipi_host.c:1923:44: error: ‘data’ undeclared (first use in this function); did you mean ‘_data’?
drivers/media/platform/hobot/mipi/hobot_mipi_host.c:3850:17: error: implicit declaration of function ‘init_timer’; did you mean ‘exit_itimers’? [-Werror=implicit-function-declaration]
```

### missing_header × 2

```
drivers/media/platform/hobot/ips/hobot_dev_ips.c:20:10: fatal error: linux/of_gpio.h: No such file or directory
drivers/media/platform/hobot/ips/hobot_dev_ips.c:20:10: fatal error: linux/of_gpio.h: No such file or directory
```

### type_or_signature_change × 2

```
drivers/media/platform/hobot/mipi/hobot_mipi_host.c:1970:44: error: passing argument 2 of ‘send_sig_info’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/media/platform/hobot/mipi/hobot_mipi_host.c:1970:44: error: passing argument 2 of ‘send_sig_info’ from incompatible pointer type [-Werror=incompatible-pointer-types]
```

> 全树编译比 C2 的 8 个代表性目录更严格，会暴露未纳入第一批的 hobot 子目录差异。
> 无真机验证；dts binding 兼容性未确认。

原始日志 `report/kernel73_c3_build.log`，明细 `report/c3_dts_wiring.json`、`report/c3_build_result.json`。
