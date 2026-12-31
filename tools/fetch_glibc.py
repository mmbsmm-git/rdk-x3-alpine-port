#!/usr/bin/env python3
"""Build an isolated aarch64 glibc runtime from Ubuntu jammy arm64 packages.

Why: the official D-Robotics userspace media/display libraries (from the
official .deb set) require GLIBC_2.34 symbols and /lib/ld-linux-aarch64.so.1,
which musl cannot provide. The runtime is installed under /opt/glibc so the
Alpine /lib (musl) and apk are never touched.

Facts (versions, filenames) come from the Ubuntu ports Packages.gz index.
"""
import gzip
import hashlib
import json
import os
import re
import subprocess

PORTS = os.environ.get("UBUNTU_PORTS", "https://ports.ubuntu.com/ubuntu-ports")
DIST = "jammy-updates"
INDEX_URL = f"{PORTS}/dists/{DIST}/main/binary-arm64/Packages.gz"
WANTED = ["libc6", "libstdc++6", "libgcc-s1", "libcjson1", "libjsoncpp25", "zlib1g"]
OUT = "bsp/glibc"


def parse_index(raw):
    txt = gzip.decompress(raw).decode(errors="replace")
    out = []
    for b in txt.split("\n\n"):
        d = {}
        for line in b.splitlines():
            if ":" in line and not line.startswith((" ", "\t")):
                k, v = line.split(":", 1)
                d[k.strip()] = v.strip()
        if d.get("Package") and d.get("Filename"):
            out.append(d)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    subprocess.run(["curl", "-fsSL", "--retry", "4", "-m", "600", "-o", f"{OUT}/Packages.gz", INDEX_URL], check=True)
    entries = parse_index(open(f"{OUT}/Packages.gz", "rb").read())
    print(f"index entries: {len(entries)}", flush=True)
    manifest = []
    for name in WANTED:
        c = [e for e in entries if e["Package"] == name and e.get("Architecture") == "arm64"]
        if not c:
            print(f"NOT FOUND {name}", flush=True)
            continue
        e = sorted(c, key=lambda x: x.get("Version", ""))[-1]
        dest = os.path.join(OUT, os.path.basename(e["Filename"]))
        url = f"{PORTS}/{e['Filename']}"
        print(f"GET {name} {e['Version']} ({e.get('Size')} B)", flush=True)
        subprocess.run(["curl", "-fsSL", "--retry", "4", "-m", "600", "-o", dest, url], check=True)
        want = e.get("SHA256")
        got = hashlib.sha256(open(dest, "rb").read()).hexdigest()
        if not want or got != want:
            print(f"FATAL sha256 {name}: index={want} got={got}", flush=True)
            sys.exit(2)
        print(f"OK   {name} sha256={got}", flush=True)
        manifest.append({"package": name, "version": e["Version"], "file": dest, "url": url,
                         "sha256_index": want, "sha256_verified": True})
    with open(f"{OUT}/manifest.json", "w") as f:
        json.dump(manifest, f, indent=2)
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
