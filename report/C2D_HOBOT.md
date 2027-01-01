# C 阶段 2（第四步）：修正回归 + BPU 目录适配

| 阶段 | 编译错误 | 其中 fatal/缺头 | `.o` |
|---|---|---|---|
| C2b 基线 | 200 | 9 | 9 |
| C2c 首批适配 | 376 | 0 | 9 |
| C2d 修正后 | 269 | 0 | 9 |

C2c→C2d 净变化：**107 条**。
分类：{'undeclared_or_implicit': 214, 'type_or_signature_change': 36, 'other': 19}

错误总数不是单调指标：修掉一个 fatal 后编译器会继续深入，暴露原本被挡住的下游错误。
`fatal_or_missing_header` 与逐目录错误分布才是这批适配的真实进展指标。

目标结果：['TARGET_EXIT=2 dir=drivers/soc/hobot/bpu', 'TARGET_EXIT=2 dir=drivers/soc/hobot/bif_lite', 'TARGET_EXIT=0 dir=drivers/media/platform/hobot/vpu', 'TARGET_EXIT=0 dir=drivers/media/platform/hobot/jpg', 'TARGET_EXIT=2 dir=drivers/media/platform/hobot/ipu', 'TARGET_EXIT=2 dir=drivers/clk/hobot', 'TARGET_EXIT=0 dir=drivers/net/ethernet/hobot', 'TARGET_EXIT=2 dir=sound/soc/hobot']

## C2d 剩余错误样例

### undeclared_or_implicit × 214

```
././drivers/soc/hobot/bpu/bpu_73_compat.h:16:11: error: invalid use of undefined type ‘struct timeval’
././drivers/soc/hobot/bpu/bpu_73_compat.h:17:11: error: invalid use of undefined type ‘struct timeval’
drivers/soc/hobot/bpu/bpu.h:65:24: error: field ‘start_point’ has incomplete type
drivers/soc/hobot/bpu/bpu.h:66:24: error: field ‘end_point’ has incomplete type
drivers/soc/hobot/bpu/bpu_core.h:151:24: error: field ‘last_done_point’ has incomplete type
drivers/soc/hobot/bpu/bpu_core.h:153:24: error: field ‘p_start_point’ has incomplete type
././drivers/soc/hobot/bpu/bpu_73_compat.h:16:11: error: invalid use of undefined type ‘struct timeval’
././drivers/soc/hobot/bpu/bpu_73_compat.h:17:11: error: invalid use of undefined type ‘struct timeval’
drivers/soc/hobot/bpu/bpu.h:65:24: error: field ‘start_point’ has incomplete type
drivers/soc/hobot/bpu/bpu.h:66:24: error: field ‘end_point’ has incomplete type
drivers/soc/hobot/bpu/bpu_core.h:151:24: error: field ‘last_done_point’ has incomplete type
drivers/soc/hobot/bpu/bpu_core.h:153:24: error: field ‘p_start_point’ has incomplete type
```

### type_or_signature_change × 36

```
drivers/soc/hobot/bpu/bpu_sched.c:159:36: error: assignment to ‘void (*)(struct timer_list *)’ from incompatible pointer type ‘void (*)(long unsigned int)’ [-Werror=incompatible-pointer-types]
./include/linux/init.h:174:22: error: passing argument 1 of ‘class_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/soc/hobot/bif_lite/bif_dev_sd.c:1678:23: error: too many arguments to function ‘class_create’
drivers/media/platform/hobot/ipu/./hobot_dev_ipu.c:3467:62: error: passing argument 2 of ‘send_sig_info’ from incompatible pointer type [-Werror=incompatible-pointer-types]
./include/linux/init.h:174:22: error: passing argument 1 of ‘class_create’ from incompatible pointer type [-Werror=incompatible-pointer-types]
drivers/media/platform/hobot/ipu/./hobot_dev_ipu.c:4700:30: error: too many arguments to function ‘class_create’
drivers/media/platform/hobot/ipu/./hobot_dev_ipu.c:5382:19: error: initialization of ‘void (*)(struct platform_device *)’ from incompatible pointer type ‘int (*)(struct platform_device *)’ [-Werror=incompatible-pointer-types]
drivers/clk/hobot/fracpll.c:306:23: error: initialization of ‘int (*)(struct clk_hw *, struct clk_rate_request *)’ from incompatible pointer type ‘long int (*)(struct clk_hw *, long unsigned int,  long unsigned int *)’ [-Werror=in
drivers/clk/hobot/div-gate.c:214:23: error: initialization of ‘int (*)(struct clk_hw *, struct clk_rate_request *)’ from incompatible pointer type ‘long int (*)(struct clk_hw *, long unsigned int,  long unsigned int *)’ [-Werror=i
drivers/clk/hobot/endiv.c:269:23: error: initialization of ‘int (*)(struct clk_hw *, struct clk_rate_request *)’ from incompatible pointer type ‘long int (*)(struct clk_hw *, long unsigned int,  long unsigned int *)’ [-Werror=inco
drivers/clk/hobot/cpu-clk-x3.c:154:23: error: initialization of ‘int (*)(struct clk_hw *, struct clk_rate_request *)’ from incompatible pointer type ‘long int (*)(struct clk_hw *, long unsigned int,  long unsigned int *)’ [-Werror
drivers/clk/hobot/cnn-clk-x3.c:151:23: error: initialization of ‘int (*)(struct clk_hw *, struct clk_rate_request *)’ from incompatible pointer type ‘long int (*)(struct clk_hw *, long unsigned int,  long unsigned int *)’ [-Werror
```

### other × 19

```
drivers/soc/hobot/bpu/bpu_stat.c:33:24: error: storage size of ‘tmp_start_point’ isn’t known
drivers/soc/hobot/bpu/bpu_stat.c:88:24: error: storage size of ‘tmp_start_point’ isn’t known
drivers/soc/hobot/bpu/bpu_stat.c:184:24: error: storage size of ‘tmp_point’ isn’t known
drivers/soc/hobot/bpu/bpu_stat.c:211:24: error: storage size of ‘tmp_point’ isn’t known
drivers/soc/hobot/bpu/bpu_stat.c:246:24: error: storage size of ‘tmp_point’ isn’t known
drivers/soc/hobot/bpu/bpu_stat.c:311:24: error: storage size of ‘tmp_point’ isn’t known
drivers/media/platform/hobot/ipu/./hobot_dev_ipu.c:792:24: error: storage size of ‘src_tv’ isn’t known
sound/soc/hobot/hobot-cpudai.c:680:27: error: initializer element is not computable at load time
sound/soc/hobot/hobot-cpudai.c:704:27: error: initializer element is not computable at load time
sound/soc/hobot/hobot-i2s-dma.c:1189:39: error: array type has incomplete element type ‘struct snd_soc_platform_driver’
sound/soc/hobot/hobot_codec.c:127:42: error: storage size of ‘soc_dummy_codec’ isn’t known
sound/soc/hobot/dummy-cpudai.c:50:23: error: initializer element is not computable at load time
```

> 编译桥与 shim 均为编译级；BPU UABI、`kfifo_in` 差异、`snd_soc_platform_driver` 等未适配。无真机验证。

明细 `report/c2d_patches.json`、`report/c2d_build_result.json`，原始日志 `report/hobot_c2d_build.log`。
