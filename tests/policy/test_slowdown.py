"""F14 (D82): A14.9 Max-slowdown swap (policy/deadline.py slowdown_select) on hand-built states.

Run: /mnt/scratch/scheduler/opt-env/bin/python -m unittest tests/policy/test_slowdown.py
Units: GB and seconds. Prefill estimate 0 (Snapshot default), so a request's time alone is out_mean · tau = 1 s.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "controller"))
import test_decision_log  # noqa: E402,F401  (stubs SGLang so the policy package imports)

from sglang.multi_model.scheduling.policy import deadline as dl  # noqa: E402

NOW = 1000.0


def m(name, need=10.0, gpu=None, waiting=(), done=(), running=(), c_at=1.0, c_rot=5.0, since=300.0):
    """waiting: seconds ago each request arrived; done: (arrived ago, finished ago); running: (arrived ago, started ago)."""
    return dl.ModelSnap(name=name, gpu=gpu, need_gb=need, free_gb=need,
                        waiting=[dl.ReqSnap(arrival=NOW - a, slo=None) for a in waiting],
                        running=len(running), active_since=NOW - since if gpu is not None else None,
                        c_at=c_at, c_rot=c_rot,
                        done=[(NOW - a, NOW - f, 0) for a, f in done],
                        run_reqs=[(NOW - a, NOW - s, 0) for a, s in running],
                        out_mean=100.0, tau=0.01)


def snap(models, free=0.0, in_flight=0):
    return dl.Snapshot(now=NOW, models={x.name: x for x in models}, gpu_free={0: free}, in_flight=in_flight)


def victims(models, free=0.0, **kw):
    return [v[0] for v in dl.slowdown_select(snap(models, free), dl.Params(budget=1, **kw)).victims]


class Estimate(unittest.TestCase):

    def test_finished_waiting_and_running_requests(self):
        x = m("x", done=[(10.0, 5.0)], waiting=[4.0], running=[(3.0, 0.5)])
        s = snap([x])
        # finished: 5 s; waiting: 4 s so far + 2 s start delay + 1 s alone = 7; running: 3 s so far + 0.5 s left = 3.5
        self.assertAlmostEqual(dl.slowdown_estimate(x, s, 2.0), (5.0 + 7.0 + 3.5) / 3.0)

    def test_no_request_is_no_slowdown(self):
        self.assertEqual(dl.slowdown_estimate(m("x"), snap([m("x")]), 5.0), 0.0)

    def test_requests_queue_behind_each_other_by_their_prefill(self):
        x = m("x")
        x.waiting = [dl.ReqSnap(arrival=NOW, slo=None, prompt_len=1000) for _ in range(2)]
        s = dl.Snapshot(now=NOW, models={"x": x}, gpu_free={0: 0.0}, prefill_b=0.0005)
        # prefill of 1000 tokens = 0.5 s: alone = 1.5 each; the second also waits the first one's prefill (0.5)
        self.assertAlmostEqual(dl.slowdown_estimate(x, s, 0.0), (1.5 + 2.0) / 3.0)


class Select(unittest.TestCase):

    def test_highest_slowdown_enters_first_when_only_one_fits(self):
        a = m("a", waiting=[3.0])
        b = m("b", waiting=[20.0])
        dec = dl.slowdown_select(snap([a, b], free=10.0), dl.Params())
        self.assertEqual(dec.activations, [("b", 0)])

    def test_rotation_when_the_incoming_model_is_worse_off_after_its_swap(self):
        incoming = m("in", waiting=[30.0])  # Ŝ_in = 30 + 5 (swap) + 1 = 36
        busy = m("v", gpu=0, waiting=[2.0])  # Ŝ_out = 2 + 5 + 1 = 8
        self.assertEqual(victims([incoming, busy]), ["v"])

    def test_no_rotation_when_the_victim_would_end_worse(self):
        incoming = m("in", waiting=[5.0])  # Ŝ_in = 11
        busy = m("v", gpu=0, waiting=[10.0])  # Ŝ_out = 16
        self.assertEqual(victims([incoming, busy]), [])

    def test_the_victims_swap_cost_counts(self):
        incoming = m("in", waiting=[10.0])  # Ŝ_in = 16
        busy = m("v", gpu=0, waiting=[8.0], c_rot=10.0)  # 9 now, 19 if it has to come back: kept
        self.assertEqual(victims([incoming, busy]), [])

    def test_idle_model_goes_first_whatever_its_past_slowdown(self):
        incoming = m("in", waiting=[30.0])
        idle = m("idle", gpu=0, done=[(100.0, 40.0)])  # suffered (60 s for 1 s alone) but has nothing waiting
        busy = m("busy", gpu=0, waiting=[1.0])
        self.assertEqual(victims([incoming, idle, busy]), ["idle"])

    def test_min_residency_and_budget(self):
        incoming = m("in", waiting=[30.0])
        fresh = m("v", gpu=0, since=3.0)
        self.assertEqual(victims([incoming, fresh], min_residency=10.0), [])
        old = m("v", gpu=0)
        self.assertEqual(dl.slowdown_select(snap([incoming, old], in_flight=1), dl.Params(budget=1)).victims, [])

    def test_reserved_model_is_placed_before_a_higher_slowdown(self):
        r = m("r", waiting=[1.0])
        r.reserved = True
        hi = m("hi", waiting=[50.0])
        dec = dl.slowdown_select(snap([r, hi], free=10.0), dl.Params())
        self.assertEqual(dec.activations, [("r", 0)])


sys.path.insert(0, HERE)
from test_sizeaware import SIZES, _Env, _run, sg  # noqa: E402

PATHS = {"32B": "Qwen/Qwen2.5-32B-Instruct", "8B": "meta-llama/Llama-3.1-8B-Instruct",
         "3B": "meta-llama/Llama-3.2-3B-Instruct", "1B": "meta-llama/Llama-3.2-1B-Instruct",
         "x": "not/in-the-table"}


def _policy(free_gb, names_sizes, **env):
    for k in list(os.environ):
        if k.startswith("PRISM_"):
            del os.environ[k]
    os.environ.update({"PRISM_EVICTION": "slowdown", "PRISM_IDLE_THRESHOLD": "50", "PRISM_MIN_RESIDENCY": "10",
                       "PRISM_CROT_FILE": "reports/registro/c_rot_f14.json", **env})
    sys.modules["sglang.srt.utils"].get_available_gpu_memory = lambda device, gpu_id: free_gb
    sg.get_available_gpu_memory = lambda device, gpu_id: free_gb
    info = {n: {"model_size": SIZES.get(s, 2.3), "cell_size": 131072, "num_layers": 32, "model_path": PATHS[s]}
            for n, s in names_sizes.items()}
    return sg.SimpleGlobalPolicy(num_gpus=1, gpu_mem=140.0, model_weights_info=info, workers_per_gpu=8)


class Wiring(_Env):
    SIZES = {"m32": "32B", "m3": "3B", "m8": "8B", "m1": "1B"}

    def test_long_starving_1b_takes_a_place(self):
        # the 1B has waited 120 s for ~1 s of work alone; the residents have work that waited 1 s
        spec = {"m32": (True, 2, 1.0), "m3": (True, 1, 1.0), "m8": (True, 2, 1.0), "m1": (False, 20, 120.0)}
        out, _ = _run(_policy(1.0, self.SIZES), spec)
        self.assertEqual(len(out), 1)
        self.assertIn(out[0], {"m3", "m8", "m32"})

    def test_fresh_waiter_does_not_evict_long_waiting_residents(self):
        spec = {"m32": (True, 20, 60.0), "m3": (True, 20, 60.0), "m8": (True, 20, 60.0), "m1": (False, 1, 0.5)}
        self.assertEqual(_run(_policy(1.0, self.SIZES), spec)[0], [])

    def test_missing_tpot_alone_is_an_error(self):
        with self.assertRaises(ValueError):
            _policy(1.0, {"a": "x"})


class Rearm(_Env):
    """D84 (PRISM_SWAP_REARM): a reservation whose victims all left without the model fitting (the freed memory went
    to the residents' KV) gives the rotation slot back at once, so a new rotation evicts more victims."""
    SIZES = {"x8": "8B", **{f"{c}3": "3B" for c in "abcdefgh"}}
    RES = [f"{c}3" for c in "abcdefgh"]

    def _two_cycles(self, **env):
        p = _policy(1.0, self.SIZES, **env)  # 1 GB free in both cycles: whatever is freed is taken again
        first = {"x8": (False, 20, 120.0), **{n: (True, 0, 0.0) for n in self.RES}}
        out1, _ = _run(p, first)
        self.assertTrue(out1)  # victims evicted for x8 (idle 3Bs)
        second = {"x8": (False, 20, 125.0), **{n: (n not in out1, 0, 0.0) for n in self.RES}}
        out2, _ = _run(p, second)
        return out1, out2, p

    def test_without_rearm_the_slot_stays_taken(self):
        _, out2, _ = self._two_cycles()
        self.assertEqual(out2, [])

    def test_rearm_evicts_more_victims(self):
        out1, out2, _ = self._two_cycles(PRISM_SWAP_REARM="1")
        self.assertTrue(out2)
        self.assertFalse(set(out1) & set(out2))

    def test_rearm_only_for_deadline_strategies(self):
        with self.assertRaises(ValueError):
            _policy(1.0, self.SIZES, PRISM_EVICTION="throughput", PRISM_SWAP_REARM="1")


class KvHold(_Env):
    """D85 (PRISM_KV_HOLD): the hold of a reserved model that does not fit yet is published per GPU (it becomes the
    controller's reservation in the arbiter state, which stops the residents' KV growth), and dropped once it fits."""
    SIZES = Rearm.SIZES
    RES = Rearm.RES

    def _policy(self, **env):
        p = _policy(1.0, self.SIZES, **env)
        p.published = []
        p._kv_hold_set = lambda gpu, nbytes: p.published.append((gpu, nbytes))
        return p

    def test_hold_is_published_then_released(self):
        p = self._policy(PRISM_KV_HOLD="file")
        first = {"x8": (False, 20, 120.0), **{n: (True, 0, 0.0) for n in self.RES}}
        out1, _ = _run(p, first)
        self.assertTrue(out1)
        self.assertEqual(p.published, [])  # victims just chosen: x8 is reserved only from now on
        second = {"x8": (False, 20, 125.0), **{n: (n not in out1, 0, 0.0) for n in self.RES}}
        _run(p, second)  # victims left, 1 GB free: x8 does not fit and holds its need
        self.assertEqual(len(p.published), 1)
        gpu, nbytes = p.published[0]
        self.assertEqual(gpu, 0)
        self.assertGreater(nbytes, 15 * (1 << 30))  # an 8B's weights alone are ~15 GB
        sg.get_available_gpu_memory = lambda device, gpu_id: 100.0
        _, acts = _run(p, second)  # now it fits: activated, the hold goes to 0
        self.assertIn("x8", acts)
        self.assertEqual(p.published[-1], (0, 0))

    def test_off_by_default(self):
        p = self._policy()
        first = {"x8": (False, 20, 120.0), **{n: (True, 0, 0.0) for n in self.RES}}
        out1, _ = _run(p, first)
        _run(p, {"x8": (False, 20, 125.0), **{n: (n not in out1, 0, 0.0) for n in self.RES}})
        self.assertEqual(p.published, [])

    def test_mode_must_match_the_arbiter(self):
        with self.assertRaises(ValueError):
            _policy(1.0, self.SIZES, PRISM_KV_HOLD="arbiter")  # arbiter off
        with self.assertRaises(ValueError):
            _policy(1.0, self.SIZES, PRISM_KV_HOLD="file", PRISM_MEMORY_ARBITER="1")
        with self.assertRaises(ValueError):
            _policy(1.0, self.SIZES, PRISM_KV_HOLD="file", PRISM_HOLD_SWAP="0")
        _policy(1.0, self.SIZES, PRISM_KV_HOLD="arbiter", PRISM_MEMORY_ARBITER="1")


if __name__ == "__main__":
    unittest.main()
