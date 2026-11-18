#!/usr/bin/env python3
"""F14 no-32B exploratory campaign (D77): the H workloads with the mix15p minus Qwen2.5-32B (14 models, 104 GB of
weights; activation need ~215 GB against ~98 GB free for models, so still overloaded), for 4 workloads: uniform,
large-popular 0.9, small-popular 0.9, real popularity. Same step names as the 15-model file, so run_examples.sh
(PRISM_H_WORKLOADS), the validator and the dedicated references (latencia_ded.json, keyed by step and model_i; model_1..14
are the same models as in mix15p) work unchanged; the dedicated references are reused, not re-measured (D77).

Shares: uniform / power law recomputed over the 14 models with f14_popularity.shares; real popularity = the 15-model
real shares without the 32B, renormalised (the same as f14_popularity's class rule with the 31-70B class empty).
"Initially on": f14_popularity's rule (most requested first, weights + 10 GB pool within 100 GB).

Usage: python3 polyaxon/f14_no32b_workloads.py [--src polyaxon/configs/h_workloads.json] [--out polyaxon/configs/h_workloads_no32b.json]
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import f14_popularity as fp  # noqa: E402

STEPS = ["ovl_h_unif", "ovl_h_g09", "ovl_h_p09", "ovl_h_real"]
DROP = "Qwen2.5-32B"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=os.path.join(HERE, "configs", "h_workloads.json"))
    ap.add_argument("--out", default=os.path.join(HERE, "configs", "h_workloads_no32b.json"))
    a = ap.parse_args()
    src = json.load(open(a.src))
    mix = [m for m in fp.MIXES["mix15p"] if m[0] != DROP]
    ms = fp.expand(mix)
    out = {"source": "polyaxon/f14_no32b_workloads.py (D77): mix15p without Qwen2.5-32B", "pool_gb": fp.POOL_GB,
           "on_budget_gb": fp.ON_BUDGET_GB, "workloads": {}}
    for step in STEPS:
        how, al, burst_cls = fp.H_WORKLOADS[step]
        old = src["workloads"][step]["models"]
        assert [m["model"] for m in old[:len(ms)]] == [n for n, _ in ms], "model_1..14 must match mix15p"
        if how == "real":
            w = [m["share"] for m in old if not m["model"].startswith(DROP)]
            t = sum(w)
            w = [x / t for x in w]
        else:
            w = list(fp.shares(ms, how, al))
        on, used = set(), 0.0
        for i in sorted(range(len(ms)), key=lambda i: (-w[i], i)):
            need = fp.gib(ms[i][1]) + fp.POOL_GB
            if used + need <= fp.ON_BUDGET_GB:
                on.add(i)
                used += need
        out["workloads"][step] = {"popularity": how, "alpha": al, "models": [
            {**{k: old[i][k] for k in ("name", "model", "path", "weights_gb", "class")},
             "share": round(float(w[i]), 6), "on": i in on, "burst": fp.size_class(b) in burst_cls}
            for i, (_, b) in enumerate(ms)]}
    json.dump(out, open(a.out, "w"), indent=1)
    for step, d in out["workloads"].items():
        cls = {}
        for m in d["models"]:
            cls[m["class"]] = cls.get(m["class"], 0) + m["share"]
        print(step, len(d["models"]), "models,", sum(m["on"] for m in d["models"]), "on;",
              {k: round(100 * v, 1) for k, v in cls.items()})
    print("wrote", a.out)


if __name__ == "__main__":
    main()
