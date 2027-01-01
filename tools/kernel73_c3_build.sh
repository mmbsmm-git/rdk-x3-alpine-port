#!/usr/bin/env bash
# C3: full-tree keep-going build against Linux 7.3 with the ported hobot BSP.
# Captures EVERY remaining error (kernel + all hobot subdirs + dtbs).
set -uo pipefail
K="bsp/linux-7.3"
CROSS="${CROSS_COMPILE:-aarch64-linux-gnu-}"
LOG="report/kernel73_c3_build.log"
: > "$LOG"
make -C "$K" ARCH=arm64 CROSS_COMPILE="$CROSS" olddefconfig >>"$LOG" 2>&1
echo "OLDDEFCONFIG_EXIT=$?" | tee -a "$LOG"
echo "=== full tree build (keep-going) ===" | tee -a "$LOG"
timeout 6000 make -C "$K" ARCH=arm64 CROSS_COMPILE="$CROSS" -j"$(nproc)" -k \
  Image modules dtbs 2>&1 | tee -a "$LOG"
echo "BUILD_EXIT=${PIPESTATUS[0]}" | tee -a "$LOG"
echo "=== artefacts ===" | tee -a "$LOG"
for f in "$K/arch/arm64/boot/Image" "$K/vmlinux" "$K/System.map" "$K/.config"; do
  [ -f "$f" ] && echo "FOUND $f $(stat -c%s "$f")" | tee -a "$LOG" || echo "MISS $f" | tee -a "$LOG"
done
find "$K/arch/arm64/boot/dts/hobot" -name '*.dtb' -printf 'DTB %p %s\n' 2>/dev/null | sort | tee -a "$LOG"
