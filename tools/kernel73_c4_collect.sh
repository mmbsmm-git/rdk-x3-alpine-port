#!/usr/bin/env bash
# C4: collect the C3-built Linux 7.3 artefacts into a transferable bundle.
# Runs on the runner right after the successful full-tree build.
set -uo pipefail
K="bsp/linux-7.3"
CROSS="${CROSS_COMPILE:-aarch64-linux-gnu-}"
O="out73"
LOG="report/kernel73_c4.log"
mkdir -p "$O/boot/hobot" "$O/rootfs/lib/modules" report
: > "$LOG"

echo "=== C4: collect Image / System.map / config / dtbs ===" | tee -a "$LOG"
cp "$K/arch/arm64/boot/Image" "$O/boot/Image"
cp "$K/System.map" "$O/boot/System.map-7.3.11"
cp "$K/.config" "$O/boot/config-7.3.11"
find "$K/arch/arm64/boot/dts/hobot" -name '*.dtb' -exec cp {} "$O/boot/hobot/" \;
ls -l "$O/boot" "$O/boot/hobot" | tee -a "$LOG"

echo "=== C4: modules (timeout-bounded, keep-going) ===" | tee -a "$LOG"
timeout 1500 make -C "$K" ARCH=arm64 CROSS_COMPILE="$CROSS" -j"$(nproc)" -k modules 2>&1 | tee -a "$LOG"
echo "MODULES_EXIT=${PIPESTATUS[0]}" | tee -a "$LOG"
echo "=== C4: modules_install ===" | tee -a "$LOG"
make -C "$K" ARCH=arm64 CROSS_COMPILE="$CROSS" \
  INSTALL_MOD_PATH="$PWD/$O/rootfs" INSTALL_MOD_STRIP=1 modules_install 2>&1 | tee -a "$LOG"
echo "MODINSTALL_EXIT=$?" | tee -a "$LOG"

echo "=== C4: inventory ===" | tee -a "$LOG"
KO=$(find "$O/rootfs/lib/modules" -name '*.ko' | wc -l)
SIZE=$(du -sh "$O/rootfs/lib/modules" | cut -f1)
echo "ko_count=$KO modules_size=$SIZE" | tee -a "$LOG"
find "$O/rootfs/lib/modules" -maxdepth 1 -mindepth 1 -printf '%f\n' | tee -a "$LOG"
find "$O/rootfs/lib/modules" -name '*.ko' | sed 's|.*/||' | sort > "$O/modules.list"

echo "=== C4: pack ===" | tee -a "$LOG"
tar -C "$O" -cJf "$O/kernel73-boot.tar.xz" boot
tar -C "$O/rootfs" --sort=name --mtime='UTC 2020-01-01' --owner=0 --group=0 --numeric-owner \
  -czf "$O/kernel73-modules.tar.gz" lib/modules
sha256sum "$O/kernel73-boot.tar.xz" "$O/kernel73-modules.tar.gz" > "$O/SHA256SUMS"
ls -lh "$O"/kernel73-*.tar.* "$O/SHA256SUMS" | tee -a "$LOG"
