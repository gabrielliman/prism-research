#!/usr/bin/env python3
"""D82 item 5: fix the model_path labels of the F14 dedicated baselines in reports/registro/latencia_ded.json.

The F14 entries (ovl_h_*) had model_13/model_14 (Qwen2.5-7B, Qwen2.5-14B) labelled "Qwen2.5-32B-Instruct" (empty in
ovl_h_g09b). The per-model measurements are right; but the pooled fields (pool_*, D21: pooled over identical models =
same model_path) were pooled over 7B + 14B + 32B. Here: model_path from polyaxon/configs/h_workloads.json, and for every
model whose path is unique in the scenario, pool_* = its own values (pool of one model; exact, no re-measurement).
Groups of identical models (1B x5, 3B x6) are left as they were (their labels were already right).

Usage: python3 polyaxon/fix_ded_labels_f14.py [--check]
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DED = ROOT / "reports" / "registro" / "latencia_ded.json"
HW = json.load(open(ROOT / "polyaxon" / "configs" / "h_workloads.json"))["workloads"]
OWN = {"pool_ttft_p95": "ttft_p95", "pool_tpot_p95": "tpot_p95", "pool_ttft_p50": "ttft_p50",
       "pool_tpot_p50": "tpot_p50", "pool_n": "n", "pool_servico_medio_s": "servico_medio_s",
       "pool_gpu_s_por_req": "gpu_s_por_req"}

d = json.load(open(DED))
changed = []
for scen, sc in d.items():
    if scen not in HW:
        continue
    paths = {m["name"]: m["path"] for m in HW[scen]["models"]}
    count = {}
    for p in paths.values():
        count[p] = count.get(p, 0) + 1
    for name, e in sc.items():
        if not name.startswith("model_"):
            continue
        p = paths[name]
        if e.get("model_path") != p:
            changed.append((scen, name, e.get("model_path"), p))
            e["model_path"] = p
        if count[p] == 1:
            for pk, k in OWN.items():
                if e.get(pk) != e.get(k):
                    changed.append((scen, name, pk, f"{e.get(pk)} -> {e.get(k)}"))
                    e[pk] = e.get(k)
            if e.get("pool_models") != 1:
                changed.append((scen, name, "pool_models", f"{e.get('pool_models')} -> 1"))
                e["pool_models"] = 1
for c in changed:
    print(*c)
print(f"{len(changed)} changes")
if "--check" not in sys.argv:
    json.dump(d, open(DED, "w"), indent=1)
