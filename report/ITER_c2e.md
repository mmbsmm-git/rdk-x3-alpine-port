# C 阶段 2 迭代：c2e

| 指标 | c2d | c2e |
|---|---|---|
| 编译错误 | 269 | 215 |
| fatal/缺头 | 0 | 0 |
| `.o` | 13 | 13 |

- 分类：{'undeclared_or_implicit': 176, 'type_or_signature_change': 25, 'other': 14}
- 目标：['TARGET_EXIT=2 dir=drivers/soc/hobot/bpu', 'TARGET_EXIT=0 dir=drivers/soc/hobot/bif_lite', 'TARGET_EXIT=0 dir=drivers/media/platform/hobot/vpu', 'TARGET_EXIT=0 dir=drivers/media/platform/hobot/jpg', 'TARGET_EXIT=2 dir=drivers/media/platform/hobot/ipu', 'TARGET_EXIT=2 dir=drivers/clk/hobot', 'TARGET_EXIT=0 dir=drivers/net/ethernet/hobot', 'TARGET_EXIT=2 dir=sound/soc/hobot']

错误总数不是单调指标：修掉 fatal 后编译器会继续深入，暴露下游错误；
`fatal/缺头`、`.o` 数量与逐目录错误分布才是真实进展指标。

## 剩余错误样例

### undeclared_or_implicit × 176

```
drivers/soc/hobot/bpu/bpu_ctrl.c:778:28: error: ‘struct devfreq’ has no member named ‘min_freq’
drivers/soc/hobot/bpu/bpu_ctrl.c:785:28: error: ‘struct devfreq’ has no member named ‘max_freq’
drivers/soc/hobot/bpu/bpu_debug.c:424:44: error: ‘struct bus_type’ has no member named ‘dev_root’
drivers/soc/hobot/bpu/bpu_debug.c:453:46: error: ‘struct bus_type’ has no member named ‘dev_root’
drivers/soc/hobot/bpu/bpu_sched.c:158:9: error: implicit declaration of function ‘init_timer’; did you mean ‘exit_itimers’? [-Werror=implicit-function-declaration]
drivers/soc/hobot/bpu/bpu_sched.c:160:25: error: ‘struct timer_list’ has no member named ‘data’
drivers/soc/hobot/bpu/bpu_sched.c:183:15: error: implicit declaration of function ‘del_timer_sync’ [-Werror=implicit-function-declaration]
drivers/media/platform/hobot/common_api/vio_framemgr.h:115:24: error: field ‘tv’ has incomplete type
drivers/media/platform/hobot/common_api/vio_framemgr.h:128:24: error: field ‘tv’ has incomplete type
drivers/media/platform/hobot/common_api/vio_group_api.h:216:24: error: field ‘g_tv’ has incomplete type
drivers/media/platform/hobot/common_api/vio_group_api.h:237:24: error: field ‘tv’ has incomplete type
drivers/media/platform/hobot/common_api/vio_framemgr.h:115:24: error: field ‘tv’ has incomplete type
```

### type_or_signature_change × 25

```
drivers/soc/hobot/bpu/bpu_sched.c:159:36: error: assignment to ‘void (*)(struct timer_list *)’ from incompatible pointer type ‘void (*)(long unsigned int)’ [-Werror=incompatible-pointer-types]
drivers/clk/hobot/dmc-clk.c:597:23: error: initialization of ‘int (*)(struct clk_hw *, long unsigned int,  long unsigned int,  u8)’ {aka ‘int (*)(struct clk_hw *, long unsigned int,  long unsigned int,  unsigned char)’} from incom
sound/soc/hobot/hobot-cpudai.c:679:26: error: initialization of ‘const char *’ from incompatible pointer type ‘int (*)(struct snd_soc_dai *)’ [-Werror=incompatible-pointer-types]
sound/soc/hobot/hobot-cpudai.c:703:26: error: initialization of ‘const char *’ from incompatible pointer type ‘int (*)(struct snd_soc_dai *)’ [-Werror=incompatible-pointer-types]
sound/soc/hobot/hobot-cpudai.c:1098:19: error: initialization of ‘void (*)(struct platform_device *)’ from incompatible pointer type ‘int (*)(struct platform_device *)’ [-Werror=incompatible-pointer-types]
sound/soc/hobot/hobot-i2s-dma.c:1101:22: error: initialization of ‘int (*)(struct snd_pcm_substream *, int)’ from incompatible pointer type ‘int (*)(struct snd_pcm_substream *, int,  long unsigned int,  void *, long unsigned int)’
sound/soc/hobot/hobot-i2s-dma.c:1462:19: error: initialization of ‘void (*)(struct platform_device *)’ from incompatible pointer type ‘int (*)(struct platform_device *)’ [-Werror=incompatible-pointer-types]
sound/soc/hobot/hobot_codec.c:157:19: error: initialization of ‘void (*)(struct platform_device *)’ from incompatible pointer type ‘int (*)(struct platform_device *)’ [-Werror=incompatible-pointer-types]
sound/soc/hobot/dummy-cpudai.c:49:22: error: initialization of ‘const char *’ from incompatible pointer type ‘int (*)(struct snd_soc_dai *)’ [-Werror=incompatible-pointer-types]
sound/soc/hobot/dummy-cpudai.c:63:22: error: initialization of ‘const char *’ from incompatible pointer type ‘int (*)(struct snd_soc_dai *)’ [-Werror=incompatible-pointer-types]
sound/soc/hobot/dummy-cpudai.c:77:22: error: initialization of ‘const char *’ from incompatible pointer type ‘int (*)(struct snd_soc_dai *)’ [-Werror=incompatible-pointer-types]
sound/soc/hobot/dummy-cpudai.c:91:22: error: initialization of ‘const char *’ from incompatible pointer type ‘int (*)(struct snd_soc_dai *)’ [-Werror=incompatible-pointer-types]
```

### other × 14

```
drivers/media/platform/hobot/ipu/./hobot_dev_ipu.c:793:24: error: storage size of ‘src_tv’ isn’t known
drivers/media/platform/hobot/ipu/./hobot_dev_ipu.c:5368:16: error: ‘return’ with a value, in function returning void [-Werror=return-type]
sound/soc/hobot/hobot-cpudai.c:680:27: error: initializer element is not computable at load time
sound/soc/hobot/hobot-cpudai.c:704:27: error: initializer element is not computable at load time
sound/soc/hobot/hobot-i2s-dma.c:1189:39: error: array type has incomplete element type ‘struct snd_soc_platform_driver’
sound/soc/hobot/hobot_codec.c:127:42: error: storage size of ‘soc_dummy_codec’ isn’t known
sound/soc/hobot/dummy-cpudai.c:50:23: error: initializer element is not computable at load time
sound/soc/hobot/dummy-cpudai.c:64:23: error: initializer element is not computable at load time
sound/soc/hobot/dummy-cpudai.c:78:23: error: initializer element is not computable at load time
sound/soc/hobot/dummy-cpudai.c:92:23: error: initializer element is not computable at load time
sound/soc/hobot/dummy-cpudai.c:106:23: error: initializer element is not computable at load time
sound/soc/hobot/dummy-cpudai.c:120:23: error: initializer element is not computable at load time
```

> 编译级适配；UABI / 运行时语义 / 真机均未验证。

明细 `report/c2e_build_result.json`，原始日志 `report/hobot_c2e_build.log`。
