# RDK X3 Alpine aarch64 (OpenRC) 干净底座移植报告

构建日期：2026-12-31。全部版本、模块名、CONFIG_*、路径与分区布局均取自实际文件（官方 `hobot-*` .deb、官方 `boot.cmd`、官方内核 defconfig、Alpine 官方 APKINDEX），未实测的真机项在末尾显式标注。

## 1. 版本与来源

| 组件 | 版本 / 事实 | 来源 |
|---|---|---|
| Alpine | 3.25.1 aarch64，musl 1.2.6-r9，apk-tools 3.0.15-r0，OpenRC 0.64.3-r1 | 官方 minirootfs + APKINDEX |
| 内核 | Linux 4.14.87，`/boot/Image` 19,572,744 B | `hobot-boot_3.0.0-20250702174242_arm64.deb` |
| DTB | 12 个 .dtb / 2 个 dtb.img，位于 `/boot/hobot/` | `hobot-dtb_3.0.0-20250627165332_arm64.deb` |
| 内核模块 | 1042 个 .ko，`/lib/modules/4.14.87/` | 同上 + hobot-boot |
| 固件 | 43 个文件（brcm/bcm/rtlbt Wi-Fi/蓝牙） | `hobot-wifi` 等官方 deb |
| glibc 运行层 | Ubuntu GLIBC 2.35-0ubuntu3.20（jammy-updates arm64） | Ubuntu ports 官方 deb，独立 `/opt/glibc` |

镜像分区完全按官方 `rdk-gen/pack_image.sh`：`msdos`、4 MiB 对齐、p1=`CONFIG` fat32 256 MiB（起始 4 MiB）、p2=`rootfs` ext4（boot 标志在 p2）、`^64bit,^huge_file` 特性、rootfs 余量 20%+200 MiB。启动参数取官方 `boot.cmd` 原文：`console=tty1 console=ttyS0,921600 video=hobot:x3sdb-hdmi rootfstype=ext4 rw rootwait root=/dev/mmcblk${devnum}p${devplist}`，串口波特率 921600 已写入 `/etc/inittab`。

## 2. GPU / 显示 / 加速栈的真实构成（重点结论）

官方 deb 中**没有** libEGL / libGLES / libgbm / Vulkan / Mesa 用户态驱动库。官方加速栈是：

- **内核侧**：`CONFIG_DRM=y`、`CONFIG_FB_HOBOT=y`、`CONFIG_FB_ARMCLCD=y`、`CONFIG_HOBOT_IAR=y`（2D/显示加速）、`CONFIG_ION=y` + ION carveout/CMA heap、`CONFIG_CMA=y`、`CONFIG_HOBOT_BPU=y`、`CONFIG_HOBOT_VIO=m`、`CONFIG_VIDEO_HOBOT_ISP/VPU/JPU=m`。`drm.ko`/`drm_kms_helper.ko`/`hobot-fb.ko`/`iar.ko` 等为 builtin；可加载模块含 `drm_avb.ko`、`drm_udl.ko`、`panel-simple.ko`（均为通用/外接显示），**没有 hobot 专用 DRM KMS 驱动**。
- **用户态（闭源、glibc）**：`/usr/lib/hbmedia/` 的 `libvio.so.2`、`libmultimedia.so.1.2.2`、`libhbmedia.so`、`libisp.so.1.0.1`、`libiar.so`、`libhbplayer.so`，以及 `/usr/lib/` 的 `libhbmem.so`、`libion.so`、`libcam.so`、`libgdcbin.so`、`libdiag*.so` 等；入口工具 `hobot_display_service`、`x3dispinit`、`hrut_bpu`、`get_hdmi_res` 等。78 个用户态 ELF 依赖 glibc 符号，最高 `GLIBC_2.34`（含 2.32/2.33），42 个以 `/lib/ld-linux-aarch64.so.1` 为解释器。
- **musl 原生开源部分**：仅安装 `libdrm`、`libdrm-tests`（modetest）、`mesa-gbm` 作为后续 apk 装桌面时的基础库；由于内核无 hobot DRM KMS 驱动，`/dev/dri/renderD*` 能否出现**必须真机确认**，不承诺 GBM/KMS 渲染可用。官方显示路径是 `/dev/fb0` + `/dev/ion` + `iar*` / `graphics` 组设备节点。

因此"GPU 加速"在本板实际是 **FB/ION/IAR/VIO/ISP/VPU/JPU/BPU 硬件加速**，而非标准 EGL/GLES；不预装任何桌面、浏览器、Mesa 驱动栈或 COSMIC 组件。

## 3. glibc 隔离方案（不破坏 musl / apk）

