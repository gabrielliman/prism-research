"""F14 (D67): A14.6 best-fit victim set and the A14.5 memory-reservation state machine, on hand-built states.

Run: /mnt/scratch/scheduler/opt-env/bin/python -m unittest tests/policy/test_sizeaware.py
Units: GB and seconds. Sizes as the mix15: 1B 2.3, 3B 6.0, 8B 15.0, 14B 27.5, 32B 61.0 (weights; need adds headroom).
"""
import itertools
import os
import random
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "controller"))
import test_decision_log  # noqa: E402,F401  (stubs SGLang so the policy package imports)

from sglang.multi_model.scheduling.policy.sizeaware import (  # noqa: E402
    MemoryReservation, ResParams, ResState, Waiter, best_fit_victims)


def brute(cands, missing):
    best = None
    for k in range(len(cands) + 1):
        for sub in itertools.combinations(cands, k):
            gb = sum(c[1] for c in sub)
            if gb + 1e-9 >= missing:
                score = (round(sum(c[2] for c in sub), 9), round(gb, 9), len(sub))
                if best is None or score < best[0]:
                    best = (score, sorted(c[0] for c in sub))
    return None if best is None else best[1]


class BestFit(unittest.TestCase):
    def test_does_not_evict_the_32b_to_admit_a_1b(self):
        # greedy by density would take the 32B first (lowest tokens/s per GB); best fit takes one 3B
        cands = [("32B", 61.0, 40.0), ("3B_a", 6.0, 30.0), ("3B_b", 6.0, 35.0), ("8B", 15.0, 90.0)]
        self.assertEqual(best_fit_victims(cands, 3.0), ["3B_a"])

    def test_minimum_loss_then_fewest_gb(self):
        cands = [("a", 10.0, 1.0), ("b", 30.0, 1.0), ("c", 20.0, 0.5)]
        self.assertEqual(best_fit_victims(cands, 25.0), ["b"])  # loss 1.0 beats a + c (1.5)
        cands = [("a", 10.0, 0.5), ("b", 30.0, 1.0), ("c", 20.0, 0.5)]
        self.assertEqual(sorted(best_fit_victims(cands, 25.0)), ["b"])  # tie on loss (1.0) and GB (30): fewer victims
        cands = [("a", 10.0, 0.5), ("b", 40.0, 1.0), ("c", 20.0, 0.5)]
        self.assertEqual(sorted(best_fit_victims(cands, 25.0)), ["a", "c"])  # tie on loss: 30 GB < 40 GB

    def test_idle_victims_zero_loss_least_memory(self):
        # all idle (loss 0): the smallest set of GB that frees enough, so the least is evicted
        cands = [("32B", 61.0, 0.0), ("14B", 27.5, 0.0), ("8B", 15.0, 0.0), ("3B", 6.0, 0.0)]
        self.assertEqual(sorted(best_fit_victims(cands, 20.0)), ["3B", "8B"])

    def test_nothing_missing_and_not_enough(self):
        self.assertEqual(best_fit_victims([("a", 5.0, 1.0)], 0.0), [])
        self.assertIsNone(best_fit_victims([("a", 5.0, 1.0)], 6.0))

    def test_matches_brute_force(self):
        rng = random.Random(7)
        for _ in range(300):
            n = rng.randint(1, 9)
            cands = [(f"m{i}", rng.choice([2.3, 6.0, 14.2, 15.0, 22.8, 27.5, 61.0]), round(rng.uniform(0, 5), 2))
                     for i in range(n)]
            missing = rng.uniform(0, 80)
            got = best_fit_victims(cands, missing)
            exp = brute(cands, missing)
            if exp is None:
                self.assertIsNone(got)
            else:
                lg = lambda ks: (round(sum(c[2] for c in cands if c[0] in ks), 9),
                                 round(sum(c[1] for c in cands if c[0] in ks), 9), len(ks))
                self.assertEqual(lg(got), lg(exp))


def W(name, need, wait, c_rot=74.0, active=False, activating=False, waiting=True):
    return Waiter(name=name, need_gb=need, c_rot=c_rot, oldest_wait=wait, has_waiting=waiting, active=active,
                  activating=activating)


