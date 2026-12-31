# RDK X3 Alpine aarch64（OpenRC）干净底座 · 移植报告

构建完成：2026-12-31（含依赖补齐 + glibc 搜索路径隔离修复）。全部版本、模块名、CONFIG_*、分区布局、启动参数均取自实际官方文件（D-Robotics `hobot-*` .deb / `boot.cmd` / `xj3_perf_ubuntu_defconfig` / `rdk-gen`，Alpine 官方 minirootfs 与 APKINDEX，Ubuntu ports jammy arm64 官方索引），未真机验证项明确标注。

## 1. 版本

| 组件 | 版本 |
|---|---|
| Alpine | 3.25.1 aarch64；musl 1.2.6-r9、apk-tools 3.0.15-r0、OpenRC 0.64.3-r1 |
| 内核 | Linux 4.14.87，`/boot/Image` 19,572,744 B（官方 `hobot-boot_3.0.0-20250702174242`） |
| DTB / 模块 / 固件 | 12 个 .dtb + 2 个 dtb.img；1042 个 .ko；17 个固件文件 |
| glibc 隔离层 | Ubuntu GLIBC 2.35-0ubuntu3.20（jammy-updates arm64），提供至 `GLIBC_2.35` |
| 依赖补齐层 | 官方 `hobot-dnn_2.1.1-20250628172957_arm64.deb`；Ubuntu jammy `libav{codec,format,util}58/56`、`libswresample3` 7:4.4.1-3ubuntu5 |

启动参数（官方 `boot.cmd` 原文）：`console=tty1 console=ttyS0,921600 video=hobot:x3sdb-hdmi rootfstype=ext4 rw rootwait root=/dev/mmcblk${devnum}p${devplist}`；`/etc/inittab` 已启用 `ttyS0` 921600 登录。分区按官方 `rdk-gen/pack_image.sh`：msdos、4 MiB 对齐、p1=`CONFIG` FAT32 256 MiB、p2=`rootfs` ext4 892 MiB（boot 标志在 p2）。镜像 1.13 GiB，压缩后约 126 MiB。

## 2. GPU / 显示 / 加速集成方案

**本板官方栈不是标准 EGL/GLES/Vulkan GPU 栈**：官方 deb 中不存在 libEGL/libGLES/libgbm/Vulkan 用户态库；硬件加速走 FB + ION + IAR + VIO/ISP/VPU/JPU + BPU。

- **开源内核侧**：`CONFIG_DRM=y`、`CONFIG_FB_HOBOT=y`、`CONFIG_FB_ARMCLCD=y`、`CONFIG_HOBOT_IAR=y`、`CONFIG_ION=y`、`CONFIG_CMA=y`、`CONFIG_HOBOT_BPU=y`、`CONFIG_HOBOT_VIO=m`、`CONFIG_VIDEO_HOBOT_ISP/VPU/JPU=m`。builtin `drm.ko`/`hobot-fb.ko`/`iar.ko`；可加载的 `drm_avb.ko`、`udl.ko`、`panel-simple.ko` 为通用/外接显示，**无 hobot 专用 DRM KMS 驱动**。
- **闭源 glibc 用户态**：`libvio.so.2`、`libmultimedia.so.1.2.2`、`libhbmedia.so`、`libisp.so`、`libiar.so`、`libhbplayer.so`、`libhbmem.so`、`libion.so`、`libcam.so` 等；入口 `hobot_display_service`、`x3dispinit`、`hrut_bpu`、`get_hdmi_res`。
- **musl 原生开源部分**：只装 `libdrm`、`libdrm-tests`（modetest）、`mesa-gbm`，供后续 `apk` 装桌面使用；**不预装任何桌面、浏览器、Mesa 驱动栈或 COSMIC 组件**。
- **musl / glibc 隔离**：glibc 运行库与 loader 置于 `/opt/glibc/lib/`；官方 glibc 用户态库统一置于 `/opt/glibc/lib/hobot/`；FFmpeg 运行库置于 `/opt/glibc/lib/ffmpeg/`。不写 `/lib`、不设全局 `LD_LIBRARY_PATH`，Alpine 的 `/lib/ld-musl-aarch64.so.1` 与 `apk` 完整保留。`sunrise` 用户已加入 17 个设备组（含 video/render/graphics/vps/input/wheel）。

