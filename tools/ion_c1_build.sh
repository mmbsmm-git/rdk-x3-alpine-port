#!/usr/bin/env bash
# C1: after grafting + patching, compile the official ION code against 7.3
# with -k so EVERY remaining error is captured, then report.
set -uo pipefail
K="bsp/linux-7.3"
CROSS="${CROSS_COMPILE:-aarch64-linux-gnu-}"
LOG="report/ion_c1_build.log"
: > "$LOG"

echo "=== C1 compile (keep-going)" | tee -a "$LOG"
make -C "$K" ARCH=arm64 CROSS_COMPILE="$CROSS" -j1 -k \
  drivers/staging/android/ion/ 2>&1 | tee -a "$LOG"
echo "MAKE_EXIT=${PIPESTATUS[0]}" | tee -a "$LOG"
echo "=== produced objects ===" | tee -a "$LOG"
find "$K/drivers/staging/android/ion" -name '*.o' -printf '%f %s bytes\n' | sort | tee -a "$LOG"
