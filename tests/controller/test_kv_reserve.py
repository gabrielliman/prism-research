"""2026-11-25 KV reserve study: the A1.1 gate's reserve by SGLang's admission rule (PRISM_KV_RESERVE_MODE=batch|head), the per-cycle
kv_gate notes and kvcached's mapped KV in the decision log.

Run: /mnt/scratch/scheduler/opt-env/bin/python -m unittest tests/controller/test_kv_reserve.py
"""
import json
import os
import struct
import sys
import tempfile
import time
import types
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_decision_log import FREE_GB, WEIGHTS, mqt, scenario, sg  # noqa: E402  (SGLang stubbed out)
from sglang.multi_model.scheduling.policy import structural  # noqa: E402
from sglang.multi_model.scheduling import decision_log  # noqa: E402

CELL = 131072  # Llama-3.1-8B KV bytes per token
GB = float(1 << 30)


class StructuralTest(unittest.TestCase):
    def test_first_batch_follows_the_prefill_budget(self):
        w = [(6000, 1000), (6000, 1000), (6000, 1000), (100, 100)]
        self.assertEqual(structural.first_batch(w, 16384), w[:2])  # 18000 > 16384 stops at the third
        self.assertEqual(structural.first_batch(w, 0), w[:1])      # head: the first only
        self.assertEqual(structural.first_batch([(20000, 10)], 16384), [(20000, 10)])  # the first always enters
        self.assertEqual(structural.first_batch([], 16384), [])

    def test_batch_reserve_tokens(self):
        w = [(1000, 9000), (2000, 500)]  # output clipped at 4096, as SGLang does
        self.assertAlmostEqual(structural.kbatch_gb(w, CELL), (1000 + 4096 + 2000 + 500) * CELL / GB)
        self.assertAlmostEqual(structural.kbatch_gb(w, CELL, 0), (1000 + 4096) * CELL / GB)
        self.assertAlmostEqual(structural.kbatch_gb([], CELL), 1024 * CELL / GB)

    def test_first_pages(self):
        self.assertAlmostEqual(structural.first_pages_gb(32), 0.625)

    def test_gate_category(self):
        # W = 15, activation KV = 1, floor = 7, K_min = 3
        cat = lambda avail: structural.gate_category(avail, 15.0, 1.0, 3.0, 7.0)
        self.assertEqual(cat(15.5), "needs_evict")
        self.assertEqual(cat(20.0), "blk_floor")
        self.assertEqual(cat(24.0), "blk_kmin")
        self.assertEqual(cat(25.0), "fits")
        # with K_min below the activation KV the b-request part never binds
        self.assertEqual(structural.gate_category(23.5, 15.0, 1.0, 0.5, 7.0), "fits")


def run_cycle(env, log_path, mutate=None):
    saved = {k: os.environ.get(k) for k in list(env) + ["PRISM_DECISION_LOG", "PRISM_IDLE_THRESHOLD"]}
    os.environ.update(env)
    os.environ["PRISM_DECISION_LOG"] = log_path
    os.environ["PRISM_IDLE_THRESHOLD"] = "50"
    try:
        policy = sg.SimpleGlobalPolicy(num_gpus=1, gpu_mem=140.0, model_weights_info=WEIGHTS, workers_per_gpu=3)
        now = time.time()
        policy.first_request_time = now - 200
        queues, insts = scenario(now)
        if mutate:
            mutate(queues)
        actions = policy.gen_actions(queues, insts)
        policy.dlog._f.close()
        return policy, queues, actions
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class PolicyGateTest(unittest.TestCase):
    def test_kv_gate_note_and_unchanged_actions(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "a.jsonl")
            _, _, actions = run_cycle({"PRISM_KV_RESERVE_REQS": "4"}, p)
            rec = json.loads(open(p).read().splitlines()[0])
        notes = [n for n in rec["notes"] if n["kind"] == "kv_gate"]
        self.assertEqual([n["model"] for n in notes], ["model_3"])
        n = notes[0]
        self.assertEqual(n["cat"], "blk_floor")  # 20 GB free < 15 + 0.625 + 7
        self.assertEqual(n["available_gb"], FREE_GB)
        self.assertAlmostEqual(n["floor_gb"], 7.0)
        self.assertFalse(any(type(a).__name__ == "ActivateAction" and a.model_name == "model_3" for a in actions))

    def test_modes_never_read_output_len(self):
        def long_queue(queues):
            q3 = queues["model_3"]
            q3.waiting_reqs.clear()
            for k, size in enumerate((6000, 2000, 9000)):
                q3.waiting_reqs.append(mqt.Req(rid=f"q{k}", arrival_time=time.time() - 5 + k, slo=1.0,
                                               model="model_3", prompt_len=size, output_len=100000,  # the oracle
                                               max_new_tokens=500))  # equal to output_len in our runs: unused too
            q3.recent_outputs.extend([300, 100])  # mean 200
        got = {}
        with tempfile.TemporaryDirectory() as d:
            for mode in ("none", "batch", "head"):
                for est in ("prompt", "hist"):
                    pol, qs, _ = run_cycle({"PRISM_KV_RESERVE_REQS": "4", "PRISM_KV_RESERVE_MODE": mode,
                                            "PRISM_KV_OUTPUT_EST": est}, os.path.join(d, mode + est), long_queue)
                    got[mode, est] = pol._kv_reserve_gb("model_3", qs["model_3"]) * GB / CELL
        self.assertEqual(got["none", "prompt"], 0.0)
        self.assertEqual(got["none", "hist"], 0.0)
        # batch = the first two (6000 + 2000 within 16384), head = the first
        self.assertAlmostEqual(got["batch", "prompt"], 8000)
        self.assertAlmostEqual(got["batch", "hist"], 8000 + 2 * 200)
        self.assertAlmostEqual(got["head", "prompt"], 6000)
        self.assertAlmostEqual(got["head", "hist"], 6200)

    def test_reserve_off_by_default(self):
        with tempfile.TemporaryDirectory() as d:
            pol, queues, _ = run_cycle({"PRISM_KV_RESERVE_REQS": "0"}, os.path.join(d, "o.jsonl"))
        self.assertEqual(pol._kv_reserve_gb("model_3", queues["model_3"]), 0.0)
        self.assertEqual(pol.KV_FLOOR_GB, 0.0)


