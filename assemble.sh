#!/usr/bin/env bash
# 把 CI 回传的 20 MiB 切片重组为交付物，并用官方 SHA256SUMS 核验。
# 用法：
#   ./assemble.sh              # 重组 img.xz、rootfs.tar.zst、deps-runtime.tar.zst
#   ./assemble.sh --check-only # 只核验已存在的交付物
set -euo pipefail
HERE="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
cd "$HERE"
OUT="${ASSEMBLE_OUT:-$HERE/assembled}"
mkdir -p "$OUT"

join_parts() {
  local prefix="$1" dest="$2" n
  n=$(find "$(dirname "$prefix")" -name "$(basename "$prefix")*" -type f | wc -l)
  [ "$n" -gt 0 ] || { echo "没有找到切片: $prefix*"; return 1; }
  echo "重组 $(basename "$dest") <- $n 个切片"
  # find + sort 保证字典序，不依赖 shell glob 的 locale
  find "$(dirname "$prefix")" -name "$(basename "$prefix")*" -type f | sort | xargs cat > "$dest"
}

if [ "${1:-}" != "--check-only" ]; then
  join_parts vendor/out/img.part- "$OUT/rdk-x3-alpine-clean.img.xz"
  join_parts vendor/out/rootfs.part- "$OUT/rootfs.tar.zst"
  join_parts vendor/deps/part- "$OUT/deps-runtime.tar.zst"
fi

SUMS=report/build/SHA256SUMS
echo "=== 按 $SUMS 核验 ==="
fail=0
while read -r want name; do
  # SUMS 中记录的是构建目录下的文件名；在 assembled/ 与仓库里查找
  for p in "$OUT/$name" "$name" "report/build/$name"; do
    [ -f "$p" ] || continue
    got=$(sha256sum "$p" | cut -d' ' -f1)
    if [ "$got" = "$want" ]; then echo "OK   $name"; else echo "FAIL $name: $got != $want"; fail=1; fi
    break
  done
done < "$SUMS"

echo "=== 附加核验：deps-runtime 与 xz 完整性 ==="
if [ -f "$OUT/deps-runtime.tar.zst" ]; then
  want=$(cut -d' ' -f1 report/deps/deps-runtime.sha256)
  got=$(sha256sum "$OUT/deps-runtime.tar.zst" | cut -d' ' -f1)
  [ "$got" = "$want" ] && echo "OK   deps-runtime.tar.zst" || { echo "FAIL deps-runtime"; fail=1; }
fi
[ -f "$OUT/rdk-x3-alpine-clean.img.xz" ] && { xz -t "$OUT/rdk-x3-alpine-clean.img.xz" && echo "OK   xz -t"; }

[ "$fail" -eq 0 ] || { echo "核验失败，请勿烧录"; exit 1; }
echo "全部核验通过。烧录：xz -dc $OUT/rdk-x3-alpine-clean.img.xz | sudo dd of=/dev/<TF卡设备> bs=4M status=progress conv=fsync"
