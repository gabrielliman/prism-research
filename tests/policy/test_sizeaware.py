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
    MemoryReservation, Plan, ResParams, ResState, Waiter, best_fit_victims, plan_victims)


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
    info = {n: {"model_size": SIZES[s], "cell_size": 131072} for n, s in names_sizes.items()}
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


def _run(p, spec, now=None):
    now = now or time.time()
    p.first_request_time = now - 600
    for name, (active, _, _) in spec.items():
        if active:
            p.active_since[name] = now - 300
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


class PlanVictims(unittest.TestCase):
    """A14.7 sizeaware.plan_victims: (instance, GB, loss); loss = waiting + rate x C_rot."""

    def test_busy_resident_chosen_when_cheapest(self):
        p = plan_victims([("3B-idle", 6.0, 0.5), ("8B-busy", 15.0, 1.0), ("14B-busy", 27.5, 9.0)], 31.0, 10.0, {})
        self.assertEqual(sorted(p.victims), ["3B-idle", "8B-busy"])  # 21 GB missing: 6 + 15, loss 1.5
        self.assertAlmostEqual(p.target_gb, 21.0)
        self.assertEqual(p.incoming, {"3B-idle": 6.0, "8B-busy": 15.0})

    def test_memory_already_leaving_is_counted(self):
        p = plan_victims([("8B", 15.0, 1.0)], 31.0, 10.0, {"3B-leaving": 6.0})
        self.assertEqual(p.victims, ["8B"])  # 31 - 10 - 6 = 15
        self.assertEqual(p.incoming, {"3B-leaving": 6.0, "8B": 15.0})
        p = plan_victims([("8B", 15.0, 1.0)], 31.0, 10.0, {"14B-leaving": 27.5})
        self.assertEqual((p.victims, p.loss), ([], 0.0))  # enough is already leaving: no new victim

    def test_no_set(self):
        self.assertIsNone(plan_victims([("3B", 6.0, 0.0)], 66.0, 10.0, {}))


def _planner(plans):
    """plans: model -> Plan or None (what the policy would find)."""
    calls = []

    def planner(gpu, w, counted):
        calls.append(w.name)
        return plans.get(w.name)
    return planner, calls


class PlannedReservation(unittest.TestCase):
    P = dict(plan=True)

    def _step(self, r, now, free, waiters, plans, still=None):
        planner, calls = _planner(plans)
        log = r.step(now, {0: free}, waiters, planner,
                     lambda inc: sum(gb for k, gb in inc.items() if (still is None or k in still)))
        return log, calls

    def test_set_picked_before_reserving(self):
        r = MemoryReservation(ResParams(**self.P))
        plan = Plan(victims=["8B"], incoming={"8B": 15.0, "3B": 6.0}, target_gb=15.0, loss=1.0)
        log, _ = self._step(r, 0.0, 10.0, {"14B": W("14B", 31.0, 50.0, c_rot=6.4)}, {"14B": plan})
        self.assertEqual(log, [(0, "14B", "none", "holding", "granted")])
        self.assertEqual(r.to_evict, [(0, "8B", "14B")])  # evicted in the grant cycle
        self.assertAlmostEqual(r.held_gb(0), 31.0 - 21.0)  # only the shortfall: others may use 10 + 21 - 31 = 0
        self.assertEqual(r.counted(), {"8B", "3B"})

    def test_no_set_no_reservation(self):
        r = MemoryReservation(ResParams(**self.P))
        log, calls = self._step(r, 0.0, 10.0, {"32B": W("32B", 66.0, 50.0, c_rot=8.7)}, {"32B": None})
        self.assertEqual((log, r.to_evict, r.held_gb(0), r.holder(0)), ([], [], 0.0, None))
        self.assertEqual(calls, ["32B"])

    def test_first_takes_the_next_starving_model_with_a_set(self):
        ws = {"32B": W("32B", 66.0, 80.0, c_rot=8.7), "14B": W("14B", 31.0, 20.0, c_rot=6.4)}
        plan = Plan(victims=["3B"], incoming={"3B": 6.0}, target_gb=6.0, loss=0.0)
        r = MemoryReservation(ResParams(pick="first", **self.P))
        log, calls = self._step(r, 0.0, 25.0, ws, {"32B": None, "14B": plan})
        self.assertEqual((calls, log[0][1]), (["32B", "14B"], "14B"))
        r = MemoryReservation(ResParams(pick="top", **self.P))
        log, calls = self._step(r, 0.0, 25.0, ws, {"32B": None, "14B": plan})
        self.assertEqual((calls, log), (["32B"], []))  # only the most starving one is tried

    def test_value_gate(self):
        plan = Plan(victims=["3B"], incoming={"3B": 6.0}, target_gb=6.0, loss=2.0)
        for value, granted in ((2.3, False), (2.5, True)):  # needs > 1.2 x 2.0
            r = MemoryReservation(ResParams(gate=True, margin=0.2, **self.P))
            w = W("14B", 31.0, 50.0, c_rot=6.4)
            w.value = value
            log, _ = self._step(r, 0.0, 25.0, {"14B": w}, {"14B": plan})
            self.assertEqual(bool(log), granted)

    def test_short_when_counted_memory_gone_and_still_not_fitting(self):
        r = MemoryReservation(ResParams(**self.P))
        plan = Plan(victims=["8B"], incoming={"8B": 15.0}, target_gb=15.0, loss=1.0)
        self._step(r, 0.0, 16.0, {"14B": W("14B", 31.0, 50.0, c_rot=6.4)}, {"14B": plan})
        log, _ = self._step(r, 5.0, 16.0, {"14B": W("14B", 31.0, 55.0, c_rot=6.4)}, {"14B": plan}, still={"8B"})
        self.assertEqual(log, [])  # the 8B is still leaving: hold on
        self.assertAlmostEqual(r.held_gb(0), 16.0)
        log, _ = self._step(r, 9.0, 28.0, {"14B": W("14B", 31.0, 59.0, c_rot=6.4)}, {"14B": plan}, still=set())
        self.assertEqual([e[4] for e in log], ["short", "granted"])  # re-planned at once

    def test_plan_off_is_a14_5(self):
        r = MemoryReservation(ResParams())  # plan=False: planner ignored, the whole need is held
        log, calls = self._step(r, 0.0, 10.0, {"32B": W("32B", 66.0, 5.0)}, {"32B": None})
        self.assertEqual((log[0][4], calls, r.held_gb(0)), ("granted", [], 66.0))


