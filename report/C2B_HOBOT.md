# C 阶段 2（第二步）：启用官方 CONFIG 后的真实编译

第一步的 0 错误是假象——Alpine 配置没启用任何 hobot CONFIG，Kbuild 什么都没编。
这里合并官方 `xj3_perf_ubuntu_defconfig` 的 141 个相关符号，由 7.3 的 olddefconfig 裁决，再真编译。

- olddefconfig：`OLDDEFCONFIG_EXIT=0`
- 7.3 不认识的符号警告：**76**
- 编译错误行：**200**
- 分类：{'missing_header': 9, 'type_or_signature_change': 38, 'undeclared_or_implicit': 147, 'other': 6}
- 产出 `.o`：**8** 个
- 目标结果：['TARGET_EXIT=2 dir=drivers/soc/hobot/bpu', 'TARGET_EXIT=2 dir=drivers/soc/hobot/bif_lite', 'TARGET_EXIT=0 dir=drivers/media/platform/hobot/vpu', 'TARGET_EXIT=0 dir=drivers/media/platform/hobot/jpg', 'TARGET_EXIT=2 dir=drivers/media/platform/hobot/ipu', 'TARGET_EXIT=2 dir=drivers/clk/hobot', 'TARGET_EXIT=0 dir=drivers/net/ethernet/hobot', 'TARGET_EXIT=2 dir=sound/soc/hobot']

### undeclared_or_implicit × 147

```
drivers/media/platform/hobot/common_api/vio_framemgr.h:113:24: error: field ‘tv’ has incomplete type
drivers/media/platform/hobot/common_api/vio_framemgr.h:126:24: error: field ‘tv’ has incomplete type
drivers/media/platform/hobot/common_api/vio_group_api.h:214:24: error: field ‘g_tv’ has incomplete type
drivers/media/platform/hobot/common_api/vio_group_api.h:235:24: error: field ‘tv’ has incomplete type
drivers/media/platform/hobot/common_api/vio_framemgr.h:113:24: error: field ‘tv’ has incomplete type
drivers/media/platform/hobot/common_api/vio_framemgr.h:126:24: error: field ‘tv’ has incomplete type
drivers/media/platform/hobot/common_api/vio_group_api.h:214:24: error: field ‘g_tv’ has incomplete type
drivers/media/platform/hobot/common_api/vio_group_api.h:235:24: error: field ‘tv’ has incomplete type
drivers/media/platform/hobot/ipu/./hobot_dev_ipu.c:83:8: error: unknown type name ‘__kernel_time_t’
drivers/media/platform/hobot/ipu/./hobot_dev_ipu.c:178:9: error: implicit declaration of function ‘vfree’; did you mean ‘kvfree’? [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/ipu/./hobot_dev_ipu.c:789:16: error: variable ‘src_tv’ has initializer but incomplete type
drivers/media/platform/hobot/ipu/./hobot_dev_ipu.c:3682:48: error: implicit declaration of function ‘vmalloc’; did you mean ‘kvmalloc’? [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/ipu/./hobot_dev_ipu.c:3912:25: error: implicit declaration of function ‘do_gettimeofday’; did you mean ‘do_settimeofday64’? [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/ipu/./hobot_dev_ipu.c:4479:68: error: ‘struct semaphore’ has no member named ‘wait_list’
drivers/media/platform/hobot/ipu/./hobot_dev_ipu.c:5206:25: error: implicit declaration of function ‘devm_ioremap_nocache’; did you mean ‘devm_ioremap_resource’? [-Werror=implicit-function-declaration]
drivers/clk/hobot/laintpll.c:110:19: error: implicit declaration of function ‘readl_relaxed’ [-Werror=implicit-function-declaration]
drivers/clk/hobot/laintpll.c:142:15: error: implicit declaration of function ‘readl’ [-Werror=implicit-function-declaration]
drivers/clk/hobot/laintpll.c:309:25: error: implicit declaration of function ‘writel’; did you mean ‘write_vl’? [-Werror=implicit-function-declaration]
drivers/clk/hobot/laintpll.c:441:10: error: ‘const struct clk_ops’ has no member named ‘round_rate’
drivers/clk/hobot/fracpll.c:137:15: error: implicit declaration of function ‘readl’ [-Werror=implicit-function-declaration]
```

### type_or_signature_change × 38

