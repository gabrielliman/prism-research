"""F4: structural constraints A1 (PLANO_AGENTE.md section A1), independent of the policy that picks models.

Pure decision functions; SimpleGlobalPolicy builds their inputs and applies the result. Every constraint is off by
default (Prism as published):

A1.1 KV reserve at activation (on with PRISM_KV_RESERVE_REQS > 0; only its sign is used since D104)
     Activate m only if  free − pending activations ≥ W_m + headroom + max(P(m), K(m)) + floor, where
       P(m)  kvcached's first mapped pages: min_reserved_pages (5) × 2 MiB × layers × 2 (K, V); 640 MB for an 8B.
             What an activation maps at once (R2.1 used a fixed 1 GB; D104, 2026-11-26: per model, from
             model_info.json "num_layers").
       K(m)  the KV the model's waiting requests need (PRISM_KV_RESERVE_MODE), by SGLang's own admission rule
             (srt/managers/schedule_policy.py PrefillAdder.add_one_req: the first request always, the next while the
             batch's prompts stay within max_prefill_tokens): none (0: P alone), head (the first waiting request:
             enough to avoid a deadlock; the default), batch (the first prefill batch). Each request = its prompt +
             its expected output (PRISM_KV_OUTPUT_EST: prompt → 0, the default; hist → the mean output of finished
             requests, the policies' chain own model → all models → 0). Never output_len, never max_new_tokens (D104:
             our load generator sets both to the exact output, an oracle).
       floor the part of the GPU kvcached never maps for KV (kvcached/slab_allocator.py: GPU_UTILIZATION = 0.95, so
             5%; fixed, Gabriel 2026-11-26). Without it the controller fills the GPU with weights down to below the
             floor and no model gets a KV page: the T1 impasse (reports/erros.md). Prism as published activates with
             the weights alone.
A1.2 Impasse detector (PRISM_DEADLOCK_S = Δ_imp > 0)
     If for Δ_imp seconds no active model served a token (prefill or decode, the engines' per-second counts) while
     an active model has waiting requests and no activation or deactivation is in flight, evict the active model
     of least value: A0.3's criterion (tokens/s served over 30 s plus its own queued tokens over 30 s, per GB it
     occupies), preempting its running requests (they cannot progress anyway).
A1.3 Minimum residency (PRISM_MIN_RESIDENCY = T_min > 0)
     No eviction (idle, pressure, fair, throughput, deadline policies, A1.2) of a model resident for less than T_min.
"""
import dataclasses
from typing import List, Optional, Sequence, Tuple


KVCACHED_MIN_PAGES = 5         # kvcached slab_allocator PageAllocator.min_reserved_pages
KVCACHED_PAGE_BYTES = 2 << 20  # kvcached slab_allocator.PAGE_SIZE, per layer and per K / V
CLIP_MAX_NEW_TOKENS = 4096     # SGLang's schedule_policy.CLIP_MAX_NEW_TOKENS (SGLANG_CLIP_MAX_NEW_TOKENS)
MAX_PREFILL_TOKENS = 16384     # SGLang's ServerArgs.max_prefill_tokens default (multi_model_server_args too)
RESERVE_MODES = ("none", "head", "batch")
OUTPUT_ESTIMATES = ("prompt", "hist")


def first_pages_gb(num_layers: int) -> float:
    """P(m): GB kvcached maps when a model is activated, min_reserved_pages pages of 2 MiB per layer for K and V."""
    return KVCACHED_MIN_PAGES * KVCACHED_PAGE_BYTES * num_layers * 2 / (1 << 30)


def activation_need_gb(weights_gb: float, headroom_gb: float, activation_kv_gb: float, kmin_gb: float,
                       floor_gb: float) -> float:
    """GB that must be free (after pending activations) to activate a model. With A1.1 off (kmin = floor = 0) this
    is the R2.1 rule: weights + headroom + the first pages kvcached maps."""
    return weights_gb + headroom_gb + max(activation_kv_gb, kmin_gb) + floor_gb


def first_batch(waiting: Sequence[Tuple[float, float]], prefill_budget: float = MAX_PREFILL_TOKENS) -> list:
    """The waiting requests (prompt, output) SGLang's PrefillAdder would admit in the first prefill batch with KV to
    spare: FIFO, the first always, the next while the batch's prompt tokens stay within prefill_budget (0 = the first
    only)."""
    batch, prompts = [], 0.0
    for prompt, output in waiting:
        if batch and prompts + prompt > prefill_budget:
            break
        batch.append((prompt, output))
        prompts += prompt
    return batch