- 官方 Ubuntu jammy arm64 的 `ld-linux-aarch64.so.1`、`libc.so.6`、`libm.so.6`、`libpthread.so.0`、`libdl.so.2`、`librt.so.1`、`libresolv.so.2`、`libnss_*`、`libutil.so.1`、`libgcc_s.so.1`、`libstdc++.so.6`、`libz.so.1` 全部放在 `/opt/glibc/lib/`（提供到 `GLIBC_2.35`，覆盖官方库所需 `GLIBC_2.34`）。
- **不**向 `/lib` 写入任何 glibc 文件，不设置全局 `LD_LIBRARY_PATH`；`/usr/bin/with-glibc` wrapper 用 `/opt/glibc/lib/ld-linux-aarch64.so.1 --library-path ...` 加载官方二进制，`/etc/profile.d/20-glibc-isolation.sh` 只导出 `HOBOT_GLIBC_ROOT` 等提示变量。Alpine 原生 `/lib/ld-musl-aarch64.so.1` 与 `apk` 保持完整可用。
- 官方 `99-hobot-group-management.rules` 等 udev 规则保留，仅把其中 `/bin/bash -c` 适配为 `/bin/sh -c`（规则条件不变）；官方 `12-sdcard.rules`（依赖 systemd-umount）与 miniboot 刷写固件 `lib/firmware/rdk/miniboot/` 明确排除。官方 `lib/modules-load.d/*.conf` 合并进 `/etc/modules` 与 `/etc/modules-load.d/`。
- 用户组按官方清单 + `input`/`render`：`audio gpio i2c video misc vps ipu jpu graphics weston-launch vpu kmem dialout disk render input wheel`；默认用户 `sunrise`（密码 sunrise）属于 wheel + 上述组，`doas` 允许 wheel；root 密码 root，SSH 禁止 root 登录。**首次上机请立即改密码**。

## 4. 已在沙盒 / Runner 内验证的项

- 所有 vendored 输入 sha256 校验通过；官方 .deb 按官方 Packages 索引 MD5sum 校验；官方 APKINDEX 用于包名存在性校验。
- ELF 架构核对：官方库与 glibc 运行库均为 AArch64 ELF64；`readelf -V` 显示 glibc 提供至 2.35。
- 官方 `xj3_perf_ubuntu_defconfig` 共 1390 个 CONFIG_ 键，DRM/FB/ION/IAR/BPU/串口/CMA 等键已逐项核对（见 `report/kernel/config_audit.md`）。
- 分区表 `fdisk -l`、ext4/vfat `fsck`、`bash -n` 脚本语法、runlevel 服务清单、依赖闭环 `dependency_check.json`（见 `report/build/`）。
- 安全底线：产物仅含 TF 卡 p1/p2 内容，不含任何自动刷写或覆盖板载 eMMC 引导区/U-Boot 的逻辑；官方 miniboot 刷写镜像已排除。

## 5. 必须真机确认（沙盒无法验证，不作兼容性承诺）

1. TF 卡启动链：板载 U-Boot/miniboot 的环境变量 `prefix`、`fdtfile`、`devnum`、`devplist`；`boot.cmd` 的 `ext4load` 是否从 p2 读到 `/boot/Image` 与 `/boot/hobot/${fdtfile}`，`dtoverlay` 所需 `config.txt` 的实际位置（已同时提供 `/boot/config.txt` 与 p1 `config.txt` 空模板）。
2. 串口 `ttyS0,921600` 是否出登录提示；`root=/dev/mmcblkXp2` 是否与实际 TF 卡枚举一致。
3. `/dev/dri/renderD*`、`/dev/fb0`、`/dev/ion`、`/dev/iar*`、`/dev/bpu*` 节点与 `video`/`render`/`graphics`/`vps` 组权限。
4. `with-glibc` 调用官方显示/BPU 工具是否成功加载全部 `.so`（含 `libcjson.so.1` / `libjsoncpp.so.25` 的补齐情况，见依赖闭环报告）。
5. Wi-Fi/蓝牙固件（brcmfmac43430-sdio、bcm43438a1、rtl8723d/8821c）实际加载；以太网 DHCP；eudev 对官方自定义子系统（vps/ipu/jpu/graphics 等）的规则适配效果。

## 6. 上机验证清单与一条加速测试命令

1. 烧录 `.img.xz` 到 TF 卡（仅 TF 卡），插入 RDK X3，串口 921600 观察 U-Boot → 内核 → OpenRC → `ttyS0` 登录。
2. `cat /etc/alpine-release; apk info -vv | head; rc-status` 确认 musl/apk/OpenRC 正常。
3. `ip -br a; ping -c 2 <网关>` 确认以太网 DHCP。
4. `ls -l /dev/dri/ /dev/fb0 /dev/ion /dev/iar* /dev/bpu*` 与 `groups sunrise` 检查节点和组。
5. **一条测试硬件加速是否生效的命令**：`with-glibc /usr/bin/hrut_bpu`（读取 BPU/加速硬件状态）；显示链用 `with-glibc /usr/bin/x3dispinit` 后 `with-glibc /usr/bin/get_hdmi_res`。若真机出现 `/dev/dri/renderD*`，另可 `modetest -M <driver> -s <connector>:<mode>` 验证 DRM/KMS（驱动名以真机 `modetest` 输出为准，不预设）。
