#!/usr/bin/env bash
# Assemble the clean Alpine aarch64 OpenRC rootfs with official RDK X3 board
# assets and an isolated glibc runtime.  Called by build.sh.
set -euo pipefail
B="$1"; MINI="$2"; ASSETS="$3"; GLIBC="$4"; OUT="$5"
R="$B/rootfs"
# Pinned by versions.lock (never latest-stable / sort -V | tail -1).
ALPINE_REPO="${ALPINE_REPO:-v3.25}"
APK_TOOLS_STATIC="${APK_TOOLS_STATIC:-apk-tools-static-3.0.15-r0.apk}"
CDN="https://dl-cdn.alpinelinux.org/alpine/$ALPINE_REPO"
# Start from a pristine tree so repeated builds are byte-identical.
rm -rf "$R"
mkdir -p "$R" "$B/bsp" "$OUT"

echo "--- extract official Alpine minirootfs"
tar -xzf "$MINI" -C "$R" --warning=no-timestamp 2>/dev/null || tar -xzf "$MINI" -C "$R"
echo "--- extract official BSP assets"
tar --zstd -xf "$ASSETS" -C "$B/bsp" 2>/dev/null || tar --zstd -xf "$ASSETS" -C "$B/bsp"

echo "--- obtain static apk (x86_64 host binary, installs aarch64 packages)"
APK="$B/sbin/apk.static"
if [ -n "${APK_STATIC:-}" ] && [ -x "$APK_STATIC" ]; then
  APK="$APK_STATIC"
elif [ ! -x "$APK" ]; then
  APK_NAME="$APK_TOOLS_STATIC"
  echo "apk-tools-static (pinned): $APK_NAME"
  curl -fsSL --retry 3 -o "$B/apk-tools-static.apk" "$CDN/main/x86_64/$APK_NAME"
  mkdir -p "$B/sbin"
  tar -xzf "$B/apk-tools-static.apk" -C "$B" sbin/apk.static 2>/dev/null ||
    tar -xzf "$B/apk-tools-static.apk" -C "$B" --wildcards '*apk.static*'
  chmod +x "$APK"
fi
"$APK" --version

echo "--- verify package names against vendored official APKINDEX"
mkdir -p "$B/index/main" "$B/index/community"
tar -xzf "$(dirname "$0")/../vendor/index/APKINDEX-main.tar.gz" -C "$B/index/main" APKINDEX 2>/dev/null
tar -xzf "$(dirname "$0")/../vendor/index/APKINDEX-community.tar.gz" -C "$B/index/community" APKINDEX 2>/dev/null
IDX="$B/index/APKINDEX"
cat "$B/index/main/APKINDEX" "$B/index/community/APKINDEX" > "$IDX"
WANT="alpine-baselayout alpine-keys apk-tools busybox musl openrc busybox-openrc
eudev eudev-openrc udev-init-scripts-openrc doas openssh openssh-server-common-openrc
libdrm libdrm-tests mesa-gbm tzdata wpa_supplicant wpa_supplicant-openrc
dhcpcd dhcpcd-openrc ifupdown-ng ifupdown-ng-openrc kmod kmod-openrc
e2fsprogs dosfstools file zstd bash"
# Pin EVERY package to the exact version in the vendored official APKINDEX.
# apk add "pkg=version" fails loudly if that version disappears, instead of
# silently drifting to whatever the CDN serves that night.
PINFILE="$OUT/apk-versions.lock"
python3 - "$IDX" "$PINFILE" $WANT <<'PY'
import sys
idx, out, want = sys.argv[1], sys.argv[2], sys.argv[3:]
vers = {}
for chunk in open(idx, errors='replace').read().split('\n\n'):
    d = {}
    for line in chunk.splitlines():
        if ':' in line:
            k, v = line.split(':', 1); d[k] = v
    if d.get('P') and d.get('V'): vers[d['P']] = d['V']
lines = []
for p in want:
    if p in vers: lines.append(f"{p}={vers[p]}")
    else: print("skip (not in index):", p)
open(out, 'w').write('\n'.join(lines) + '\n')
PY
PKGS=$(tr '\n' ' ' < "$PINFILE")
echo "pinned packages: $(wc -l < "$PINFILE")"; cat "$PINFILE"

