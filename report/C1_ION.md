# C 阶段 1：官方 ION 驱动在 Alpine 7.3 内核上的编译结果

前置：`ion_stage1.sh` 搬运官方 11 个 ION 文件并做 3 处 Kconfig/Makefile 接线；
`ion_patch_c1.py` 施加 8 类经 v7.3 源码实证的适配（详见 `report/c1_patches.json`）。

- 编译：`MAKE_EXIT=2`
- 剩余编译错误：**12**
- 分类：{'undeclared_or_implicit': 7, 'type_or_signature_change': 4, 'other': 1}
- 官方 `.c` 文件 9 个，产出 `.o` **7** 个：ion-ioctl.o, ion_carveout_heap.o, ion_chunk_heap.o, ion_cma_heap.o, ion_heap.o, ion_page_pool.o, ion_system_heap.o

## 剩余错误（原文）

### undeclared_or_implicit × 7

```
drivers/staging/android/ion/ion.c:1387:17: error: implicit declaration of function ‘zap_page_range’; did you mean ‘vmap_page_range’? [-Werror=implicit-function-declaration]
drivers/staging/android/ion/ion.c:1405:15: error: implicit declaration of function ‘vm_insert_pfn’; did you mean ‘vmf_insert_pfn’? [-Werror=implicit-function-declaration]
drivers/staging/android/ion/ion.c:1552:10: error: ‘const struct dma_buf_ops’ has no member named ‘map_atomic’
drivers/staging/android/ion/ion.c:1553:10: error: ‘const struct dma_buf_ops’ has no member named ‘unmap_atomic’
drivers/staging/android/ion/ion.c:1554:10: error: ‘const struct dma_buf_ops’ has no member named ‘map’; did you mean ‘mmap’?
drivers/staging/android/ion/ion.c:1555:10: error: ‘const struct dma_buf_ops’ has no member named ‘unmap’; did you mean ‘vunmap’?
drivers/staging/android/ion/ion.c:2440:33: error: implicit declaration of function ‘memblock_alloc_base’; did you mean ‘memblock_alloc_node’? [-Werror=implicit-function-declaration]
```

### type_or_signature_change × 4

```
drivers/staging/android/ion/ion.c:1452:18: error: initialization of ‘vm_fault_t (*)(struct vm_fault *)’ {aka ‘unsigned int (*)(struct vm_fault *)’} from incompatible pointer type ‘int (*)(struct vm_fault *)’ [-Werror=incompatible-
drivers/staging/android/ion/ion.c:1552:23: error: initialization of ‘int (*)(struct dma_buf *, struct vm_area_struct *)’ from incompatible pointer type ‘void * (*)(struct dma_buf *, long unsigned int)’ [-Werror=incompatible-pointe
drivers/staging/android/ion/ion.c:1553:25: error: initialization of ‘int (*)(struct dma_buf *, struct iosys_map *)’ from incompatible pointer type ‘void (*)(struct dma_buf *, long unsigned int,  void *)’ [-Werror=incompatible-poin
drivers/staging/android/ion/ion.c:1554:16: error: initialization of ‘void (*)(struct dma_buf *, struct iosys_map *)’ from incompatible pointer type ‘void * (*)(struct dma_buf *, long unsigned int)’ [-Werror=incompatible-pointer-ty
```

### other × 1

```
drivers/staging/android/ion/ion.c:1469:31: error: assignment of read-only member ‘vm_flags’
```

> 编译通过 ≠ 运行兼容。`register_shrinker` 桥接与 cache 维护映射仅保证编译；
> `/dev/ion` ioctl 语义、carveout/CMA heap 行为、闭源库 UABI 契约均未真机验证。

原始日志 `report/ion_c1_build.log`。
