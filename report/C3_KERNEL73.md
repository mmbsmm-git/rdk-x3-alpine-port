# C 阶段 3：Linux 7.3 全树编译（含已移植 hobot BSP 与官方 DTS）

- olddefconfig：`OLDDEFCONFIG_EXIT=0`
- 构建：`BUILD_EXIT=2`
- 编译错误：**291**
- 分类：{'symbol_or_linkage': 118, 'undeclared_or_implicit': 149, 'type_or_signature_change': 4, 'other': 20}
- hobot `.o`：**105**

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

### undeclared_or_implicit × 149

```
drivers/soc/hobot/performance/devfreq-qos.c:63:24: error: ‘struct hb_devfreq_qos_data’ has no member named ‘scaling_max_freq’
drivers/soc/hobot/performance/devfreq-qos.c:118:17: error: ‘struct hb_devfreq_qos_data’ has no member named ‘scaling_max_freq’
drivers/soc/hobot/performance/devfreq-qos.c:125:19: error: ‘pm_qos_class_register’ undeclared (first use in this function); did you mean ‘hobot_pm_qos_class_register’?
drivers/soc/hobot/iar/hobot_rotation_neon64.c:51:9: error: implicit declaration of function ‘hobot_hobot_kernel_neon_begin’; did you mean ‘hobot_kernel_neon_begin’? [-Werror=implicit-function-declaration]
drivers/soc/hobot/iar/hobot_rotation_neon64.c:219:9: error: implicit declaration of function ‘hobot_hobot_kernel_neon_end’; did you mean ‘hobot_kernel_neon_end’? [-Werror=implicit-function-declaration]
drivers/soc/hobot/iar/hobot_iar.c:1278:56: error: invalid use of undefined type ‘struct platform_device’
drivers/soc/hobot/iar/hobot_iar.c:1399:16: error: implicit declaration of function ‘pinctrl_select_state’ [-Werror=implicit-function-declaration]
drivers/soc/hobot/iar/hobot_iar.c:2208:20: error: ‘iartimer’ undeclared (first use in this function); did you mean ‘iar_timer’?
drivers/soc/hobot/iar/hobot_iar.c:2248:49: error: invalid use of undefined type ‘struct platform_device’
drivers/soc/hobot/iar/hobot_iar.c:2254:57: error: invalid use of undefined type ‘struct platform_device’
drivers/soc/hobot/iar/hobot_iar.c:2286:49: error: invalid use of undefined type ‘struct platform_device’
drivers/soc/hobot/iar/hobot_iar.c:2292:57: error: invalid use of undefined type ‘struct platform_device’
drivers/soc/hobot/iar/hobot_iar.c:3191:15: error: implicit declaration of function ‘gpio_request’ [-Werror=implicit-function-declaration]
drivers/soc/hobot/iar/hobot_iar.c:3197:17: error: implicit declaration of function ‘gpio_direction_output’; did you mean ‘gpiod_direction_output’? [-Werror=implicit-function-declaration]
drivers/soc/hobot/iar/hobot_iar.c:3208:9: error: implicit declaration of function ‘gpio_free’; did you mean ‘ion_free’? [-Werror=implicit-function-declaration]
drivers/soc/hobot/iar/hobot_iar.c:4562:39: error: invalid use of undefined type ‘struct platform_device’
drivers/soc/hobot/iar/hobot_iar.c:4564:30: error: invalid use of undefined type ‘struct platform_device’
drivers/soc/hobot/iar/hobot_iar.c:4567:30: error: invalid use of undefined type ‘struct platform_device’
drivers/soc/hobot/iar/hobot_iar.c:4583:49: error: invalid use of undefined type ‘struct platform_device’
drivers/soc/hobot/iar/hobot_iar.c:4585:30: error: invalid use of undefined type ‘struct platform_device’
```

### symbol_or_linkage × 118

```
././drivers/soc/hobot/diag/../hobot_global_73_compat.h:37:20: error: redefinition of ‘hobot_kernel_neon_begin’
././drivers/soc/hobot/diag/../hobot_global_73_compat.h:38:20: error: redefinition of ‘hobot_kernel_neon_end’
././drivers/soc/hobot/diag/../hobot_global_73_compat.h:37:20: error: redefinition of ‘hobot_kernel_neon_begin’
././drivers/soc/hobot/diag/../hobot_global_73_compat.h:38:20: error: redefinition of ‘hobot_kernel_neon_end’
././drivers/soc/hobot/performance/../hobot_global_73_compat.h:37:20: error: redefinition of ‘hobot_kernel_neon_begin’
././drivers/soc/hobot/performance/../hobot_global_73_compat.h:38:20: error: redefinition of ‘hobot_kernel_neon_end’
././drivers/soc/hobot/performance/../hobot_global_73_compat.h:37:20: error: redefinition of ‘hobot_kernel_neon_begin’
././drivers/soc/hobot/performance/../hobot_global_73_compat.h:38:20: error: redefinition of ‘hobot_kernel_neon_end’
././drivers/soc/hobot/performance/../hobot_global_73_compat.h:37:20: error: redefinition of ‘hobot_kernel_neon_begin’
././drivers/soc/hobot/performance/../hobot_global_73_compat.h:38:20: error: redefinition of ‘hobot_kernel_neon_end’
././drivers/soc/hobot/ddr_monitor/../hobot_global_73_compat.h:37:20: error: redefinition of ‘hobot_kernel_neon_begin’
././drivers/soc/hobot/ddr_monitor/../hobot_global_73_compat.h:38:20: error: redefinition of ‘hobot_kernel_neon_end’
././drivers/soc/hobot/ddr_monitor/../hobot_global_73_compat.h:37:20: error: redefinition of ‘hobot_kernel_neon_begin’
././drivers/soc/hobot/ddr_monitor/../hobot_global_73_compat.h:38:20: error: redefinition of ‘hobot_kernel_neon_end’
././drivers/soc/hobot/ddr_monitor/../hobot_global_73_compat.h:37:20: error: redefinition of ‘hobot_kernel_neon_begin’
././drivers/soc/hobot/ddr_monitor/../hobot_global_73_compat.h:38:20: error: redefinition of ‘hobot_kernel_neon_end’
././drivers/soc/hobot/ddr_monitor/../hobot_global_73_compat.h:37:20: error: redefinition of ‘hobot_kernel_neon_begin’
././drivers/soc/hobot/ddr_monitor/../hobot_global_73_compat.h:38:20: error: redefinition of ‘hobot_kernel_neon_end’
././drivers/soc/hobot/ddr_monitor/../hobot_global_73_compat.h:37:20: error: redefinition of ‘hobot_kernel_neon_begin’
././drivers/soc/hobot/ddr_monitor/../hobot_global_73_compat.h:38:20: error: redefinition of ‘hobot_kernel_neon_end’
```

