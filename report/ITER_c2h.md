# C 阶段 2 迭代：c2h

| 指标 | c2g | c2h |
|---|---|---|
| 编译错误 | 26 | 19 |
| fatal/缺头 | 0 | 0 |
| `.o` | 38 | 38 |

- 分类：{'undeclared_or_implicit': 16, 'type_or_signature_change': 1, 'other': 2}
- 目标：['TARGET_EXIT=0 dir=drivers/soc/hobot/bpu', 'TARGET_EXIT=0 dir=drivers/soc/hobot/bif_lite', 'TARGET_EXIT=0 dir=drivers/media/platform/hobot/vpu', 'TARGET_EXIT=0 dir=drivers/media/platform/hobot/jpg', 'TARGET_EXIT=0 dir=drivers/media/platform/hobot/ipu', 'TARGET_EXIT=2 dir=drivers/clk/hobot', 'TARGET_EXIT=0 dir=drivers/net/ethernet/hobot', 'TARGET_EXIT=2 dir=sound/soc/hobot']

错误总数不是单调指标：修掉 fatal 后编译器会继续深入，暴露下游错误；
`fatal/缺头`、`.o` 数量与逐目录错误分布才是真实进展指标。

## 剩余错误样例

### undeclared_or_implicit × 16

```
drivers/clk/hobot/dmc-clk.c:355:9: error: implicit declaration of function ‘strncpy’ [-Werror=implicit-function-declaration]
sound/soc/hobot/hobot-i2s-dma.c:270:36: error: ‘struct snd_pcm_substream’ has no member named ‘buf’
sound/soc/hobot/hobot-i2s-dma.c:310:52: error: ‘struct snd_soc_pcm_runtime’ has no member named ‘cpu_dai’
sound/soc/hobot/hobot-i2s-dma.c:434:17: error: implicit declaration of function ‘snd_soc_platform_get_drvdata’; did you mean ‘snd_soc_card_get_drvdata’? [-Werror=implicit-function-declaration]
sound/soc/hobot/hobot-i2s-dma.c:434:57: error: ‘struct snd_soc_pcm_runtime’ has no member named ‘platform’
sound/soc/hobot/hobot-i2s-dma.c:527:57: error: ‘struct snd_soc_pcm_runtime’ has no member named ‘platform’
sound/soc/hobot/hobot-i2s-dma.c:597:57: error: ‘struct snd_soc_pcm_runtime’ has no member named ‘platform’
sound/soc/hobot/hobot-i2s-dma.c:957:68: error: ‘struct snd_soc_pcm_runtime’ has no member named ‘cpu_dai’
sound/soc/hobot/hobot-i2s-dma.c:959:57: error: ‘struct snd_soc_pcm_runtime’ has no member named ‘platform’
sound/soc/hobot/hobot-i2s-dma.c:1052:57: error: ‘struct snd_soc_pcm_runtime’ has no member named ‘platform’
sound/soc/hobot/hobot-i2s-dma.c:1101:10: error: ‘struct snd_pcm_ops’ has no member named ‘copy_user’
sound/soc/hobot/hobot-i2s-dma.c:1179:58: error: ‘struct snd_soc_pcm_runtime’ has no member named ‘platform’
```

### type_or_signature_change × 1

```
sound/soc/hobot/hobot-i2s-dma.c:1101:22: error: initialization of ‘int (*)(struct snd_pcm_substream *, int)’ from incompatible pointer type ‘int (*)(struct snd_pcm_substream *, int,  long unsigned int,  void *, long unsigned int)’
```

### other × 2

```
sound/soc/hobot/hobot-i2s-dma.c:1189:39: error: array type has incomplete element type ‘struct snd_soc_platform_driver’
sound/soc/hobot/hobot_codec.c:127:42: error: storage size of ‘soc_dummy_codec’ isn’t known
```

> 编译级适配；UABI / 运行时语义 / 真机均未验证。

明细 `report/c2h_build_result.json`，原始日志 `report/hobot_c2h_build.log`。