echo "--- apk --root install (no scripts, no chroot needed)"
APK_EXTRA=""
if [ -d "$R/etc/apk/keys" ] && ls "$R/etc/apk/keys"/*.pub >/dev/null 2>&1; then
  APK_EXTRA="--keys-dir $R/etc/apk/keys"
else
  APK_EXTRA="--allow-untrusted"
fi
"$APK" --root "$R" --arch aarch64 --initdb --no-scripts $APK_EXTRA \
  --repository "$CDN/main" --repository "$CDN/community" \
  --no-cache add $PKGS

echo "--- /etc/apk/repositories"
cat > "$R/etc/apk/repositories" <<EOF
$CDN/main
$CDN/community
# Optional China mirror (same pinned branch):
# https://mirrors.ustc.edu.cn/alpine/$ALPINE_REPO/main
# https://mirrors.ustc.edu.cn/alpine/$ALPINE_REPO/community
EOF

echo "--- integrate official kernel / dtb / modules / firmware (excluding eMMC/NAND miniboot flash images)"
mkdir -p "$R/boot" "$R/lib" "$R/usr/lib" "$R/usr/bin"
cp -a "$B/bsp/boot/." "$R/boot/"
cp -a "$B/bsp/lib/modules" "$R/lib/"
mkdir -p "$R/lib/firmware"
cp -a "$B/bsp/lib/firmware/." "$R/lib/firmware/"
rm -rf "$R/lib/firmware/rdk/miniboot"
printf '' > "$R/boot/config.txt"   # U-Boot dtoverlay reads ${prefix}config.txt (see official boot.cmd)
cat > "$R/boot/README-boot.txt" <<'EOF'
Boot facts come from the official hobot-boot/boot.cmd:
  imagefile="Image"; ext4load ... ${prefix}hobot/${fdtfile}
  setenv bootargs "console=tty1 console=ttyS0,921600 video=hobot:x3sdb-hdmi rootfstype=ext4 rw rootwait root=/dev/mmcblk${devnum}p${devplist} ..."
config.txt is an EMPTY template for the official dtoverlay command; the board's
U-Boot environment supplies prefix/fdtfile/devnum/devplist. Nothing here writes
to eMMC or U-Boot.
EOF

echo "--- integrate official display/media userspace libraries into ONE isolated glibc dir"
# Alpine's /usr/lib is musl territory (libapk, libcrypto.so.3, libdrm.so.2,
# libelf.so.1, libstdc++.so.6 ...).  Never put official glibc libraries there
# and never let the glibc loader search it.  Everything official is flattened
# into /opt/glibc/lib/hobot, which contains ONLY glibc (Ubuntu/origin) ELFs.
HOBOT_LIB="$R/opt/glibc/lib/hobot"
mkdir -p "$HOBOT_LIB"
cp -a "$B"/bsp/usr/lib/hbmedia/. "$HOBOT_LIB"/ 2>/dev/null || true
cp -a "$B"/bsp/usr/lib/*.so* "$HOBOT_LIB"/ 2>/dev/null || true
[ -d "$B/bsp/usr/lib/aarch64-linux-gnu" ] && cp -a "$B"/bsp/usr/lib/aarch64-linux-gnu/. "$HOBOT_LIB"/ 2>/dev/null || true
for t in hrut_bpu hrut_boardid hrut_ddr hrut_ip hrut_mac hrut_somid devmem \
         x3dispinit hobot_display_service get_edid_raw_data get_hdmi_res \
         hobot_parse_std_timing resize_tty; do
  [ -f "$B/bsp/usr/bin/$t" ] && cp -a "$B/bsp/usr/bin/$t" "$R/usr/bin/"
done

echo "--- official udev rules (bash -> sh interpreter adaptation only)"
mkdir -p "$R/etc/udev/rules.d"
for r in 99-hobot-group-management.rules 60-persistent-v4l.rules 70-isp.rules 80-drivers.rules; do
  [ -f "$B/bsp/etc/udev/rules.d/$r" ] || continue
  sed 's#/bin/bash -c#/bin/sh -c#g' "$B/bsp/etc/udev/rules.d/$r" > "$R/etc/udev/rules.d/$r"
done

echo "--- official modules-load lists -> /etc/modules + /etc/modules-load.d"
mkdir -p "$R/etc/modules-load.d"
: > "$R/etc/modules"
for f in "$B"/bsp/lib/modules-load.d/*.conf; do
  [ -f "$f" ] || continue
  cp -a "$f" "$R/etc/modules-load.d/"
  grep -v '^#' "$f" | grep -v '^$' >> "$R/etc/modules" || true
done
sort -u "$R/etc/modules" -o "$R/etc/modules"

echo "--- isolated glibc runtime (never touches /lib musl)"
tar --zstd -xf "$GLIBC" -C "$R" 2>/dev/null || tar --zstd -xf "$GLIBC" -C "$R"
[ -f "$R/lib/ld-musl-aarch64.so.1" ] || { echo "FATAL: musl loader missing"; exit 3; }
[ -f "$R/opt/glibc/lib/ld-linux-aarch64.so.1" ] || { echo "FATAL: isolated glibc loader missing"; exit 3; }
[ ! -e "$R/lib/ld-linux-aarch64.so.1" ] || { echo "FATAL: glibc overwrote musl /lib"; exit 3; }

echo "--- complete the two JSON libraries required by official glibc ELFs"
python3 - "$B" "$R" <<'PY'
import gzip, subprocess, os, sys, glob, shutil
B, R = sys.argv[1], sys.argv[2]
PORTS = "http://ports.ubuntu.com/ubuntu-ports"
targets = {"libcjson1": "jammy/universe", "libjsoncpp25": "jammy/main"}
for pkg, dist in targets.items():
    idx = f"{PORTS}/dists/{dist}/binary-arm64/Packages.gz"
    try:
        raw = subprocess.check_output(["curl", "-fsSL", "--retry", "3", "-m", "300", idx])
    except Exception as e:
        print("WARN index unreachable", pkg, e); continue
    best = None
    for b in gzip.decompress(raw).decode(errors="replace").split("\n\n"):
        d = {}
        for line in b.splitlines():
            if ":" in line and not line.startswith((" ", "\t")):
                k, v = line.split(":", 1); d[k.strip()] = v.strip()
        if d.get("Package") == pkg and d.get("Architecture") == "arm64": best = d
    if not best: print("WARN not in index", pkg); continue
    deb = f"{B}/json-{pkg}.deb"
    try:
        subprocess.check_call(["curl", "-fsSL", "--retry", "3", "-m", "300", "-o", deb,
                               f"{PORTS}/{best['Filename']}"])
        out = f"{B}/json-{pkg}"; os.makedirs(out, exist_ok=True)
        subprocess.check_call(["dpkg-deb", "-x", deb, out])
        n = 0
        for f in glob.glob(out + "/**/lib*.so*", recursive=True):
            if os.path.isfile(f):
                shutil.copy2(os.path.realpath(f), os.path.join(R, "opt/glibc/lib", os.path.basename(f)))
                n += 1
        print("added", pkg, best.get("Version"), n, "files")
    except Exception as e:
        print("WARN", pkg, e)
