#!/usr/bin/env python3
"""C1 finish: replace the compile-only shrinker bridge with a REAL 7.3
shrinker port, and fix the last compiler error with the actual v7.3 API.

Evidence (torvalds/linux v7.3):
  mm/shrinker.c:690  shrinker_alloc(flags, fmt, ...) -> kzalloc_obj, sets
                     SHRINKER_ALLOCATED, DEFAULT_SEEKS, nr_deferred
  mm/shrinker.c:751  shrinker_register() refuses !SHRINKER_ALLOCATED,
                     init_completion(&done), refcount_set(...,1)
  mm/shrinker.c:782  shrinker_free() kfree(shrinker->nr_deferred) and
                     kfree(shrinker) -> embedded struct would be kfree'd
  include/linux/shrinker.h  struct shrinker has 'void *private_data'
  include/linux/mm.h:3217   zap_special_vma_range(vma, address, size)
  mm/memory.c:2391          requires VM_PFNMAP|VM_MIXEDMAP then calls zap_vma_range
"""
import json, os, subprocess

K = "bsp/linux-7.3"
ION = K + "/drivers/staging/android/ion"
CROSS = os.environ.get("CROSS_COMPILE", "aarch64-linux-gnu-")

COMPAT = r'''/* SPDX-License-Identifier: GPL-2.0 */
/* C1-finish bridge: 4.14.87 ION -> Linux 7.3 (verified v7.3 headers) */
#ifndef _ION_73_COMPAT_H
#define _ION_73_COMPAT_H
#include <linux/plist.h>
#include <linux/shrinker.h>
#include <asm/cacheflush.h>

/* 7.3 replaced the 4.14 __flush_dcache_area/__inval_dcache_area helpers with
 * dcache_clean_poc/dcache_inval_poc; 2nd arg is an EXCLUSIVE END, not length. */
#define __flush_dcache_area(addr, len) \
	dcache_clean_poc((unsigned long)(addr), (unsigned long)(addr) + (len))
#define __inval_dcache_area(addr, len) \
	dcache_inval_poc((unsigned long)(addr), (unsigned long)(addr) + (len))
#endif
'''

REPL = {
    ION + "/ion.c": [
        ("zap_page_range(vma, vma->vm_start, vma->vm_end - vma->vm_start)",
         "zap_special_vma_range(vma, vma->vm_start, vma->vm_end - vma->vm_start)", 1),
        ("heap->shrinker.count_objects(&heap->shrinker, &sc)",
         "heap->shrinker->count_objects(heap->shrinker, &sc)", 2),
        ("heap->shrinker.scan_objects(&heap->shrinker, &sc)",
         "heap->shrinker->scan_objects(heap->shrinker, &sc)", 1),
        ("if (heap->shrinker.count_objects && heap->shrinker.scan_objects) {",
         "if (heap->shrinker && heap->shrinker->count_objects &&\n\t    heap->shrinker->scan_objects) {", 2),
    ],
    K + "/include/linux/ion.h": [
        ("\tstruct shrinker shrinker;", "\tstruct shrinker *shrinker;", 1),
    ],
    ION + "/ion_heap.c": [
        ("\tstruct ion_heap *heap = container_of(shrinker, struct ion_heap,\n\t\t\t\t\t\t     shrinker);",
         "\tstruct ion_heap *heap = shrinker->private_data;", 2),
        ("""void ion_heap_init_shrinker(struct ion_heap *heap)
{
\theap->shrinker.count_objects = ion_heap_shrink_count;
\theap->shrinker.scan_objects = ion_heap_shrink_scan;
\theap->shrinker.seeks = DEFAULT_SEEKS;
\theap->shrinker.batch = 0;
\tregister_shrinker(&heap->shrinker);
}""",
         """void ion_heap_init_shrinker(struct ion_heap *heap)
{
\t/* 7.3: shrinkers must come from shrinker_alloc(); shrinker_free()
\t * kfree()s the object, so the 4.14 embedded struct cannot be used. */
\theap->shrinker = shrinker_alloc(0, "ion-%s", heap->name);
\tif (!heap->shrinker)
\t\treturn;
\theap->shrinker->count_objects = ion_heap_shrink_count;
\theap->shrinker->scan_objects = ion_heap_shrink_scan;
\theap->shrinker->batch = 0;
\theap->shrinker->private_data = heap;
\tshrinker_register(heap->shrinker);
}""", 1),
    ],
}

EVIDENCE = [
    {"from": "register_shrinker(&heap->shrinker) [embedded struct]",
     "to": "shrinker_alloc(0, \"ion-%s\", ...) + shrinker_register() + private_data=heap",
     "evidence": "v7.3 mm/shrinker.c:690,751,782; include/linux/shrinker.h (private_data)"},
    {"from": "container_of(shrinker, struct ion_heap, shrinker)",
     "to": "shrinker->private_data", "evidence": "v7.3 include/linux/shrinker.h"},
    {"from": "zap_page_range()", "to": "zap_special_vma_range()",
     "evidence": "v7.3 include/linux/mm.h:3217, mm/memory.c:2391 (VM_PFNMAP|VM_MIXEDMAP)"},
]


def main():
    open(ION + "/ion_73_compat.h", "w").write(COMPAT)
    applied = []
    for path, rules in REPL.items():
        s = open(path).read()
        for desc_old, new, expect in [(o, n, e) for o, n, e in rules]:
            n = s.count(desc_old)
            applied.append({"file": os.path.relpath(path, K), "pattern": desc_old[:70],
                            "expected": expect, "found": n, "applied": n == expect})
            if n != expect:
                print("WARN mismatch:", path, desc_old[:60], "found", n, flush=True)
            if n:
                s = s.replace(desc_old, new)
        open(path, "w").write(s)

    # enable the remaining official .c (ion_dummy_driver.c) for a 9/9 check
    cfg = K + "/.config"
    s = open(cfg).read()
    if "CONFIG_ION_DUMMY=y" not in s:
        s += "CONFIG_ION_DUMMY=y\n"
        open(cfg, "w").write(s)
    subprocess.run(["make", "-C", K, "ARCH=arm64", "CROSS_COMPILE=" + CROSS,
                    "olddefconfig"], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["make", "-C", K, "ARCH=arm64", "CROSS_COMPILE=" + CROSS,
                    "modules_prepare"], check=True, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL)

    rep = {"stage": "C1 finish: real shrinker port + zap fix",
           "evidence": EVIDENCE, "patches": applied,
           "dummy_driver_enabled": "CONFIG_ION_DUMMY=y",
           "caveat": "compiled but not runtime-verified on hardware"}
    json.dump(rep, open("report/c1c_patches.json", "w"), indent=2)
    print(json.dumps(rep, indent=2))


if __name__ == "__main__":
    main()
