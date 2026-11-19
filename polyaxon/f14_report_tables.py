#!/usr/bin/env python3
"""F14 report tables (D56 standard + size classes) from polyaxon/f14_analysis.py outputs.

Usage: /mnt/scratch/scheduler/opt-env/bin/python polyaxon/f14_report_tables.py <analysis dir> <out.md> [--title T]

Each cell is the mean over the repetitions of that arm (and over the 7 H workloads in the pooled tables); "reps" says
how many jobs the cell averages. Columns (CLAUDE.md rule 7, D56): TTFT-only 1/2/5 s; TPOT-only 2x and 5x the
model's dedicated P95; combined TTFT < 1 s and TPOT <= 5xP95; TPOT 100 ms (secondary); plus the size-relative
TTFT deadlines S3 kA=5 and S6 kR=1, the worst model at S3 (>= 20 requests), TTFT p50/p90 and deactivations.
"""
import sys

import numpy as np
import pandas as pd

D = sys.argv[1].rstrip("/") + "/"
OUT = sys.argv[2]
TITLE = sys.argv[sys.argv.index("--title") + 1] if "--title" in sys.argv else "Tabelas da F14"
n = pd.read_csv(D + "niveis.csv")
c = pd.read_csv(D + "classes.csv")
ARMS = ["A0.2_A1", "A0.2_A1_R0", "A0.2_A1_R2", "A0.4", "A0.4_BF", "A9.2_BF", "A9.2", "A2.1"]
NAME = {"A0.2_A1": "Idle eviction 10 s", "A0.2_A1_R0": "Idle eviction 10 s + Reservation k=0",
        "A0.2_A1_R2": "Idle eviction 10 s + Reservation k=2", "A0.4": "Throughput swap (with Swap hold)",
        "A0.4_BF": "Throughput swap + Best-fit victims", "A9.2_BF": "Residency-aware VLT + Best-fit victims",
        "A9.2": "Residency-aware VLT", "A2.1": "EDF"}
WN = {"unif": "Uniforme", "g09": "Grandes populares 0,9", "g21": "Grandes populares 2,1", "p09": "Pequenos populares 0,9",
      "p21": "Pequenos populares 2,1", "real": "Popularidade real", "g09b": "Grandes populares 0,9 com rajadas",
      "c10": "Controle de tamanhos (C10)"}
ORDER = ["unif", "g09", "g21", "p09", "p21", "real", "g09b", "c10"]
COLS = [("ttft_1s", "TTFT<1s", 100), ("ttft_2s", "<2s", 100), ("ttft_5s", "<5s", 100),
        ("tpot_2xP95", "TPOT≤2×P95", 100), ("tpot_5xP95", "≤5×P95", 100), ("comb_1s_5xP95", "1s e 5×P95", 100),
        ("tpot_100ms", "TPOT<100ms", 100), ("S3k5_ttft", "S3 kA=5", 100), ("S6k1_ttft", "S6 kR=1", 100),
        ("pior_modelo_S3k5_n20", "pior modelo S3", 100), ("ttft_p50", "TTFT p50 (s)", 1),
        ("ttft_p90", "TTFT p90 (s)", 1), ("trocas_desativacoes", "desativações", 1)]


def f(x, s):
    return "—" if pd.isna(x) else (f"{s * x:.1f}" if s == 100 else f"{x:.1f}")


def table(df, title):
    L = [f"### {title}", "", "| política | reps | " + " | ".join(c[1] for c in COLS) + " |",
         "| --- | --- |" + " --- |" * len(COLS)]
    for a in ARMS:
        x = df[df.config == a]
        if x.empty:
            continue
        reps = x.groupby("carga").size().max()
        L.append(f"| {NAME[a]} | {reps} | " + " | ".join(f(x[k].mean(), s) for k, _, s in COLS) + " |")
    return L + [""]


L = [f"## {TITLE}", ""]
H = n[n.carga != "c10"]
L += table(H, "Média das 7 cargas H")
for w in ORDER:
    L += table(n[n.carga == w], WN[w])
L += ["### Prazo relativo (S3 kA=5) por classe de tamanho, média das 7 cargas H", "",
      "| política | 1–3B | 4–8B | 9–30B | 32B | GB·s/req 1–3B | GB·s/req 4–8B | GB·s/req 9–30B | GB·s/req 32B |",
      "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
HC = c[(c.carga != "c10") & (c.enviadas > 0)].copy()
HC["ratio"] = HC.fracao_gbs / HC.fracao_req
for a in ARMS:
    x = HC[HC.config == a]
    if x.empty:
        continue
    s3 = [x[x.classe == k].S3k5_ttft.mean() for k in ["1-3B", "4-8B", "9-30B", "31-70B"]]
    r = [x[x.classe == k].ratio.mean() for k in ["1-3B", "4-8B", "9-30B", "31-70B"]]
    L.append(f"| {NAME[a]} | " + " | ".join(f(v, 100) for v in s3) + " | " + " | ".join(f"{v:.2f}" for v in r) + " |")
L += ["", "### 32B e 14B no prazo relativo, por carga (média das repetições)", "",
      "| política | " + " | ".join(f"{WN[w]} 32B | 14B" for w in ORDER) + " |", "| --- |" + " --- | --- |" * len(ORDER)]
for a in ARMS:
    x = c[c.config == a]
    if x.empty:
        continue
    cells = []
    for w in ORDER:
        for k in ("31-70B", "9-30B"):
            v = x[(x.carga == w) & (x.classe == k)].S3k5_ttft
            cells.append(f(v.mean() if len(v) else np.nan, 100))
    L.append(f"| {NAME[a]} | " + " | ".join(cells) + " |")
open(OUT, "w").write("\n".join(L) + "\n")
print(f"wrote {OUT}")