class PlannedReservationWiring(_Env):
    """Idle policy, 20 GB free, a 14B waits 30 s and does not fit (28.5 GB); every resident is busy, so A14.5 finds
    no idle victim and stalls. The 8B has the fewest waiting requests (loss 1)."""
    SIZES = {"a3": "3B", "b3": "3B", "c8": "8B", "d14": "14B", "e1": "1B"}
    SPEC = {"a3": (True, 2, 1.0), "b3": (True, 2, 1.0), "c8": (True, 1, 1.0),
            "d14": (False, 2, 30.0), "e1": (False, 1, 5.0)}
    PLAN = dict(PRISM_RESERVE="1", PRISM_RESERVE_PLAN="1")

    def test_a14_5_stalls_on_busy_residents(self):
        p = _policy("idle", 20.0, self.SIZES, PRISM_RESERVE="1")
        self.assertEqual(_run(p, self.SPEC), ([], []))  # holds 28.5 GB, evicts nothing, blocks the 1B
        self.assertEqual(p.reservation.holder(0), "d14")

    def test_set_picked_before_reserving_includes_busy(self):
        p = _policy("idle", 20.0, self.SIZES, **self.PLAN)
        dea, act = _run(p, self.SPEC)
        self.assertEqual(dea, ["c8"])  # busy, the cheapest set freeing 8.5 GB
        self.assertEqual(p.reservation.holder(0), "d14")
        self.assertEqual(act, ["e1"])  # 20 + 15 - 28.5 = 6.5 GB beyond the reservation: the 1B (3.3 GB) fits

    def test_no_set_no_reservation_small_not_blocked(self):
        p = _policy("idle", 20.0, self.SIZES, PRISM_MIN_RESIDENCY="400", **self.PLAN)  # nobody may be evicted
        dea, act = _run(p, self.SPEC)
        self.assertEqual((dea, act), ([], ["e1"]))
        self.assertIsNone(p.reservation.holder(0))

    def test_starving_threshold(self):
        p = _policy("idle", 20.0, self.SIZES, PRISM_RESERVE_KF="2", **self.PLAN)  # 30 s < 2 x C_rot(27.5 GB)
        self.assertEqual(_run(p, self.SPEC), ([], ["e1"]))
        self.assertIsNone(p.reservation.holder(0))

    def test_knob_needs_reserve_and_idle(self):
        with self.assertRaises(ValueError):
            _policy("idle", 20.0, self.SIZES, PRISM_RESERVE_PLAN="1")
        with self.assertRaises(ValueError):
            _policy("throughput", 20.0, self.SIZES, **self.PLAN)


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
