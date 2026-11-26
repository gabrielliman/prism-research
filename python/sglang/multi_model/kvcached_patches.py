"""Prism's fixes to kvcached (prism/shm branch) under memory pressure, applied at run time.

kvcached maps KV pages with CHECK_DRV, which calls abort() when cuMemCreate/cuMemMap/cuMemSetAccess fail:
a page map that does not fit kills the whole engine process, and Prism keeps routing requests to it. The
map is preceded only by a free-memory snapshot (available_size), taken independently by every engine on
the GPU, so two engines can count the same free memory. These patches replace kvcached's Python
allocation paths so that a page is mapped only after checking, under the GPU's memory arbiter lock
(memory_arbiter.py), that it fits:

  PageAllocator.alloc_page      page does not fit -> page back to the free list, KVMemoryUnavailable
  PageAllocator._prealloc_worker  pre-mapping of reserved pages skips what does not fit
  KVCacheManager.alloc          KVMemoryUnavailable -> blocks taken by this call are freed, returns None
                                (what kvcached already returns when available_size is too small)
  KVCacheManager._physical_free_size  free memory minus pending activation reservations (arbiter)

Applied by the worker pool model runner before its first KV pool (apply(gpu_id)), only with
PRISM_MEMORY_ARBITER=1 (off by default). Only D105 below is on by default; kvcached runs exactly as published only
with PRISM_KV_RESERVED_PAGES=0 and the arbiter and KV hold off.

D85, PRISM_KV_HOLD=file with the arbiter off: only KVCacheManager._physical_free_size is patched, to subtract what
the other processes reserve on the GPU (the controller's swap holds; memory_arbiter.HeldByOthers, read without the
lock). kvcached's alloc already refuses when available_size is too small, so the residents' KV stops growing into
memory held for a swap target. (With the arbiter on, the patched _physical_free_size above already subtracts it.)

D105, PRISM_KV_RESERVED_PAGES=1 (default; 0 = kvcached as published), with or without the patches above: backport
of kvcached's own fix "Make available_size() and available blocks count correctly" (ovg-project/kvcached #54,
commit 19a0aea, 2025-08-06), which came three weeks after the prism/shm branch Prism installs (d78649d,
2025-07-15). Ported by reading kvcached's current main; the whole kvcached cannot be upgraded because its main
needs SGLang >= 0.5.11 and dropped the slab_allocator / MemoryUsageReader / sgl_alloc_kv_cache API that Prism
(SGLang 0.3.4) is built on. Two parts, as in #54:

  KVCacheManager.available_size   also counts the engine's reserved pages (mapped, empty, kept by the
                                  PageAllocator for fast allocation): published, below kvcached's 5% headroom an
                                  engine reported ~0 free while holding up to 10 mapped empty pages that alloc()
                                  then never handed out -> every model waiting, nothing running (T1 freeze, C1n14)
  PageAllocator._prealloc_worker  refills the reserved pages only with physical memory above the headroom (#54's
                                  min(..., get_avail_physical_pages())); published, it maps with no check, so with
                                  the first part alone each reserved page used below the headroom would be
                                  replaced from it until cuMemCreate fails (abort). With the arbiter on its own
                                  _prealloc_worker above already maps only what fits.
"""
import logging
import os
from typing import List

logger = logging.getLogger(__name__)

_APPLIED = False


class KVMemoryUnavailable(Exception):
    """The KV pages asked for do not fit in the GPU's free memory now."""


def reserved_pages_on() -> bool:
    """D105: count the reserved pages as available (kvcached #54). On unless PRISM_KV_RESERVED_PAGES=0."""
    return os.environ.get("PRISM_KV_RESERVED_PAGES", "1") != "0"


def apply(gpu_id: int):
    global _APPLIED
    from sglang.multi_model.memory_arbiter import get_arbiter_or_none, kv_hold_mode

    if _APPLIED:
        return
    arbiter = get_arbiter_or_none(gpu_id)
    held = None
    if arbiter is not None:
        _apply_arbiter(gpu_id, arbiter)
    elif kv_hold_mode() == "file":
        held = _apply_hold_file(gpu_id)
    if reserved_pages_on():
        _apply_reserved_pages(gpu_id, arbiter_on=arbiter is not None, held=held)
    _APPLIED = arbiter is not None or held is not None or reserved_pages_on()


