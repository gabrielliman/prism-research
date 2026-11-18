"""F14 size-aware adaptations (D65-D67; references R15 backfilling/LOS, R8 GreedyDual-Size). Pure functions and an
explicit state machine, no server state; simple_global.py and deadline.py call them.

A14.6 best_fit_victims: the set of victims, on one GPU, that frees at least the missing memory with the smallest
    total loss (each policy's own loss: A0.4 tokens/s, A9.2 eviction cost K_v); ties: fewer GB freed (less
    over-eviction), then fewer victims. Exact search with pruning (at most ~15 candidates per GPU), in place of
    taking the policy's ordered candidates one by one until the model fits. Knob PRISM_VICTIM_BESTFIT=1.

A14.5 MemoryReservation: one reservation per GPU, an explicit lifecycle (no flags spread over the controller):
        NONE --grant--> HOLDING --fits--> ADMITTING --model active--> NONE
        HOLDING | ADMITTING --model has nothing waiting--> NONE        (withdrawn)
        ADMITTING --activation not pending and model not active--> HOLDING (activation failed: hold again)
        HOLDING --held longer than timeout_factor x C_rot(m)--> NONE      (expired: safety bound only)
    A model gets a reservation when it has requests, does not fit, and its oldest request has waited at least
    k_F x C_rot(m) (k_F = 0: as soon as it does not fit; selective backfilling of R15 otherwise); among several, the
    largest wait / C_rot(m). While a GPU holds memory for m, other models are activated there only into memory beyond
    m's need (conservative backfilling: our models do not finish, so there is no end time to backfill around).
    Knobs PRISM_RESERVE=1, PRISM_RESERVE_KF (0), PRISM_RESERVE_TIMEOUT (4, times C_rot(m)), PRISM_RESERVE_EVICT_IDLE
    (1: with PRISM_EVICTION=idle, evict idle models at once, chosen by best_fit_victims, to fill the reservation).

A14.7 planned reservation (D74 item 4, D75; R19 Kubernetes preemption, R20 Borg): MemoryReservation with a planner.
    A model is only granted a reservation if a victim set exists: before reserving, the planner picks by best fit,
    among ALL resident models (busy ones too; never the model itself, nor models activating, deactivating or under
    the minimum residency), the set that frees target = need - available - memory already leaving (not counted by
    another reservation) with the smallest loss (waiting requests + arrival rate x C_rot of each victim). The set
    is evicted in the grant cycle (no preemption, D68) and the memory already leaving is counted for the model.
    The reservation holds only the shortfall, need - (counted memory still leaving): other models may use
    available + leaving - need, which stays constant while the victims leave. Extra transition:
        HOLDING --all counted memory gone and the model still does not fit--> NONE   ("short"; re-planned at once)
    No set -> no reservation. Pick: "first" = the first starving model (by wait / C_rot) with a set, "top" = only
    the top one. Optional value gate (as A0.4): grant only if the model's aged value beats (1 + margin) x the
    set's loss. Knobs PRISM_RESERVE_PLAN=1 (needs PRISM_RESERVE=1, PRISM_EVICTION=idle), PRISM_RESERVE_PLAN_PICK
    (first|top), PRISM_RESERVE_PLAN_GATE (0|1), with PRISM_SWAP_AGING_S and PRISM_SWAP_MARGIN.
"""
import dataclasses
import enum
from typing import Callable, Dict, Hashable, List, Optional, Sequence, Set, Tuple


# ---- A14.6 ---------------------------------------------------------------------------------------------------------

def best_fit_victims(cands: Sequence[Tuple[Hashable, float, float]], missing_gb: float) -> Optional[List[Hashable]]:
    """cands: (key, gb freed, loss). Returns the keys of the subset with sum(gb) >= missing_gb minimizing
    (sum(loss), sum(gb), len); [] if nothing is missing; None if even all of them do not free enough."""
    if missing_gb <= 1e-9:
        return []
    items = sorted(cands, key=lambda c: (c[2], -c[1]))  # cheap and large first: good solutions found early
    if sum(c[1] for c in items) + 1e-9 < missing_gb:
        return None
    n = len(items)
    suffix_gb = [0.0] * (n + 1)
    for i in range(n - 1, -1, -1):
        suffix_gb[i] = suffix_gb[i + 1] + items[i][1]
    best: List = [None, None]  # [score tuple, chosen indices]

    def dfs(i, gb, loss, chosen):
        if gb + 1e-9 >= missing_gb:
            score = (round(loss, 9), round(gb, 9), len(chosen))
            if best[0] is None or score < best[0]:
                best[0], best[1] = score, list(chosen)
            return
        if i == n or gb + suffix_gb[i] + 1e-9 < missing_gb:
            return
        if best[0] is not None and loss > best[0][0] + 1e-12:  # losses are >= 0: cannot improve
            return
        chosen.append(i)
        dfs(i + 1, gb + items[i][1], loss + items[i][2], chosen)
        chosen.pop()
        dfs(i + 1, gb, loss, chosen)

    dfs(0, 0.0, 0.0, [])
    return None if best[1] is None else [items[i][0] for i in best[1]]