```
drivers/soc/hobot/bif_lite/bif_dev_spi.c:459:34: error: passing argument 4 of ‘proc_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/soc/hobot/bif_lite/bif_dev_spi.c:467:34: error: passing argument 4 of ‘proc_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/soc/hobot/bif_lite/bif_dev_spi.c:475:34: error: passing argument 4 of ‘proc_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/soc/hobot/bif_lite/bif_dev_spi.c:483:34: error: passing argument 4 of ‘proc_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/soc/hobot/bif_lite/bif_dev_spi.c:491:34: error: passing argument 4 of ‘proc_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
./include/linux/init.h:174:22: error: passing argument 1 of ‘class_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/soc/hobot/bif_lite/bif_dev_spi.c:1582:23: error: too many arguments to function ‘class_create’
drivers/soc/hobot/bif_lite/bif_dev_spi.c:1942:19: error: initialization of ‘void (*)(struct platform_device *)’ from incompatible pointer type ‘int (*)(struct platform_device *)’ [-Werror=incompatible-pointer-types]
drivers/soc/hobot/bif_lite/bif_dev_sd.c:559:33: error: passing argument 4 of ‘proc_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/soc/hobot/bif_lite/bif_dev_sd.c:567:33: error: passing argument 4 of ‘proc_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/soc/hobot/bif_lite/bif_dev_sd.c:575:33: error: passing argument 4 of ‘proc_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/soc/hobot/bif_lite/bif_dev_sd.c:583:33: error: passing argument 4 of ‘proc_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/soc/hobot/bif_lite/bif_dev_sd.c:591:33: error: passing argument 4 of ‘proc_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/soc/hobot/bif_lite/bif_dev_sd.c:599:33: error: passing argument 4 of ‘proc_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
./include/linux/init.h:174:22: error: passing argument 1 of ‘class_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/soc/hobot/bif_lite/bif_dev_sd.c:1684:23: error: too many arguments to function ‘class_create’
drivers/soc/hobot/bif_lite/bif_dev_sd.c:2051:19: error: initialization of ‘void (*)(struct platform_device *)’ from incompatible pointer type ‘int (*)(struct platform_device *)’ [-Werror=incompatible-pointer-types]
drivers/media/platform/hobot/ipu/./hobot_dev_ipu.c:3464:62: error: passing argument 2 of ‘send_sig_info’ from incompatible pointer type [-Werror=incompatible-pointer-types]
./include/linux/init.h:174:22: error: passing argument 1 of ‘class_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/media/platform/hobot/ipu/./hobot_dev_ipu.c:4696:30: error: too many arguments to function ‘class_create’
```

### missing_header × 9

```
drivers/soc/hobot/bpu/bpu.h:21:10: fatal error: uapi/hobot/bpu.h: No such file or directory
drivers/soc/hobot/bpu/bpu.h:21:10: fatal error: uapi/hobot/bpu.h: No such file or directory
drivers/soc/hobot/bpu/bpu.h:21:10: fatal error: uapi/hobot/bpu.h: No such file or directory
drivers/soc/hobot/bpu/bpu.h:21:10: fatal error: uapi/hobot/bpu.h: No such file or directory
drivers/soc/hobot/bpu/bpu.h:21:10: fatal error: uapi/hobot/bpu.h: No such file or directory
drivers/soc/hobot/bpu/bpu.h:21:10: fatal error: uapi/hobot/bpu.h: No such file or directory
sound/soc/hobot/hobot-cpudai.c:21:10: fatal error: linux/of_gpio.h: No such file or directory
sound/soc/hobot/hobot_codec.c:19:10: fatal error: linux/of_gpio.h: No such file or directory
sound/soc/hobot/dummy-cpudai.c:21:10: fatal error: linux/of_gpio.h: No such file or directory
```

### other × 6

```
drivers/media/platform/hobot/ipu/./hobot_dev_ipu.c:789:24: error: storage size of ‘src_tv’ isn’t known
drivers/media/platform/hobot/ipu/./hobot_dev_ipu.c:3802:23: error: assignment of read-only member ‘vm_flags’
drivers/media/platform/hobot/ipu/./hobot_dev_ipu.c:3911:40: error: storage size of ‘tmp_tv’ isn’t known
sound/soc/hobot/hobot-i2s-dma.c:131:25: error: array type has incomplete element type ‘struct timespec’
sound/soc/hobot/hobot-i2s-dma.c:662:33: error: storage size of ‘curr_tstamp’ isn’t known
sound/soc/hobot/hobot-i2s-dma.c:1188:39: error: array type has incomplete element type ‘struct snd_soc_platform_driver’
```

> 编译错误来自官方 4.14.87 驱动与 7.3 内核 API 的真实差异；
> 与 ION 一样需要逐目录迭代适配。无真机验证。

原始日志 `report/hobot_c2b_build.log`，明细 `report/c2b_build_result.json`。
