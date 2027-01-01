#!/usr/bin/env python3
"""C2 wiring: attach the official 4.14.87 hobot sub-trees to a Linux 7.3 tree.

Only Kconfig/Makefile wiring + an ARCH_HOBOT compat shim; official C sources
are copied verbatim. Every CONFIG_ name used is read from the official 4.14.87
Kconfig files, not invented.
"""
import json, os, shutil, subprocess

O = "bsp/kernel-4.14"
K = "bsp/linux-7.3"

DIRS = [
    "drivers/soc/hobot", "drivers/media/platform/hobot",
    "drivers/clk/hobot", "drivers/pinctrl/hobot",
    "sound/soc/hobot", "drivers/net/ethernet/hobot",
    "include/soc/hobot", "arch/arm64/boot/dts/hobot",
    "drivers/md/hobot",
]
# parent Kconfig -> official Kconfig path ; parent Makefile -> CONFIG symbol
WIRE = [
    ("drivers/soc/Kconfig", "drivers/soc/hobot/Kconfig", "HOBOT_SOC_DRIVERS", "drivers/soc/Makefile"),
    ("drivers/media/platform/Kconfig", "drivers/media/platform/hobot/Kconfig", "HOBOT_VIO", "drivers/media/platform/Makefile"),
    ("drivers/clk/Kconfig", "drivers/clk/hobot/Kconfig", "HOBOT_COMMON_CLK", "drivers/clk/Makefile"),
    ("drivers/pinctrl/Kconfig", "drivers/pinctrl/hobot/Kconfig", "PINCTRL_HOBOT_X2", "drivers/pinctrl/Makefile"),
    ("sound/soc/Kconfig", "sound/soc/hobot/Kconfig", "HOBOT_AUDIO", "sound/soc/Makefile"),
    ("drivers/net/ethernet/Kconfig", "drivers/net/ethernet/hobot/Kconfig", "NET_VENDOR_HOBOT", "drivers/net/ethernet/Makefile"),
]


def insert_before_last_guard(path, line):
    """Insert before the final endmenu/endif so `source` stays in scope."""
    s = open(path).read()
    if line in s:
        return False
    L = s.splitlines(keepends=True)
    idx = None
    for i in range(len(L) - 1, -1, -1):
        t = L[i].strip()
        if t.startswith(("endmenu", "endif")):
            idx = i
            break
    if idx is None:
        L.append(line + "\n")
    else:
        L.insert(idx, line + "\n")
    open(path, "w").writelines(L)
    return True


def main():
    os.makedirs("report", exist_ok=True)
    copied = []
    for d in DIRS:
        src, dst = os.path.join(O, d), os.path.join(K, d)
        if os.path.isdir(src):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if os.path.exists(dst): shutil.rmtree(dst)
            shutil.copytree(src, dst)
            n = sum(len(fs) for _, _, fs in os.walk(dst))
            copied.append({"dir": d, "files": n})

    kcfg_fixed = []
    for base, _, fs in os.walk(K):
        for f in fs:
            if f != "Kconfig": continue
            p = os.path.join(base, f)
            s = open(p, errors='replace').read()
            if "---help---" in s:
                n = s.count("---help---")
                open(p, "w").write(s.replace("---help---", "help"))
                kcfg_fixed.append({"file": os.path.relpath(p, K), "count": n})

    # ARCH_HOBOT is defined by the 4.14 BSP arch tree; 7.3 arm64 has no such
    # symbol. Provide an explicit compat shim so official Kconfig dependencies
    # resolve. Documented, not hidden.
    shim = K + "/arch/arm64/Kconfig"
    s = open(shim).read()
    if "config ARCH_HOBOT" not in s:
        s += ("\n# C2 compat shim: D-Robotics 4.14.87 BSP Kconfigs depend on\n"
              "# ARCH_HOBOT (defined in their arch/arm64/Kconfig). 7.3 has no\n"
              "# such symbol; provided here so official driver Kconfigs resolve.\n"
              "config ARCH_HOBOT\n\tbool\n\tdefault y if ARM64\n")
        open(shim, "w").write(s)

    wired = []
    for kcfg, subkcfg, sym, mk in WIRE:
        a = insert_before_last_guard(os.path.join(K, kcfg), f'source "{subkcfg}"')
        mp = os.path.join(K, mk)
        s = open(mp).read()
        line = f"obj-$(CONFIG_{sym})\t+= {os.path.basename(os.path.dirname(subkcfg))}/"
        # for soc/media the subdir is 'hobot' under the parent
        line = f"obj-$(CONFIG_{sym})\t+= hobot/"
        b = line not in s
        if b:
            open(mp, "a").write("\n# C2: official 4.14.87 hobot BSP\n" + line + "\n")
        wired.append({"parent_kconfig": kcfg, "source": subkcfg,
                      "config_symbol": sym, "makefile": mk,
                      "kconfig_inserted": a, "makefile_inserted": b})

    rep = {"stage": "C2 wiring: official hobot BSP sub-trees -> Linux 7.3",
           "copied": copied, "kconfig_obsolete_keyword_fixed": kcfg_fixed,
           "arch_hobot_shim": "arch/arm64/Kconfig: config ARCH_HOBOT / bool / default y if ARM64",
           "wiring": wired,
           "caveat": "wiring only; no official C source was modified"}
    json.dump(rep, open("report/c2_wiring.json", "w"), indent=2)
    print(json.dumps(rep, indent=2))


if __name__ == "__main__":
    main()
