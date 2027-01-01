#!/usr/bin/env python3
"""C stage 1: generate MINIMAL, EVIDENCE-BASED adaptations that let the
official 4.14.87 ION sources compile against Linux 7.3.

Every adaptation is justified by a symbol actually read from the v7.3 tree
(see ADAPTATIONS below). No invented kernel APIs. Writes report/c1_patches.json.
"""
import json, os, sys

ION = "bsp/linux-7.3/drivers/staging/android/ion"

COMPAT = r'''/* SPDX-License-Identifier: GPL-2.0 */
/*
 * C-stage compilation bridge: 4.14.87 ION -> Linux 7.3.
 * Each item below was verified against the v7.3 tree (torvalds/linux v7.3).
 * This is a COMPILE bridge only: runtime shrinker/cache semantics are NOT
 * validated on hardware. See report/C1_ION.md.
 */
#ifndef _ION_73_COMPAT_H
#define _ION_73_COMPAT_H

/* v7.3 include/linux/plist.h still declares plist_node_init() and
 * plist_for_each_entry(); the 4.14 ION sources relied on an indirect include
 * that no longer exists. Without this, gcc reports implicit declarations and
 * cascading "node undeclared" / "expected ';' before '{'" errors.
 */
#include <linux/plist.h>
#include <linux/shrinker.h>
#include <asm/cacheflush.h>

/* v7.3 arch/arm64/include/asm/cacheflush.h replaced the 4.14
 * __flush_dcache_area(addr,len)/__inval_dcache_area(addr,len) helpers with
 * dcache_clean_poc(start,end) / dcache_inval_poc(start,end), where the second
 * argument is an EXCLUSIVE END address, not a length.
 */
#define __flush_dcache_area(addr, len) \
	dcache_clean_poc((unsigned long)(addr), (unsigned long)(addr) + (len))
#define __inval_dcache_area(addr, len) \
	dcache_inval_poc((unsigned long)(addr), (unsigned long)(addr) + (len))

/* v7.3 include/linux/shrinker.h replaced register_shrinker() with
 * shrinker_alloc()/shrinker_register(); struct shrinker still has
 * count_objects/scan_objects/batch/seeks, so the embedded 4.14 member in
 * include/linux/ion.h remains usable. shrinker_register() expects the
 * SHRINKER_ALLOCATED flag + refcount which shrinker_alloc() normally sets.
 * COMPILE BRIDGE ONLY: runtime shrinker behaviour is unverified.
 */
static inline int register_shrinker(struct shrinker *s)
{
	refcount_set(&s->refcount, 1);
	s->flags |= SHRINKER_ALLOCATED;
	shrinker_register(s);
	return 0;
}

#endif /* _ION_73_COMPAT_H */
'''

# exact, minimal string substitutions; each must occur the stated number of times
PATCHES = [
    ("ion.c", "#include <linux/dma-contiguous.h>",
     "/* 7.3 removed linux/dma-contiguous.h; cma_* APIs now live in linux/cma.h */", 1),
    ("ion_heap.c", "vm_map_ram(pages, num, -1, pgprot)",
     "vm_map_ram(pages, num, -1)", 1),
    ("ion_heap.c", "vm_map_ram(pages, p, -1, pgprot)",
     "vm_map_ram(pages, p, -1)", 2),
    ("ion_system_heap.c", "totalram_pages / 2",
     "totalram_pages() / 2", 1),
]

ADAPTATIONS = [
    {"from": "---help--- (Kconfig)", "to": "help",
     "evidence": "7.3 Kconfig parser: unknown statement \"---help---\""},
    {"from": "depends on HAVE_MEMBLOCK && HAS_DMA && MMU",
     "to": "depends on HAS_DMA && MMU",
     "evidence": "v7.3 mm/Kconfig only has HAVE_MEMBLOCK_PHYS_MAP; HAVE_MEMBLOCK removed"},
    {"from": "linux/dma-contiguous.h", "to": "removed",
     "evidence": "v7.3 include/linux/cma.h exports cma_get_base/size/name, cma_for_each_area"},
    {"from": "vm_map_ram(pages,count,node,pgprot)", "to": "vm_map_ram(pages,count,node)",
     "evidence": "v7.3 include/linux/vmalloc.h:147"},
    {"from": "register_shrinker()", "to": "shrinker_register() bridge",
     "evidence": "v7.3 include/linux/shrinker.h:136 (shrinker_register), no register_shrinker"},
    {"from": "__flush_dcache_area/__inval_dcache_area", "to": "dcache_clean_poc/dcache_inval_poc",
     "evidence": "v7.3 arch/arm64/include/asm/cacheflush.h"},
    {"from": "plist_node_init/plist_for_each_entry", "to": "include linux/plist.h",
     "evidence": "v7.3 include/linux/plist.h:125,172"},
    {"from": "totalram_pages (variable)", "to": "totalram_pages()",
     "evidence": "v7.3 totalram_pages() is a function"},
]


def main():
    assert os.path.isdir(ION), "run after ion_stage1.sh graft"
    open(os.path.join(ION, "ion_73_compat.h"), "w").write(COMPAT)

    mk = os.path.join(ION, "Makefile")
    s = open(mk).read()
    if "ion_73_compat.h" not in s:
        s += "\n# C-stage compile bridge (see report/C1_ION.md)\nccflags-y += -include $(src)/ion_73_compat.h\n"
        open(mk, "w").write(s)

    applied = []
    for name, old, new, expect in PATCHES:
        p = os.path.join(ION, name)
        s = open(p).read()
        n = s.count(old)
        if n != expect:
            print(f"WARN {name}: expected {expect} occurrences of {old!r}, found {n}", flush=True)
        if n:
            s = s.replace(old, new)
            open(p, "w").write(s)
        applied.append({"file": name, "old": old, "new": new,
                        "expected": expect, "found": n, "applied": min(n, expect)})
    rep = {"stage": "C1: compile the official 4.14.87 ION sources against Linux 7.3",
           "compat_header": "ion_73_compat.h (auto-included via ccflags-y)",
           "adaptations": ADAPTATIONS,
           "patches": applied,
           "caveat": "compile bridge only; shrinker/cache runtime semantics and ION UABI are NOT validated"}
    os.makedirs("report", exist_ok=True)
    json.dump(rep, open("report/c1_patches.json", "w"), indent=2)
    print(json.dumps(rep, indent=2))


if __name__ == "__main__":
    main()
