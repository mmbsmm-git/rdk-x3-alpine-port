# 上机验证结果回填模板

> 复制本清单内容提交 issue 或 PR，把 `[ ]` 改成 `[x]` 并附上命令输出。
> 当前状态：**尚未真机验证**。以下项目均未在板上确认，不得以沙盒自检结果代替。

## A. 启动链

- [ ] TF 卡烧录成功，`sha256sum -c SHA256SUMS` 通过
- [ ] U-Boot 环境变量 `prefix` / `fdtfile` / `devnum` / `devplist` 记录：______
- [ ] `ext4load` 能从 p2 读到 `/boot/Image` 与 `/boot/hobot/${fdtfile}`
- [ ] `dtoverlay` 使用的 `config.txt` 实际位置（p1 CONFIG 还是 p2 /boot/config）：______
- [ ] 串口 921600 8N1 输出完整内核日志，`root=/dev/mmcblkXp2` 与 TF 卡枚举一致
- [ ] OpenRC 进入 default，`ttyS0` 出现登录提示
- [ ] **bootargs 中 `mtdparts=hr_nand.0:...` 对板载 NAND 的实际影响**：______（仅内核传参，无刷写逻辑，需专项确认）

## B. 系统底座

- [ ] 首次交互式登录强制改密生效（`99-firstboot-passwd.sh`）
- [ ] `cat /etc/alpine-release` = 3.25.1；`apk info -vv | head`、`apk add` 可用
- [ ] `rc-status`：服务清单符合预期，sshd 不在 default
- [ ] `ip -br a` / DHCP 联网成功；`groups` 含 17 个设备组
- [ ] Wi-Fi/蓝牙固件加载（brcm/bcm/rtlbt）；`wpa_supplicant` + dhcpcd 配网一致

## C. 显示 / 硬件加速

- [ ] `/dev/fb0`、`/dev/ion`、`/dev/iar*`、`/dev/bpu*` 节点与组权限
- [ ] `/dev/dri/renderD*` 是否出现：______（不作承诺）
- [ ] `glibc-loader-check /usr/bin/hobot_display_service` 全部 `=>` 落在 `/opt/glibc/` 且无 `not found`
- [ ] 带 hobot-dnn / FFmpeg 的官方工具实测（`libffmedia.so`、`libtestlib.so`、`libdnn.so`）
- [ ] `with-glibc /usr/bin/hrut_bpu` 输出：______
- [ ] `with-glibc /usr/bin/x3dispinit` + `with-glibc /usr/bin/get_hdmi_res` 输出：______
- [ ] 若存在 render 节点：`modetest` 输出驱动名：______
- [ ] 是否发现 `dlopen()` 命中 musl 库导致的 ABI 崩溃：______

## D. 回填信息

- 板卡版本 / 官方镜像版本：______
- TF 卡型号与容量：______
- 内核版本（`uname -a`）：______
- 备注与失败现象：______
