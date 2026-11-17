#!/usr/bin/env python3
"""F14 diagnosis (D74): how each policy uses the GPU over time, from the decision logs.

Usage: /mnt/scratch/scheduler/opt-env/bin/python polyaxon/f14_diag_ocupacao.py <campaign raw dir> <out.md>

Per level (time-weighted over the controller cycles of the load window): GB of weights resident (ACTIVE models), number
of resident models, free GB, GB in transition (activating/deactivating), resident models with no request queued or
running (loaded but idle), and inactive models with requests waiting. Averages per arm over the 7 H workloads x 2 reps.
"""
import collections
import glob
import json
import sys

JOBS = (["f14p-g09-r1b", "f14p-g21-r1b", "f14p-real-r1b"] + [f"f14p-{w}-r1" for w in "unif p09 p21 g09b".split()]
        + [f"f14p-{w}-r2" for w in "g09 g21 real g09b unif p09 p21".split()])
ARMS = ["A0.2_A1", "A0.2_A1_R0", "A0.2_A1_R2", "A0.4", "A9.2_BF", "A9.2", "A2.1", "A0.4_BF"]


def level(path):
    rows = [json.loads(line) for line in open(path)]
    acc = collections.Counter()
    T = 0.0
    for i, d in enumerate(rows[:-1]):
        dt = rows[i + 1]["t"] - d["t"]
        if dt <= 0 or dt > 30:
            continue
        T += dt
        ms = d["models"].values()
        act = [m for m in ms if m.get("lifecycle") == "ACTIVE"]
        trans = [m for m in ms if m.get("lifecycle") not in ("ACTIVE", "INACTIVE")]
        acc["res_gb"] += dt * sum(m["weights_gb"] for m in act)
        acc["res_n"] += dt * len(act)
        acc["trans_gb"] += dt * sum(m["weights_gb"] for m in trans)
        acc["free_gb"] += dt * d["gpus"]["0"]["free_gb"]
        acc["idle_loaded"] += dt * sum((m.get("waiting") or 0) + (m.get("running") or 0) == 0 for m in act)
        acc["waiting_out"] += dt * sum(m.get("lifecycle") == "INACTIVE" and (m.get("waiting") or 0) > 0 for m in ms)
    return {k: v / T for k, v in acc.items()} if T else None


def main():
    raw, out = sys.argv[1], sys.argv[2]
    by = collections.defaultdict(list)
    for j in JOBS:
        for arm in ARMS:
            for p in glob.glob(f"{raw}/{j}/outputs/{arm}/ovl_*/rate*/decisions.jsonl"):
                r = level(p)
                if r:
                    by[arm].append(r)
    keys = [("res_gb", "pesos residentes (GB)"), ("res_n", "modelos residentes"), ("trans_gb", "GB em transição"),
            ("free_gb", "GB livres"), ("idle_loaded", "residentes sem requisição"),
            ("waiting_out", "fora da GPU com fila")]
    L = ["# F14 — Ocupação da GPU por política (média no tempo; 7 cargas H × repetições)", "",
         "Gerado por `polyaxon/f14_diag_ocupacao.py`.", "",
         "| política | níveis | " + " | ".join(k[1] for k in keys) + " |", "| --- | --- |" + " --- |" * len(keys)]
    for arm in ARMS:
        rs = by.get(arm)
        if not rs:
            continue
        L.append(f"| {arm} | {len(rs)} | " + " | ".join(f"{sum(r[k] for r in rs) / len(rs):.1f}" for k, _ in keys) + " |")
    open(out, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
