# ION 4.14.87 → Alpine 7.3.11：第一阶段真机级交叉编译实证

这不是评估推演：把官方 `D-Robotics/kernel` 的 `drivers/staging/android/ion/` 11 个文件原样搬进
`linux-7.3.tar.xz` 树，只加两行 Kconfig/Makefile 接线，然后跑真实的 `make ARCH=arm64` 编译，逐条收集编译器错误。

- 编译结果：`MAKE_EXIT=0`
- 捕获错误行：**2**
- 分类：{'symbol_or_linkage': 2}

## 接线（唯一新增内容）

- `drivers/staging/Kconfig: source ...ion/Kconfig`
- `drivers/staging/Makefile: obj-$(CONFIG_ION) += android/ion/`
- `include/linux/ion.h + include/uapi/ion.h copied verbatim`

## 错误类别与样例（原文）

### symbol_or_linkage × 2

```
HOSTCC  scripts/mod/modpost.o
HOSTLD  scripts/mod/modpost
```

## 逐文件实测数据 + 工时估算

| 文件 | LOC | includes | API 调用 | 本阶段报错 | 扫描缺失 API | 估算 h |
|---|---|---|---|---|---|---|
| `ion-ioctl.c` | 112 | 5 | 11 | 0 | 4 | 1.0 |
| `ion.c` | 2463 | 28 | 221 | 0 | 25 | 14.8 |
| `ion_carveout_heap.c` | 241 | 11 | 36 | 0 | 14 | 2.6 |
| `ion_chunk_heap.c` | 192 | 9 | 31 | 0 | 9 | 1.9 |
| `ion_cma_heap.c` | 268 | 8 | 44 | 0 | 9 | 2.2 |
| `ion_dummy_driver.c` | 652 | 15 | 77 | 0 | 25 | 5.8 |
| `ion_heap.c` | 457 | 12 | 67 | 0 | 25 | 4.8 |
| `ion_page_pool.c` | 179 | 9 | 27 | 0 | 11 | 2.0 |
| `ion_system_heap.c` | 427 | 10 | 53 | 0 | 23 | 4.4 |

ION 子系统合计估算：**39.5 h**。
估算模型：1 error≈0.25h + 1 missing-API≈0.1h + 100LOC≈0.5h; estimate only, not a commitment。

> 这只是 ION 一个子系统（11 个文件）。后续 `drivers/soc/hobot`(254)、`drivers/media/platform/hobot`(394)、
> 21 个 dts 与闭源 UAPI 节点对齐尚未开始，且全程无真机验证。

原始日志 `report/ion_stage1_build.log`，明细 `report/ion_stage1_report.json`。
