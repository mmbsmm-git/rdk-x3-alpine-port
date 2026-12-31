#!/usr/bin/env bash
# Pack the TF-card image using the OFFICIAL D-Robotics rdk-gen/pack_image.sh
# partition layout (msdos, 4 MiB align, p1=CONFIG fat32 256 MiB, p2=rootfs
# ext4 with boot flag).  Requires root (losetup + mount).  No eMMC/U-Boot writes.
set -euo pipefail
B="$1"; OUT="$2"; HERE="$(cd "$(dirname "$0")/.." && pwd)"
R="$B/rootfs"; MNT="$B/img_mnt"
IMG="$OUT/rdk-x3-alpine-clean.img"

CONFIG_SIZE=$((256*1024*1024))
ALIGN=$((4*1024*1024))
ROOT_SIZE=$(du --apparent-size -s --exclude boot/config --block-size=1 "$R" | cut -f1)
ROOT_MARGIN=$(( (ROOT_SIZE/5) + 200*1024*1024 ))
CONFIG_START=$ALIGN
CONFIG_END=$((CONFIG_START+CONFIG_SIZE))
ROOT_START=$CONFIG_END
ROOT_END=$((ROOT_START + ( (ROOT_SIZE+ROOT_MARGIN+ALIGN-1)/ALIGN )*ALIGN ))
IMG_SIZE=$ROOT_END
echo "layout: p1 [$CONFIG_START,$CONFIG_END) fat32 CONFIG; p2 [$ROOT_START,$IMG_SIZE) ext4 rootfs; boot flag on p2"
truncate -s "$IMG_SIZE" "$IMG"
parted --script "$IMG" mklabel msdos
parted --script "$IMG" unit B mkpart primary fat32 "$CONFIG_START" "$((CONFIG_END-1))"
parted --script "$IMG" unit B mkpart primary ext4 "$ROOT_START" "$((IMG_SIZE-1))"
parted --script "$IMG" set 2 boot on
# parted writes a random MBR disk identifier; pin it for byte-identical images.
python3 - "$IMG" "${FIXED_MBR_DISK_ID:-1cdf0800}" <<'PY'
import sys
p, hexid = sys.argv[1], sys.argv[2]
b = bytearray(open(p, 'rb').read(512))
b[440:444] = bytes.fromhex(hexid)[::-1]  # MBR disk id is little-endian on disk
with open(p, 'r+b') as f: f.write(b[:512])
PY
fdisk -l "$IMG" | tee "$OUT/partition_table.txt"

if ! LOOP=$(losetup --show --find --partscan "$IMG" 2>"$B/losetup.err"); then
  echo "losetup UNAVAILABLE: $(cat "$B/losetup.err")"
  rm -f "$IMG"
  exit 4
fi
echo "loop=$LOOP"
cleanup() {
  sync
  for t in "$MNT/boot/config" "$MNT"; do mountpoint -q "$t" 2>/dev/null && umount "$t" || true; done
  losetup -d "$LOOP" 2>/dev/null || true
}
trap cleanup EXIT
mkfs.vfat -n CONFIG -F 32 -s 4 -i "${FIXED_VFAT_VOLID:-1cdf0800}" "${LOOP}p1"
mkfs.ext4 -q -F -L rootfs -U "${FIXED_ROOTFS_UUID:-8a3c1f6e-0b21-4d57-9c8a-1e2f3a4b5c6d}" \
  -E "hash_seed=${FIXED_ROOTFS_UUID:-8a3c1f6e-0b21-4d57-9c8a-1e2f3a4b5c6d}" \
  -O '^64bit,^huge_file' "${LOOP}p2"
mkdir -p "$MNT"
mount "${LOOP}p2" "$MNT" -t ext4
# After mounting p2 the original directory content is hidden: create the
# nested mount point on the NEW filesystem before mounting p1.
mkdir -p "$MNT/boot/config"
mount "${LOOP}p1" "$MNT/boot/config" -t vfat
rsync -aHAXx --exclude /boot/config "$R/" "$MNT/"
if [ -d "$HERE/config" ]; then rsync -rtx "$HERE/config/" "$MNT/boot/config/"; fi
# empty dtoverlay template on the CONFIG partition as well (official boot.cmd uses ${prefix}config.txt)
[ -e "$MNT/boot/config/config.txt" ] || printf '' > "$MNT/boot/config/config.txt"
sync
cleanup
trap - EXIT

echo "--- verify filesystems"
dd if="$IMG" of="$B/p1.vfat" bs=512 skip=$((CONFIG_START/512)) count=$((CONFIG_SIZE/512)) status=none
dd if="$IMG" of="$B/p2.ext4" bs=512 skip=$((ROOT_START/512)) status=none
fsck.vfat -n "$B/p1.vfat" 2>&1 | tee "$OUT/fsck-vfat.txt" || true
e2fsck -fn "$B/p2.ext4" 2>&1 | tee "$OUT/fsck-ext4.txt" || true
rm -f "$B/p1.vfat" "$B/p2.ext4"

echo "--- compress"
xz -T0 -9 -f "$IMG"
ls -lh "$OUT/rdk-x3-alpine-clean.img.xz"