### other × 20

```
drivers/soc/hobot/performance/devfreq-qos.c:125:78: error: macro "pm_qos_class_register" passed 2 arguments, but takes just 1
drivers/soc/hobot/ddr_monitor/hobot_apb_timeout.c:209:17: error: ‘return’ with a value, in function returning void [-Werror=return-type]
drivers/soc/hobot/iar/hobot_iar.c:2202:46: error: macro "DEFINE_TIMER" passed 4 arguments, but takes just 2
drivers/soc/hobot/iar/hobot_iar.c:2202:8: error: type defaults to ‘int’ in declaration of ‘DEFINE_TIMER’ [-Werror=implicit-int]
drivers/soc/hobot/iar/hobot_iar.c:2744:5: error: type of ‘layer_no’ defaults to ‘int’ [-Werror=implicit-int]
drivers/soc/hobot/iar/hobot_iar.c:2756:5: error: type of ‘layer_no’ defaults to ‘int’ [-Werror=implicit-int]
drivers/soc/hobot/iar/hobot_iar.c:5262:19: error: extra brace group at end of initializer
drivers/soc/hobot/iar/hobot_iar.c:5259:31: error: storage size of ‘hobot_iar_driver’ isn’t known
drivers/soc/hobot/performance/devfreq-qos.c:125:78: error: macro "pm_qos_class_register" passed 2 arguments, but takes just 1
drivers/soc/hobot/ddr_monitor/hobot_apb_timeout.c:209:17: error: ‘return’ with a value, in function returning void [-Werror=return-type]
drivers/soc/hobot/iar/hobot_iar.c:2202:46: error: macro "DEFINE_TIMER" passed 4 arguments, but takes just 2
drivers/soc/hobot/iar/hobot_iar.c:2202:8: error: type defaults to ‘int’ in declaration of ‘DEFINE_TIMER’ [-Werror=implicit-int]
drivers/soc/hobot/iar/hobot_iar.c:2744:5: error: type of ‘layer_no’ defaults to ‘int’ [-Werror=implicit-int]
drivers/soc/hobot/iar/hobot_iar.c:2756:5: error: type of ‘layer_no’ defaults to ‘int’ [-Werror=implicit-int]
drivers/soc/hobot/iar/hobot_iar.c:5262:19: error: extra brace group at end of initializer
drivers/soc/hobot/iar/hobot_iar.c:5259:31: error: storage size of ‘hobot_iar_driver’ isn’t known
drivers/media/platform/hobot/gdc/gdc_dev.c:922:16: error: ‘return’ with a value, in function returning void [-Werror=return-type]
drivers/media/platform/hobot/pym/hobot_dev_pym.c:3024:16: error: ‘return’ with a value, in function returning void [-Werror=return-type]
drivers/media/platform/hobot/sif/hobot_dev_sif.c:5145:16: error: ‘return’ with a value, in function returning void [-Werror=return-type]
drivers/media/platform/hobot/osd/./hobot_dev_osd.c:2607:12: error: ‘return’ with a value, in function returning void [-Werror=return-type]
```

### type_or_signature_change × 4

```
drivers/soc/hobot/performance/devfreq-qos.c:93:24: error: too few arguments to function ‘devfreq_get_devfreq_by_phandle’
drivers/soc/hobot/performance/devfreq-qos.c:99:30: error: too many arguments to function ‘of_property_read_bool’
drivers/soc/hobot/performance/devfreq-qos.c:93:24: error: too few arguments to function ‘devfreq_get_devfreq_by_phandle’
drivers/soc/hobot/performance/devfreq-qos.c:99:30: error: too many arguments to function ‘of_property_read_bool’
```

> 全树编译比 C2 的 8 个代表性目录更严格，会暴露未纳入第一批的 hobot 子目录差异。
> 无真机验证；dts binding 兼容性未确认。

原始日志 `report/kernel73_c3_build.log`，明细 `report/c3_dts_wiring.json`、`report/c3_build_result.json`。