PY
ls -1 "$R/opt/glibc/lib" | sort

echo "--- integrate the dependency-closure runtime (official hobot-dnn + jammy FFmpeg)"
DEPS_TAR="$B/deps-runtime.tar.zst"
if [ -d "$(dirname "$0")/../vendor/deps" ]; then
  cat "$(dirname "$0")"/../vendor/deps/part-* > "$DEPS_TAR"
  tar --zstd -xf "$DEPS_TAR" -C "$R" 2>/dev/null || tar --zstd -xf "$DEPS_TAR" -C "$R"
  [ -f "$R/opt/glibc/lib/ffmpeg/libavcodec.so.58" ] || { echo "FATAL: FFmpeg runtime missing"; exit 3; }
  # The bundle may still materialise the hobot-dnn libraries as usr/lib/hbbpu;
  # fold them into the isolated dir so the glibc search path never sees /usr/lib.
  if [ -d "$R/usr/lib/hbbpu" ] && [ ! -L "$R/usr/lib/hbbpu" ]; then
    cp -a "$R/usr/lib/hbbpu/." "$HOBOT_LIB"/ 2>/dev/null || true
    rm -rf "$R/usr/lib/hbbpu"
  fi
  [ -f "$HOBOT_LIB/libcnn_intf.so.1" ] || { echo "FATAL: hobot-dnn runtime missing"; exit 3; }
  # Compatibility symlinks only: any official tool hard-coding these paths
  # still resolves to glibc libraries; --library-path deliberately excludes them.
  for d in hbmedia hbbpu aarch64-linux-gnu; do
    if [ ! -e "$R/usr/lib/$d" ] && [ ! -L "$R/usr/lib/$d" ]; then
      ln -s /opt/glibc/lib/hobot "$R/usr/lib/$d"
    fi
  done
  # Search ONLY the isolated glibc tree.  No /usr/lib, no /lib, no global
  # LD_LIBRARY_PATH: musl libraries can never be picked up by this loader.
  cat > "$R/usr/bin/with-glibc" <<'EOF'
