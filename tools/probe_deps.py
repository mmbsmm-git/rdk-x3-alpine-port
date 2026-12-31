#!/usr/bin/env python3
"""Locate the 6 missing SONAMEs. Facts only: download official packages,
unpack, and report which file/URL provides each library; also compute the
Ubuntu jammy arm64 FFmpeg runtime dependency closure from official indexes."""
import gzip, json, os, re, subprocess, sys

ARCHIVE = "http://archive.d-robotics.cc/ubuntu-rdk"
PORTS = "http://ports.ubuntu.com/ubuntu-ports"
TARGETS = ["libhbrt_bernoulli_aarch64.so", "libcnn_intf.so.1",
           "libavformat.so.58", "libavcodec.so.58", "libavutil.so.56", "libswresample.so.3"]
CANDIDATES = ["hobot-dnn", "hobot-spdev", "hobot-multimedia-dev",
              "hobot-multimedia-samples", "hobot-bpu-drivers", "hobot-sp-samples"]


def parse_packages(path):
    raw = gzip.decompress(open(path, 'rb').read()).decode(errors='replace') if path.endswith('.gz') else open(path, errors='replace').read()
    out = []
    for b in raw.split('\n\n'):
        d = {}
        for line in b.splitlines():
            if ":" in line and not line.startswith((' ', '\t')):
                k, v = line.split(':', 1); d[k.strip()] = v.strip()
        if d.get('Package'): out.append(d)
    return out


def curl(url, dest):
    subprocess.run(["curl", "-fsSL", "--retry", "3", "-m", "900", "-o", dest, url], check=True)


def main():
    os.makedirs("report/deps", exist_ok=True)
    os.makedirs("bsp/probe", exist_ok=True)
    idx = parse_packages("vendor/d-robotics/Packages")
    found = {}
    inspected = []
    for name in CANDIDATES:
        c = [e for e in idx if e['Package'] == name and e.get('Architecture', 'arm64') == 'arm64']
        if not c: continue
        e = sorted(c, key=lambda x: x.get('Version', ''))[-1]
        url = f"{ARCHIVE}/{e['Filename']}"
        deb = f"bsp/probe/{name}.deb"
        try:
            curl(url, deb)
        except Exception as ex:
            print("FAIL", name, ex); continue
        root = f"bsp/probe/{name}"
        os.makedirs(root, exist_ok=True)
        subprocess.run(["dpkg-deb", "-x", deb, root], check=True)
        sos = []
        for base, _, fs in os.walk(root):
            for f in fs:
                if '.so' in f: sos.append((f, os.path.join(base, f), os.path.getsize(os.path.join(base, f))))
        inspected.append({"package": name, "version": e['Version'], "url": url,
                          "so_files": len(sos), "names": sorted({s[0] for s in sos})})
        for t in TARGETS:
            hit = [s for s in sos if s[0] == t or s[0].startswith(t + '.')]
            if hit and t not in found:
                found[t] = {"provider": name, "version": e['Version'], "url": url,
                            "files": [h[1] for h in hit], "size": hit[0][2]}
        print(f"{name}: {len(sos)} .so files, hits={[t for t in TARGETS if any(s[0]==t for s in sos)]}", flush=True)
    with open("report/deps/provider_probe.json", "w") as f:
        json.dump({"targets": TARGETS, "found": found,
                   "not_found": [t for t in TARGETS if t not in found],
                   "inspected": inspected}, f, indent=2)
    print(json.dumps({"found": {k: v['provider'] for k, v in found.items()},
                      "not_found": [t for t in TARGETS if t not in found]}, indent=2), flush=True)

    # --- Ubuntu jammy FFmpeg dependency closure ---
    indexes = []
    for comp in ["main", "universe"]:
        for dist in ["jammy", "jammy-updates"]:
            u = f"{PORTS}/dists/{dist}/{comp}/binary-arm64/Packages.gz"
            p = f"bsp/probe/Packages-{dist}-{comp}.gz"
            try:
                curl(u, p); indexes.append(p)
            except Exception as ex:
                print("index fail", u, ex)
    entries = []
    for p in indexes: entries += parse_packages(p)
    byname = {}
    for e in entries:
        if e.get('Architecture') == 'arm64':
            byname.setdefault(e['Package'], e)
    print("ubuntu arm64 entries:", len(byname), flush=True)
    roots = ["libavcodec58", "libavformat58", "libavutil56", "libswresample3"]
    want, queue, log = [], list(roots), []
    while queue:
        n = queue.pop(0)
        if n in want: continue
        want.append(n)
        e = byname.get(n)
        if not e: log.append({"package": n, "status": "NOT IN INDEX"}); continue
        deps = re.findall(r'([a-z0-9][a-z0-9+.\-]+)(?::arm64)?(?:\s*\([^)]*\))?', e.get('Depends', ''))
        for d in deps:
            if d in byname and d not in want: queue.append(d)
    pkgs = [byname[n] for n in want if n in byname]
    total = sum(int(e.get('Size', 0)) for e in pkgs)
    with open("report/deps/ffmpeg_closure.json", "w") as f:
        json.dump({"roots": roots, "packages": [{"package": e['Package'], "version": e['Version'],
                    "size": int(e.get('Size', 0)), "filename": e['Filename']} for e in pkgs],
                   "count": len(pkgs), "total_deb_bytes": total, "log": log}, f, indent=2)
    print(f"ffmpeg closure: {len(pkgs)} packages, {total/1048576:.1f} MiB of .deb", flush=True)


if __name__ == "__main__":
    main()
