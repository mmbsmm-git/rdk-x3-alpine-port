#!/usr/bin/env bash
# Reproducible build entry point for the clean Alpine aarch64 (OpenRC) port to
# D-Robotics RDK X3.  All board facts come from vendored OFFICIAL files:
#   vendor/bsp/part-*        official hobot-* .deb unpack (Image/dtb/modules/firmware/libs)
#   vendor/glibc/...         isolated Ubuntu jammy arm64 glibc runtime
#   vendor/alpine/...        official Alpine minirootfs + APKINDEX
#   src/rdk-gen (referenced in docs) official partition layout / boot.cmd facts
#
# Usage:
#   ./build.sh              # full build: rootfs + img.xz + SHA256SUMS (needs root)
#   ./build.sh --rootfs-only# only rootfs.tar.zst + boot/ (no losetup/mount)
#   ./build.sh --ci         # same as full, non-interactive, for GitHub Actions
set -euo pipefail

HERE="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
OUT="$HERE/out"
BUILD="$HERE/build"
VENDOR="$HERE/vendor"
LOG="$OUT/build.log"
MODE="${1:-all}"

mkdir -p "$OUT" "$BUILD"
exec > >(tee -a "$LOG") 2>&1
echo "=== RDK X3 Alpine clean build $(date -u +%FT%TZ) mode=$MODE ==="

need() { command -v "$1" >/dev/null 2>&1 || { echo "MISSING TOOL: $1"; exit 2; }; }
for t in tar zstd xz curl sha256sum readelf file; do need "$t"; done

# ---------- 0. inputs -----------------------------------------------------
MINIROOTFS=$(ls "$VENDOR"/alpine/alpine-minirootfs-*-aarch64.tar.gz | head -1)
GLIBC_RT="$VENDOR/glibc/glibc-runtime.tar.zst"
ASSETS="$BUILD/assets.tar.zst"
[ -f "$MINIROOTFS" ] && [ -f "$GLIBC_RT" ] || { echo "vendor inputs missing"; exit 2; }
cat "$VENDOR"/bsp/part-* > "$ASSETS"
sha256sum "$MINIROOTFS" "$GLIBC_RT" "$ASSETS" | tee "$OUT/input-sha256.txt"

# ---------- 1. rootfs assembly -------------------------------------------
bash "$HERE/tools/build_rootfs.sh" "$BUILD" "$MINIROOTFS" "$ASSETS" "$GLIBC_RT" "$OUT"

# ---------- 2. pack TF-card image -----------------------------------------
if [ "$MODE" = "--rootfs-only" ]; then
  echo "rootfs-only: skipping .img (no losetup/mount needed)"
else
  if [ "$(id -u)" != 0 ]; then
    echo "WARNING: not root; falling back to boot/ + rootfs.tar.zst delivery."
  else
    bash "$HERE/tools/pack_image.sh" "$BUILD" "$OUT" || {
      rm -f "$OUT/rdk-x3-alpine-clean.img"
      echo "WARNING: .img packing unavailable here; boot/ + rootfs.tar.zst + tools/pack_image.sh are the deliverables"
    }
  fi
fi

# ---------- 3. checksums / report ----------------------------------------
( cd "$OUT" && sha256sum $(find . -maxdepth 1 -type f ! -name 'SHA256SUMS' ! -name '*.log' -printf '%f\n' | sort) > SHA256SUMS ) || true
cp "$HERE/report/PORT_REPORT.md" "$OUT/PORT_REPORT.md" 2>/dev/null || true
cp "$HERE/build.sh" "$OUT/build.sh"
echo "=== DONE ==="; ls -lh "$OUT"
