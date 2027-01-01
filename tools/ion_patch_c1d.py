#!/usr/bin/env python3
"""C1d: fix the last 3 errors found after the C1c shrinker port.
- ion_heap.c: the two container_of() calls were NOT replaced by c1c because
  the official file uses spaces, not tabs. Now replaced with a regex.
- ion_dummy_driver.c: linux/bootmem.h was removed in 7.3; the file already
  includes linux/memblock.h and uses no bootmem_* API (verified by scanning
  all 652 lines), so the stale include is simply dropped.
"""
import json, os, re

K = "bsp/linux-7.3"
H = K + "/drivers/staging/android/ion/ion_heap.c"
D = K + "/drivers/staging/android/ion/ion_dummy_driver.c"

def main():
    s = open(H).read()
    pat = re.compile(r'container_of\(shrinker,\s*struct ion_heap,\s*shrinker\);')
    n = len(pat.findall(s))
    s = pat.sub('shrinker->private_data;', s)
    open(H, 'w').write(s)

    d = open(D).read()
    m = d.count('#include <linux/bootmem.h>')
    d = d.replace('#include <linux/bootmem.h>',
                  '/* 7.3 removed linux/bootmem.h; this file already uses linux/memblock.h */')
    open(D, 'w').write(d)

    rep = {"stage": "C1d final cleanups",
           "ion_heap_container_of_replaced": n,
           "bootmem_include_removed": m,
           "evidence": [
               "v7.3 include/linux/shrinker.h: struct shrinker.private_data",
               "v7.3 has no include/linux/bootmem.h; linux/memblock.h exports memblock_reserve/alloc",
               "4.14 ion_dummy_driver.c uses alloc_pages_exact/free_pages_exact, no bootmem_* API"]}
    json.dump(rep, open("report/c1d_patches.json", "w"), indent=2)
    print(json.dumps(rep, indent=2))

if __name__ == '__main__':
    main()
