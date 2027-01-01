# C 阶段 2（第三步）：第一批证据驱动适配后的编译对比

- C2b 基线：**200** 条错误，8 个 `.o`
- C2c 适配后：**376** 条错误，8 个 `.o`
- **净减少 -176 条**（{'missing_header': 9, 'type_or_signature_change': 38, 'undeclared_or_implicit': 147, 'other': 6} → {'undeclared_or_implicit': 235, 'type_or_signature_change': 111, 'other': 30}）

C2c 各目标：['TARGET_EXIT=2 dir=drivers/soc/hobot/bpu', 'TARGET_EXIT=2 dir=drivers/soc/hobot/bif_lite', 'TARGET_EXIT=0 dir=drivers/media/platform/hobot/vpu', 'TARGET_EXIT=0 dir=drivers/media/platform/hobot/jpg', 'TARGET_EXIT=2 dir=drivers/media/platform/hobot/ipu', 'TARGET_EXIT=2 dir=drivers/clk/hobot', 'TARGET_EXIT=0 dir=drivers/net/ethernet/hobot', 'TARGET_EXIT=2 dir=sound/soc/hobot']

## 适配后剩余错误（原文）

### undeclared_or_implicit × 235

```
drivers/soc/hobot/bpu/bpu.h:65:24: error: field ‘start_point’ has incomplete type
drivers/soc/hobot/bpu/bpu.h:66:24: error: field ‘end_point’ has incomplete type
drivers/soc/hobot/bpu/bpu_core.h:63:22: error: ‘FC_SIZE’ undeclared here (not in a function); did you mean ‘CT_SIZE’?
drivers/soc/hobot/bpu/bpu_core.h:73:32: error: ‘BPU_PRIO_NUM’ undeclared here (not in a function)
drivers/soc/hobot/bpu/bpu_core.h:151:24: error: field ‘last_done_point’ has incomplete type
drivers/soc/hobot/bpu/bpu_core.h:153:24: error: field ‘p_start_point’ has incomplete type
drivers/soc/hobot/bpu/bpu_drv.c:34:25: error: implicit declaration of function ‘vfree’; did you mean ‘kvfree’? [-Werror=implicit-function-declaration]
drivers/soc/hobot/bpu/bpu_drv.c:183:31: error: implicit declaration of function ‘vmalloc’; did you mean ‘kvmalloc’? [-Werror=implicit-function-declaration]
drivers/soc/hobot/bpu/bpu_drv.c:221:9: error: implicit declaration of function ‘do_gettimeofday’; did you mean ‘do_settimeofday64’? [-Werror=implicit-function-declaration]
drivers/soc/hobot/bpu/bpu_drv.c:273:24: error: implicit declaration of function ‘FC_PRIO’ [-Werror=implicit-function-declaration]
drivers/soc/hobot/bpu/bpu_drv.c:277:46: error: implicit declaration of function ‘FC_ID’; did you mean ‘HCR_ID’? [-Werror=implicit-function-declaration]
drivers/soc/hobot/bpu/bpu_drv.c:286:33: error: implicit declaration of function ‘FC_PRIO_ID’ [-Werror=implicit-function-declaration]
drivers/soc/hobot/bpu/bpu.h:65:24: error: field ‘start_point’ has incomplete type
drivers/soc/hobot/bpu/bpu.h:66:24: error: field ‘end_point’ has incomplete type
drivers/soc/hobot/bpu/bpu_core.h:63:22: error: ‘FC_SIZE’ undeclared here (not in a function); did you mean ‘CT_SIZE’?
```

### type_or_signature_change × 111

