# CONTRIBUTING

- 文档用中文，脚本注释与 CI 日志用英文；提交信息用英文短句。
- 硬件参数、CONFIG_*、驱动名、分区布局必须来自官方文件并注明来源，禁止推测。
- 修改 `build.sh` / `tools/*.sh` 后必须本地 `bash -n` 并跑一次 `./build.sh --rootfs-only`。
- 新增第三方二进制必须同时更新 `NOTICE`、`LICENSES/THIRD_PARTY.md` 与 `versions.lock`。
- 上板验证结果请回填 `report/ONBOARD_CHECKLIST.md` 并提交 issue/PR。
- 仅面向 TF 卡：不接受任何刷写板载 eMMC / U-Boot 的逻辑。