def kbatch_gb(waiting: Sequence[Tuple[float, float]], cell_bytes: float, prefill_budget: float = MAX_PREFILL_TOKENS,
              default_tokens: float = 1024.0) -> float:
    """K(m), PRISM_KV_RESERVE_MODE=batch|head: the tokens SGLang reserves to admit the first batch (prompt +
    min(expected output, CLIP_MAX_NEW_TOKENS) each) × KV bytes per token; one default request with an empty queue."""
    batch = first_batch(waiting, prefill_budget)
    tokens = sum(p + min(o, CLIP_MAX_NEW_TOKENS) for p, o in batch) if batch else default_tokens
    return tokens * cell_bytes / (1 << 30)


def gate_category(available_gb: float, weights_gb: float, activation_kv_gb: float, kmin_gb_: float,
                  floor_gb: float) -> str:
    """Why an inactive model with waiting requests is (not) admitted by the A1.1 gate on a GPU with available_gb:
    needs_evict (does not fit even with W + its first pages), blk_floor (fits that, not with kvcached's floor),
    blk_kmin (fits that + floor, not with the requests' reserve K), fits (the gate admits it)."""
    base = weights_gb + activation_kv_gb
    if available_gb < base:
        return "needs_evict"
    if available_gb < base + floor_gb:
        return "blk_floor"
    if available_gb < weights_gb + max(activation_kv_gb, kmin_gb_) + floor_gb:
        return "blk_kmin"
    return "fits"


def resident_long_enough(active_for_s: Optional[float], min_residency_s: float) -> bool:
    """A1.3: an active model may be evicted only after T_min s resident (unknown residency counts as long enough,
    the state before the controller saw the model active)."""
    return min_residency_s <= 0 or active_for_s is None or active_for_s >= min_residency_s


@dataclasses.dataclass
class StallInput:
    """What the detector sees in one controller cycle."""
    now: float
    served_total: float           # sum of every model's served_tokens (monotone; tokens only come from engines)
    active_with_waiting: int      # active models with waiting (non-warmup) requests
    transitions: int              # activations pending + models ACTIVATING / DEACTIVATING


class DeadlockDetector:
    """A1.2 stall clock. The clock runs while the system could make progress (an active model has work) and none
    does (no token), with no transition in flight that will change memory; anything else resets it."""

    def __init__(self, delta_s: float):
        self.delta_s = delta_s
        self.since: Optional[float] = None
        self.last_served: Optional[float] = None

    @property
    def enabled(self) -> bool:
        return self.delta_s > 0

    def update(self, x: StallInput) -> float:
        """Seconds stalled so far (0 when not stalled)."""
        progressed = self.last_served is not None and x.served_total != self.last_served
        self.last_served = x.served_total
        if x.active_with_waiting == 0 or x.transitions > 0:
            self.since = None
            return 0.0
        if progressed or self.since is None:  # the stall counts from the last cycle that saw progress
            self.since = x.now
            return 0.0
        return x.now - self.since

    def fired(self, stalled_s: float) -> bool:
        return self.enabled and stalled_s >= self.delta_s

    def reset(self, now: float):
        """After an eviction: the next one only after another Δ_imp of stall."""
        self.since = None


@dataclasses.dataclass
class VictimCand:
    name: str
    gpu: int
    value_per_gb: float           # A0.3: (served tokens/s + queued tokens / 30 s) / GB occupied
    active_for_s: Optional[float]
    excluded: bool = False        # already leaving this cycle (idle eviction) or otherwise unavailable


def deadlock_victim(cands: List[VictimCand], min_residency_s: float) -> Optional[VictimCand]:
    """A1.2: the active model of least value per GB among those resident for at least T_min (A1.3). Ties: the one
    active for longest (it has had its turn)."""
    ok = [c for c in cands if not c.excluded and resident_long_enough(c.active_for_s, min_residency_s)]
    if not ok:
        return None
    return min(ok, key=lambda c: (c.value_per_gb, -(c.active_for_s or 0.0), c.name))
