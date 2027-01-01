#!/usr/bin/env bash
# C2 step 1: try olddefconfig (Kconfig parse) then a keep-going real cross
# compile of representative official hobot driver directories.
set -uo pipefail
K="bsp/linux-7.3"
CROSS="${CROSS_COMPILE:-aarch64-linux-gnu-}"
LOG="report/hobot_c2_build.log"
: > "$LOG"

echo "=== C2 Kconfig parse (olddefconfig) ===" | tee -a "$LOG"
make -C "$K" ARCH=arm64 CROSS_COMPILE="$CROSS" olddefconfig 2>&1 | tee -a "$LOG"
echo "OLDDEFCONFIG_EXIT=${PIPESTATUS[0]}" | tee -a "$LOG"

echo "=== C2 prepare ===" | tee -a "$LOG"
make -C "$K" ARCH=arm64 CROSS_COMPILE="$CROSS" modules_prepare 2>&1 | tail -20 | tee -a "$LOG"

echo "=== C2 representative compile (keep-going) ===" | tee -a "$LOG"
for d in drivers/soc/hobot/bpu drivers/media/platform/hobot/vpu \
         drivers/media/platform/hobot/jpg drivers/clk/hobot \
         drivers/net/ethernet/hobot sound/soc/hobot; do
  [ -d "$K/$d" ] || continue
  echo "--- TARGET $d" | tee -a "$LOG"
  timeout 420 make -C "$K" ARCH=arm64 CROSS_COMPILE="$CROSS" -j1 -k "$d/" 2>&1 | tee -a "$LOG"
  echo "TARGET_EXIT=$? dir=$d" | tee -a "$LOG"
done
echo "=== produced objects ===" | tee -a "$LOG"
find "$K/drivers" "$K/sound" -path '*hobot*' -name '*.o' -printf '%p %s\n' 2>/dev/null | sort | tee -a "$LOG"
