#!/usr/bin/env python3
"""C1b: second iteration, targeting the 12 remaining errors ALL in ion.c.
Every mapping is verified against torvalds/linux v7.3 headers. The single
zap_page_range() error is deliberately LEFT UNFIXED: 7.3 removed the API and
no equivalent exported helper exists (verified in mm/memory.c), so bridging it
would mean inventing an API. It is reported as a real functional gap.
"""
import json, os

P = "bsp/linux-7.3/drivers/staging/android/ion/ion.c"

OLD_FAULT = """static int ion_vm_fault(struct vm_fault *vmf)
{
\tstruct ion_buffer *buffer = vmf->vma->vm_private_data;
\tunsigned long pfn;
\tint ret;

\tmutex_lock(&buffer->lock);
\tion_buffer_page_dirty(buffer->pages + vmf->pgoff);
\tBUG_ON(!buffer->pages || !buffer->pages[vmf->pgoff]);

\tpfn = page_to_pfn(ion_buffer_page(buffer->pages[vmf->pgoff]));
\tret = vm_insert_pfn(vmf->vma, (unsigned long)vmf->address, pfn);
\tmutex_unlock(&buffer->lock);

\tif (ret == 0 || ret == -EBUSY)
\t\treturn VM_FAULT_NOPAGE;
\tif (ret == -ENOMEM)
\t\treturn VM_FAULT_OOM;

\treturn VM_FAULT_SIGBUS;
}"""

NEW_FAULT = """/* 7.3: .fault must return vm_fault_t; vm_insert_pfn() was replaced by
 * vmf_insert_pfn() (include/linux/mm.h:4784), which returns vm_fault_t. */
static vm_fault_t ion_vm_fault(struct vm_fault *vmf)
{
\tstruct ion_buffer *buffer = vmf->vma->vm_private_data;
\tunsigned long pfn;

\tmutex_lock(&buffer->lock);
\tion_buffer_page_dirty(buffer->pages + vmf->pgoff);
\tBUG_ON(!buffer->pages || !buffer->pages[vmf->pgoff]);

\tpfn = page_to_pfn(ion_buffer_page(buffer->pages[vmf->pgoff]));
\tmutex_unlock(&buffer->lock);

\treturn vmf_insert_pfn(vmf->vma, (unsigned long)vmf->address, pfn);
}"""

NEW_VMAP = """/* 7.3 dma_buf_ops: map_atomic/unmap_atomic/map/unmap were replaced by
 * vmap/vunmap using struct iosys_map (include/linux/dma-buf.h).
 * iosys_map_set_vaddr() is in include/linux/iosys-map.h. */
static int ion_dma_buf_vmap(struct dma_buf *dmabuf, struct iosys_map *map)
{
\tvoid *vaddr = ion_dma_buf_kmap(dmabuf, 0);

\tif (IS_ERR(vaddr))
\t\treturn PTR_ERR(vaddr);
\tiosys_map_set_vaddr(map, vaddr);
\treturn 0;
}

static void ion_dma_buf_vunmap(struct dma_buf *dmabuf, struct iosys_map *map)
{
\tion_dma_buf_kunmap(dmabuf, 0, map->vaddr);
}

"""

REPL = [
    ("fault callback -> vm_fault_t + vmf_insert_pfn", OLD_FAULT, NEW_FAULT, 1),
    ("vm_flags assignment -> vm_flags_set()",
     "\t\tvma->vm_flags |= VM_IO | VM_PFNMAP | VM_DONTEXPAND |\n\t\t\t\t\t\t\tVM_DONTDUMP;",
     "\t\tvm_flags_set(vma, vma->vm_flags | VM_IO | VM_PFNMAP |\n\t\t\t\t\t\tVM_DONTEXPAND | VM_DONTDUMP);", 1),
    ("insert vmap/vunmap adapters",
     "static const struct dma_buf_ops dma_buf_ops = {",
     NEW_VMAP + "static const struct dma_buf_ops dma_buf_ops = {", 1),
    ("dma_buf_ops old map fields -> vmap/vunmap",
     "\t.map_atomic = ion_dma_buf_kmap,\n\t.unmap_atomic = ion_dma_buf_kunmap,\n\t.map = ion_dma_buf_kmap,\n\t.unmap = ion_dma_buf_kunmap,",
     "\t.vmap = ion_dma_buf_vmap,\n\t.vunmap = ion_dma_buf_vunmap,", 1),
    ("memblock_alloc_base -> memblock_phys_alloc",
     "\t\t\tpaddr = memblock_alloc_base(data->heaps[i].size,\n\t\t\t\t\t\t    data->heaps[i].align,\n\t\t\t\t\t\t    MEMBLOCK_ALLOC_ANYWHERE);",
     "\t\t\tpaddr = memblock_phys_alloc(data->heaps[i].size,\n\t\t\t\t\t\t    data->heaps[i].align);", 1),
]

EVIDENCE = [
    {"issue": ".fault int -> vm_fault_t", "fix": "vm_fault_t + vmf_insert_pfn",
     "evidence": "v7.3 include/linux/mm.h:4784 vmf_insert_pfn(...)"},
    {"issue": "vm_insert_pfn removed", "fix": "vmf_insert_pfn",
     "evidence": "v7.3 include/linux/mm.h:4784"},
    {"issue": "vma->vm_flags read-only", "fix": "vm_flags_set()",
     "evidence": "v7.3 include/linux/mm.h:1038"},
    {"issue": "dma_buf_ops.map_atomic/unmap_atomic/map/unmap removed",
     "fix": ".vmap/.vunmap + iosys_map adapters",
     "evidence": "v7.3 include/linux/dma-buf.h (int (*vmap)(struct dma_buf *, struct iosys_map *)); include/linux/iosys-map.h iosys_map_set_vaddr()"},
    {"issue": "memblock_alloc_base removed", "fix": "memblock_phys_alloc",
     "evidence": "v7.3 include/linux/memblock.h:409 (wraps memblock_phys_alloc_range(size, align, 0, MEMBLOCK_ALLOC_ANYWHERE))"},
    {"issue": "zap_page_range removed", "fix": "NOT FIXED (real functional gap)",
     "evidence": "v7.3 include/linux/mm.h and mm/memory.c contain no zap_page_range/zap_vma_ptes/zap_page_range_single; requires 7.3 mmu_gather rewrite"},
]


def main():
    s = open(P).read()
    out = []
    for desc, old, new, expect in REPL:
        n = s.count(old)
        out.append({"desc": desc, "expected": expect, "found": n, "applied": n == expect})
        if n == expect:
            s = s.replace(old, new)
        else:
            print("WARN: pattern count mismatch:", desc, "found", n, flush=True)
    open(P, "w").write(s)
    rep = {"stage": "C1b ion.c adaptations", "evidence": EVIDENCE, "patches": out,
           "deliberately_unfixed": ["zap_page_range() at ion.c:1387"],
           "caveat": "compile-level only; runtime dma-buf/mmap/memblock semantics unverified"}
    json.dump(rep, open("report/c1b_patches.json", "w"), indent=2)
    print(json.dumps(rep, indent=2))


if __name__ == "__main__":
    main()