class Reservation(unittest.TestCase):
    def test_grant_hold_admit_release(self):
        r = MemoryReservation(ResParams(k_f=0.0))
        log = r.step(0.0, {0: 20.0}, {"32B": W("32B", 66.0, 5.0), "1B": W("1B", 4.0, 1.0)})
        self.assertEqual(log, [(0, "32B", "none", "holding", "granted")])  # only models that do not fit
        self.assertEqual(r.held_gb(0), 66.0)
        self.assertEqual(r.holder(0), "32B")
        self.assertEqual(r.admit(0, 10.0), [(0, "32B", "holding", "admitting", "fits")])
        self.assertEqual(r.held_gb(0), 0.0)  # the pending activation is counted elsewhere (R2.1)
        log = r.step(20.0, {0: 2.0}, {"32B": W("32B", 66.0, 0.0, active=True, waiting=True)})
        self.assertEqual(log[0][4], "admitted")
        self.assertEqual(r.get(0).state, ResState.NONE)

    def test_selective_needs_wait_over_kf_crot(self):
        r = MemoryReservation(ResParams(k_f=2.0))
        self.assertEqual(r.step(0.0, {0: 20.0}, {"32B": W("32B", 66.0, 100.0, c_rot=74.0)}), [])  # 100 < 148
        self.assertEqual(r.step(5.0, {0: 20.0}, {"32B": W("32B", 66.0, 150.0, c_rot=74.0)})[0][4], "granted")

    def test_largest_relative_wait_wins(self):
        r = MemoryReservation(ResParams())
        log = r.step(0.0, {0: 10.0}, {"32B": W("32B", 66.0, 80.0, c_rot=74.0), "14B": W("14B", 31.0, 40.0, c_rot=30.0)})
        self.assertEqual(log[0][1], "14B")  # 40/30 > 80/74

    def test_withdrawn_when_queue_empties(self):
        r = MemoryReservation(ResParams())
        r.step(0.0, {0: 10.0}, {"32B": W("32B", 66.0, 5.0)})
        log = r.step(5.0, {0: 10.0}, {"32B": W("32B", 66.0, 0.0, waiting=False)})
        self.assertEqual(log, [(0, "32B", "holding", "none", "withdrawn")])

    def test_expires_as_a_safety_bound_only(self):
        r = MemoryReservation(ResParams(timeout_factor=4.0, min_timeout_s=60.0))
        r.step(0.0, {0: 10.0}, {"32B": W("32B", 66.0, 5.0, c_rot=74.0)})
        self.assertEqual(r.step(290.0, {0: 10.0}, {"32B": W("32B", 66.0, 295.0)}), [])  # 290 < 296
        log = r.step(300.0, {0: 10.0}, {"32B": W("32B", 66.0, 305.0)})
        self.assertEqual(log[0][4], "expired")
        self.assertEqual(log[1][4], "granted")  # still waiting and not fitting: granted again, a fresh bound

    def test_failed_activation_holds_again(self):
        r = MemoryReservation(ResParams())
        r.step(0.0, {0: 10.0}, {"32B": W("32B", 66.0, 5.0)})
        r.admit(0, 5.0)
        log = r.step(10.0, {0: 70.0}, {"32B": W("32B", 66.0, 15.0, activating=False)})
        self.assertEqual(log, [(0, "32B", "admitting", "holding", "activation_failed")])

    def test_one_model_one_reservation(self):
        r = MemoryReservation(ResParams())
        log = r.step(0.0, {0: 10.0, 1: 5.0}, {"32B": W("32B", 66.0, 5.0)})
        self.assertEqual(len(log), 1)
        self.assertEqual(log[0][0], 0)  # the GPU with the most free memory


# ---------------------------------------------------------------- wired into SimpleGlobalPolicy

import time  # noqa: E402
import types  # noqa: E402

from test_decision_log import FREE_GB, sg, mqt, st  # noqa: E402

SIZES = {"32B": 61.0, "14B": 27.5, "8B": 15.0, "3B": 6.0, "1B": 2.3}