# ---- A14.5 ---------------------------------------------------------------------------------------------------------

class ResState(enum.Enum):
    NONE = "none"
    HOLDING = "holding"
    ADMITTING = "admitting"


@dataclasses.dataclass
class Waiter:
    """What the reservation needs to know about a model this cycle."""
    name: str
    need_gb: float  # free memory it needs to be activated
    c_rot: float  # its measured swap time C_rot(m) (s)
    oldest_wait: float  # wait of its oldest waiting request (s); 0 if none
    has_waiting: bool
    active: bool  # its lifecycle is ACTIVE
    activating: bool  # an activation of it is in flight
    value: float = 0.0  # A14.7 gate: aged value of admitting it (requests), compared with the victims' loss


@dataclasses.dataclass
class Reservation:
    state: ResState = ResState.NONE
    model: Optional[str] = None
    need_gb: float = 0.0
    since: float = 0.0  # time of the last transition
    granted_at: float = 0.0
    c_rot: float = 0.0
    incoming: Dict[Hashable, float] = dataclasses.field(default_factory=dict)  # A14.7: instance -> GB counted
    leaving_gb: float = 0.0  # A14.7: GB of `incoming` still leaving the GPU (updated every step)


@dataclasses.dataclass
class Plan:
    """A14.7: what the planner found for one starving model on one GPU."""
    victims: List[Hashable]  # instances to evict now
    incoming: Dict[Hashable, float]  # victims + memory already leaving, instance -> GB: counted for the model
    target_gb: float  # need - available - already leaving (<= 0: no victim needed)
    loss: float  # sum of the victims' loss


@dataclasses.dataclass
class ResParams:
    k_f: float = 0.0
    timeout_factor: float = 4.0
    min_timeout_s: float = 60.0
    plan: bool = False  # A14.7
    pick: str = "first"  # A14.7: "first" model with a victim set, or only the "top" one
    gate: bool = False  # A14.7: grant only if waiter.value > (1 + margin) x plan.loss
    margin: float = 0.0


def plan_victims(cands: Sequence[Tuple[Hashable, float, float]], need_gb: float, available_gb: float,
                 already_leaving: Dict[Hashable, float]) -> Optional[Plan]:
    """A14.7: cands (instance, GB freed, loss) are the residents that may be evicted; already_leaving the memory
    being freed and not counted by another reservation. None if even all candidates do not free enough."""
    target = need_gb - available_gb - sum(already_leaving.values())
    keys = best_fit_victims(cands, target)
    if keys is None:
        return None
    by_key = {c[0]: c for c in cands}
    incoming = dict(already_leaving)
    incoming.update({k: by_key[k][1] for k in keys})
    return Plan(victims=list(keys), incoming=incoming, target_gb=target, loss=sum(by_key[k][2] for k in keys))