FINISH_FIELDS = "rid: str|model: str|finish_time: float|is_warmup: bool = False|gpu_ids: Optional[List[int]] = None"


def load_finish_tokens():
    """finish_tokens against a FinishReq dataclass shaped as SGLang's (the tests stub io_struct out); the fields are
    checked against srt/managers/io_struct.py so a change there fails here."""
    import dataclasses
    import importlib
    import re
    from typing import List, Optional
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "python", "sglang", "srt",
                            "managers", "io_struct.py")).read()
    body = re.search(r"class FinishReq:\n((?:    .*\n)+)", src).group(1)
    assert "|".join(l.strip() for l in body.strip().splitlines()) == FINISH_FIELDS, body

    @dataclasses.dataclass
    class FinishReq:
        rid: str
        model: str
        finish_time: float
        is_warmup: bool = False
        gpu_ids: Optional[List[int]] = None

    io = sys.modules["sglang.srt.managers.io_struct"]
    saved = getattr(io, "__dict__", {}).get("FinishReq")
    io.FinishReq = FinishReq
    try:
        sys.modules.pop("sglang.multi_model.finish_tokens", None)
        ft = importlib.import_module("sglang.multi_model.finish_tokens")
    finally:
        if saved is None:
            del io.FinishReq
        else:
            io.FinishReq = saved
    assert issubclass(ft.FinishReqTokens, FinishReq)
    return ft.FinishReqTokens, ft.completion_tokens


class NoOracleInputsTest(unittest.TestCase):
    def test_declared_max_new_tokens(self):
        f = mqt.declared_max_new_tokens
        self.assertEqual(f(types.SimpleNamespace(sampling_params={"max_new_tokens": 700})), 700)
        self.assertEqual(f(types.SimpleNamespace(sampling_params=[{"max_new_tokens": 9}])), 9)
        self.assertEqual(f(types.SimpleNamespace(sampling_params={})), 128)
        self.assertEqual(f(types.SimpleNamespace(sampling_params=None)), 128)

    def test_enqueue_keeps_the_cap_and_finish_feeds_the_history(self):
        FinishReqTokens, completion_tokens = load_finish_tokens()
        q = mqt.ModelQueueTracker("m")
        gen = types.SimpleNamespace(rid="r1", arrival_time=1.0, slo=5.0, prompt_len=100, output_len=50,
                                    is_warmup=False, sampling_params={"max_new_tokens": 400})
        q.enqueue_req(gen)
        self.assertEqual(q.received_reqs["r1"].max_new_tokens, 400)
        requeued = types.SimpleNamespace(**{**gen.__dict__, "output_len": 512, "sampling_params": {}})
        q.enqueue_req(requeued)  # back from a deactivated engine: the first cap stays
        self.assertEqual(q.received_reqs["r1"].max_new_tokens, 400)
        q.finish_req(FinishReqTokens(rid="r1", model="m", finish_time=2.0,
                                     output_tokens=completion_tokens({"meta_info": {"completion_tokens": 37}})))
        self.assertEqual(q.mean_recent_output(), 37)
        self.assertIsNone(completion_tokens({}))


class MappedKVTest(unittest.TestCase):
    def test_reads_kvcached_segments(self):
        with tempfile.TemporaryDirectory() as d:
            for w, nbytes in (("0", 3 << 30), ("1", 1 << 29)):
                with open(os.path.join(d, f"ipc_0_{w}_alice"), "wb") as f:
                    f.write(struct.pack("<q", nbytes))
            with open(os.path.join(d, "ipc_1_0_alice"), "wb") as f:  # another GPU
                f.write(struct.pack("<q", 1 << 30))
            with open(os.path.join(d, "ipc_0_2_bob"), "wb") as f:  # another user
                f.write(struct.pack("<q", 1 << 30))
            got = decision_log.kv_mapped_by_worker(0, shm_dir=d, user="alice")
        self.assertEqual(got, {"0": 3.0, "1": 0.5})

    def test_none_without_kvcached(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(decision_log.kv_mapped_by_worker(0, shm_dir=d, user="alice"), {})


if __name__ == "__main__":
    unittest.main()
