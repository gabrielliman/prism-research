"""D104: the controller uses only what a real server knows. The policies' output estimate comes from finished requests
(the model's own, then all models', then 0), never output_len; an active model's memory is weights + the KV kvcached
measures for its worker (kv_usage.py), never prompt + output_len.

Run: /mnt/scratch/scheduler/opt-env/bin/python -m unittest tests/controller/test_no_oracle.py
"""
import getpass
import json
import os
import struct
import sys
import tempfile
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_decision_log import WEIGHTS, mqt, sg  # noqa: E402  (SGLang stubbed out)
from sglang.multi_model.scheduling import kv_usage  # noqa: E402

GB = float(1 << 30)


def _req(rid, prompt, output, state=mqt.ReqState.WAITING):
    return mqt.Req(rid=rid, arrival_time=time.time() - 3, slo=1.0, model="model_1", prompt_len=prompt,
                   output_len=output, state=state)


def _policy():
    return sg.SimpleGlobalPolicy(num_gpus=1, gpu_mem=140.0, model_weights_info=WEIGHTS, workers_per_gpu=3)


def _queue(output):
    """model_1: two waiting requests (prompts 1000, 500), one running (prompt 2000), all with the given output_len, and
    one finished request that generated 300 tokens."""
    q = mqt.ModelQueueTracker("model_1")
    q.waiting_reqs.extend([_req("w1", 1000, output), _req("w2", 500, output)])
    q.running_reqs.append(_req("r1", 2000, output, mqt.ReqState.RUNNING))
    q.received_reqs.update({r.rid: r for r in list(q.waiting_reqs) + q.running_reqs})
    q.recent_outputs.append(300)
    return q


def _write_counter(d, gpu, worker, nbytes):
    with open(os.path.join(d, f"ipc_{gpu}_{worker}_{getpass.getuser()}"), "wb") as f:
        f.write(struct.pack("<q", nbytes))


class ShmDir(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.d = self._tmp.name
        self._saved = kv_usage.SHM_DIR
        kv_usage.SHM_DIR = self.d

    def tearDown(self):
        kv_usage.SHM_DIR = self._saved
        self._tmp.cleanup()


class KVUsageTest(ShmDir):
    def test_map_and_counters_join_per_model(self):
        kv_usage.publish_worker_map(0, {"model_1": 0, "model_2": 2})
        for w, nbytes in ((0, 3 << 30), (1, 1 << 30), (2, 1 << 29)):  # worker 1 serves nothing
            _write_counter(self.d, 0, w, nbytes)
        self.assertEqual(kv_usage.read_worker_map(0), {"0": "model_1", "2": "model_2"})
        self.assertEqual(kv_usage.kv_mapped_by_model(0), {"model_1": 3.0, "model_2": 0.5})
        self.assertEqual(kv_usage.kv_mapped_by_model(1), {})
        self.assertFalse([f for f in os.listdir(self.d) if f.endswith(".tmp")])

    def test_other_users_counters_ignored(self):
        with open(os.path.join(self.d, "ipc_0_0_someoneelse"), "wb") as f:
            f.write(struct.pack("<q", 1 << 30))
        self.assertEqual(kv_usage.kv_mapped_by_worker(0), {})

    def test_unreadable_map_is_empty(self):
        with open(kv_usage.worker_map_path(0), "w") as f:
            f.write("{not json")
        self.assertEqual(kv_usage.read_worker_map(0), {})


class ExpectedOutputTest(unittest.TestCase):
    def test_own_then_all_models_then_zero(self):
        p = _policy()
        qa, qb = mqt.ModelQueueTracker("model_1"), mqt.ModelQueueTracker("model_2")
        p._refresh_measurements({"model_1": qa, "model_2": qb})
        self.assertEqual(p._expected_output(qa), 0.0)  # nothing finished anywhere: prompts only
        qb.recent_outputs.extend([100, 300])
        p._refresh_measurements({"model_1": qa, "model_2": qb})
        self.assertEqual(p._expected_output(qa), 200.0)  # model_1 has none: all models'
        qa.recent_outputs.append(50)
        p._refresh_measurements({"model_1": qa, "model_2": qb})
        self.assertEqual(p._expected_output(qa), 50.0)  # its own
        self.assertEqual(p._expected_output(qb), 200.0)

    def test_history_window(self):
        q = mqt.ModelQueueTracker("m")
        q.recent_outputs.extend(range(100))
        self.assertEqual(len(q.recent_outputs), 20)  # PRISM_KV_HIST_N default
        self.assertEqual(q.mean_recent_output(), sum(range(80, 100)) / 20)


class OutputLenIgnoredTest(unittest.TestCase):
    def test_demand_value_and_slowdown_inputs(self):
        p = _policy()
        now = time.time()
        got = []
        for output in (10, 100000):  # the same queue but for output_len
            q = _queue(output)
            p._refresh_measurements({"model_1": q})
            got.append((p._aged_demand(q, now, "model_1"), p._keep_value("model_1", q), p._slowdown_inputs(q, now)[2],
                        p._queued_tokens(q)))
        self.assertAlmostEqual(got[0][0], got[1][0], places=2)  # aging: requests created microseconds apart
        self.assertEqual(got[0][1:], got[1][1:])
        self.assertEqual(got[0][2], 300.0)
        self.assertAlmostEqual(got[0][3], 1500 + 2 * 300)  # prompts + 2 waiting × the mean of finished requests


class MeasuredMemoryTest(ShmDir):
    def test_measured_kv_replaces_the_estimate(self):
        kv_usage.publish_worker_map(0, {"model_1": 0})
        _write_counter(self.d, 0, 0, 2 << 30)
        p = _policy()
        q = _queue(100000)
        p._refresh_measurements({"model_1": q, "model_2": mqt.ModelQueueTracker("model_2")})
        self.assertTrue(p.kv_measured_ok)
        self.assertAlmostEqual(p._occupied_gb("model_1", q), 15.0 + 2.0)
        self.assertAlmostEqual(p._occupied_gb("model_2", None), 15.0)  # no worker: no KV

    def test_without_kvcached_estimates_without_the_oracle(self):
        p = _policy()
        q = _queue(100000)
        p._refresh_measurements({"model_1": q})
        self.assertFalse(p.kv_measured_ok)
        # running: prompt 2000 + expected output 300, × 131072 B per token
        self.assertAlmostEqual(p._model_kv_gb("model_1", q), 2300 * 131072 / GB)

    def test_decision_log_records_kv_per_model(self):
        from sglang.multi_model.scheduling.decision_log import DecisionLog
        kv_usage.publish_worker_map(0, {"model_3": 1})
        _write_counter(self.d, 0, 1, 1 << 30)
        path = os.path.join(self.d, "dec.jsonl")
        log = DecisionLog(path)
        log.begin(time.time())
        log.gpu(0, 20.0, 0.0, 20.0, [])
        log.end()
        log._f.close()
        with open(path) as f:
            rec = json.loads(f.read())
        self.assertEqual(rec["gpus"]["0"]["kv_mapped_models"], {"model_3": 1.0})
        self.assertEqual(rec["gpus"]["0"]["kv_mapped_gb"], 1.0)


if __name__ == "__main__":
    unittest.main()
