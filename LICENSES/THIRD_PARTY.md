# 第三方组件清单（来源 / 版本 / 许可状态）

本文件列出镜像与 `vendor/` 中非本项目原创的材料。许可栏为**已知的上游通用许可**，不代表本仓库已获得再分发授权；D-Robotics 闭源用户态库的许可条款需向厂商确认。逐文件级的包名、版本、URL 由 `report/deps/fill_report.json` 的 `provenance` 与 `.github/workflows/fill-deps.yml` 可复现。

| 组件 | 精确版本 / 文件 | 来源 | 许可状态 |
|---|---|---|---|
| Alpine minirootfs | 3.25.1 aarch64，sha256 `ec3045bc…` | dl-cdn.alpinelinux.org/alpine/v3.25 | 各 apk 包自带许可，多为 MIT/BSD/GPL 系，见 apk 内 `/usr/share/licenses` |
| Alpine apk 包 | 84 个包（musl 1.2.6-r9、apk-tools 3.0.15-r0、OpenRC 0.64.3-r1、busybox 1.38.0-r13、openssh 10.6_p2-r0、mesa 26.3.2-r0、libdrm 2.4.134-r0 等） | 同上 main/community | 同上，`apk info -L` 可查 |
| 内核 / 引导 | Linux 4.14.87，`Image` 19,572,744 B；`hobot-boot_3.0.0-20250702174242_arm64.deb`、`hobot-dtb_3.0.0-20250627165332_arm64.deb` | D-Robotics 官方归档 | 内核 GPL-2.0；厂商 BSP 附加条款需确认 |
| 内核模块 / 固件 | 1042 个 .ko、17 个固件（brcm/bcm/rtlbt） | 同上 | 混合（GPL / 厂商固件许可） |
| BPU 运行时 | `hobot-dnn_2.1.1-20250628172957_arm64.deb`（13 个库到 `/opt/glibc/lib/hobot`） | 同上 | **闭源，未获再分发许可** |
| 显示/媒体用户态 | `hobot-multimedia_3.0.0-20250627165332_arm64.deb`、`hobot-display` 等，63 个库到 `/opt/glibc/lib/hobot` | 同上 | **闭源，未获再分发许可** |
| glibc 运行层 | Ubuntu `libc6` 2.35-0ubuntu3.20 等，到 `/opt/glibc/lib` | ports.ubuntu.com/ubuntu-ports jammy-updates arm64 | LGPL-2.1+ / GPL 例外条款，随包许可文本 |
| FFmpeg 运行库 | `libavcodec58` / `libavformat58` / `libavutil56` / `libswresample3` 7:4.4.1-3ubuntu5 及 115 个 readelf 闭包库，到 `/opt/glibc/lib/ffmpeg` | ports.ubuntu.com/ubuntu-ports jammy arm64 | LGPL-2.1+ / GPL-2+（依编译选项），随包许可文本 |
| JSON 辅助库 | `libcjson1` 1.7.15-1、`libjsoncpp25` 1.9.5-3 | 同上 | MIT / 公共领域式许可 |
| 官方配置事实 | `boot.cmd`、分区布局、`xj3_perf_ubuntu_defconfig`、`rdk-gen` 脚本 | D-Robotics 官方 | 参考用途，含 GPL 脚本 |

**结论**：这是一个个人移植验证仓库，不构成可自由再分发的发行版。公开分发前需取得 D-Robotics 闭源库的再分发许可，或把 `vendor/` 改为构建时下载（`.github/workflows/fetch-*.yml` 已可复现来源），并补齐各上游许可文本。
