# C 阶段 3：Linux 7.3 全树编译（含已移植 hobot BSP 与官方 DTS）

- olddefconfig：`OLDDEFCONFIG_EXIT=0`
- 构建：`BUILD_EXIT=124`
- 编译错误：**148**
- 分类：{'undeclared_or_implicit': 78, 'type_or_signature_change': 58, 'missing_header': 6, 'other': 6}
- hobot `.o`：**107**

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

### undeclared_or_implicit × 78

```
drivers/soc/hobot/diag/diag.c:326:48: error: ‘NETLINK_DIAG’ undeclared (first use in this function); did you mean ‘NETLINK_DIAG_H’?
drivers/soc/hobot/diag/diag.c:911:25: error: ‘NETLINK_DIAG’ undeclared (first use in this function); did you mean ‘NETLINK_DIAG_H’?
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
drivers/soc/hobot/ddr_monitor/hobot_ddr_monitor.c:249:28: error: implicit declaration of function ‘vmalloc’; did you mean ‘kvmalloc’? [-Werror=implicit-function-declaration]
drivers/soc/hobot/ddr_monitor/hobot_ddr_monitor.c:550:17: error: implicit declaration of function ‘vfree’; did you mean ‘kvfree’? [-Werror=implicit-function-declaration]
drivers/soc/hobot/ddr_monitor/hobot_ddr_ecc.c:180:49: error: ‘panic_notifier_list’ undeclared (first use in this function)
./include/asm-generic/io.h:1157:50: error: ‘_PAGE_IOREMAP’ undeclared (first use in this function)
drivers/soc/hobot/ddr_monitor/hobot_ddr_axictrl.c:750:30: error: implicit declaration of function ‘devm_ioremap_nocache’; did you mean ‘devm_ioremap_resource’? [-Werror=implicit-function-declaration]
drivers/soc/hobot/iar/hobot_iar_cdev.c:1509:35: error: ‘fb_class’ undeclared (first use in this function); did you mean ‘vps_class’?
drivers/soc/hobot/iar/hobot_iar_mmap.c:121:33: error: ‘fb_class’ undeclared (first use in this function); did you mean ‘vps_class’?
```

### type_or_signature_change × 58

