# C 阶段 1：官方 ION 驱动在 Alpine 7.3 内核上的编译结果

前置：`ion_stage1.sh` 搬运官方 11 个 ION 文件并做 3 处 Kconfig/Makefile 接线；
`ion_patch_c1.py` 施加 8 类经 v7.3 源码实证的适配（详见 `report/c1_patches.json`）。

- 编译：`MAKE_EXIT=2`
- 剩余编译错误：**3**
- 分类：{'other': 2, 'missing_header': 1}
- 官方 `.c` 文件 9 个，产出 `.o` **7** 个：ion-ioctl.o, ion.o, ion_carveout_heap.o, ion_chunk_heap.o, ion_cma_heap.o, ion_page_pool.o, ion_system_heap.o

## 剩余错误（原文）

### other × 2

```
./include/linux/build_bug.h:80:41: error: static assertion failed: "pointer type mismatch in container_of()"
./include/linux/build_bug.h:80:41: error: static assertion failed: "pointer type mismatch in container_of()"
```

### missing_header × 1

```
drivers/staging/android/ion/ion_dummy_driver.c:21:10: fatal error: linux/bootmem.h: No such file or directory
```

> 编译通过 ≠ 运行兼容。`register_shrinker` 桥接与 cache 维护映射仅保证编译；
> `/dev/ion` ioctl 语义、carveout/CMA heap 行为、闭源库 UABI 契约均未真机验证。

原始日志 `report/ion_c1_build.log`。