#!/bin/sh
GLIBC=/opt/glibc/lib
exec "$GLIBC/ld-linux-aarch64.so.1" \
  --library-path "$GLIBC:$GLIBC/ffmpeg:$GLIBC/hobot" \
  "$@"
EOF
  chmod 755 "$R/usr/bin/with-glibc"
  # On-board verification helper: print where the glibc loader actually
  # resolves every NEEDED of an official tool (no execution of the tool).
  cat > "$R/usr/bin/glibc-loader-check" <<'EOF'
#!/bin/sh
# Usage: glibc-loader-check /usr/bin/hobot_display_service [more ELFs...]
GLIBC=/opt/glibc/lib
P="$GLIBC:$GLIBC/ffmpeg:$GLIBC/hobot"
for e in "$@"; do
  echo "===== $e ====="
  "$GLIBC/ld-linux-aarch64.so.1" --library-path "$P" --list "$e"
done
EOF
  chmod 755 "$R/usr/bin/glibc-loader-check"
  cp "$(dirname "$0")/../report/deps/fill_report.json" "$OUT/fill_report.json" 2>/dev/null || true
  sha256sum "$DEPS_TAR" > "$OUT/deps-runtime.tar.zst.sha256"
else
  echo "WARNING: vendor/deps missing; 6 non-core deps stay unresolved"
fi
ls -1 "$R/opt/glibc/lib/ffmpeg" 2>/dev/null | wc -l | xargs echo "ffmpeg libs:"
ls -1 "$HOBOT_LIB" 2>/dev/null | wc -l | xargs echo "isolated hobot libs:"

echo "--- OpenRC / system configuration"
cat >> "$R/etc/fstab" <<'EOF'
LABEL=CONFIG /boot/config vfat defaults,noatime 0 2
EOF
mkdir -p "$R/boot/config"
grep -q '^unicode=' "$R/etc/rc.conf" 2>/dev/null || echo 'unicode="YES"' >> "$R/etc/rc.conf"
if ! grep -q '^ttyS0:' "$R/etc/inittab" 2>/dev/null; then
  echo 'ttyS0::respawn:/sbin/getty -L 921600 ttyS0 vt100' >> "$R/etc/inittab"
fi
echo "rdk-x3-alpine" > "$R/etc/hostname"
grep -q 'rdk-x3-alpine' "$R/etc/hosts" || echo '127.0.1.1 rdk-x3-alpine' >> "$R/etc/hosts"
ln -sf /usr/share/zoneinfo/Asia/Shanghai "$R/etc/localtime"
echo "Asia/Shanghai" > "$R/etc/timezone"
cat > "$R/etc/network/interfaces" <<'EOF'
auto lo
iface lo inet loopback

auto eth0
iface eth0 inet dhcp
EOF
mkdir -p "$R/etc/wpa_supplicant"
cat > "$R/etc/wpa_supplicant/wpa_supplicant.conf" <<'EOF'
# Wi-Fi template: fill in the network block, then
#   rc-update add wpa_supplicant default; rc-service wpa_supplicant start
# DHCP is provided by dhcpcd (already in the default runlevel), not udhcpc.
ctrl_interface=/run/wpa_supplicant
update_config=1
# network={
#   ssid="YOUR_SSID"
#   psk="YOUR_PSK"
# }
EOF
mkdir -p "$R/etc/doas.d"
cat > "$R/etc/doas.d/doas.conf" <<'EOF'
permit persist :wheel
EOF
if [ -f "$R/etc/ssh/sshd_config" ]; then
  sed -i 's/^#\?PermitRootLogin .*/PermitRootLogin no/' "$R/etc/ssh/sshd_config"
  sed -i 's/^#\?PasswordAuthentication .*/PasswordAuthentication no/' "$R/etc/ssh/sshd_config"
  sed -i 's/^#\?KbdInteractiveAuthentication .*/KbdInteractiveAuthentication no/' "$R/etc/ssh/sshd_config"
  grep -q '^PasswordAuthentication no' "$R/etc/ssh/sshd_config" || \
    echo 'PasswordAuthentication no' >> "$R/etc/ssh/sshd_config"