def _policy(eviction, free_gb, names_sizes, **env):
    for k in list(os.environ):
        if k.startswith("PRISM_"):
            del os.environ[k]
    os.environ.update({"PRISM_EVICTION": eviction, "PRISM_IDLE_THRESHOLD": "50", **env})
    sys.modules["sglang.srt.utils"].get_available_gpu_memory = lambda device, gpu_id: free_gb
    sg.get_available_gpu_memory = lambda device, gpu_id: free_gb
    info = {n: {"model_size": SIZES[s], "cell_size": 131072, "num_layers": 32} for n, s in names_sizes.items()}
    return sg.SimpleGlobalPolicy(num_gpus=1, gpu_mem=140.0, model_weights_info=info, workers_per_gpu=8)


def _state(now, spec):
    """spec: name -> (active, n waiting, oldest wait s). Requests of 1250 tokens; last arrival 0.5 s ago."""
    mem = types.SimpleNamespace(model_weights_memory=1.0, memory_pool_memory=1.0, total_used_memory=2.0,
                                req_to_token_pool_memory=0.0, token_to_kv_pool_memory=1.0)
    insts, queues = {}, {}
    for name, (active, n, wait) in spec.items():
        state = st.ModelState.ACTIVE if active else st.ModelState.INACTIVE
        insts[name] = [st.ModelInstanceState(model_name=name, model_path="p", instance_idx=0, gpu_ids=[0],
                                             state=state, memory_usage=mem, init_memory_pool_size=6.0)]
        q = queues[name] = mqt.ModelQueueTracker(name)
        q._last_arrival_time = now - 0.5
        for k in range(n):
            q.waiting_reqs.append(mqt.Req(rid=f"{name}-w{k}", arrival_time=now - wait + k * 0.01, slo=7.0,
                                          model=name, prompt_len=1000, output_len=250))
    return queues, insts


def _run(p, spec, now=None, age=300.0):
    """age: how long the active models have been resident (s)."""
    now = now or time.time()
    p.first_request_time = now - 600
    for name, (active, _, _) in spec.items():
        if active:
            p.active_since[name] = now - age
    queues, insts = _state(now, spec)
    acts = p.gen_actions(queues, insts)
    return ([a.model_name for a in acts if type(a).__name__ == "DeactivateAction"],
            [a.model_name for a in acts if type(a).__name__ == "ActivateAction"])


class _Env(unittest.TestCase):
    def tearDown(self):
        sg.get_available_gpu_memory = lambda device, gpu_id: FREE_GB
        for k in list(os.environ):
            if k.startswith("PRISM_"):
                del os.environ[k]


class BestFitWiring(_Env):
    """A0.4: the 32B serves the fewest tokens/s per GB, so the greedy order takes it first even to admit a 1B."""
    SIZES = {"m32": "32B", "m3": "3B", "m8": "8B", "m1": "1B"}
    SPEC = {"m32": (True, 2, 1.0), "m3": (True, 1, 1.0), "m8": (True, 2, 1.0), "m1": (False, 20, 120.0)}

    def test_greedy_evicts_the_32b(self):
        p = _policy("throughput", 1.0, self.SIZES)
        self.assertEqual(_run(p, self.SPEC)[0], ["m32"])

    def test_best_fit_evicts_a_3b(self):
        p = _policy("throughput", 1.0, self.SIZES, PRISM_VICTIM_BESTFIT="1")
        self.assertEqual(_run(p, self.SPEC)[0], ["m3"])

    def test_knob_only_where_implemented(self):
        with self.assertRaises(ValueError):
            _policy("idle", 1.0, self.SIZES, PRISM_VICTIM_BESTFIT="1")


