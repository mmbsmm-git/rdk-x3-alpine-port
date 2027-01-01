# C 阶段 3：Linux 7.3 全树编译（含已移植 hobot BSP 与官方 DTS）

- olddefconfig：`OLDDEFCONFIG_EXIT=0`
- 构建：`BUILD_EXIT=124`
- 编译错误：**129**
- 分类：{'undeclared_or_implicit': 72, 'type_or_signature_change': 32, 'other': 24, 'missing_header': 1}
- hobot `.o`：**127**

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

### undeclared_or_implicit × 72

```
drivers/soc/hobot/performance/cpufreq-qos.c:57:20: error: ‘CPUFREQ_ADJUST’ undeclared (first use in this function)
drivers/soc/hobot/performance/cpufreq-qos.c:85:34: error: ‘PM_QOS_CPU_FREQ_MAX’ undeclared (first use in this function)
drivers/soc/hobot/performance/cpufreq-qos.c:86:39: error: ‘PM_QOS_CPU_FREQ_MIN’ undeclared (first use in this function)
drivers/soc/hobot/performance/cpufreq-qos.c:95:9: error: implicit declaration of function ‘get_online_cpus’; did you mean ‘get_online_mems’? [-Werror=implicit-function-declaration]
drivers/soc/hobot/performance/cpufreq-qos.c:97:13: error: implicit declaration of function ‘cpufreq_get_policy’; did you mean ‘cpufreq_cpu_policy’? [-Werror=implicit-function-declaration]
drivers/soc/hobot/performance/cpufreq-qos.c:112:9: error: implicit declaration of function ‘put_online_cpus’; did you mean ‘num_online_cpus’? [-Werror=implicit-function-declaration]
drivers/soc/hobot/performance/cpufreq-qos.c:129:9: error: implicit declaration of function ‘pm_qos_add_notifier’; did you mean ‘freq_qos_add_notifier’? [-Werror=implicit-function-declaration]
drivers/soc/hobot/performance/cpufreq-qos.c:129:29: error: ‘PM_QOS_CPU_FREQ_MIN’ undeclared (first use in this function)
drivers/soc/hobot/performance/cpuhp-qos.c:228:9: error: implicit declaration of function ‘pm_qos_add_notifier’; did you mean ‘freq_qos_add_notifier’? [-Werror=implicit-function-declaration]
drivers/soc/hobot/performance/cpuhp-qos.c:228:29: error: ‘PM_QOS_CPU_ONLINE_MIN’ undeclared (first use in this function)
drivers/soc/hobot/performance/cpuhp-qos.c:229:29: error: ‘PM_QOS_CPU_ONLINE_MAX’ undeclared (first use in this function)
drivers/soc/hobot/performance/devfreq-qos.c:63:43: error: ‘PM_QOS_DEVFREQ_MAX_VALUE’ undeclared (first use in this function); did you mean ‘PM_QOS_DEFAULT_VALUE’?
drivers/soc/hobot/performance/devfreq-qos.c:70:29: error: ‘struct devfreq’ has no member named ‘min_freq’
drivers/soc/hobot/performance/devfreq-qos.c:72:29: error: ‘struct devfreq’ has no member named ‘max_freq’
drivers/soc/hobot/performance/devfreq-qos.c:74:9: error: implicit declaration of function ‘devfreq_update_stats’; did you mean ‘cpufreq_update_limits’? [-Werror=implicit-function-declaration]
drivers/soc/hobot/performance/devfreq-qos.c:102:48: error: ‘PM_QOS_DEVFREQ_MIN_DEFAULT_VALUE’ undeclared (first use in this function); did you mean ‘PM_QOS_MIN_FREQUENCY_DEFAULT_VALUE’?
drivers/soc/hobot/performance/devfreq-qos.c:107:52: error: ‘struct devfreq’ has no member named ‘min_freq’
drivers/soc/hobot/performance/devfreq-qos.c:109:48: error: ‘PM_QOS_DEVFREQ_MAX_DEFAULT_VALUE’ undeclared (first use in this function); did you mean ‘PM_QOS_MIN_FREQUENCY_DEFAULT_VALUE’?
drivers/soc/hobot/performance/devfreq-qos.c:114:52: error: ‘struct devfreq’ has no member named ‘max_freq’
drivers/soc/hobot/performance/devfreq-qos.c:119:42: error: ‘struct devfreq’ has no member named ‘max_freq’
```

### type_or_signature_change × 32