def _apply_arbiter(gpu_id: int, arbiter):
    from kvcached import slab_allocator as sa

    def _guarded_map(allocator, page_ids: List[int]):
        """Map these pages (all layers, K and V) only if they fit; else KVMemoryUnavailable."""
        nbytes = len(page_ids) * allocator.page_size_all_layers
        with arbiter.locked():
            if arbiter.free_bytes() < nbytes:
                raise KVMemoryUnavailable(f"{nbytes / (1 << 20):.0f} MiB of KV pages do not fit")
            sa.map_to_kv_tensors([pid * allocator.page_size for pid in page_ids])

    def alloc_page(self):
        # Fast path: allocate from reserved pages (already mapped)
        page_id = None
        with self.prealloc_lock:
            if self.reserved_page_list:
                page_id = self.reserved_page_list.pop()
                if len(self.reserved_page_list) < self.min_reserved_pages:
                    self.prealloc_needed = True
                    self.prealloc_cond.notify()
        if page_id is not None:
            return sa.Page(page_id, self.page_size)

        # Slow path: allocate from free list and map it, if it fits
        with self.prealloc_lock:
            if not self.free_page_list:
                raise ValueError("No free page available")
            page_id = self.free_page_list.popleft()
        try:
            _guarded_map(self, [page_id])
        except KVMemoryUnavailable:
            with self.prealloc_lock:
                self.free_page_list.appendleft(page_id)
            raise
        if self.shm is not None:
            self.memory_in_use[0] += self.page_size_all_layers
        self._trigger_preallocation()
        return sa.Page(page_id, self.page_size)

    def _prealloc_worker(self):
        """Pre-maps up to min_reserved_pages pages, as kvcached does, skipping the ones that do not fit."""
        while self.prealloc_running:
            with self.prealloc_lock:
                while not self.prealloc_needed and self.prealloc_running:
                    self.prealloc_cond.wait()
                if not self.prealloc_running:
                    break
                self.prealloc_needed = False
                to_reserve = max(0, self.min_reserved_pages - len(self.reserved_page_list))
                to_reserve = min(to_reserve, len(self.free_page_list))
                pages = [self.free_page_list.popleft() for _ in range(to_reserve)]
            mapped = []
            for pid in pages:  # one by one: map what fits
                try:
                    _guarded_map(self, [pid])
                    mapped.append(pid)
                except KVMemoryUnavailable:
                    break
            with self.prealloc_lock:
                self.free_page_list.extendleft(p for p in pages if p not in mapped)
                self.reserved_page_list.extend(mapped)
            if mapped and self.shm is not None:
                self.memory_in_use[0] += len(mapped) * self.page_size_all_layers

    def kv_alloc(self, need_size: int):
        if self.available_size() < need_size:
            return None
        taken: List[int] = []
        try:
            return _kv_alloc(self, need_size, taken)
        except KVMemoryUnavailable as e:
            if taken:
                self.free(taken)
            logger.warning(f"KV allocation of {need_size} tokens refused: {e}")
            return None

    def _kv_alloc(self, need_size: int, taken: List[int]):
        # kvcached's KVCacheManager.alloc, recording in `taken` what it has handed out so far
        remaining_need = need_size
        if self.reserved_blocks:
            if len(self.reserved_blocks) >= remaining_need:
                taken.extend(self.reserved_blocks[:remaining_need])
                self.reserved_blocks = self.reserved_blocks[remaining_need:]
                remaining_need = 0
            else:
                taken.extend(self.reserved_blocks)
                remaining_need -= len(self.reserved_blocks)
                self.reserved_blocks = []
        while remaining_need > 0:
            if not self.avail_pages:
                page = self.page_allocator.alloc_page()
                page.init(self.block_mem_size)
                self.num_avail_blocks += page.num_free_blocks()
            else:
                _, page = self.avail_pages.popitem()
            if page.num_free_blocks() > remaining_need:
                self.num_avail_blocks -= remaining_need
                taken.extend(page.free_list[:remaining_need])
                page.free_list = page.free_list[remaining_need:]
                remaining_need = 0
                self.avail_pages[page.page_id] = page
            else:
                self.num_avail_blocks -= page.num_free_blocks()
                taken.extend(page.free_list)
                remaining_need -= len(page.free_list)
                page.free_list = []
                self.full_pages[page.page_id] = page
        return list(taken)

    def _physical_free_size(self) -> int:
        avail = max(arbiter.free_bytes(), 0)
        avail_pages = avail // sa.PAGE_SIZE
        return (avail_pages // self.num_layers // 2) * (sa.PAGE_SIZE // self.block_mem_size)

    sa.PageAllocator.alloc_page = alloc_page
    sa.PageAllocator._prealloc_worker = _prealloc_worker
    sa.KVCacheManager.alloc = kv_alloc
    sa.KVCacheManager._physical_free_size = _physical_free_size
    logger.info(f"kvcached patched: KV pages are mapped under GPU {gpu_id}'s memory arbiter")


def _apply_hold_file(gpu_id: int):
    """D85 PRISM_KV_HOLD=file: kvcached's _physical_free_size minus the other processes' reservations on this GPU."""
    from kvcached import slab_allocator as sa
    from sglang.multi_model.memory_arbiter import HeldByOthers

    held = HeldByOthers(gpu_id)
    original = sa.KVCacheManager._physical_free_size

    def _physical_free_size(self) -> int:
        blocks = original(self)
        nbytes = held.bytes()
        if nbytes <= 0:
            return blocks
        pages = -(-nbytes // sa.PAGE_SIZE)  # rounded up: never less than what is held
        held_blocks = -(-pages // (self.num_layers * 2)) * (sa.PAGE_SIZE // self.block_mem_size)
        return max(0, blocks - held_blocks)

    sa.KVCacheManager._physical_free_size = _physical_free_size
    logger.info(f"kvcached patched (D85, PRISM_KV_HOLD=file): GPU {gpu_id}'s KV free size excludes the swap holds")
    return held


def _apply_reserved_pages(gpu_id: int, arbiter_on: bool, held=None):
    """D105: backport of kvcached #54 (see the module docstring). `held`: the D85 swap holds, if on."""
    import torch
    from kvcached import slab_allocator as sa

    def available_size(self) -> int:
        # kvcached #54: num_avail_blocks + reserved_blocks + min(virtual, physical) free + the reserved pages, which
        # are mapped (so outside the physical free memory) and off the free list (so outside the virtual free size)
        avail = self.num_avail_blocks + len(self.reserved_blocks)
        if self.in_shrink:
            return avail
        pa = self.page_allocator
        free = min(pa.get_num_free_blocks(self.block_mem_size), self._physical_free_size())
        return avail + free + pa.get_num_reserved_pages() * pa._num_blocks_per_page(self.block_mem_size)

    sa.KVCacheManager.available_size = available_size

    if not arbiter_on:  # the arbiter's _prealloc_worker already maps only what fits
        def pages_above_headroom(self) -> int:
            """#54's get_avail_physical_pages: free memory minus kvcached's headroom (and D85 holds), in pages."""
            free, total = torch.cuda.mem_get_info(gpu_id)
            free -= int(total * (1 - sa.GPU_UTILIZATION))
            if held is not None:
                free -= held.bytes()
            return max(free, 0) // self.page_size_all_layers

        def _prealloc_worker(self):
            """kvcached's prealloc thread, refilling up to min_reserved_pages only above the headroom (#54)."""
            while self.prealloc_running:
                with self.prealloc_lock:
                    while not self.prealloc_needed and self.prealloc_running:
                        self.prealloc_cond.wait()
                    if not self.prealloc_running:
                        break
                    self.prealloc_needed = False
                    to_reserve = max(0, self.min_reserved_pages - len(self.reserved_page_list))
                    to_reserve = min(to_reserve, len(self.free_page_list), pages_above_headroom(self))
                    if to_reserve <= 0:
                        continue
                    pages = [self.free_page_list.popleft() for _ in range(to_reserve)]
                    try:  # mapped under the lock, as published
                        sa.map_to_kv_tensors([pid * self.page_size for pid in pages])
                        if self.shm is not None:
                            self.memory_in_use[0] += len(pages) * self.page_size_all_layers
                        self.reserved_page_list.extend(pages)
                    except Exception as e:  # noqa: BLE001 (as published: give the pages back)
                        self.free_page_list.extendleft(pages)
                        logger.warning(f"Failed to preallocate {len(pages)} pages: {e}")

        sa.PageAllocator._prealloc_worker = _prealloc_worker
    logger.info(f"kvcached patched (D105, kvcached #54): GPU {gpu_id}'s reserved KV pages count as available"
                + ("" if arbiter_on else "; their refill stays above kvcached's headroom"))
