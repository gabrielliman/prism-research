"""F14 (D75): A14.3 (EDF with the model's own swap time) and A14.2 (size-aware residency-aware VLT) on hand-built states.

Run: /mnt/scratch/scheduler/opt-env/bin/python -m unittest tests/policy/test_size_deadline.py
Units: GB and seconds. Swap times as the F14 table without preemption (reports/registro/c_rot_f14.json): 1B 5.4 s,
32B 11.2 s; load times Ĉ_at 0.6 s (1B) and 4.3 s (32B).
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "controller"))
import test_decision_log  # noqa: E402,F401  (stubs SGLang so the policy package imports)

from sglang.multi_model.scheduling.policy import deadline as dl  # noqa: E402

NOW = 1000.0


def m(name, need, c_at, c_rot, gpu=None, waiting=(), running=0, free_gb=None):
    """waiting: (seconds ago, TTFT SLO)."""
    reqs = [dl.ReqSnap(arrival=NOW - ago, slo=slo) for ago, slo in waiting]
    return dl.ModelSnap(name=name, gpu=gpu, need_gb=need, free_gb=need if free_gb is None else free_gb,
                        waiting=reqs, running=running, active_since=NOW - 300 if gpu is not None else None,
                        c_at=c_at, c_rot=c_rot)


def snap(models, free):
    return dl.Snapshot(now=NOW, models={x.name: x for x in models}, gpu_free={0: free})


class EdfRealSwapCost(unittest.TestCase):
    """A14.3."""

    def test_slack_uses_the_swap_time_when_the_model_does_not_fit(self):
        one = m("e1", 3.3, 0.6, 5.4, waiting=[(1.0, 5.0)])  # 4 s left before its deadline
        p0, p1 = dl.Params(), dl.Params(edf_cost_aware=True)
        s = snap([one], free=0.0)
        self.assertAlmostEqual(dl.urgency(one, s, p0)[0], 3.4)  # 4 − Ĉ_at: looks viable
        self.assertEqual(dl.urgency(one, s, p1)[:2], (dl.INF, 0))  # 4 − Ĉ_rot < 0: a swap cannot save it

    def test_slack_uses_the_load_time_when_it_fits(self):
        one = m("e1", 3.3, 0.6, 5.4, waiting=[(1.0, 5.0)])
        self.assertAlmostEqual(dl.urgency(one, snap([one], free=10.0), dl.Params(edf_cost_aware=True))[0], 3.4)

    def _rotation(self, victim_slack, **kw):
        incoming = m("x", 16.0, 1.4, 6.6, waiting=[(0.0, 11.4)])  # u = 10 s with Ĉ_at, 4.8 s with Ĉ_rot
        victim = m("v", 16.0, 1.4, 6.6, gpu=0, waiting=[(0.0, victim_slack)], running=1)
        s = snap([incoming, victim], free=0.0)
        return dl.edf_select(s, dl.Params(**kw)).victims

    def test_victim_must_afford_its_own_return(self):
        # the victim's earliest deadline is 11 s away: later than the incoming 10 s (A2.1), but not once it waits
        # its own 6.6 s swap to come back (11 − 6.6 = 4.4 < 4.8, A14.3)
        self.assertEqual([v[0] for v in self._rotation(11.0)], ["v"])
        self.assertEqual(self._rotation(11.0, edf_cost_aware=True), [])

    def test_victim_with_room_to_return_is_taken(self):
        self.assertEqual([v[0] for v in self._rotation(20.0, edf_cost_aware=True)], ["v"])


class SizeAwareLag(unittest.TestCase):
    """A14.2: the 32B (69 GB) needs four busy small models (18 GB each) out; each costs K = 3 s of lag."""

    def _state(self, gain):
        # lag_m(t) = t − arrival − β_F·SLO (β_F = 0.5, SLO = 10): G = Ĉ_rot + wait − 5
        big = m("x32", 69.0, 4.3, 11.2, waiting=[(gain - 11.2 + 5.0, 10.0)])
        small = [m(f"s{i}", 18.0, 0.8, 5.4, gpu=0, waiting=[(3.0 - 5.4 + 5.0, 10.0)], running=1) for i in range(4)]
        return snap([big] + small, free=0.0)

    def _victims(self, gain, **kw):
        return sorted(v[0] for v in dl.lvf_select(self._state(gain), dl.Params(cost_aware=True, **kw)).victims)

    def test_gain_must_beat_the_sum_not_each(self):
        self.assertEqual(self._victims(8.0), ["s0", "s1", "s2", "s3"])  # 8 > 3 for each victim
        self.assertEqual(self._victims(8.0, size_aware=True), [])  # 8 < 4 × 3

    def test_rotates_when_the_gain_pays_for_all(self):
        self.assertEqual(self._victims(20.0, size_aware=True), ["s0", "s1", "s2", "s3"])

    def test_least_cost_set(self):
        # an idle small model (cost 0) and three busy ones: with enough free memory for one more, the idle one
        # plus the cheapest busy ones are taken
        s = self._state(20.0)
        s.models["s0"].waiting, s.models["s0"].running = [], 0
        s.gpu_free[0] = 18.0
        self.assertEqual(sorted(v[0] for v in dl.lvf_select(s, dl.Params(cost_aware=True, size_aware=True)).victims),
                         ["s0", "s1", "s2"])


if __name__ == "__main__":
    unittest.main()
