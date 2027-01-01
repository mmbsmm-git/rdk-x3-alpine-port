#!/usr/bin/env bash
# C2c: recompile the SAME representative target set as C2b, after the C2c
# adaptations, so the error counts are directly comparable.
set -uo pipefail
K="bsp/linux-7.3"
CROSS="${CROSS_COMPILE:-aarch64-linux-gnu-}"
LOG="report/hobot_c2c_build.log"
: > "$LOG"
for d in drivers/soc/hobot/bpu drivers/soc/hobot/bif_lite \
         drivers/media/platform/hobot/vpu drivers/media/platform/hobot/jpg \
         drivers/media/platform/hobot/ipu drivers/clk/hobot \
         drivers/net/ethernet/hobot sound/soc/hobot; do
  [ -d "$K/$d" ] || continue
  echo "--- TARGET $d" | tee -a "$LOG"
  timeout 420 make -C "$K" ARCH=arm64 CROSS_COMPILE="$CROSS" -j1 -k "$d/" 2>&1 | tee -a "$LOG"
  echo "TARGET_EXIT=$? dir=$d" | tee -a "$LOG"
done
echo "=== produced objects ===" | tee -a "$LOG"
find "$K/drivers" "$K/sound" -path '*hobot*' -name '*.o' -printf '%p %s\n' 2>/dev/null | sort | tee -a "$LOG"
