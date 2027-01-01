#!/usr/bin/env bash
# C2 step 2: C2's first compile produced 0 objects because Alpine's
# lts.aarch64.config enables none of the official hobot CONFIG_* symbols.
# Here we merge the OFFICIAL xj3_perf_ubuntu_defconfig symbols, let 7.3's
# olddefconfig decide which ones actually exist, and compile for real.
set -uo pipefail
K="bsp/linux-7.3"
CROSS="${CROSS_COMPILE:-aarch64-linux-gnu-}"
LOG="report/hobot_c2b_build.log"
: > "$LOG"

echo "=== C2b: merge official defconfig symbols ===" | tee -a "$LOG"
python3 - <<'PY' | tee -a "$LOG"
import re
s=open('report/kernel/xj3_perf_ubuntu_defconfig',errors='replace').read()
kw=['HOBOT','ION','VIO','ISP','VPU','JPU','BPU','IAR','CMA','DMA','FB','DRM','VIDEO','MEDIA','V4L','PINCTRL','SND','CLK','ETHERNET','NET_VENDOR','MIPI','PYM','GDC','IPU','OSD','SIF']
sel=[l.strip() for l in s.splitlines() if l.strip().startswith('CONFIG_') and any(k in l for k in kw)]
p='bsp/linux-7.3/.config'; c=open(p).read()
open(p,'w').write(c+'\n# C2b: official xj3_perf_ubuntu_defconfig symbols\n'+'\n'.join(sel)+'\n')
print('official CONFIG symbols merged:',len(sel))
PY

echo "=== C2b olddefconfig (unknown symbols are EXPECTED) ===" | tee -a "$LOG"
make -C "$K" ARCH=arm64 CROSS_COMPILE="$CROSS" olddefconfig 2>&1 | tee -a "$LOG"
echo "OLDDEFCONFIG_EXIT=${PIPESTATUS[0]}" | tee -a "$LOG"
echo "unknown-symbol warnings: $(grep -c 'warning:.*symbol' report/hobot_c2b_build.log || true)" | tee -a "$LOG"
echo "=== effective hobot config ===" | tee -a "$LOG"
grep -E '^CONFIG_(HOBOT|VIDEO_HOBOT|ION|NET_VENDOR_HOBOT|PINCTRL_HOBOT|X3_ETH|ARCH_HOBOT)' "$K/.config" | head -60 | tee -a "$LOG"

echo "=== C2b representative compile (keep-going) ===" | tee -a "$LOG"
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
