#!/usr/bin/env python3
"""D84 summary: the D82 base (without the stuck-reservation fix) and the D84 campaign (deadline-style arms with
PRISM_SWAP_REARM, Idle eviction 50 s) together. Per policy: mean over runs per workload, then over the workloads of
the group, of ANTT, worst-model slowdown, TTFT p90/p99 and deactivations. Anchor check: Throughput swap ran in both
campaigns; its ANTT and median TPOT per workload in D82 vs D84 (rule 3: cross-campaign comparison only if it matches).

Usage: /mnt/scratch/scheduler/opt-env/bin/python polyaxon/d84_resumo.py [<out.md>]
Inputs: reports/data/F14/apresentacao/desaceleracao_execucoes.csv (src d82/d84, polyaxon/f14_desaceleracao.py),
reports/data/F14/{d82,d84}/analise/niveis.csv (polyaxon/f14_analysis.py), raw requests for the TPOT anchor.
"""
import glob
import json
import pathlib
import sys

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
R = pd.read_csv(ROOT / "reports/data/F14/apresentacao/desaceleracao_execucoes.csv")
R = R[R.src.isin(["d82", "d84"])]
N = pd.concat(pd.read_csv(ROOT / f"reports/data/F14/{c}/analise/niveis.csv")[["job", "config", "trocas_desativacoes"]]
              for c in ("d82", "d84"))
R = R.merge(N, on=["job", "config"], how="left")
NAME = {"A0.2_A1": "Idle eviction 10 s", "A0.1_A1": "Idle eviction 50 s", "A0.4": "Throughput swap",
        "A2.1_S6k2": "EDF", "A9.2_S6k2": "Residency-aware VLT", "A14.3_S6k2": "EDF with swap-time slack",
        "A14.9": "Max-slowdown swap"}
R["arm"] = R.apply(lambda r: f"{NAME[r.config.replace('_RA', '')]}{' + re-arm' if r.config.endswith('_RA') else ''}"
                   + (f" ({r.src.upper()})" if r.config == "A0.4" else ""), axis=1)
GROUPS = {"com o 32B (g09, g21, g09b, real)": ["g09", "g21", "g09b", "real"], "8B iguais (C1n10, T1)": ["c1n10", "t1"]}
WN = {"g09": "g09", "g21": "g21", "g09b": "g09b", "real": "real", "c1n10": "C1n10", "t1": "T1"}
L = ["# D82 + D84 — resumo (`polyaxon/d84_resumo.py`)", "",
     "D82: políticas por prazo sem a correção; D84: com a correção das reservas presas (`PRISM_SWAP_REARM`, \"+ re-arm\") "
     "e a *Idle eviction 50 s*. Média por carga (2 rep.), depois média das cargas do grupo. ANTT = média das "
     "desacelerações por modelo contra o modelo sozinho; pior = maior desaceleração; TTFT de todas as requisições.", ""]
for g, loads in GROUPS.items():
    x = R[R.carga.isin(loads)].groupby(["arm", "carga"])[["antt", "max", "ttft_p90", "ttft_p99",
                                                         "trocas_desativacoes"]].mean()
    t = x.groupby("arm").mean().sort_values("antt")
    per = x.antt.unstack()[loads]
    L += [f"## {g}", "", "| política | ANTT | pior modelo | TTFT p90 (s) | TTFT p99 (s) | desativações | "
          + " | ".join(f"ANTT {WN[w]}" for w in loads) + " |", "|" + " --- |" * (6 + len(loads))]
    for a, r in t.iterrows():
        L.append(f"| {a} | {r.antt:.1f}× | {r['max']:.1f}× | {r.ttft_p90:.0f} | {r.ttft_p99:.0f} | "
                 f"{r.trocas_desativacoes:.0f} | " + " | ".join(f"{per.loc[a, w]:.1f}×" for w in loads) + " |")
    L.append("")
# anchor: Throughput swap in both campaigns
rows = []
for w, step in [("g09", "ovl_h_g09"), ("g21", "ovl_h_g21"), ("g09b", "ovl_h_g09b"), ("real", "ovl_h_real"),
                ("c1n10", "ovl_mem"), ("t1", "ovl_trace_big")]:
    for c in ("d82", "d84"):
        tp = []
        for f in glob.glob(f"/mnt/scratch/scheduler/prism-raw/F14/{c}/f14{c}-{w}-r*/outputs/A0.4/{step}/*/requests.json"):
            q = pd.DataFrame(json.load(open(f)))
            tp.append(q[q.status == "ok"].tpot.median() * 1000)
        a = R[(R.src == c) & (R.config == "A0.4") & (R.carga == w)].antt.mean()
        rows.append((w, c, a, sum(tp) / len(tp) if tp else float("nan")))
A = pd.DataFrame(rows, columns=["carga", "camp", "antt", "tpot"]).pivot(index="carga", columns="camp")
L += ["## Âncora: *Throughput swap* nas duas campanhas", "",
      "| carga | ANTT D82 | ANTT D84 | TPOT p50 D82 (ms) | TPOT p50 D84 (ms) | ΔTPOT |", "| --- | --- | --- | --- | --- | --- |"]
for w in WN:
    r = A.loc[w]
    L.append(f"| {WN[w]} | {r[('antt', 'd82')]:.1f}× | {r[('antt', 'd84')]:.1f}× | {r[('tpot', 'd82')]:.1f} | "
             f"{r[('tpot', 'd84')]:.1f} | {100 * (r[('tpot', 'd84')] / r[('tpot', 'd82')] - 1):+.0f}% |")
out = "\n".join(x.replace(".", ",") if x.startswith("| ") else x for x in L) + "\n"
print(out)
if len(sys.argv) > 1:
    pathlib.Path(sys.argv[1]).write_text(out)
