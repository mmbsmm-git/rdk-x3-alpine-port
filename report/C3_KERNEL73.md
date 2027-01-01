# C 阶段 3：Linux 7.3 全树编译（含已移植 hobot BSP 与官方 DTS）

- olddefconfig：`OLDDEFCONFIG_EXIT=0`
- 构建：`BUILD_EXIT=0`
- 编译错误：**37**
- 分类：{'symbol_or_linkage': 37}
- hobot `.o`：**150**

## 产物

```
MISS bsp/linux-7.3/arch/arm64/boot/Image
MISS bsp/linux-7.3/vmlinux
MISS bsp/linux-7.3/System.map
FOUND bsp/linux-7.3/.config 331275
DTB bsp/linux-7.3/arch/arm64/boot/dts/hobot/hobot-j3-dvb.dtb 69781
DTB bsp/linux-7.3/arch/arm64/boot/dts/hobot/hobot-x3-cm.dtb 67163
DTB bsp/linux-7.3/arch/arm64/boot/dts/hobot/hobot-x3-dvb.dtb 72953
DTB bsp/linux-7.3/arch/arm64/boot/dts/hobot/hobot-x3-pi.dtb 66544
DTB bsp/linux-7.3/arch/arm64/boot/dts/hobot/hobot-x3-pi_v2_1.dtb 66933
DTB bsp/linux-7.3/arch/arm64/boot/dts/hobot/hobot-x3-sdb.dtb 67026
DTB bsp/linux-7.3/arch/arm64/boot/dts/hobot/hobot-x3-sdb_v4.dtb 66817
DTB bsp/linux-7.3/arch/arm64/boot/dts/hobot/hobot-xj3-cvb.dtb 69060
```

### symbol_or_linkage × 37

```
/home/runner/work/rdk-x3-alpine-port/rdk-x3-alpine-port/bsp/linux-7.3/drivers/soc/hobot/iar/mipi_dsi.c:410: undefined reference to `mipi_dphy_set_lanemode'
aarch64-linux-gnu-ld: /home/runner/work/rdk-x3-alpine-port/rdk-x3-alpine-port/bsp/linux-7.3/drivers/soc/hobot/iar/mipi_dsi.c:411: undefined reference to `mipi_dphy_set_freqrange'
aarch64-linux-gnu-ld: /home/runner/work/rdk-x3-alpine-port/rdk-x3-alpine-port/bsp/linux-7.3/drivers/soc/hobot/iar/mipi_dsi.c:413: undefined reference to `mipi_dphy_set_freqrange'
aarch64-linux-gnu-ld: /home/runner/work/rdk-x3-alpine-port/rdk-x3-alpine-port/bsp/linux-7.3/drivers/soc/hobot/iar/mipi_dsi.c:415: undefined reference to `mipi_dphy_set_freqrange'
aarch64-linux-gnu-ld: /home/runner/work/rdk-x3-alpine-port/rdk-x3-alpine-port/bsp/linux-7.3/drivers/soc/hobot/iar/mipi_dsi.c:419: undefined reference to `mipi_dphy_set_freqrange'
/home/runner/work/rdk-x3-alpine-port/rdk-x3-alpine-port/bsp/linux-7.3/drivers/soc/hobot/iar/hobot_iar.c:2499: undefined reference to `trans_frame'
/home/runner/work/rdk-x3-alpine-port/rdk-x3-alpine-port/bsp/linux-7.3/drivers/soc/hobot/iar/hobot_iar.c:2844: undefined reference to `trans_frame'
/home/runner/work/rdk-x3-alpine-port/rdk-x3-alpine-port/bsp/linux-7.3/drivers/soc/hobot/iar/hobot_iar.c:2879: undefined reference to `trans_frame'
/home/runner/work/rdk-x3-alpine-port/rdk-x3-alpine-port/bsp/linux-7.3/drivers/soc/hobot/iar/hobot_iar.c:2528: undefined reference to `peek_frame'
aarch64-linux-gnu-ld: /home/runner/work/rdk-x3-alpine-port/rdk-x3-alpine-port/bsp/linux-7.3/drivers/soc/hobot/iar/hobot_iar.c:2531: undefined reference to `trans_frame'
/home/runner/work/rdk-x3-alpine-port/rdk-x3-alpine-port/bsp/linux-7.3/drivers/soc/hobot/iar/hobot_iar.c:2793: undefined reference to `peek_frame'
aarch64-linux-gnu-ld: /home/runner/work/rdk-x3-alpine-port/rdk-x3-alpine-port/bsp/linux-7.3/drivers/soc/hobot/iar/hobot_iar.c:2796: undefined reference to `trans_frame'
/home/runner/work/rdk-x3-alpine-port/rdk-x3-alpine-port/bsp/linux-7.3/drivers/soc/hobot/iar/hobot_iar.c:5218: undefined reference to `iar_register_get_frame_cnt_callback'
/home/runner/work/rdk-x3-alpine-port/rdk-x3-alpine-port/bsp/linux-7.3/drivers/soc/hobot/iar/hobot_iar.c:2444: undefined reference to `frame_manager_flush'
aarch64-linux-gnu-ld: /home/runner/work/rdk-x3-alpine-port/rdk-x3-alpine-port/bsp/linux-7.3/drivers/soc/hobot/iar/hobot_iar.c:2445: undefined reference to `frame_manager_close'
/home/runner/work/rdk-x3-alpine-port/rdk-x3-alpine-port/bsp/linux-7.3/drivers/soc/hobot/iar/hobot_iar.c:2765: undefined reference to `frame_manager_flush'
aarch64-linux-gnu-ld: /home/runner/work/rdk-x3-alpine-port/rdk-x3-alpine-port/bsp/linux-7.3/drivers/soc/hobot/iar/hobot_iar.c:2766: undefined reference to `frame_manager_close'
/home/runner/work/rdk-x3-alpine-port/rdk-x3-alpine-port/bsp/linux-7.3/drivers/soc/hobot/iar/hobot_iar.c:2468: undefined reference to `frame_manager_open'
/home/runner/work/rdk-x3-alpine-port/rdk-x3-alpine-port/bsp/linux-7.3/drivers/soc/hobot/iar/hobot_iar.c:2900: undefined reference to `frame_manager_open'
/home/runner/work/rdk-x3-alpine-port/rdk-x3-alpine-port/bsp/linux-7.3/drivers/soc/hobot/iar/hobot_iar.c:2180: undefined reference to `frame_manager_close'
```

> 全树编译比 C2 的 8 个代表性目录更严格，会暴露未纳入第一批的 hobot 子目录差异。
> 无真机验证；dts binding 兼容性未确认。

原始日志 `report/kernel73_c3_build.log`，明细 `report/c3_dts_wiring.json`、`report/c3_build_result.json`。
