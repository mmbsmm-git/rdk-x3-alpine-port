#!/usr/bin/env python3
"""C1e: last compiler error, in the OPTIONAL dummy test driver only.

4.14 ion_dummy_driver.c calls __flush_dcache_all() via smp_call_function_single
for ION_CACHE_FLUSH_ALL. v7.3 arch/arm64/include/asm/cacheflush.h has neither
__flush_dcache_all nor flush_cache_all; include/asm-generic/cacheflush.h defines
flush_cache_all() as an EMPTY inline. Replacing it makes the tree compile but
this test-only ioctl becomes a no-op on arm64 -> explicitly recorded as a
functional downgrade, NOT claimed as compatible.
"""
import json

P = "bsp/linux-7.3/drivers/staging/android/ion/ion_dummy_driver.c"

def main():
    s = open(P).read()
    old = "(smp_call_func_t)__flush_dcache_all"
    n = s.count(old)
    s = s.replace(old, "(smp_call_func_t)flush_cache_all")
    open(P, 'w').write(s)
    rep = {"stage": "C1e final error", "replaced_occurrences": n,
           "from": "__flush_dcache_all", "to": "flush_cache_all",
           "evidence": "v7.3 arch/arm64/include/asm/cacheflush.h has neither; "
                       "include/asm-generic/cacheflush.h:20-23 defines flush_cache_all() as empty inline",
           "functional_downgrade": "ION_CACHE_FLUSH_ALL in CONFIG_ION_DUMMY test driver becomes a no-op on arm64; "
                                   "core ION heaps/ioctl unaffected; requires real-hardware review"}
    json.dump(rep, open("report/c1e_patches.json", "w"), indent=2)
    print(json.dumps(rep, indent=2))

if __name__ == '__main__':
    main()