class ReservationWiring(_Env):
    """Idle policy: a 14B waits and does not fit (20 GB free); a 1B that fits also waits."""
    SIZES = {"a3": "3B", "b3": "3B", "c8": "8B", "d14": "14B", "e1": "1B"}
    SPEC = {"a3": (True, 0, 0.0), "b3": (True, 2, 1.0), "c8": (True, 0, 0.0),
            "d14": (False, 2, 30.0), "e1": (False, 1, 5.0)}

    def test_default_lets_the_1b_take_the_memory(self):
        dea, act = _run(_policy("idle", 20.0, self.SIZES), self.SPEC)
        self.assertEqual((dea, act), ([], ["e1"]))

    def test_reservation_holds_and_evicts_idle_best_fit(self):
        p = _policy("idle", 20.0, self.SIZES, PRISM_RESERVE="1")
        dea, act = _run(p, self.SPEC)
        self.assertEqual(act, [])  # the 1B may only use memory beyond the 14B's reservation
        self.assertEqual(dea, ["c8"])  # 28.5 - 20 = 8.5 GB missing: the idle 8B alone (15 GB), not 3B + 8B
        self.assertEqual(p.reservation.holder(0), "d14")

    def test_selective_reservation_waits_for_kf(self):
        p = _policy("idle", 20.0, self.SIZES, PRISM_RESERVE="1", PRISM_RESERVE_KF="2")
        dea, act = _run(p, self.SPEC)  # 30 s < 2 x C_rot(27.5 GB): no reservation yet
        self.assertEqual((dea, act), ([], ["e1"]))
        self.assertIsNone(p.reservation.holder(0))

    def test_not_for_deadline_policies(self):
        with self.assertRaises(ValueError):
            _policy("edf", 20.0, self.SIZES, PRISM_RESERVE="1")


class HoldForSwapTarget(_Env):
    """D69: victims were evicted for the 32B (swap reservation); 40 GB are free so far and a 1B also waits."""
    SIZES = {"b3": "3B", "x32": "32B", "e1": "1B"}
    SPEC = {"b3": (True, 2, 1.0), "x32": (False, 3, 30.0), "e1": (False, 1, 5.0)}

    def _go(self, **env):
        p = _policy("throughput", 40.0, self.SIZES, **env)
        p._reserve("x32", time.time())  # as after a throughput swap for it
        return p, _run(p, self.SPEC)

    def test_default_holds_the_memory_for_the_32b(self):
        _, (dea, act) = self._go()
        self.assertEqual(act, [])  # the 1B may not take the memory being freed for the 32B

    def test_previous_behaviour_with_the_knob_off(self):
        _, (dea, act) = self._go(PRISM_HOLD_SWAP="0")
        self.assertEqual(act, ["e1"])

    def test_holder_activated_when_it_fits(self):
        p = _policy("throughput", 80.0, self.SIZES)
        p._reserve("x32", time.time())
        self.assertEqual(_run(p, self.SPEC)[1][0], "x32")  # 80 GB: the 32B first, the 1B also fits after it


class HoldDoesNotLeak(_Env):
    """P18 (F14 A0.4 logs): a model blocked only by the 32B's hold got a victimless swap reservation and, placed
    first in the next cycle, took the memory held for the 32B."""
    SIZES = HoldForSwapTarget.SIZES

    def test_blocked_model_gets_no_reservation(self):
        p = _policy("throughput", 40.0, self.SIZES)
        p._reserve("x32", time.time())
        dea, act = _run(p, HoldForSwapTarget.SPEC)
        self.assertEqual((dea, act), ([], []))
        self.assertFalse(p._reserved("e1", time.time()))

    def test_older_reservation_keeps_the_memory(self):
        # the 1B comes first in the queue order and also holds a (later) reservation: the 32B's is older, so the
        # 32B still goes first and the 1B may not take the memory being freed for it
        # e1's requests are past their 7 s SLO and x32's are not, so by violation rate e1 would go first
        spec = {"e1": (False, 3, 60.0), "b3": (True, 2, 1.0), "x32": (False, 1, 3.0)}
        p = _policy("throughput", 40.0, self.SIZES)
        now = time.time()
        p._reserve("x32", now - 60)
        p._reserve("e1", now - 1)
        self.assertEqual(_run(p, spec)[1], [])