class MemoryReservation:
    """One reservation per GPU. step() applies the cycle's events, then grants if the GPU holds nothing; it returns the
    transitions taken, [(gpu, model, from, to, why)], for the decision log."""

    def __init__(self, params: ResParams):
        self.p = params
        self.res: Dict[int, Reservation] = {}
        self.to_evict: List[Tuple[int, Hashable, str]] = []  # A14.7: (gpu, instance, holder) planned in the last step
        self.plans: List[tuple] = []  # A14.7: (gpu, model, plan or None, granted) tried in the last step, for the log

    def get(self, gpu: int) -> Reservation:
        return self.res.setdefault(gpu, Reservation())

    def _go(self, gpu, r, to, now, why, log):
        log.append((gpu, r.model, r.state.value, to.value, why))
        r.state, r.since = to, now
        if to == ResState.NONE:
            r.model, r.need_gb, r.c_rot = None, 0.0, 0.0
            r.incoming, r.leaving_gb = {}, 0.0

    def counted(self, except_gpu: Optional[int] = None) -> Set[Hashable]:
        """A14.7: instances whose memory a reservation already counts (not to be counted or chosen again)."""
        return {k for g, r in self.res.items() if g != except_gpu and r.state != ResState.NONE for k in r.incoming}

    def step(self, now: float, gpu_free: Dict[int, float], waiters: Dict[str, Waiter],
             planner: Optional[Callable[[int, Waiter, Set[Hashable]], Optional[Plan]]] = None,
             leaving: Optional[Callable[[Dict[Hashable, float]], float]] = None) -> List[tuple]:
        """planner/leaving (A14.7, with ResParams.plan): planner(gpu, waiter, instances counted elsewhere) -> Plan or
        None; leaving(incoming) -> GB of those instances still leaving the GPU."""
        log: List[tuple] = []
        self.to_evict, self.plans = [], []
        plan_mode = self.p.plan and planner is not None and leaving is not None
        for gpu in sorted(gpu_free):
            r = self.get(gpu)
            if r.state == ResState.NONE:
                continue
            if plan_mode:
                r.leaving_gb = leaving(r.incoming)
            w = waiters.get(r.model)
            if w is None or (not w.has_waiting and not w.activating and not w.active):
                self._go(gpu, r, ResState.NONE, now, "withdrawn", log)
            elif w.active:
                self._go(gpu, r, ResState.NONE, now, "admitted", log)
            elif r.state == ResState.ADMITTING and not w.activating:
                self._go(gpu, r, ResState.HOLDING, now, "activation_failed", log)
            elif (plan_mode and r.state == ResState.HOLDING and r.leaving_gb <= 1e-9
                  and w.need_gb > gpu_free[gpu] + 1e-9):
                self._go(gpu, r, ResState.NONE, now, "short", log)
            elif r.state == ResState.HOLDING and now - r.granted_at > max(self.p.min_timeout_s,
                                                                           self.p.timeout_factor * r.c_rot):
                self._go(gpu, r, ResState.NONE, now, "expired", log)
        held = {r.model for r in self.res.values() if r.state != ResState.NONE}
        for gpu in sorted(gpu_free, key=lambda g: -gpu_free[g]):
            r = self.get(gpu)
            if r.state != ResState.NONE:
                continue
            cands = [w for w in waiters.values()
                     if w.has_waiting and not w.active and not w.activating and w.name not in held
                     and w.need_gb > gpu_free[gpu] + 1e-9 and w.oldest_wait >= self.p.k_f * w.c_rot]
            if not cands:
                continue
            cands.sort(key=lambda w: (w.oldest_wait / max(w.c_rot, 1e-3), w.need_gb, w.name), reverse=True)
            chosen, plan = None, None
            if not plan_mode:
                chosen = cands[0]
            else:
                for w in (cands if self.p.pick == "first" else cands[:1]):
                    plan = planner(gpu, w, self.counted(except_gpu=gpu))
                    ok = plan is not None and (not self.p.gate or w.value > (1 + self.p.margin) * plan.loss)
                    self.plans.append((gpu, w.name, plan, ok))
                    if ok:
                        chosen = w
                        break
            if chosen is None:
                continue  # A14.7: no victim set (or not worth it): no reservation
            w = chosen
            r.model, r.need_gb, r.c_rot, r.granted_at = w.name, w.need_gb, w.c_rot, now
            if plan is not None:
                r.incoming, r.leaving_gb = dict(plan.incoming), sum(plan.incoming.values())
                self.to_evict.extend((gpu, k, w.name) for k in plan.victims)
            log.append((gpu, w.name, ResState.NONE.value, ResState.HOLDING.value, "granted"))
            r.state, r.since = ResState.HOLDING, now
            held.add(w.name)
        return log

    def admit(self, gpu: int, now: float) -> List[tuple]:
        """The held model was planned for activation on this GPU this cycle."""
        r, log = self.get(gpu), []
        if r.state == ResState.HOLDING:
            self._go(gpu, r, ResState.ADMITTING, now, "fits", log)
        return log

    def held_gb(self, gpu: int) -> float:
        """Memory other models may not use on this GPU (HOLDING only: once ADMITTING, the activation itself is
        counted by the pending-activation accounting). A14.7: the need minus the counted memory still leaving, so the
        others may use available + leaving - need."""
        r = self.get(gpu)
        if r.state != ResState.HOLDING:
            return 0.0
        return max(0.0, r.need_gb - r.leaving_gb)  # A14.5: leaving_gb is always 0

    def holder(self, gpu: int) -> Optional[str]:
        r = self.get(gpu)
        return r.model if r.state == ResState.HOLDING else None