fi
# First interactive login MUST change the initial password.  The marker is not
# shipped, so every fresh image asks once; the initial hash itself is fixed
# (fixed salt) so the image stays reproducible.
mkdir -p "$R/etc/profile.d"
cat > "$R/etc/profile.d/99-firstboot-passwd.sh" <<'EOF'
# Force initial-password change on the first interactive (login) shell.
# /etc/profile.d is only sourced by login shells; -t 0 guards non-TTY cases.
[ -f /etc/.firstboot-passwd-done ] && return 0
[ -t 0 ] || return 0
echo "=== 首次登录：必须修改 sunrise 的初始口令 sunrise ===" >&2
if passwd; then
  : > /etc/.firstboot-passwd-done
  chmod 644 /etc/.firstboot-passwd-done
  echo "口令已更新，后续登录不再提示。" >&2
else
  echo "改密未完成，本次会话终止；请重新登录并修改口令。" >&2
  exit 1
fi
EOF
chmod 644 "$R/etc/profile.d/99-firstboot-passwd.sh"

echo "--- groups, default user, doas"
# NOTE: never use the name GROUPS here: it is a read-only bash special array.
HOBOT_GROUPS="audio gpio i2c video misc vps ipu jpu graphics weston-launch vpu kmem dialout disk render input wheel"
python3 - "$R" "$HOBOT_GROUPS" <<'PY'
import sys
R, wanted = sys.argv[1], sys.argv[2].split()
p = R + "/etc/group"
lines = [l for l in open(p).read().splitlines() if l.strip()]
by_name = {l.split(':')[0]: i for i, l in enumerate(lines)}
used_gids = {l.split(':')[2] for l in lines}
gid = 200
for g in wanted:
    if g not in by_name:
        while str(gid) in used_gids: gid += 1
        lines.append(f"{g}:x:{gid}:")
        by_name[g] = len(lines) - 1
        used_gids.add(str(gid)); gid += 1
# Ensure the user's primary group exists too.
if "sunrise" not in by_name:
    lines.append("sunrise:x:1000:")
    by_name["sunrise"] = len(lines) - 1
for g in wanted:
    i = by_name[g]
    f = lines[i].split(':')
    members = [m for m in f[3].split(',') if m] if len(f) > 3 else []
    if "sunrise" not in members:
        members.append("sunrise")
    while len(f) < 4: f.append('')
    f[3] = ','.join(members)
    lines[i] = ':'.join(f)
open(p, 'w').write('\n'.join(lines) + '\n')
print("groups configured:", len(wanted), "user sunrise in",
      sum(1 for g in wanted if "sunrise" in lines[by_name[g]].split(':')[3].split(',')))
PY
# Fixed salt => byte-identical /etc/shadow => reproducible image.
# Security comes from the forced first-login change above, not from salt randomness.
HASH=$(openssl passwd -6 -salt rdkx3alpine sunrise)
if ! grep -q '^sunrise:' "$R/etc/passwd"; then
  echo 'sunrise:x:1000:1000:RDK X3 user:/home/sunrise:/bin/sh' >> "$R/etc/passwd"
  printf 'sunrise:%s:1:0:99999:7:::\n' "$HASH" >> "$R/etc/shadow"
fi
mkdir -p "$R/home/sunrise"; chown 1000:1000 "$R/home/sunrise" 2>/dev/null || true

echo "--- enable real OpenRC services (only those the installed packages provide)"
declare -A RL=(
  [sysinit]="devfs dmesg hwdrivers udev modules"
  [boot]="hostname bootmisc syslog hwclock modules-load localmount networking udev-postmount"
  # sshd intentionally NOT auto-enabled: enable manually after adding a key.
  [default]="local klogd wpa_supplicant dhcpcd"
  [shutdown]="killprocs mount-ro savecache"
)
for level in sysinit boot default shutdown; do
  mkdir -p "$R/etc/runlevels/$level"
  for s in ${RL[$level]}; do
    [ -f "$R/etc/init.d/$s" ] && ln -sf "/etc/init.d/$s" "$R/etc/runlevels/$level/$s"
  done
