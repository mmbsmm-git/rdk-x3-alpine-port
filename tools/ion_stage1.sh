#!/usr/bin/env bash
# Stage 1 empirical port: graft the OFFICIAL 4.14.87 ION subsystem into the
# exact Linux 7.3 tree Alpine 3.25 linux-lts is built from, then run a real
# ARCH=arm64 cross compile and capture every compiler error.
# No source is modified by hand: only Kconfig/Makefile wiring is added.
set -uo pipefail
K="bsp/linux-7.3"
O="bsp/kernel-4.14"
LOG="report/ion_stage1_build.log"
CROSS="${CROSS_COMPILE:-aarch64-linux-gnu-}"
JOBS="$(nproc)"

echo "=== 0. facts"
head -6 "$O/Makefile" | tee -a "$LOG"
head -6 "$K/Makefile" | tee -a "$LOG"
echo "cross: $CROSS  jobs: $JOBS" | tee -a "$LOG"
"$CROSS"gcc --version | head -1 | tee -a "$LOG"

echo "=== 1. graft official ION files (verbatim, no edits)" | tee -a "$LOG"
mkdir -p "$K/drivers/staging/android/ion"
cp -a "$O"/drivers/staging/android/ion/. "$K/drivers/staging/android/ion/"
cp -a "$O/include/linux/ion.h" "$K/include/linux/ion.h"
cp -a "$O/include/uapi/ion.h" "$K/include/uapi/ion.h"
ls -1 "$K/drivers/staging/android/ion/" | tee report/ion_stage1_files.txt

echo "=== 2. Kconfig / Makefile wiring (the ONLY new lines)" | tee -a "$LOG"
# Wiring adaptation #1: 4.14 Kconfig uses the obsolete "---help---" keyword;
# 7.3's Kconfig parser rejects it ("unknown statement ---help---").
sed -i 's/^\s*---help---\s*$/help/' "$K/drivers/staging/android/ion/Kconfig"
# Wiring adaptation #2: HAVE_MEMBLOCK was removed by 7.3 (only
# HAVE_MEMBLOCK_PHYS_MAP remains in mm/Kconfig); memblock is unconditional now.
sed -i 's/depends on HAVE_MEMBLOCK && HAS_DMA && MMU/depends on HAS_DMA \&\& MMU/' \
  "$K/drivers/staging/android/ion/Kconfig"
grep -n '^depends on' "$K/drivers/staging/android/ion/Kconfig" | head -8 | tee -a "$LOG"
grep -n '^help$' "$K/drivers/staging/android/ion/Kconfig" | head -3 | tee -a "$LOG"
printf '\nsource "drivers/staging/android/ion/Kconfig"\n' >> "$K/drivers/staging/Kconfig"
printf '\nobj-$(CONFIG_ION) += android/ion/\n' >> "$K/drivers/staging/Makefile"

echo "=== 3. base config = Alpine lts.aarch64.config, enable ION heaps" | tee -a "$LOG"
cp report/alpine-lts.aarch64.config "$K/.config"
make -C "$K" ARCH=arm64 CROSS_COMPILE="$CROSS" olddefconfig >>"$LOG" 2>&1
python3 - "$K/.config" <<'PY'
import sys
p=sys.argv[1]; s=open(p).read()
for k in ["CONFIG_ION","CONFIG_ION_SYSTEM_HEAP","CONFIG_ION_CARVEOUT_HEAP",
          "CONFIG_ION_CHUNK_HEAP","CONFIG_ION_CMA_HEAP","CONFIG_DMA_CMA","CONFIG_CMA"]:
    if f"{k}=y" not in s: s += f"{k}=y\n"
open(p,'w').write(s)
PY
make -C "$K" ARCH=arm64 CROSS_COMPILE="$CROSS" olddefconfig >>"$LOG" 2>&1
grep -E '^CONFIG_(ION|DMA_CMA|CMA|DMA_SHARED_BUFFER|GENERIC_ALLOCATOR)' "$K/.config" | tee -a "$LOG"

echo "=== 4. prepare (real, required by Kbuild)" | tee -a "$LOG"
make -C "$K" ARCH=arm64 CROSS_COMPILE="$CROSS" -j"$JOBS" prepare modules_prepare >>"$LOG" 2>&1 || \
  echo "PREPARE FAILED (captured)" | tee -a "$LOG"

echo "=== 5. REAL cross compile of the 11 official ION files" | tee -a "$LOG"
# M= external-module mode only produces obj-m; the official ION Makefile uses
# obj-$(CONFIG_ION) with a bool Kconfig, so use the in-tree directory target.
make -C "$K" ARCH=arm64 CROSS_COMPILE="$CROSS" -j1 -k \
  drivers/staging/android/ion/ 2>&1 | tee -a "$LOG"
echo "MAKE_EXIT=${PIPESTATUS[0]}" | tee -a "$LOG"
echo "=== 6. done; python report generator classifies the log ==="