class HoldShortfall(_Env):
    """D80 item 3 (PRISM_SWAP_HOLD_SHORTFALL): the 32B (needs 62 GB) was swapped in with a 14B victim (27.5 GB) still
    finishing its batch; 40 GB are free and a 1B (3.3 GB) waits. Full hold: 40 - 62 < 0, the 1B waits. Shortfall hold:
    the 32B holds 62 - 27.5 = 34.5 GB, so 5.5 GB are free beyond it and the 1B goes in now; when the 14B is gone its
    27.5 GB are measured free and the hold is the full need again."""
    SIZES = {"b3": "3B", "v14": "14B", "x32": "32B", "e1": "1B"}
    SPEC = {"b3": (True, 2, 1.0), "v14": (True, 0, 0.0), "x32": (False, 3, 30.0), "e1": (False, 1, 5.0)}

    def _go(self, victim_state, **env):
        p = _policy("throughput", 40.0, self.SIZES, **env)
        now = time.time()
        p.first_request_time = now - 600
        p.active_since["b3"] = now - 300
        p._reserve("x32", now, {("v14", 0): 27.5})  # as after the throughput swap that evicted the 14B
        queues, insts = _state(now, self.SPEC)
        insts["v14"][0].state = victim_state
        acts = p.gen_actions(queues, insts)
        return p, [a.model_name for a in acts if type(a).__name__ == "ActivateAction"]

    def test_full_hold_by_default(self):
        _, act = self._go(st.ModelState.DEACTIVATING)
        self.assertEqual(act, [])

    def test_shortfall_lets_the_1b_in_while_the_victim_leaves(self):
        p, act = self._go(st.ModelState.DEACTIVATING, PRISM_SWAP_HOLD_SHORTFALL="1")
        self.assertEqual(act, ["e1"])
        self.assertTrue(p._reserved("x32", time.time()))  # the 32B keeps its reservation

    def test_full_need_once_the_victim_is_gone(self):
        _, act = self._go(st.ModelState.INACTIVE, PRISM_SWAP_HOLD_SHORTFALL="1")
        self.assertEqual(act, [])

    def test_hold_gb(self):
        p = _policy("throughput", 40.0, self.SIZES, PRISM_SWAP_HOLD_SHORTFALL="1")
        p._reserve("x32", time.time(), {("v14", 0): 27.5, ("b3", 0): 6.0})
        states = {("v14", 0): st.ModelState.DEACTIVATING, ("b3", 0): st.ModelState.INACTIVE}
        self.assertEqual(p._hold_gb("x32", 62.0, states), (34.5, 27.5))
        self.assertEqual(p._hold_gb("x32", 20.0, states), (0.0, 27.5))  # never negative

    def test_victims_cleared_with_the_reservation(self):
        p = _policy("throughput", 40.0, self.SIZES)
        p._reserve("x32", time.time(), {("v14", 0): 27.5})
        p._end_reservations(time.time(), {"x32"}, {"x32": mqt.ModelQueueTracker("x32")})
        self.assertNotIn("x32", p.swap_victims)

    def test_knob_only_with_the_throughput_swap_hold(self):
        with self.assertRaises(ValueError):
            _policy("idle", 40.0, self.SIZES, PRISM_SWAP_HOLD_SHORTFALL="1")
        with self.assertRaises(ValueError):
            _policy("throughput", 40.0, self.SIZES, PRISM_SWAP_HOLD_SHORTFALL="1", PRISM_HOLD_SWAP="0")


