#!/usr/bin/env python3
"""Fetch D-Robotics official .deb packages listed in the official Packages index.

Facts come exclusively from vendor/d-robotics/Packages, which was copied from
http://archive.d-robotics.cc/ubuntu-rdk/dists/jammy/main/binary-arm64/Packages
on a GitHub Actions runner. Every download is verified against the MD5sum
field of that same index.
"""
import hashlib
import json
import os
import subprocess
import sys

ARCHIVE = os.environ.get("RDK_ARCHIVE_URL", "https://archive.d-robotics.cc/ubuntu-rdk")
INDEX = "vendor/d-robotics/Packages"
OUT = "bsp/debs"

# Only board-level / graphics / media / boot packages. No desktop, no browser.
WANTED = [
    "hobot-boot",
    "hobot-dtb",
    "hobot-display",
    "hobot-multimedia",
    "hobot-multimedia-dev",
    "hobot-bpu-drivers",
    "hobot-wifi",
    "hobot-utils",
    "hobot-configs",
    "hobot-miniboot",
    "hobot-kernel-headers",
]


def parse_index(path):
    blocks = open(path, errors="replace").read().split("\n\n")
    out = []
    for b in blocks:
        d = {}
        for line in b.splitlines():
            if ":" in line and not line.startswith((" ", "\t")):
                k, v = line.split(":", 1)
                d[k.strip()] = v.strip()
        if d.get("Package") and d.get("Filename"):
            out.append(d)
    return out


def pick_latest(entries, name):
    c = [e for e in entries if e["Package"] == name and e.get("Architecture") == "arm64"]
    if not c:
        return None
    return sorted(c, key=lambda e: e.get("Version", ""))[-1]


def curl(url, dest):
    subprocess.run(
        ["curl", "-fsSL", "--retry", "4", "--retry-delay", "2",
         "--connect-timeout", "15", "-m", "900", "-o", dest, url],
        check=True,
    )


def main():
    os.makedirs(OUT, exist_ok=True)
    entries = parse_index(INDEX)
    print(f"index entries: {len(entries)}", flush=True)
    manifest = []
    for name in WANTED:
        e = pick_latest(entries, name)
        if not e:
            print(f"SKIP {name}: not found in index", flush=True)
            continue
        # keep the small (9 MB) kernel-headers build instead of the 93 MB one
        if name == "hobot-kernel-headers":
            small = [x for x in entries if x["Package"] == name and x.get("Size", "9999999999") and int(x.get("Size", 0)) < 20000000]
            if small:
                e = sorted(small, key=lambda x: x.get("Version", ""))[-1]
        dest = os.path.join(OUT, os.path.basename(e["Filename"]))
        url = f"{ARCHIVE}/{e['Filename']}"
        want = e.get("SHA256")
        if not want:
            print(f"FATAL: no SHA256 in official index for {name}", flush=True)
            sys.exit(2)
        if os.path.exists(dest):
            got = hashlib.sha256(open(dest, "rb").read()).hexdigest()
            if got == want:
                print(f"CACHED {dest}", flush=True)
                manifest.append({**e, "url": url, "file": dest})
                continue
            os.remove(dest)
        print(f"GET {name} {e['Version']} ({e.get('Size')} B) {url}", flush=True)
        try:
            curl(url, dest)
        except subprocess.CalledProcessError as ex:
            print(f"FATAL download {name}: {ex}", flush=True)
            sys.exit(2)
        got = hashlib.sha256(open(dest, "rb").read()).hexdigest()
        if got != want:
            print(f"FATAL sha256 {name}: expected {want} got {got}", flush=True)
            os.remove(dest)
            sys.exit(2)
        print(f"OK   {dest} sha256={got}", flush=True)
        manifest.append({**e, "url": url, "file": dest})
    with open(os.path.join(OUT, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"downloaded {len(manifest)} packages", flush=True)


if __name__ == "__main__":
    main()
