#!/usr/bin/env bash
# C3: staged Linux 7.3 build with the ported hobot BSP.
# Split into Image / dtbs / hobot sub-tree targets: a full `make modules`
# builds 3500+ generic Alpine modules and hits the runner timeout (exit 124)
# before the hobot port can be judged.
set -uo pipefail
K="bsp/linux-7.3"
CROSS="${CROSS_COMPILE:-aarch64-linux-gnu-}"
LOG="report/kernel73_c3_build.log"
: > "$LOG"
echo "=== PROBE (C3h diagnostics) ===" | tee -a "$LOG"
grep -n hobot "$K/drivers/media/platform/Makefile" | tee -a "$LOG"
grep -nE 'common_api|mipi|ips|hmipc|obj-' "$K/drivers/media/platform/hobot/Makefile" | tee -a "$LOG"
grep -nE 'CONFIG_HOBOT_(VIO|MIPI|IAR)' "$K/.config" | tee -a "$LOG"
echo "--- common_api/Makefile ---" | tee -a "$LOG"
cat "$K/drivers/media/platform/hobot/common_api/Makefile" | tee -a "$LOG"
echo "--- mipi/Makefile ---" | tee -a "$LOG"
cat "$K/drivers/media/platform/hobot/mipi/Makefile" | tee -a "$LOG"
echo "=== END PROBE ===" | tee -a "$LOG"
make -C "$K" ARCH=arm64 CROSS_COMPILE="$CROSS" olddefconfig >>"$LOG" 2>&1
echo "OLDDEFCONFIG_EXIT=$?" | tee -a "$LOG"
J="-j$(nproc)"

echo "=== stage 1: Image (kernel + built-in hobot drivers) ===" | tee -a "$LOG"
timeout 2400 make -C "$K" ARCH=arm64 CROSS_COMPILE="$CROSS" $J -k Image 2>&1 | tee -a "$LOG"
echo "IMAGE_EXIT=${PIPESTATUS[0]}" | tee -a "$LOG"

echo "=== stage 2: dtbs ===" | tee -a "$LOG"
timeout 900 make -C "$K" ARCH=arm64 CROSS_COMPILE="$CROSS" $J -k dtbs 2>&1 | tee -a "$LOG"
echo "DTBS_EXIT=${PIPESTATUS[0]}" | tee -a "$LOG"

echo "=== stage 3: every hobot sub-tree (keep-going error inventory) ===" | tee -a "$LOG"
FINAL=0
for d in drivers/soc/hobot drivers/media/platform/hobot drivers/clk/hobot \
         drivers/net/ethernet/hobot sound/soc/hobot; do
  [ -d "$K/$d" ] || continue
  echo "--- SUBTREE $d" | tee -a "$LOG"
  timeout 900 make -C "$K" ARCH=arm64 CROSS_COMPILE="$CROSS" $J -k "$d/" 2>&1 | tee -a "$LOG"
  e=${PIPESTATUS[0]}
  echo "SUBTREE_EXIT=$e dir=$d" | tee -a "$LOG"
  [ "$e" != 0 ] && FINAL="$e"
done
echo "BUILD_EXIT=$FINAL" | tee -a "$LOG"

echo "=== artefacts ===" | tee -a "$LOG"
for f in "$K/arch/arm64/boot/Image" "$K/vmlinux" "$K/System.map" "$K/.config"; do
  [ -f "$f" ] && echo "FOUND $f $(stat -c%s "$f")" | tee -a "$LOG" || echo "MISS $f" | tee -a "$LOG"
done
find "$K/arch/arm64/boot/dts/hobot" -name '*.dtb' -printf 'DTB %p %s\n' 2>/dev/null | sort | tee -a "$LOG"
