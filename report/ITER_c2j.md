# C 阶段 2 迭代：c2j

| 指标 | c2i | c2j |
|---|---|---|
| 编译错误 | 21 | 0 |
| fatal/缺头 | 0 | 0 |
| `.o` | 41 | 41 |

- 分类：{}
- 目标：['TARGET_EXIT=0 dir=drivers/soc/hobot/bpu', 'TARGET_EXIT=0 dir=drivers/soc/hobot/bif_lite', 'TARGET_EXIT=0 dir=drivers/media/platform/hobot/vpu', 'TARGET_EXIT=0 dir=drivers/media/platform/hobot/jpg', 'TARGET_EXIT=0 dir=drivers/media/platform/hobot/ipu', 'TARGET_EXIT=0 dir=drivers/clk/hobot', 'TARGET_EXIT=0 dir=drivers/net/ethernet/hobot', 'TARGET_EXIT=0 dir=sound/soc/hobot']

错误总数不是单调指标：修掉 fatal 后编译器会继续深入，暴露下游错误；
`fatal/缺头`、`.o` 数量与逐目录错误分布才是真实进展指标。

## 剩余错误样例

> 编译级适配；UABI / 运行时语义 / 真机均未验证。

明细 `report/c2j_build_result.json`，原始日志 `report/hobot_c2j_build.log`。
