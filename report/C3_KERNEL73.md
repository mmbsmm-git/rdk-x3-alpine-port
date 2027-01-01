# C 阶段 3：Linux 7.3 全树编译（含已移植 hobot BSP 与官方 DTS）

- olddefconfig：`OLDDEFCONFIG_EXIT=0`
- 构建：`BUILD_EXIT=2`
- 编译错误：**8**
- 分类：{'type_or_signature_change': 2, 'undeclared_or_implicit': 3, 'symbol_or_linkage': 3}
- hobot `.o`：**141**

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

### undeclared_or_implicit × 3

```
drivers/soc/hobot/debug/hobot_sched_logger.c:250:9: error: implicit declaration of function ‘register_sched_logger’; did you mean ‘stop_sched_logger’? [-Werror=implicit-function-declaration]
drivers/soc/hobot/debug/hobot_sched_logger.c:265:9: error: implicit declaration of function ‘unregister_sched_logger’; did you mean ‘stop_sched_logger’? [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/sif/hobot_dev_sif.c:814:9: error: implicit declaration of function ‘getnstimeofday’; did you mean ‘do_gettimeofday’? [-Werror=implicit-function-declaration]
```

### symbol_or_linkage × 3

```
././drivers/soc/hobot/bifsd/../hobot_73_compat.h:33:37: error: redefinition of ‘hobot_gpio_direction_output’
././drivers/soc/hobot/bif_base/../hobot_73_compat.h:33:37: error: redefinition of ‘hobot_gpio_direction_output’
././drivers/soc/hobot/sscg/../hobot_73_compat.h:33:37: error: redefinition of ‘hobot_gpio_direction_output’
```

### type_or_signature_change × 2

```
drivers/soc/hobot/performance/devfreq-qos.c:99:30: error: too many arguments to function ‘of_property_read_bool’
drivers/soc/hobot/performance/devfreq-qos.c:99:30: error: too many arguments to function ‘of_property_read_bool’
```

> 全树编译比 C2 的 8 个代表性目录更严格，会暴露未纳入第一批的 hobot 子目录差异。
> 无真机验证；dts binding 兼容性未确认。

原始日志 `report/kernel73_c3_build.log`，明细 `report/c3_dts_wiring.json`、`report/c3_build_result.json`。
