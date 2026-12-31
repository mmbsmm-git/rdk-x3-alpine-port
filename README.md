# RDK X3 Alpine 干净底座（aarch64 / OpenRC）

把 Alpine Linux 3.25.1 移植到地瓜派 RDK X3（旭日 X3 / Horizon Sunrise X3）的**极简 TF 卡镜像**。只保留启动、网络、SSH、基础硬件管理与调试所需组件；不预装桌面、浏览器、COSMIC 或任何多余应用，后续软件自行 `apk add`。

> **状态：尚未真机验证。** 内核、DTB、模块、固件、分区布局与启动参数均取自 D-Robotics 官方文件；GPU/显示/BPU 用户态为官方闭源 glibc 库，以隔离方式集成。沙盒/Runner 内只完成静态与文件系统级验证，上板结论以 `report/ONBOARD_CHECKLIST.md` 回填为准。

## 快速开始（烧 TF 卡）

优先用 **Release 附件**（img.xz、rootfs.tar.zst、SHA256SUMS、报告），不要直接拿 `vendor/**/part-*` 切片：

```sh
sha256sum -c SHA256SUMS
xz -dc rdk-x3-alpine-clean.img.xz | sudo dd of=/dev/<TF卡设备> bs=4M status=progress conv=fsync
sync
```

仓库内切片是 CI 回传中转，可用一键脚本重组并核验：

```sh
./assemble.sh              # 重组到 assembled/ 并按 SHA256SUMS 核验
./assemble.sh --check-only # 只核验
```

**安全底线**：仅面向 TF 卡；镜像与脚本不含任何刷写/覆盖板载 eMMC 引导区或 U-Boot 的逻辑。官方 `boot.cmd` 的 bootargs 含 `mtdparts=hr_nand.0:...`，这只是内核传参，上机时仍需专门确认它对板载 NAND 的影响（见上机清单）。

## 登录与首次改密（强制）

- 串口：**921600 8N1**，`ttyS0`；本机控制台 `tty1`–`tty6`。
- 默认用户 `sunrise` / `sunrise`（**仅初始口令**）：首次交互式登录会由 `/etc/profile.d/99-firstboot-passwd.sh` 强制调用 `passwd` 改密，改完才进入 shell。`root` 账户在官方 minirootfs 中即为锁定状态（`root:*::0:::::`），需要 root 权限用 `doas`（sunrise 属于 wheel）。
- SSH 默认**不自启**，`PasswordAuthentication no`、`PermitRootLogin no`。需要 SSH 时上机手动启用并放置公钥：

```sh
# 用 doas（sunrise 属于 wheel）或 root 执行
mkdir -p ~/.ssh && chmod 700 ~/.ssh
# 写入 ~/.ssh/authorized_keys 后：
doas rc-update add sshd default
doas rc-service sshd start
```

## 构建

```sh
./build.sh               # 完整：rootfs + img.xz + SHA256SUMS（需 root，losetup/mount）
./build.sh --rootfs-only # 仅 rootfs.tar.zst + boot/（无挂载权限时）
./build.sh --ci          # CI 非交互全量构建
```

输入版本固定在 `versions.lock`；`build.sh` 会先 `sha256sum -c` 核验 vendored 输入，失败即退出。CI 流水线见 `.github/workflows/build-image.yml`（含依赖闭环质量门与启动链自检），发布流水线见 `release.yml`。

## 上机验证清单

1. `cat /etc/alpine-release; apk info -vv | head; rc-status` —— musl / apk / OpenRC 正常。
2. `ip -br a; ping -c 2 <网关>` —— 以太网 DHCP；`groups` 查看 17 个设备组。
3. `ls -l /dev/dri/ /dev/fb0 /dev/ion /dev/iar* /dev/bpu*` —— 设备节点（**`/dev/dri/renderD*` 是否出现不作承诺**）。
4. `glibc-loader-check /usr/bin/hobot_display_service` —— 确认所有 `=>` 路径都在 `/opt/glibc/` 内、无 `not found`；优先实测带 hobot-dnn / FFmpeg 的官方工具。
5. `with-glibc /usr/bin/hrut_bpu` —— 一条硬件加速测试命令；显示链用 `with-glibc /usr/bin/x3dispinit`、`with-glibc /usr/bin/get_hdmi_res`。
6. 把结果回填到 `report/ONBOARD_CHECKLIST.md` 并提交 issue/PR。

## 技术要点

- **双运行层隔离**：Alpine musl 与 apk 原封不动；官方 glibc 2.35 运行库、loader、官方用户态库、FFmpeg 运行库全部置于 `/opt/glibc/lib{,/hobot,/ffmpeg}`。`with-glibc` 的 `--library-path` 只搜索隔离树，不含 `/usr/lib`、`/lib`；不设全局 `LD_LIBRARY_PATH`。
- **依赖闭环**：188 个 glibc ELF 的 `NEEDED` 全部在隔离树内解析（`missing: {}`、`unresolved_in_isolated_path: {}`）。残留风险：glibc loader 内置的默认 trusted dirs 无法用参数禁用，若官方程序 `dlopen()` 到隔离树中缺失而 musl 侧同名的库仍有理论风险，需真机实测。
- **官方事实溯源**：内核 4.14.87、`Image`、12 个 dtb、1042 个 .ko、17 个固件、msdos 双分区、`console=ttyS0,921600`、udev 组规则均来自官方 `.deb` / `boot.cmd` / `rdk-gen`。逐库来源与版本见 `report/deps/fill_report.json`。
- **已知限制**：官方栈是 **FB / ION / IAR / VIO / ISP / VPU / JPU / BPU** 硬件加速，**不是** EGL/GLES/Vulkan；官方包里没有 libEGL/libGLES/Vulkan 用户态库，也没有 hobot 专用 DRM KMS 驱动。不承诺 GBM/KMS 渲染可用。

## 合规

第三方二进制（D-Robotics 官方 `.deb` 内容、Ubuntu jammy glibc / FFmpeg 运行时等）与本项目的 Apache-2.0 许可不同，见 `NOTICE` 与 `LICENSES/THIRD_PARTY.md`。**本仓库未取得这些二进制的再分发授权**，仅作个人移植验证用途；正式分发前请自行取得授权或改为构建时下载。

## 目录

| 路径 | 内容 |
|---|---|
| `report/PORT_REPORT.md` | 移植报告（单一来源） |
| `report/ONBOARD_CHECKLIST.md` | 上机结果回填模板 |
| `report/deps/` | 依赖来源探测与补齐报告 |
| `report/build/` | 最近一次构建的校验和、分区表、fsck、服务清单、boot/（构建产物副本） |
| `vendor/out/`、`vendor/deps/` | CI 回传切片（中转，非下载入口） |
| `tools/` | 构建、打包、自检、来源探测脚本 |