```
./include/linux/init.h:176:21: error: passing argument 1 of ‘class_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/soc/hobot/diag/diag_dev.c:220:28: error: too many arguments to function ‘class_create’
drivers/soc/hobot/performance/cpufreq-qos.c:64:38: error: passing argument 1 of ‘cpufreq_verify_within_limits’ from incompatible pointer type [-Werror=incompatible-pointer-types]
./include/linux/init.h:176:21: error: passing argument 1 of ‘class_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/soc/hobot/ddr_monitor/hobot_ddr_monitor.c:458:31: error: too many arguments to function ‘class_create’
drivers/soc/hobot/ddr_monitor/hobot_ddr_monitor.c:1509:19: error: initialization of ‘void (*)(struct platform_device *)’ from incompatible pointer type ‘int (*)(struct platform_device *)’ [-Werror=incompatible-pointer-types]
drivers/soc/hobot/ddr_monitor/hobot_apb_timeout.c:242:19: error: initialization of ‘void (*)(struct platform_device *)’ from incompatible pointer type ‘int (*)(struct platform_device *)’ [-Werror=incompatible-pointer-types]
drivers/soc/hobot/socinfo/socinfo.c:383:34: error: initialization of ‘ssize_t (*)(const struct class *, const struct class_attribute *, char *)’ {aka ‘long int (*)(const struct class *, const struct class_attribute *, char *)’} fr
drivers/soc/hobot/socinfo/socinfo.c:383:45: error: initialization of ‘ssize_t (*)(const struct class *, const struct class_attribute *, const char *, size_t)’ {aka ‘long int (*)(const struct class *, const struct class_attribute *
drivers/soc/hobot/socinfo/socinfo.c:386:32: error: initialization of ‘ssize_t (*)(const struct class *, const struct class_attribute *, char *)’ {aka ‘long int (*)(const struct class *, const struct class_attribute *, char *)’} fr
drivers/soc/hobot/socinfo/socinfo.c:386:41: error: initialization of ‘ssize_t (*)(const struct class *, const struct class_attribute *, const char *, size_t)’ {aka ‘long int (*)(const struct class *, const struct class_attribute *
drivers/soc/hobot/socinfo/socinfo.c:389:39: error: initialization of ‘ssize_t (*)(const struct class *, const struct class_attribute *, char *)’ {aka ‘long int (*)(const struct class *, const struct class_attribute *, char *)’} fr
drivers/soc/hobot/socinfo/socinfo.c:389:55: error: initialization of ‘ssize_t (*)(const struct class *, const struct class_attribute *, const char *, size_t)’ {aka ‘long int (*)(const struct class *, const struct class_attribute *
drivers/soc/hobot/socinfo/socinfo.c:392:34: error: initialization of ‘ssize_t (*)(const struct class *, const struct class_attribute *, char *)’ {aka ‘long int (*)(const struct class *, const struct class_attribute *, char *)’} fr
drivers/soc/hobot/socinfo/socinfo.c:392:51: error: initialization of ‘ssize_t (*)(const struct class *, const struct class_attribute *, const char *, size_t)’ {aka ‘long int (*)(const struct class *, const struct class_attribute *
drivers/soc/hobot/socinfo/socinfo.c:395:32: error: initialization of ‘ssize_t (*)(const struct class *, const struct class_attribute *, char *)’ {aka ‘long int (*)(const struct class *, const struct class_attribute *, char *)’} fr
drivers/soc/hobot/socinfo/socinfo.c:395:47: error: initialization of ‘ssize_t (*)(const struct class *, const struct class_attribute *, const char *, size_t)’ {aka ‘long int (*)(const struct class *, const struct class_attribute *
drivers/soc/hobot/socinfo/socinfo.c:398:32: error: initialization of ‘ssize_t (*)(const struct class *, const struct class_attribute *, char *)’ {aka ‘long int (*)(const struct class *, const struct class_attribute *, char *)’} fr
drivers/soc/hobot/socinfo/socinfo.c:398:47: error: initialization of ‘ssize_t (*)(const struct class *, const struct class_attribute *, const char *, size_t)’ {aka ‘long int (*)(const struct class *, const struct class_attribute *
drivers/soc/hobot/socinfo/socinfo.c:401:32: error: initialization of ‘ssize_t (*)(const struct class *, const struct class_attribute *, char *)’ {aka ‘long int (*)(const struct class *, const struct class_attribute *, char *)’} fr
```

### missing_header × 6

```
drivers/soc/hobot/performance/devfreq-qos.c:45:10: fatal error: governor.h: No such file or directory
drivers/soc/hobot/ddr_monitor/hobot_ddr_mpu.c:27:10: fatal error: linux/dma-contiguous.h: No such file or directory
drivers/soc/hobot/vcam/hb_vcam.c:12:10: fatal error: linux/of_gpio.h: No such file or directory
drivers/soc/hobot/iar/hobot_iar.c:16:10: fatal error: linux/of_gpio.h: No such file or directory
drivers/soc/hobot/bif_base/bif_base.c:61:10: fatal error: linux/of_gpio.h: No such file or directory
drivers/soc/hobot/sscg/hobot_sscg.c:13:10: fatal error: linux/of_gpio.h: No such file or directory
```

### other × 6

```
drivers/soc/hobot/iar/hobot_iar_mmap.c:87:24: error: assignment of read-only member ‘vm_flags’
drivers/soc/hobot/iar/hobot_iar_mmap.c:88:24: error: assignment of read-only member ‘vm_flags’
drivers/soc/hobot/cpu_cal/hobot_cpu_cal_cdev.c:280:21: error: extra brace group at end of initializer
drivers/soc/hobot/cpu_cal/hobot_cpu_cal_cdev.c:277:31: error: storage size of ‘cpu_cal_test_driver’ isn’t known
drivers/soc/hobot/bifspi/hobot_bifspi.c:799:19: error: extra brace group at end of initializer
drivers/soc/hobot/bifspi/hobot_bifspi.c:798:31: error: storage size of ‘bifspi_hobot_driver’ isn’t known
```

> 全树编译比 C2 的 8 个代表性目录更严格，会暴露未纳入第一批的 hobot 子目录差异。
> 无真机验证；dts binding 兼容性未确认。

原始日志 `report/kernel73_c3_build.log`，明细 `report/c3_dts_wiring.json`、`report/c3_build_result.json`。
