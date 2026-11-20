#!/usr/bin/env python3
"""D82 base campaign summary: per policy, the mean over runs of ANTT, worst-model slowdown, TTFT p90/p99 and
deactivations, pooled over the four 15-model workloads (g09, g21, g09b, real) and over the two equal-size ones
(C1n10, T1), plus the per-workload rank by ANTT and by worst model.

Usage: /mnt/scratch/scheduler/opt-env/bin/python polyaxon/d82_resumo.py [<out.md>]
Inputs: reports/data/F14/apresentacao/desaceleracao_execucoes.csv (src d82, from polyaxon/f14_desaceleracao.py) and
reports/data/F14/d82/analise/niveis.csv (deactivations, from polyaxon/f14_analysis.py).
"""
import pathlib
import sys

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
R = pd.read_csv(ROOT / "reports/data/F14/apresentacao/desaceleracao_execucoes.csv")
R = R[R.src == "d82"]
N = pd.read_csv(ROOT / "reports/data/F14/d82/analise/niveis.csv")[["job", "config", "trocas_desativacoes"]]
R = R.merge(N, on=["job", "config"], how="left")
NAME = {"A0.2_A1": "Idle eviction 10 s", "A0.4": "Throughput swap", "A2.1_S6k2": "EDF",
        "A9.2_S6k2": "Residency-aware VLT", "A14.3_S6k2": "EDF with swap-time slack", "A14.9": "Max-slowdown swap"}
GROUPS = {"com o 32B (g09, g21, g09b, real)": ["g09", "g21", "g09b", "real"], "8B iguais (C1n10, T1)": ["c1n10", "t1"]}
L = ["# Base D82 — resumo (`polyaxon/d82_resumo.py`)", "",
     "Média por carga (2 rep.), depois média das cargas do grupo. ANTT = média das desacelerações por modelo contra "
     "o modelo sozinho; pior = maior desaceleração; TTFT de todas as requisições enviadas.", ""]
for g, loads in GROUPS.items():
    x = R[R.carga.isin(loads)].groupby(["config", "carga"])[["antt", "max", "ttft_p90", "ttft_p99",
                                                            "trocas_desativacoes"]].mean()
    t = x.groupby("config").mean().sort_values("antt")
    rk = x.reset_index().assign(r_antt=lambda d: d.groupby("carga").antt.rank(),
                                r_max=lambda d: d.groupby("carga")["max"].rank())
    rk = rk.groupby("config")[["r_antt", "r_max"]].mean()
    L += [f"## {g}", "", "| política | ANTT | pior modelo | TTFT p90 (s) | TTFT p99 (s) | desativações | posição média "
          "por ANTT | posição média por pior modelo |", "|" + " --- |" * 8]
    for c, r in t.iterrows():
        L.append(f"| {NAME[c]} | {r.antt:.1f}× | {r['max']:.1f}× | {r.ttft_p90:.0f} | {r.ttft_p99:.0f} | "
                 f"{r.trocas_desativacoes:.0f} | {rk.loc[c, 'r_antt']:.1f} | {rk.loc[c, 'r_max']:.1f} |")
    L.append("")
out = "\n".join(x.replace(".", ",") if x.startswith("| ") else x for x in L) + "\n"
print(out)
if len(sys.argv) > 1:
    pathlib.Path(sys.argv[1]).write_text(out)
