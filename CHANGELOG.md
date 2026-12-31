# CHANGELOG

## 0.1.0（2026-12-31）
- 首个可烧录的 Alpine 3.25.1 aarch64 / OpenRC 极简 TF 卡镜像（官方内核 4.14.87、DTB、模块、固件）。
- 官方 FB/ION/IAR/VIO/BPU 用户态 glibc 库隔离集成于 `/opt/glibc`，不破坏 musl / apk。
- 补齐 6 个残留 SONAME（官方 hobot-dnn + Ubuntu jammy FFmpeg 4.4），188 个 glibc ELF 依赖闭环。
- 修复 `GROUPS` bash 内建冲突、镜像挂载点顺序、glibc 搜索路径混入 musl `/usr/lib` 三处缺陷。
- 工程化：固定版本/哈希（`versions.lock`）、输入强校验、可复现构建常量、质量门、Release 与 `assemble.sh`。
- 安全：sshd 默认不自启、禁用 SSH 口令登录、首次登录强制改密、仅 TF 卡交付。

**状态：尚未真机验证。** 见 `report/ONBOARD_CHECKLIST.md`。