## 3. 6 个残留依赖的补齐

全部用**官方原厂/官方发行版包**补齐，没有自行编译：

| 缺失 SONAME | 来源 | 安装位置 |
|---|---|---|
| `libhbrt_bernoulli_aarch64.so`、`libcnn_intf.so.1` | 官方 `hobot-dnn_2.1.1-20250628172957_arm64.deb`（13 库） | `/opt/glibc/lib/hobot/` |
| `libavcodec.so.58`、`libavformat.so.58`、`libavutil.so.56`、`libswresample.so.3` | Ubuntu jammy arm64 官方 `libavcodec58`/`libavformat58`/`libavutil56`/`libswresample3`（7:4.4.1-3ubuntu5） | `/opt/glibc/lib/ffmpeg/` |

做法：还原 FFmpeg 的 121 个 apt 依赖包（51.6 MiB 官方 deb、552 个不同 SONAME 文件），全部解包后用 `readelf -d` 实算 NEEDED 可达闭包，只保留必需的 115 个库；与现有隔离 glibc 冲突的旧版 `libc6` 等被排除，避免把 GLIBC 2.35-0ubuntu3.20 降级。每个库由哪个 deb/URL 提供，逐项记在 `fill_report.json` 的 `provenance`。

## 4. 搜索路径隔离修复（针对 `/usr/lib` 混入 musl 的隐患）

**外部评审指出的问题成立**：旧 wrapper 的 `--library-path` 含 `/usr/lib` 与 `/usr/lib/aarch64-linux-gnu`。实测证据：旧 rootfs 的 `/usr/lib` 顶层有 191 个 `.so`，其中 16 个与 glibc ELF 的 NEEDED 同名；`libcrypto.so.3`、`libelf.so.1`、`libz.so.1`、`libstdc++.so.6`、`libgcc_s.so.1` 等是 Alpine apk 装的 **musl** 库 — 一旦 glibc loader / `dlopen()` 解析到它们，就会 ABI 崩溃。

**已修复**：
1. 官方库从 `/usr/lib` 顶层、`hbmedia`、`hbbpu`、`aarch64-linux-gnu` 全部平铺收敛到 `/opt/glibc/lib/hobot/`（63 个文件）；`/usr/lib` 下只保留 Alpine musl 的 165 个 `.so`。
2. `/usr/lib/hbmedia`、`/usr/lib/hbbpu`、`/usr/lib/aarch64-linux-gnu` 改为指向 `/opt/glibc/lib/hobot` 的**目录软链**，兼容官方硬编码路径（已用 `strings` 检查官方二进制无 `/usr/lib` 绝对路径）。
3. wrapper 改为只搜索隔离树：
   ```
   --library-path "$GLIBC:$GLIBC/ffmpeg:$GLIBC/hobot"
   ```
   不含 `/usr/lib`、`/lib`，不设全局环境变量。
4. 新增 `/usr/bin/glibc-loader-check`，真机可一键打印 loader 实际解析路径：
   ```
   glibc-loader-check /usr/bin/hobot_display_service \
     /opt/glibc/lib/hobot/libffmedia.so.1.1.2 \
     /opt/glibc/lib/hobot/libtestlib.so
   ```
   期望所有 `=>` 路径均以 `/opt/glibc/` 开头且无 `not found`。

**静态审计结果**（`dependency_check.json`）：`glibc_elfs=188`、`available_sonames=364`、`missing={}`、`unresolved_in_isolated_path={}`、`musl_dir_in_glibc_path=false`、`isolated_sonames=199`。即所有 glibc ELF 的 NEEDED 都能在隔离树内解析，**没有任何一个需要落到 musl 目录**。

**残留风险（如实标注）**：glibc loader 编译时内置的默认 trusted dirs（`/lib`、`/usr/lib` 等）无法用 `--library-path` 禁用；若官方程序 `dlopen()` 一个隔离树里没有、而 `/usr/lib` 里恰好同名的 musl 库，仍可能命中。彻底消除需 mount namespace / chroot（与"干净极简底座 + 后续 apk 装桌面"冲突），因此留给真机实测。Runner 上的 qemu-user 动态 `--list` 实测多次挂起，未能完成，**不宣称已做动态验证**；已改为提供上机自检脚本。