```
drivers/soc/hobot/performance/cpufreq-qos.c:64:38: error: passing argument 1 of ‘cpufreq_verify_within_limits’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/soc/hobot/performance/devfreq-qos.c:93:24: error: too few arguments to function ‘devfreq_get_devfreq_by_phandle’
drivers/soc/hobot/cr5_service/cr5_service.c:275:41: error: passing argument 5 of ‘kernel_read_file’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/soc/hobot/bifspi/hobot_bifspi.c:714:44: error: assignment to ‘void (*)(struct timer_list *)’ from incompatible pointer type ‘void (*)(long unsigned int)’ [-Werror=incompatible-pointer-types]
drivers/soc/hobot/bifsd/hobot_bifsd.c:1304:43: error: assignment to ‘void (*)(struct timer_list *)’ from incompatible pointer type ‘void (*)(long unsigned int)’ [-Werror=incompatible-pointer-types]
drivers/soc/hobot/bif_base/bif_base.c:1186:17: error: too many arguments to function ‘vm_map_ram’
./include/linux/init.h:174:22: error: passing argument 1 of ‘class_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/media/platform/hobot/sif/hobot_dev_sif.c:4221:30: error: too many arguments to function ‘class_create’
./include/linux/init.h:174:22: error: passing argument 1 of ‘class_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/media/platform/hobot/sif/hobot_dev_sif.c:4474:33: error: too many arguments to function ‘class_create’
./include/linux/init.h:174:22: error: passing argument 1 of ‘class_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/media/platform/hobot/sif/hobot_dev_sif.c:4610:35: error: too many arguments to function ‘class_create’
drivers/media/platform/hobot/sif/hobot_dev_sif.c:5161:19: error: initialization of ‘void (*)(struct platform_device *)’ from incompatible pointer type ‘int (*)(struct platform_device *)’ [-Werror=incompatible-pointer-types]
./include/linux/init.h:174:22: error: passing argument 1 of ‘class_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/media/platform/hobot/pym/hobot_dev_pym.c:2537:30: error: too many arguments to function ‘class_create’
drivers/media/platform/hobot/pym/hobot_dev_pym.c:3039:19: error: initialization of ‘void (*)(struct platform_device *)’ from incompatible pointer type ‘int (*)(struct platform_device *)’ [-Werror=incompatible-pointer-types]
./include/linux/init.h:174:22: error: passing argument 1 of ‘class_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/media/platform/hobot/gdc/gdc_dev.c:736:30: error: too many arguments to function ‘class_create’
drivers/media/platform/hobot/gdc/gdc_dev.c:937:19: error: initialization of ‘void (*)(struct platform_device *)’ from incompatible pointer type ‘int (*)(struct platform_device *)’ [-Werror=incompatible-pointer-types]
./include/linux/init.h:174:22: error: passing argument 1 of ‘class_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
```

### other × 24

```
drivers/soc/hobot/ddr_monitor/hobot_apb_timeout.c:209:17: error: ‘return’ with a value, in function returning void [-Werror=return-type]
drivers/media/platform/hobot/sif/hobot_dev_sif.c:813:25: error: storage size of ‘ts’ isn’t known
drivers/media/platform/hobot/sif/hobot_dev_sif.c:980:25: error: storage size of ‘wait_start’ isn’t known
drivers/media/platform/hobot/sif/hobot_dev_sif.c:981:25: error: storage size of ‘wait_end’ isn’t known
drivers/media/platform/hobot/sif/hobot_dev_sif.c:3192:40: error: storage size of ‘tmp_tv’ isn’t known
drivers/media/platform/hobot/sif/hobot_dev_sif.c:818:1: error: control reaches end of non-void function [-Werror=return-type]
drivers/media/platform/hobot/pym/hobot_dev_pym.c:2023:23: error: assignment of read-only member ‘vm_flags’
drivers/media/platform/hobot/pym/hobot_dev_pym.c:2106:24: error: storage size of ‘tmp_tv’ isn’t known
drivers/media/platform/hobot/gdc/gdc_dev.c:437:24: error: storage size of ‘tmp_tv’ isn’t known
drivers/media/platform/hobot/osd/./hobot_dev_osd.c:749:20: error: storage size of ‘tmp_tv’ isn’t known
drivers/media/platform/hobot/osd/./hobot_osd_process.c:62:20: error: storage size of ‘time_now’ isn’t known
drivers/media/platform/hobot/osd/./hobot_osd_process.c:63:20: error: storage size of ‘time_next’ isn’t known
drivers/media/platform/hobot/osd/./hobot_osd_process.c:214:20: error: storage size of ‘time_now’ isn’t known
drivers/media/platform/hobot/osd/./hobot_osd_process.c:215:20: error: storage size of ‘time_next’ isn’t known
drivers/media/platform/hobot/osd/./hobot_osd_process.c:358:20: error: storage size of ‘time_now’ isn’t known
drivers/media/platform/hobot/osd/./hobot_osd_process.c:359:20: error: storage size of ‘time_next’ isn’t known
drivers/media/platform/hobot/osd/./hobot_osd_process.c:519:20: error: storage size of ‘time_now’ isn’t known
drivers/media/platform/hobot/osd/./hobot_osd_process.c:520:20: error: storage size of ‘time_next’ isn’t known
drivers/media/platform/hobot/osd/./hobot_osd_process.c:634:20: error: storage size of ‘time_now’ isn’t known
drivers/media/platform/hobot/osd/./hobot_osd_process.c:635:20: error: storage size of ‘time_next’ isn’t known
```

### missing_header × 1

```
drivers/soc/hobot/iar/hobot_iar.c:32:10: fatal error: asm/unaligned.h: No such file or directory
```

> 全树编译比 C2 的 8 个代表性目录更严格，会暴露未纳入第一批的 hobot 子目录差异。
> 无真机验证；dts binding 兼容性未确认。

原始日志 `report/kernel73_c3_build.log`，明细 `report/c3_dts_wiring.json`、`report/c3_build_result.json`。
