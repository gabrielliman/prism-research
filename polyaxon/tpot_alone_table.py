#!/usr/bin/env python3
"""A14.9 (Max-slowdown swap, D82): per-model TPOT alone table and an offline check of the "time alone" estimate.

Usage:
  /mnt/scratch/scheduler/opt-env/bin/python polyaxon/tpot_alone_table.py [--write]

Table (reports/registro/tpot_sozinho.json, {model_path: s/token}): median over the dedicated-baseline entries of
latencia_ded.json (model alone on a GPU, D20) of `tpot_p50` for that model_path.

Check: the controller estimates a request's time alone as  T̂ = p̂(prompt) + ō_m · τ_m  (p̂ = the controller's prefill
estimate PRISM_PREFILL_A + PRISM_PREFILL_B · tokens, ō_m = mean output length of the model's requests, τ_m = table).
For every scenario with a dedicated baseline, the mean of T̂ over each model's requests (lengths from one shared run of
that scenario, same requests as the baseline) is compared with the measured mean response time alone
(`servico_medio_s`). Printed: ratio estimate/measured per size and scenario.
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
DED = json.load(open(ROOT / "reports" / "registro" / "latencia_ded.json"))
OUT = ROOT / "reports" / "registro" / "tpot_sozinho.json"
PA, PB = 0.01228, 3.342e-05  # simple_global.py defaults (PRISM_PREFILL_A / PRISM_PREFILL_B)

vals = {}
for scen, sc in DED.items():
    for m, e in sc.items():
        if m.startswith("model_") and e.get("model_path") and e.get("tpot_p50"):
            vals.setdefault(e["model_path"], []).append(e["tpot_p50"])
table = {p: float(np.median(v)) for p, v in sorted(vals.items())}
for p, v in table.items():
    print(f"{p:40s} τ = {1000 * v:5.1f} ms/token  ({len(vals[p])} baseline entries)")

# lengths per scenario: any shared run's request list (same requests as the baseline when the counts match)
SRC = {**{f"ovl_h_{w}": f"reports/data/F14/apresentacao/d76_parcial/levels/f14d76-{w}-r1/A0.4/ovl_h_{w}/rate4/requests.csv"
          for w in ("g09", "g21", "real", "g09b", "unif")},
       "ovl_mem": "/mnt/scratch/scheduler/prism-raw/F6/f615/f615-c1n10-1/outputs/A0.4/ovl_mem/rate0.2/requests.json",
       "ovl_trace_big": "/mnt/scratch/scheduler/prism-raw/F6/f615/f615-t1-1/outputs/A0.4/ovl_trace_big/ts1/requests.json",
       "ovl_tr_azfn": "/mnt/scratch/scheduler/prism-raw/F6/f615/f615-t3-1/outputs/A0.4/ovl_tr_azfn/ts1/requests.json"}
rows = []
for scen, f in SRC.items():
    f = ROOT / f if not f.startswith("/") else pathlib.Path(f)
    if not f.exists():
        print(f"missing {f}")
        continue
    r = pd.read_csv(f) if f.suffix == ".csv" else pd.DataFrame(json.load(open(f)))
    for m, x in r.groupby("model"):
        e = DED[scen][m]
        tau = table[e["model_path"]]
        est = float(np.mean(PA + PB * x.prompt_len + x.output_len.mean() * tau))
        rows.append({"cenário": scen, "modelo": m, "path": e["model_path"].split("/")[-1], "est": est,
                     "medido": e["servico_medio_s"], "razao": est / e["servico_medio_s"]})
R = pd.DataFrame(rows)
print(R.groupby(["cenário", "path"]).razao.agg(["mean", "min", "max", "count"]).round(2).to_string())
print(f"overall ratio estimate/measured: median {R.razao.median():.2f}, p10 {R.razao.quantile(.1):.2f}, "
      f"p90 {R.razao.quantile(.9):.2f}")
if "--write" in sys.argv:
    json.dump({"source": "polyaxon/tpot_alone_table.py: median tpot_p50 of latencia_ded.json per model_path (D82)",
               "tpot_s": table}, open(OUT, "w"), indent=1)
    print(f"wrote {OUT}")