## 5. 已在沙盒 / Runner 验证

- 官方输入 sha256 校验、官方 .deb 按 Packages 索引 MD5 校验、APKINDEX 包名存在性校验、Ubuntu deb 来源与版本记录。
- `xz -t` 通过；MBR 签名 `55aa`，p1 `0xc` 256 MiB @8192、p2 `0x83` 892 MiB @532480 且 boot 标志 `0x80`；`fsck.fat`、`e2fsck -fn` 无错误。
- ELF 架构核对：musl loader 与 glibc loader 均 AArch64 ELF64；glibc 提供至 2.35；188 个 glibc ELF 依赖闭环 `missing={}`。
- 脚本 `bash -n` / `sh -n`、runlevel 服务清单、`sha256sum -c SHA256SUMS` 逐项通过。
- 安全底线：仅 TF 卡 p1/p2 内容；官方 miniboot/eMMC 刷写固件已排除，产物无覆盖板载 eMMC 引导区或 U-Boot 的逻辑。

## 6. 必须真机确认

1. 板载 U-Boot/miniboot 的 `prefix`、`fdtfile`、`devnum`、`devplist`；`ext4load` 能否从 p2 读 `/boot/Image` 与 `/boot/hobot/${fdtfile}`，`dtoverlay` 所用 `config.txt` 位置。
2. 串口 921600 登录、`root=/dev/mmcblkXp2` 与 TF 卡实际枚举一致。
3. `/dev/dri/renderD*`、`/dev/fb0`、`/dev/ion`、`/dev/iar*`、`/dev/bpu*` 节点及组权限；**`/dev/dri/renderD*` 是否出现不作承诺**。
4. 优先用 `glibc-loader-check` 带 hobot-dnn / FFmpeg 的官方工具实测解析路径，再跑 `with-glibc` 调用显示/BPU 工具、`libffmedia.so` / `libtestlib.so` 的运行时行为；Wi-Fi/蓝牙固件、以太网 DHCP、eudev 规则效果。

## 7. 上机验证清单

1. `xz -dk rdk-x3-alpine-clean.img.xz` → 烧录到 **TF 卡**（仅 TF 卡），串口 921600 观察 U-Boot → 内核 → OpenRC → `ttyS0` 登录（`sunrise` / `sunrise`，`root` / `root`，首次登录请改密码）。
2. `cat /etc/alpine-release; apk info -vv | head; rc-status` 确认 musl / apk / OpenRC 正常。
3. `ip -br a; ping -c 2 <网关>` 确认以太网 DHCP；`groups` 查看设备组。
4. `ls -l /dev/dri/ /dev/fb0 /dev/ion /dev/iar* /dev/bpu*` 检查节点。
5. `glibc-loader-check /usr/bin/hobot_display_service` 检查解析路径无越界；**一条测试硬件加速是否生效的命令**：`with-glibc /usr/bin/hrut_bpu`；显示链另用 `with-glibc /usr/bin/x3dispinit` 后 `with-glibc /usr/bin/get_hdmi_res`。

## 8. 交付物

- `rdk-x3-alpine-clean.img.xz`（约 126 MiB，sha256 `d060ba2e90af36061cb8c3363dbb17119f9ba244fa8529fb04d92955ced633f6`）
- `rootfs.tar.zst`（约 200 MiB）与 `boot/`；同目录另有 `partition_table.txt`、`fsck-*.txt`、`dependency_check.json`、`fill_report.json`、`services.txt`、`rootfs-manifest.txt`
- `build.sh`（可复现构建入口；配套 `tools/build_rootfs.sh`、`tools/pack_image.sh`、`tools/fill_deps.py`、`.github/workflows/build-image.yml` 在仓库中）
- `SHA256SUMS`（`sha256sum -c SHA256SUMS` 校验）

仓库与全部中间产物：`https://github.com/mmbsmm-git/rdk-x3-alpine-port`（`vendor/out/` 为镜像与 rootfs 分片，`vendor/deps/` 为补齐运行库分片，`report/deps/` 为来源报告，`report/build/` 为构建报告与 boot/）。