```
./include/linux/kfifo.h:557:21: error: invalid type argument of ‘->’ (have ‘int’)
./include/linux/kfifo.h:559:47: error: invalid type argument of ‘->’ (have ‘int’)
./include/linux/kfifo.h:560:41: error: invalid type argument of ‘->’ (have ‘int’)
./include/linux/kfifo.h:303:48: error: invalid type argument of ‘->’ (have ‘int’)
./include/linux/kfifo.h:204:40: error: invalid type argument of ‘->’ (have ‘int’)
./include/linux/kfifo.h:241:15: error: invalid type argument of ‘->’ (have ‘int’)
./include/linux/kfifo.h:241:34: error: invalid type argument of ‘->’ (have ‘int’)
./include/linux/kfifo.h:303:48: error: invalid type argument of ‘->’ (have ‘int’)
./include/linux/kfifo.h:204:40: error: invalid type argument of ‘->’ (have ‘int’)
./include/linux/kfifo.h:241:15: error: invalid type argument of ‘->’ (have ‘int’)
./include/linux/kfifo.h:241:34: error: invalid type argument of ‘->’ (have ‘int’)
./include/linux/kfifo.h:251:15: error: invalid type argument of ‘->’ (have ‘int’)
./include/linux/kfifo.h:251:35: error: invalid type argument of ‘->’ (have ‘int’)
./include/linux/kfifo.h:481:21: error: invalid type argument of ‘->’ (have ‘int’)
./include/linux/kfifo.h:483:47: error: invalid type argument of ‘->’ (have ‘int’)
```

### other × 30

```
drivers/soc/hobot/bpu/bpu_stat.c:33:24: error: storage size of ‘tmp_start_point’ isn’t known
drivers/soc/hobot/bpu/bpu_stat.c:88:24: error: storage size of ‘tmp_start_point’ isn’t known
drivers/soc/hobot/bpu/bpu_stat.c:184:24: error: storage size of ‘tmp_point’ isn’t known
drivers/soc/hobot/bpu/bpu_stat.c:211:24: error: storage size of ‘tmp_point’ isn’t known
drivers/soc/hobot/bpu/bpu_stat.c:246:24: error: storage size of ‘tmp_point’ isn’t known
drivers/soc/hobot/bpu/bpu_stat.c:311:24: error: storage size of ‘tmp_point’ isn’t known
drivers/soc/hobot/bif_lite/bif_dev_spi.c:406:9: error: expected ‘=’, ‘,’, ‘;’, ‘asm’ or ‘__attribute__’ before ‘.’ token
drivers/soc/hobot/bif_lite/bif_dev_spi.c:413:9: error: expected ‘=’, ‘,’, ‘;’, ‘asm’ or ‘__attribute__’ before ‘.’ token
drivers/soc/hobot/bif_lite/bif_dev_spi.c:420:9: error: expected ‘=’, ‘,’, ‘;’, ‘asm’ or ‘__attribute__’ before ‘.’ token
drivers/soc/hobot/bif_lite/bif_dev_spi.c:427:9: error: expected ‘=’, ‘,’, ‘;’, ‘asm’ or ‘__attribute__’ before ‘.’ token
drivers/soc/hobot/bif_lite/bif_dev_spi.c:434:9: error: expected ‘=’, ‘,’, ‘;’, ‘asm’ or ‘__attribute__’ before ‘.’ token
drivers/soc/hobot/bif_lite/bif_dev_sd.c:497:9: error: expected ‘=’, ‘,’, ‘;’, ‘asm’ or ‘__attribute__’ before ‘.’ token
drivers/soc/hobot/bif_lite/bif_dev_sd.c:504:9: error: expected ‘=’, ‘,’, ‘;’, ‘asm’ or ‘__attribute__’ before ‘.’ token
drivers/soc/hobot/bif_lite/bif_dev_sd.c:511:9: error: expected ‘=’, ‘,’, ‘;’, ‘asm’ or ‘__attribute__’ before ‘.’ token
drivers/soc/hobot/bif_lite/bif_dev_sd.c:518:9: error: expected ‘=’, ‘,’, ‘;’, ‘asm’ or ‘__attribute__’ before ‘.’ token
```

> 本批只处理了证据确凿的一小片；`clk determine_rate` 桥是语义近似，
> `snd_soc_platform_driver`、`kernel_siginfo`、`hw_resource.wait_list` 等仍未适配。无真机验证。

明细 `report/c2c_patches.json`、`report/c2c_build_result.json`，原始日志 `report/hobot_c2c_build.log`。