done
ls -l "$R/etc/runlevels"/* > "$OUT/services.txt"

echo "--- self checks"
for f in "$R/usr/bin/with-glibc" "$R/usr/bin/glibc-loader-check" "$R/etc/profile.d/20-glibc-isolation.sh"; do sh -n "$f"; done
bash -n "$(dirname "$0")/../build.sh" "$(dirname "$0")/build_rootfs.sh"
export R
python3 - <<'PY' > "$OUT/dependency_check.json"
import json, os, subprocess, re
R = os.path.abspath(os.environ['R'])
search = ["opt/glibc/lib", "opt/glibc/lib/ffmpeg", "opt/glibc/lib/hobot",
          "usr/lib", "usr/lib/hbmedia", "usr/lib/hbbpu",
          "usr/lib/aarch64-linux-gnu", "lib"]
avail = set()
for d in search:
    p = os.path.join(R, d)
    if os.path.isdir(p): avail |= set(os.listdir(p))
iso_dirs = ["opt/glibc/lib", "opt/glibc/lib/ffmpeg", "opt/glibc/lib/hobot"]
iso = set()
for d in iso_dirs:
    p = os.path.join(R, d)
    if os.path.isdir(p): iso |= set(os.listdir(p))
wrapper = open(os.path.join(R, 'usr/bin/with-glibc')).read()
path_dirs = re.search(r'--library-path\s+"([^"]+)"', wrapper).group(1).split(':')
musl_in_path = any(x in wrapper for x in ['/usr/lib', ':/lib', ' /lib'])
elfs, missing, iso_missing, all_needs = [], {}, {}, set()
for base, _, names in os.walk(R):
    for n in names:
        p = os.path.join(base, n)
        if os.path.islink(p) or n.endswith('.ko'): continue
        try:
            if open(p, 'rb').read(4) != b'\x7fELF': continue
        except OSError: continue
        d = subprocess.run(['readelf', '-dW', p], capture_output=True, text=True).stdout
        i = subprocess.run(['readelf', '-lW', p], capture_output=True, text=True).stdout
        # A glibc ELF is one whose interpreter is ld-linux or whose DT_NEEDED
        # contains libc.so.6.  Version-node strings alone are not reliable.
        if 'ld-linux-aarch64' not in i and 'libc.so.6' not in d: continue
        rel = os.path.relpath(p, R)
        elfs.append(rel)
        for need in re.findall(r'\(NEEDED\)\s+Shared library: \[([^\]]+)\]', d):
            all_needs.add(need)
            if need not in avail: missing.setdefault(need, []).append(rel)
            if need not in iso: iso_missing.setdefault(need, []).append(rel)
print(json.dumps({"glibc_elfs": len(elfs), "available_sonames": len(avail),
                  "missing": missing,
                  "glibc_path_dirs": path_dirs,
                  "musl_dir_in_glibc_path": musl_in_path,
                  "isolated_sonames": len(iso),
                  "unresolved_in_isolated_path": iso_missing,
                  "musl_loader": os.path.exists(os.path.join(R, 'lib/ld-musl-aarch64.so.1')),
                  "glibc_loader": os.path.exists(os.path.join(R, 'opt/glibc/lib/ld-linux-aarch64.so.1')),
                  "lib_glibc_override": os.path.exists(os.path.join(R, 'lib/ld-linux-aarch64.so.1'))}, indent=2))
PY
cat "$OUT/dependency_check.json"
echo "--- quality gate: dependency closure + loader isolation"
python3 - "$OUT/dependency_check.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
bad = []
if d.get("missing"): bad.append("missing SONAMEs: " + str(list(d["missing"])[:8]))
if d.get("unresolved_in_isolated_path"): bad.append("unresolved in isolated path")
if d.get("musl_dir_in_glibc_path"): bad.append("musl dir in glibc --library-path")
if not d.get("musl_loader") or not d.get("glibc_loader"): bad.append("loader missing")
if d.get("lib_glibc_override"): bad.append("glibc overwrote /lib")
if bad:
    print("FATAL quality gate:", "; ".join(bad)); sys.exit(3)
print("quality gate: PASS")
PY
echo "--- quality gate: official boot chain"
python3 "$(dirname "$0")/check_bootchain.py" "$R" "$OUT/bootchain_check.json"
find "$R" -type f -printf '%s %P\n' | sort > "$OUT/rootfs-manifest.txt"

echo "--- deliver boot/ + rootfs.tar.zst"
rm -rf "$OUT/boot"; cp -a "$R/boot" "$OUT/boot"
tar -C "$R" --sort=name --mtime="@${SOURCE_DATE_EPOCH:-1798675200}" \
  --owner=0 --group=0 --numeric-owner --zstd -cf "$OUT/rootfs.tar.zst" .
sha256sum "$OUT/rootfs.tar.zst" > "$OUT/rootfs.tar.zst.sha256"
ls -lh "$OUT"
