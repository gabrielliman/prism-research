#!/usr/bin/env python3
"""D84 paired differences against Throughput swap (same job), 95% CI by bootstrap stratified by workload (F14 report,
criterion "IC 95% pareado"). Pairs: each D84 job runs every arm, so arm − A0.4 per job; 2 jobs per workload.
Metrics: ANTT, worst model, TTFT p99 (from desaceleracao_execucoes.csv, polyaxon/f14_desaceleracao.py).
Groups: the 4 workloads with the 32B (8 pairs), the 2 equal-8B workloads (4 pairs), all 6 (12 pairs).
With 2 pairs per workload the CI is fragile (stated in the output).

Usage: /mnt/scratch/scheduler/opt-env/bin/python polyaxon/d84_pareado.py [<out.md>] [--boot 10000]
"""
import pathlib
import sys

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
B = int(sys.argv[sys.argv.index("--boot") + 1]) if "--boot" in sys.argv else 10000
R = pd.read_csv(ROOT / "reports/data/F14/apresentacao/desaceleracao_execucoes.csv")
R = R[R.src == "d84"]
NAME = {"A9.2_S6k2_RA": "Residency-aware VLT + re-arm", "A14.9_RA": "Max-slowdown swap + re-arm",
        "A2.1_S6k2_RA": "EDF + re-arm", "A14.3_S6k2_RA": "EDF with swap-time slack + re-arm",
        "A0.1_A1": "Idle eviction 50 s"}
GROUPS = {"com o 32B (g09, g21, g09b, real)": ["g09", "g21", "g09b", "real"], "8B iguais (C1n10, T1)": ["c1n10", "t1"],
          "as 6 cargas": ["g09", "g21", "g09b", "real", "c1n10", "t1"]}
MET = [("antt", "Δ ANTT (×)"), ("max", "Δ pior modelo (×)"), ("ttft_p99", "Δ TTFT p99 (s)")]
base = R[R.config == "A0.4"].set_index("job")
rng = np.random.default_rng(0)


def boot(d, loads):
    """Mean paired difference and 95% CI: resample the pairs within each workload, keep the design."""
    by_w = [d[d.carga == w].delta.to_numpy() for w in loads]
    by_w = [v for v in by_w if len(v)]
    means = np.empty(B)
    for i in range(B):
        means[i] = np.mean(np.concatenate([rng.choice(v, len(v)) for v in by_w]))
    return np.mean(np.concatenate(by_w)), np.percentile(means, 2.5), np.percentile(means, 97.5)


def num(x, d=1):
    return f"{x:+.{d}f}".replace(".", ",")


L = ["# D84: diferença pareada contra a *Throughput swap* (mesmo job), IC 95% por bootstrap estratificado por carga "
     "(`polyaxon/d84_pareado.py`)", "",
     "Negativo = melhor que a *Throughput swap* (menos desaceleração, cauda menor); \\* = IC não cruza zero. 2 pares por "
     f"carga: IC frágil. {B} reamostragens.", ""]
for g, loads in GROUPS.items():
    L += [f"## {g}", "", "| política | pares | " + " | ".join(f"{lab} | IC 95%" for _, lab in MET) + " |",
          "|" + " --- |" * (2 + 2 * len(MET))]
    for cfg, name in NAME.items():
        x = R[(R.config == cfg) & R.carga.isin(loads)].copy()
        cells = []
        for k, _ in MET:
            x["delta"] = x[k].to_numpy() - base.loc[x.job, k].to_numpy()
            m, lo, hi = boot(x, loads)
            star = "*" if lo > 0 or hi < 0 else ""
            d = 0 if k == "ttft_p99" else 1
            cells += [f"{num(m, d)}{star}", f"[{num(lo, d)}; {num(hi, d)}]"]
        L.append(f"| {name} | {len(x)} | " + " | ".join(cells) + " |")
    L.append("")
out = "\n".join(L)
print(out)
if len(sys.argv) > 1 and not sys.argv[1].startswith("--"):
    pathlib.Path(sys.argv[1]).write_text(out)
