# 原厂 4.14.87 驱动 → Alpine 7.3.11 内核：可移植性实证扫描

来源：官方 `D-Robotics/kernel` main（全部分支均为 4.14.87）；Alpine `linux-lts` 7.3.11-r0 对应 `linux-7.3.tar.xz`。

- 官方 hobot/xj3/ION 相关源码文件：**879**（.c 445，dts/dtsi 21）
- 4.14 `drivers/staging/android/ion/`：11 个文件；7.3 `drivers/dma-buf/heaps/`：4 个文件
- 私有头文件（7.3 上游不存在，需随移植提供）：98 种
- 调用的 4.14 内核 API 在 7.3 中未找到声明/导出：341 种

## 最常缺失的私有头文件

- `linux/ion.h` × 24
- `soc/hobot/diag.h` × 21
- `vio_group_api.h` × 19
- `linux/completion.h` × 15
- `vio_config.h` × 12
- `./hobot-i2s.h` × 9
- `vio_framemgr.h` × 8
- `linux/version.h` × 8
- `hobot-clk-xj3.dtsi` × 7
- `hobot-pinctrl-xj3.dtsi` × 7
- `hobot-xj3.dtsi` × 7
- `bpu_core.h` × 7
- `soc/hobot/hobot_bus.h` × 6
- `vio_hw_common_api.h` × 6
- `hobot_isp_reg_dma.h` × 5
- `bpu.h` × 5
- `bpu_ctrl.h` × 5
- `runtime_initialization_settings.h` × 4
- `application_command_api.h` × 4
- `acamera_calibrations.h` × 4
- `soc/hobot/hobot_mipi_dphy.h` × 4
- `hobot_vpu_utils.h` × 4
- `soc/hobot/hobot_iar.h` × 4
- `hobot-xj3-xvb.dtsi` × 3
- `noise_reduction_fsm.h` × 3

## 最常缺失/变更的内核 API

- `ion_alloc` × 12
- `ion_client_create` × 12
- `clk_get_register_base` × 11
- `ion_free` × 11
- `ion_phys` × 11
- `ion_client_destroy` × 11
- `ion_check_in_heap_carveout` × 9
- `devm_ioremap_nocache` × 8
- `ion_map_kernel` × 8
- `ion_unmap_kernel` × 6
- `of_get_named_gpio` × 6
- `ion_dcache_flush` × 5
- `ion_dcache_invalid` × 5
- `devm_gpio_request` × 5
- `clk_get_ipsregister_base` × 4
- `dma_writer_return_metadata` × 4
- `dma_isp_reg_dma_sram_ch_en_read` × 4
- `ion_buffer_cached` × 4
- `ion_heap_buffer_zero` × 4
- `clk_readl` × 3
- `clk_writel` × 3
- `dma_writer_configure_pipe` × 3
- `dma_writer_config_done` × 3
- `dma_reader_output` × 3
- `dma_writer_exit` × 3
- `dma_writer_get_ptr_settings` × 3
- `dma_writer_get_settings` × 3
- `dma_writer_init` × 3
- `dma_writer_process_interrupt` × 3
- `dma_writer_set_initialized` × 3
- `dma_writer_set_settings` × 3
- `dma_writer_request_interrupt` × 3
- `dma_writer_update_address_interrupt` × 3
- `ion_device_add_heap` × 3
- `ion_heap_pages_zero` × 3
- `dma_writer_clear` × 2
- `dma_writer_disable` × 2
- `dma_writer_fr_dma_disable` × 2
- `dma_writer_get_fsm_common` × 2
- `dma_writer_update_state` × 2

## ION ABI 结论

4.14 staging/android ION (ion-ioctl + carveout/cma/chunk heaps) is absent in 7.3; only dma-buf heaps (system/cma) exist. Closed-source hobot libraries encode BACKEND_ION_CARVEOUT/CMA/SRAM and /dev/* ioctl nodes, so ABI replication is required.

逐文件明细见 `portability_scan.json` 的 `per_file`。
