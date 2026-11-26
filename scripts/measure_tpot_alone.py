"""Measure a model's decode speed alone on the GPU (median time per output token), the entry the Max-slowdown swap
policy needs in prism_data/tpot_alone.json for every model_path it serves.

1. Start a Prism server whose config holds only that model, marked "on", e.g. with PRISM_PRESET=idle.
2. Run:  python3 scripts/measure_tpot_alone.py --url http://127.0.0.1:30000 --model-path Qwen/Qwen2.5-7B-Instruct --write
   (--model defaults to the server's only model; --write adds/updates the entry in prism_data/tpot_alone.json).

Requests are sent one at a time, so the number is the model's speed with nothing else running.
"""

import argparse
import json
import os
import statistics
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "clients", "python"))
from prism_client import PrismClient  # noqa: E402

TABLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "prism_data", "tpot_alone.json")

p = argparse.ArgumentParser()
p.add_argument("--url", default="http://127.0.0.1:30000")
p.add_argument("--model", help="model_name on the server (default: its only model)")
p.add_argument("--model-path", required=True, help="the model_path of that model in the config (the table key)")
p.add_argument("--requests", type=int, default=20)
p.add_argument("--max-new-tokens", type=int, default=256)
p.add_argument("--write", action="store_true")
a = p.parse_args()

c = PrismClient(a.url)
c.wait_until_ready()
model = a.model or c.models()[0]
prompt = "Write a detailed essay about the history of computing. " * 8
c.generate(model, prompt, max_new_tokens=8)  # warm-up (and activation if the model was off)

tpots = []
for i in range(a.requests):
    res = []
    for _ in c.generate_stream(model, prompt, max_new_tokens=a.max_new_tokens,
                               sampling_params={"ignore_eos": True}, result=res):
        pass
    r = res[0]
    if r.completion_tokens and r.completion_tokens > 1 and r.ttft_s is not None:
        tpots.append((r.latency_s - r.ttft_s) / (r.completion_tokens - 1))
tpot = statistics.median(tpots)
print(f"{a.model_path}: median TPOT alone = {tpot * 1000:.2f} ms/token over {len(tpots)} requests")

if a.write:
    with open(TABLE) as f:
        table = json.load(f)
    table.setdefault("tpot_s", {})[a.model_path] = tpot
    with open(TABLE, "w") as f:
        json.dump(table, f, indent=1)
        f.write("\n")
    print(f"written to {os.path.normpath(TABLE)}")
