# C 阶段 2 迭代：c2f

| 指标 | c2e | c2f |
|---|---|---|
| 编译错误 | 215 | 94 |
| fatal/缺头 | 0 | 0 |
| `.o` | 20 | 20 |

- 分类：{'type_or_signature_change': 5, 'undeclared_or_implicit': 84, 'other': 5}
- 目标：['TARGET_EXIT=2 dir=drivers/soc/hobot/bpu', 'TARGET_EXIT=0 dir=drivers/soc/hobot/bif_lite', 'TARGET_EXIT=0 dir=drivers/media/platform/hobot/vpu', 'TARGET_EXIT=0 dir=drivers/media/platform/hobot/jpg', 'TARGET_EXIT=2 dir=drivers/media/platform/hobot/ipu', 'TARGET_EXIT=2 dir=drivers/clk/hobot', 'TARGET_EXIT=0 dir=drivers/net/ethernet/hobot', 'TARGET_EXIT=2 dir=sound/soc/hobot']

错误总数不是单调指标：修掉 fatal 后编译器会继续深入，暴露下游错误；
`fatal/缺头`、`.o` 数量与逐目录错误分布才是真实进展指标。

## 剩余错误样例

### type_or_signature_change × 5

```
drivers/soc/hobot/bpu/bpu_sched.c:159:36: error: assignment to ‘void (*)(struct timer_list *)’ from incompatible pointer type ‘void (*)(long unsigned int)’ [-Werror=incompatible-pointer-types]
drivers/clk/hobot/dmc-clk.c:597:23: error: initialization of ‘int (*)(struct clk_hw *, long unsigned int,  long unsigned int,  u8)’ {aka ‘int (*)(struct clk_hw *, long unsigned int,  long unsigned int,  unsigned char)’} from incom
sound/soc/hobot/hobot-cpudai.c:700:26: error: initialization of ‘const char *’ from incompatible pointer type ‘int (*)(struct snd_soc_dai *)’ [-Werror=incompatible-pointer-types]
sound/soc/hobot/hobot-i2s-dma.c:1101:22: error: initialization of ‘int (*)(struct snd_pcm_substream *, int)’ from incompatible pointer type ‘int (*)(struct snd_pcm_substream *, int,  long unsigned int,  void *, long unsigned int)’
sound/soc/hobot/hobot-snd-dummy.c:141:31: error: too few arguments to function ‘snd_soc_of_get_dai_name’
```

### undeclared_or_implicit × 84

```
drivers/soc/hobot/bpu/bpu_sched.c:160:25: error: ‘struct timer_list’ has no member named ‘data’
drivers/media/platform/hobot/ipu/./hobot_dev_ipu.c:793:16: error: variable ‘src_tv’ has initializer but incomplete type
drivers/media/platform/hobot/ipu/./hobot_dev_ipu.c:4484:68: error: ‘struct semaphore’ has no member named ‘wait_list’
drivers/clk/hobot/laintpll.c:442:28: error: ‘laintpll_determine_rate’ undeclared here (not in a function); did you mean ‘laintpll_set_rate’?
drivers/clk/hobot/fracpll.c:306:28: error: ‘fracpll_determine_rate’ undeclared here (not in a function); did you mean ‘fracpll_set_rate’?
drivers/clk/hobot/div-gate.c:214:28: error: ‘div_gate_clk_determine_rate’ undeclared here (not in a function); did you mean ‘div_gate_clk_round_rate’?
drivers/clk/hobot/endiv.c:269:28: error: ‘endiv_clk_determine_rate’ undeclared here (not in a function); did you mean ‘divider_determine_rate’?
drivers/clk/hobot/cpu-clk-x3.c:154:28: error: ‘cpuclk_determine_rate’ undeclared here (not in a function); did you mean ‘cpuclk_set_rate’?
drivers/clk/hobot/cnn-clk-x3.c:151:28: error: ‘cnnclk_determine_rate’ undeclared here (not in a function); did you mean ‘cnnclk_set_rate’?
drivers/clk/hobot/dmc-clk.c:354:9: error: implicit declaration of function ‘strncpy’ [-Werror=implicit-function-declaration]
drivers/clk/hobot/dmc-clk.c:470:18: error: ‘DEVFREQ_NAME_LEN’ undeclared (first use in this function); did you mean ‘DEVFREQ_PARENT_DEV’?
drivers/clk/hobot/dmc-clk.c:597:10: error: ‘const struct clk_ops’ has no member named ‘round_rate’
```

### other × 5

```
drivers/media/platform/hobot/ipu/./hobot_dev_ipu.c:793:24: error: storage size of ‘src_tv’ isn’t known
drivers/media/platform/hobot/ipu/./hobot_dev_ipu.c:5368:16: error: ‘return’ with a value, in function returning void [-Werror=return-type]
sound/soc/hobot/hobot-cpudai.c:701:27: error: initializer element is not computable at load time
sound/soc/hobot/hobot-i2s-dma.c:1189:39: error: array type has incomplete element type ‘struct snd_soc_platform_driver’
sound/soc/hobot/hobot_codec.c:127:42: error: storage size of ‘soc_dummy_codec’ isn’t known
```

> 编译级适配；UABI / 运行时语义 / 真机均未验证。

明细 `report/c2f_build_result.json`，原始日志 `report/hobot_c2f_build.log`。
