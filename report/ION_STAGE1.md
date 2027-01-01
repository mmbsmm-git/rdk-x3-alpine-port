# ION 4.14.87 → Alpine 7.3.11：第一阶段真机级交叉编译实证

这不是评估推演：把官方 `D-Robotics/kernel` 的 `drivers/staging/android/ion/` 11 个文件搬进
`linux-7.3.tar.xz` 树，仅做下列 Kconfig/Makefile 接线适配，然后跑真实的 `make ARCH=arm64 -k` 编译，逐条收集编译器错误。

- 编译结果：`MAKE_EXIT=2`
- 编译错误行：**15**（另 11 行 make 级联失败信息）
- 分类：{'missing_header': 1, 'type_or_signature_change': 3, 'undeclared_or_implicit': 8, 'other': 3}

## 接线（唯一新增内容）

- `drivers/staging/Kconfig: source ...ion/Kconfig`
- `ION/Kconfig: ---help--- -> help (obsolete keyword in 7.3)`
- `ION/Kconfig: depends on HAVE_MEMBLOCK && HAS_DMA && MMU -> HAS_DMA && MMU (HAVE_MEMBLOCK removed in 7.3)`
- `drivers/staging/Makefile: obj-$(CONFIG_ION) += android/ion/`
- `include/linux/ion.h + include/uapi/ion.h copied verbatim`

## 错误类别与样例（原文）

### undeclared_or_implicit × 8

```
drivers/staging/android/ion/ion_heap.c:391:9: error: implicit declaration of function ‘register_shrinker’; did you mean ‘register_chrdev’? [-Werror=implicit-function-declaration]
drivers/staging/android/ion/ion_page_pool.c:163:9: error: implicit declaration of function ‘plist_node_init’; did you mean ‘hlist_del_init’? [-Werror=implicit-function-declaration]
drivers/staging/android/ion/ion_carveout_heap.c:134:17: error: implicit declaration of function ‘__flush_dcache_area’; did you mean ‘flush_dcache_page’? [-Werror=implicit-function-declaration]
drivers/staging/android/ion/ion_cma_heap.c:66:9: error: implicit declaration of function ‘__inval_dcache_area’ [-Werror=implicit-function-declaration]
drivers/staging/android/ion/ion_cma_heap.c:84:9: error: implicit declaration of function ‘__flush_dcache_area’; did you mean ‘flush_dcache_page’? [-Werror=implicit-function-declaration]
drivers/staging/android/ion/ion_cma_heap.c:188:9: error: implicit declaration of function ‘plist_for_each_entry’; did you mean ‘llist_for_each_entry’? [-Werror=implicit-function-declaration]
drivers/staging/android/ion/ion_cma_heap.c:188:49: error: ‘node’ undeclared (first use in this function); did you mean ‘inode’?
drivers/staging/android/ion/ion_cma_heap.c:239:57: error: ‘node’ undeclared (first use in this function); did you mean ‘inode’?
```

### type_or_signature_change × 3

```
drivers/staging/android/ion/ion_heap.c:114:22: error: too many arguments to function ‘vm_map_ram’
drivers/staging/android/ion/ion_heap.c:197:32: error: too many arguments to function ‘vm_map_ram’
drivers/staging/android/ion/ion_heap.c:206:24: error: too many arguments to function ‘vm_map_ram’
```

### other × 3

```
drivers/staging/android/ion/ion_system_heap.c:140:47: error: invalid operands to binary / (have ‘long unsigned int (*)(void)’ and ‘int’)
drivers/staging/android/ion/ion_cma_heap.c:188:54: error: expected ‘;’ before ‘{’ token
drivers/staging/android/ion/ion_cma_heap.c:239:62: error: expected ‘;’ before ‘{’ token
```

### missing_header × 1

```
drivers/staging/android/ion/ion.c:46:10: fatal error: linux/dma-contiguous.h: No such file or directory
```

## 逐文件实测数据 + 工时估算

| 文件 | LOC | includes | API 调用 | 本阶段报错 | 扫描缺失 API | 估算 h |
|---|---|---|---|---|---|---|
| `ion-ioctl.c` | 112 | 5 | 11 | 0 | 4 | 1.0 |
| `ion.c` | 2463 | 28 | 221 | 1 | 25 | 15.1 |
| `ion_carveout_heap.c` | 241 | 11 | 36 | 1 | 14 | 2.9 |
| `ion_chunk_heap.c` | 192 | 9 | 31 | 0 | 9 | 1.9 |
| `ion_cma_heap.c` | 268 | 8 | 44 | 7 | 9 | 4.0 |
| `ion_dummy_driver.c` | 652 | 15 | 77 | 0 | 25 | 5.8 |
| `ion_heap.c` | 457 | 12 | 67 | 4 | 25 | 5.8 |
| `ion_page_pool.c` | 179 | 9 | 27 | 1 | 11 | 2.2 |
| `ion_system_heap.c` | 427 | 10 | 53 | 1 | 23 | 4.7 |

ION 子系统合计估算：**43.4 h**。
估算模型：1 error≈0.25h + 1 missing-API≈0.1h + 100LOC≈0.5h; estimate only, not a commitment。

> 这只是 ION 一个子系统（11 个文件）。后续 `drivers/soc/hobot`(254)、`drivers/media/platform/hobot`(394)、
> 21 个 dts 与闭源 UAPI 节点对齐尚未开始，且全程无真机验证。

原始日志 `report/ion_stage1_build.log`，明细 `report/ion_stage1_report.json`。