class StarvationAwareSwap(_Env):
    """A14.8 (D75/D76): three busy 8B models with long queues hold the GPU; the 32B waits with one request. Its aged
    demand never beats the 8Bs' tokens/s, so the plain Throughput swap never brings it in; with the starvation bound
    S, once it waited S × Ĉ_rot(32B) (11.2 s in the F14 table) it is swapped in anyway."""
    SIZES = {"a8": "8B", "b8": "8B", "c8": "8B", "x32": "32B"}
    CROT = {"PRISM_CROT_FILE": "reports/registro/c_rot_f14.json", "PRISM_MIN_RESIDENCY": "10"}  # A1.3 as in the suites

    def spec(self, wait32=120.0, wait_a=1.0):
        return {"a8": (True, 20, wait_a), "b8": (True, 20, 1.0), "c8": (True, 20, 1.0), "x32": (False, 1, wait32)}

    def _go(self, spec=None, **env):
        p = _policy("throughput", 40.0, self.SIZES, **{**self.CROT, **env})
        return p, _run(p, spec or self.spec())

    def test_plain_throughput_swap_never_brings_it(self):
        self.assertEqual(self._go()[1], ([], []))

    def test_starving_model_is_swapped_in(self):
        p, (dea, act) = self._go(PRISM_SWAP_STARVE_S="5")
        self.assertEqual(sorted(dea), ["a8", "b8"])  # two 8Bs free the missing ~30 GB with the least loss
        self.assertTrue(p._reserved("x32", time.time()))
        self.assertEqual((p.starve["x32"].state, p.starve["x32"].gpu), (sg.StarveState.PROMOTED, 0))

    def test_not_yet_starving(self):
        self.assertEqual(self._go(self.spec(wait32=30.0), PRISM_SWAP_STARVE_S="5")[1], ([], []))  # 30 < 5 × 11.2

    def test_starving_victim_is_protected(self):
        _, (dea, _) = self._go(self.spec(wait_a=60.0), PRISM_SWAP_STARVE_S="5")  # a8's queue: 60 s > 5 × 6.6 s
        self.assertNotIn("a8", dea)
        self.assertEqual(sorted(dea), ["b8", "c8"])

    def test_one_starving_swap_per_gpu(self):
        # a starving 14B's swap is already filling the GPU: the 32B waits for it instead of evicting more
        p = _policy("throughput", 40.0, {**self.SIZES, "y14": "14B"}, PRISM_SWAP_STARVE_S="5", **self.CROT)
        p.starve = {"y14": sg.Starve(sg.StarveState.PROMOTED, 0, promoted_at=time.time() - 5)}
        p._reserve("y14", time.time() - 5)
        self.assertEqual(_run(p, {**self.spec(), "y14": (False, 1, 200.0)})[0], [])

    def test_forced_swap_takes_victims_resident_10_to_20_s(self):
        # v2 (D78): residents 15 s old are too young for an ordinary swap (20 s) but not for a forced one (10 s)
        p = _policy("throughput", 40.0, self.SIZES, PRISM_SWAP_STARVE_S="5", **self.CROT)
        self.assertEqual(sorted(_run(p, self.spec(), age=15.0)[0]), ["a8", "b8"])

    def test_head_holds_the_gpu_until_the_forced_swap_is_possible(self):
        # v2 (D78): residents only 5 s old (< 10 s): the forced swap is not possible, the 32B becomes the head; next
        # cycle a 1B that fits in the free memory is not activated (the head holds it) and no ordinary swap starts
        sizes = {**self.SIZES, "e1": "1B"}
        p = _policy("throughput", 40.0, sizes, PRISM_SWAP_STARVE_S="5", **self.CROT)
        spec = self.spec()
        self.assertEqual(_run(p, spec, age=5.0), ([], []))
        self.assertEqual((p.starve["x32"].state, p.starve["x32"].gpu), (sg.StarveState.HEAD, 0))
        self.assertEqual(_run(p, {**spec, "e1": (False, 1, 1.0)}, age=5.0), ([], []))
        self.assertEqual(sorted(_run(p, spec, age=15.0)[0]), ["a8", "b8"])  # residents now ≥ 10 s: forced swap
        self.assertEqual(p.starve["x32"].state, sg.StarveState.PROMOTED)

    def test_without_the_head_the_1b_takes_the_memory(self):
        # control for the test above: with S off nothing holds, and the 1B is activated
        sizes = {**self.SIZES, "e1": "1B"}
        p = _policy("throughput", 40.0, sizes, **self.CROT)
        self.assertEqual(_run(p, {**self.spec(), "e1": (False, 1, 1.0)}, age=5.0)[1], ["e1"])

    def _serving(self, promoted_ago, protect_left, wait_a):
        # a8 was brought in by a forced swap promoted_ago s ago; its oldest request waited wait_a s
        p = _policy("throughput", 40.0, self.SIZES, PRISM_SWAP_STARVE_S="5", **self.CROT)
        now = time.time()
        p.starve = {"a8": sg.Starve(sg.StarveState.SERVING, 0, promoted_at=now - promoted_ago,
                                    protect_until=now + protect_left)}
        return p, _run(p, self.spec(wait_a=wait_a), now=now)

    def test_serving_model_is_not_a_forced_swap_victim(self):
        # v3 (D79): a8's request from before its promotion is still queued and its quantum runs 30 s more
        p, (dea, _) = self._serving(promoted_ago=30.0, protect_left=30.0, wait_a=31.0)
        self.assertEqual(sorted(dea), ["b8", "c8"])
        self.assertEqual(p.starve["a8"].state, sg.StarveState.SERVING)

    def test_serving_ends_when_its_queue_is_served(self):
        # only requests that arrived after the promotion are left: the protection ends, a8 is a victim again
        p, (dea, _) = self._serving(promoted_ago=30.0, protect_left=30.0, wait_a=1.0)
        self.assertNotIn("a8", p.starve)
        self.assertIn("a8", dea)

    def test_serving_ends_when_the_quantum_is_over(self):
        p, (dea, _) = self._serving(promoted_ago=60.0, protect_left=-1.0, wait_a=31.0)
        self.assertNotIn("a8", p.starve)
        self.assertIn("a8", dea)

    def test_promoted_becomes_serving_when_active(self):
        p = _policy("throughput", 40.0, self.SIZES, PRISM_SWAP_STARVE_S="5", **self.CROT)
        now = time.time()
        p.starve = {"a8": sg.Starve(sg.StarveState.PROMOTED, 0, promoted_at=now - 20)}
        _run(p, self.spec(), now=now)  # a8 is active in this state
        e = p.starve["a8"]
        self.assertEqual(e.state, sg.StarveState.SERVING)
        self.assertAlmostEqual(e.protect_until - now, 5 * 6.644, delta=1.0)  # S × Ĉ_rot(8B)

    def test_head_is_not_blocked_by_a_later_holder(self):
        # D79 fix (smoke cb15e9e0, t = 75-125 s): the 32B is the starving head and goes first; a 14B holds 35.5 GB for an
        # older ordinary swap and is placed after it. The head's forced swap must count all 40 GB free (not 40 - 35.5),
        # so two 8Bs are enough and it fires in this cycle
        sizes = {**self.SIZES, "y14": "14B"}
        p = _policy("throughput", 40.0, sizes, PRISM_SWAP_STARVE_S="5", **self.CROT)
        now = time.time()
        p._reserve("y14", now - 10)
        p.starve = {"x32": sg.Starve(sg.StarveState.HEAD, 0)}
        dea, act = _run(p, {**self.spec(), "y14": (False, 3, 20.0)}, now=now)
        self.assertEqual(sorted(dea), ["a8", "b8"])
        self.assertEqual(p.starve["x32"].state, sg.StarveState.PROMOTED)

    def test_hrrn_aging_scales_with_own_swap_time(self):
        p = _policy("throughput", 40.0, self.SIZES, PRISM_SWAP_AGING="hrrn", **self.CROT)
        queues, _ = _state(time.time(), {"x32": (False, 1, 112.43)})
        base = 1000 / p.DEMAND_WINDOW  # D104: the prompt only (no finished request yet: expected output 0)
        self.assertAlmostEqual(p._aged_demand(queues["x32"], time.time(), "x32") / base, 11.0, places=1)

    def test_knobs_only_for_throughput(self):
        with self.assertRaises(ValueError):
            _policy("idle", 40.0, self.SIZES, PRISM_SWAP_STARVE_S="5", **self.CROT)


class HoldInDeadlinePlace(unittest.TestCase):
    def test_reserved_model_holds_in_place(self):
        from sglang.multi_model.scheduling.policy import deadline as dl
        big = dl.ModelSnap(name="x32", gpu=None, need_gb=69.0, free_gb=0.0, reserved=True)
        small = dl.ModelSnap(name="e1", gpu=None, need_gb=3.3, free_gb=0.0)
        dec = dl.Decision()
        left = dl._place([big, small], {0: 40.0}, dec, hold=True)
        self.assertEqual([m.name for m in left], ["x32", "e1"])
        self.assertEqual(dec.activations, [])
        dec = dl.Decision()
        left = dl._place([big, small], {0: 40.0}, dec, hold=False)
        self.assertEqual(dec.activations, [("e1", 0)])


if __name__ == "__main__":
    unittest.main()
