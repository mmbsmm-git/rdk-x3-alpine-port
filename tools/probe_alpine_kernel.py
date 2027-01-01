#!/usr/bin/env python3
"""Probe the OFFICIAL Alpine aarch64 linux-lts package (no speculation).

Downloads the exact .apk recorded in the vendored APKINDEX, unpacks it, and
reports kernel version, config, shipped dtbs, modules and whether ANY hobot /
X3 board-specific driver exists. Output goes to report/alpine_kernel_probe.json.
"""
import gzip, json, os, re, subprocess, sys

CDN = "https://dl-cdn.alpinelinux.org/alpine/v3.25/main"
OUT = "report/alpine_kernel_probe.json"


def parse_index(path):
    # vendored index is a .tar.gz containing a single APKINDEX file
    tmp = "bsp/akprobe/index"
    os.makedirs(tmp, exist_ok=True)
    subprocess.run(["tar", "-xzf", path, "-C", tmp, "APKINDEX"], check=True)
    raw = open(os.path.join(tmp, "APKINDEX"), errors='replace').read()
    out = []
    for b in raw.split('\n\n'):
        d = {}
        for line in b.splitlines():
            if ':' in line and not line.startswith((' ', '\t')):
                k, v = line.split(':', 1); d[k.strip()] = v.strip()
        if d.get('P'): out.append(d)
    return out


def main():
    os.makedirs("bsp/akprobe", exist_ok=True)
    idx = parse_index("vendor/index/APKINDEX-main.tar.gz")
    e = next(x for x in idx if x['P'] == 'linux-lts' and x.get('A') == 'aarch64')
    name = f"linux-lts-{e['V']}.apk"
    url = f"{CDN}/aarch64/{name}"
    deb = "bsp/akprobe/" + name
    print("GET", url, "size", e.get('S'), flush=True)
    subprocess.run(["curl", "-fsSL", "--retry", "4", "-m", "900", "-o", deb, url], check=True)
    root = "bsp/akprobe/unpack"
    os.makedirs(root, exist_ok=True)
    subprocess.run(["tar", "-xzf", deb, "-C", root], check=True)
    files = []
    for base, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(base, f)
            files.append({"path": os.path.relpath(p, root),
                          "size": os.lstat(p).st_size,
                          "link": os.path.islink(p)})

    conf = next((f for f in files if f['path'].endswith('config-lts') or '/config' in f['path']), None)
    cfg = {}
    hobot_keys = []
    if conf:
        txt = open(os.path.join(root, conf['path']), errors='replace').read()
        for line in txt.splitlines():
            m = re.match(r'^(CONFIG_[A-Z0-9_]+)=(.*)$', line)
            if m: cfg[m.group(1)] = m.group(2)
        hobot_keys = sorted(k for k in cfg if any(x in k for x in
            ('HOBOT', 'XJ3', 'ION_CARVEOUT', 'FB_ARMCLCD', 'VIDEO_HOBOT', 'SERIAL_HOBOT', 'MIPI_CSI')))

    dtbs = [f['path'] for f in files if f['path'].endswith('.dtb')]
    mods = [f['path'] for f in files if f['path'].endswith('.ko') or f['path'].endswith('.ko.zst') or f['path'].endswith('.ko.gz')]
    vmlinuz = [f['path'] for f in files if 'vmlinuz' in f['path'] or f['path'].endswith('/Image')]
    hobot_files = [f['path'] for f in files if 'hobot' in f['path'].lower() or 'xj3' in f['path'].lower()]

    report = {
        "source": url,
        "package": e['P'], "alpine_version": e['V'], "architecture": e.get('A'),
        "apk_size_bytes": int(e.get('S', 0)),
        "file_count": len(files),
        "config_file": conf['path'] if conf else None,
        "config_keys": len(cfg),
        "hobot_related_config_keys": hobot_keys,
        "sample_arm64_config": {k: cfg[k] for k in
            ('CONFIG_ARM64', 'CONFIG_DRM', 'CONFIG_FB', 'CONFIG_CMA', 'CONFIG_ION', 'CONFIG_MODULES', 'CONFIG_OF') if k in cfg},
        "dtb_count": len(dtbs), "dtbs": dtbs[:20],
        "module_count": len(mods), "sample_modules": mods[:15],
        "kernel_images": vmlinuz,
        "hobot_named_files": hobot_files[:20],
        "verdict": ("no board-specific hobot/X3 content in this official Alpine kernel package"
                    if not hobot_keys and not hobot_files and not dtbs else "see fields"),
    }
    os.makedirs("report", exist_ok=True)
    json.dump(report, open(OUT, 'w'), indent=2)
    print(json.dumps(report, indent=2), flush=True)


if __name__ == "__main__":
    main()
