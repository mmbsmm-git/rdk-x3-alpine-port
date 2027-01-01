# C 阶段 2 迭代：c2i

| 指标 | c2h | c2i |
|---|---|---|
| 编译错误 | 19 | 21 |
| fatal/缺头 | 0 | 0 |
| `.o` | 40 | 40 |

- 分类：{'other': 1, 'type_or_signature_change': 20}
- 目标：['TARGET_EXIT=0 dir=drivers/soc/hobot/bpu', 'TARGET_EXIT=0 dir=drivers/soc/hobot/bif_lite', 'TARGET_EXIT=0 dir=drivers/media/platform/hobot/vpu', 'TARGET_EXIT=0 dir=drivers/media/platform/hobot/jpg', 'TARGET_EXIT=0 dir=drivers/media/platform/hobot/ipu', 'TARGET_EXIT=0 dir=drivers/clk/hobot', 'TARGET_EXIT=0 dir=drivers/net/ethernet/hobot', 'TARGET_EXIT=2 dir=sound/soc/hobot']

错误总数不是单调指标：修掉 fatal 后编译器会继续深入，暴露下游错误；
`fatal/缺头`、`.o` 数量与逐目录错误分布才是真实进展指标。

## 剩余错误样例

### other × 1

```
sound/soc/hobot/hobot-i2s-dma.c:270:25: error: invalid operands to binary - (have ‘void *’ and ‘unsigned char *’)
```

### type_or_signature_change × 20

```
sound/soc/hobot/hobot-i2s-dma.c:1226:28: error: initialization of ‘int (*)(struct snd_soc_component *, struct snd_soc_pcm_runtime *)’ from incompatible pointer type ‘int (*)(struct snd_soc_pcm_runtime *)’ [-Werror=incompatible-poi
sound/soc/hobot/hobot-i2s-dma.c:1227:29: error: initialization of ‘void (*)(struct snd_soc_component *, struct snd_pcm *)’ from incompatible pointer type ‘void (*)(struct snd_pcm *)’ [-Werror=incompatible-pointer-types]
sound/soc/hobot/hobot-i2s-dma.c:1239:28: error: initialization of ‘int (*)(struct snd_soc_component *, struct snd_soc_pcm_runtime *)’ from incompatible pointer type ‘int (*)(struct snd_soc_pcm_runtime *)’ [-Werror=incompatible-poi
sound/soc/hobot/hobot-i2s-dma.c:1240:29: error: initialization of ‘void (*)(struct snd_soc_component *, struct snd_pcm *)’ from incompatible pointer type ‘void (*)(struct snd_pcm *)’ [-Werror=incompatible-pointer-types]
sound/soc/hobot/hobot-i2s-dma.c:1252:28: error: initialization of ‘int (*)(struct snd_soc_component *, struct snd_soc_pcm_runtime *)’ from incompatible pointer type ‘int (*)(struct snd_soc_pcm_runtime *)’ [-Werror=incompatible-poi
sound/soc/hobot/hobot-i2s-dma.c:1253:29: error: initialization of ‘void (*)(struct snd_soc_component *, struct snd_pcm *)’ from incompatible pointer type ‘void (*)(struct snd_pcm *)’ [-Werror=incompatible-pointer-types]
sound/soc/hobot/hobot-i2s-dma.c:1265:28: error: initialization of ‘int (*)(struct snd_soc_component *, struct snd_soc_pcm_runtime *)’ from incompatible pointer type ‘int (*)(struct snd_soc_pcm_runtime *)’ [-Werror=incompatible-poi
sound/soc/hobot/hobot-i2s-dma.c:1266:29: error: initialization of ‘void (*)(struct snd_soc_component *, struct snd_pcm *)’ from incompatible pointer type ‘void (*)(struct snd_pcm *)’ [-Werror=incompatible-pointer-types]
sound/soc/hobot/hobot-i2s-dma.c:1278:28: error: initialization of ‘int (*)(struct snd_soc_component *, struct snd_soc_pcm_runtime *)’ from incompatible pointer type ‘int (*)(struct snd_soc_pcm_runtime *)’ [-Werror=incompatible-poi
sound/soc/hobot/hobot-i2s-dma.c:1279:29: error: initialization of ‘void (*)(struct snd_soc_component *, struct snd_pcm *)’ from incompatible pointer type ‘void (*)(struct snd_pcm *)’ [-Werror=incompatible-pointer-types]
sound/soc/hobot/hobot-i2s-dma.c:1291:28: error: initialization of ‘int (*)(struct snd_soc_component *, struct snd_soc_pcm_runtime *)’ from incompatible pointer type ‘int (*)(struct snd_soc_pcm_runtime *)’ [-Werror=incompatible-poi
sound/soc/hobot/hobot-i2s-dma.c:1292:29: error: initialization of ‘void (*)(struct snd_soc_component *, struct snd_pcm *)’ from incompatible pointer type ‘void (*)(struct snd_pcm *)’ [-Werror=incompatible-pointer-types]
```

> 编译级适配；UABI / 运行时语义 / 真机均未验证。

明细 `report/c2i_build_result.json`，原始日志 `report/hobot_c2i_build.log`。
