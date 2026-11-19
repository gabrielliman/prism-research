#!/usr/bin/env python3
"""Candidate target metrics combining response time and fairness between models (2026-11-19, exploratory).

Usage: /mnt/scratch/scheduler/opt-env/bin/python polyaxon/f14_metric_candidates.py <out.md>

Per level (job x arm x workload), from the extracted requests (f14_analysis.py levels/), per model m with requests:
  Apdex_m(k) = (satisfied + tolerating/2) / sent, satisfied = TTFT <= T_m, tolerating = T_m < TTFT <= 4 T_m,
               frustrated = slower or never served; T_m = k x Ĉ_rot(m) (the model's measured swap time,
               reports/registro/c_rot_f14.json, as the S6 deadline), k in {1, 2} (Apdex: Apdex Alliance spec v1.1).
  aggregated over the models: mean (each model counts the same), min (max-min fairness), geometric mean
  (proportional fairness, Mo & Walrand alpha = 1: one model at 0 -> 0), and the plain request-level Apdex
  (what a web dashboard shows: every request counts the same, so popular models dominate).
  Stretch (Bender et al. SODA'98): TTFT / Ĉ_rot(m) per request (unserved: end of run - arrival); worst model's p90.
Averages over the levels of a policy with [min-max]. Sources: apresentacao/r12 (with the 32B, 7 H workloads),
n32/analise (without the 32B, 3 workloads), apresentacao/d76_parcial (new campaign with the 32B, workloads so far).
"""
import json
import math
import pathlib
import sys

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "reports" / "data" / "F14"
SRC = {"r12": D / "apresentacao" / "r12", "n32": D / "n32" / "analise", "d76": D / "apresentacao" / "d76_parcial"}
CROT = {float(k): v["c_rot"] for k, v in
        json.load(open(ROOT / "reports" / "registro" / "c_rot_f14.json"))["sem_preempcao"]["por_pesos_gb"].items()}
NAME = {"A0.2_A1": "Idle eviction 10 s", "A0.4": "Throughput swap", "A2.1": "EDF (5× carga)",
        "A9.2": "Residency-aware VLT (5× carga)", "A0.2_A1_R0": "Idle eviction 10 s + reserva k = 0",
        "A0.4_BF": "Throughput swap + Best-fit victims", "A9.2_BF": "Residency-aware VLT + Best-fit victims",
        "A2.1_S6k2": "EDF", "A14.3_S6k2": "EDF with swap-time slack", "A9.2_S6k2": "Residency-aware VLT",
        "A14.2_S6k2": "Size-aware residency-aware VLT", "A14.8_S5_v3": "Starvation-aware Throughput swap"}
SHOW = {"r12": ["A0.2_A1", "A0.4", "A2.1", "A9.2", "A0.2_A1_R0", "A9.2_BF"],
        "n32": ["A0.2_A1", "A0.4", "A2.1_S6k2", "A9.2_S6k2", "A14.3_S6k2", "A14.2_S6k2", "A14.8_S5_v3"],
        "d76": ["A0.2_A1", "A0.4", "A2.1_S6k2", "A9.2_S6k2", "A14.3_S6k2", "A14.2_S6k2", "A14.8_S5_v3"]}
TITLE = {"r12": "Com o 32B, primeira campanha (7 cenários, 2 repetições; EDF e VLT 1)",
         "n32": "Sem o 32B (3 cenários)", "d76": "Com o 32B, campanha nova (cenários prontos)"}


def crot(w):
    k = min(CROT, key=lambda x: abs(x - w))
    return CROT[k]


def level_metrics(req, weights):
    end = float((req.arrival + req.latency.where(req.status == "ok", 0)).max())
    out, per = {}, []
    for m, r in req.groupby("model"):
        c = crot(weights[m])
        ttft = np.where(r.status == "ok", r.ttft, np.inf)
        row = {"model": m}
        for k in (1, 2):
            T = k * c
            row[f"apdex{k}"] = (np.sum(ttft <= T) + 0.5 * np.sum((ttft > T) & (ttft <= 4 * T))) / len(r)
        wait = np.where(r.status == "ok", r.ttft, end - r.arrival)
        row["stretch_p90"] = float(np.percentile(wait / c, 90))
        row["n"] = len(r)
        per.append(row)
    per = pd.DataFrame(per)
    for k in (1, 2):
        a = per[f"apdex{k}"]
        out[f"req{k}"] = float((a * per.n).sum() / per.n.sum())
        out[f"mean{k}"] = float(a.mean())
        out[f"min{k}"] = float(a.min())
        out[f"geo{k}"] = float(np.exp(np.mean(np.log(a)))) if (a > 0).all() else 0.0
    out["stretch_max"] = float(per.stretch_p90.max())
    return out


def collect(src):
    p = SRC[src]
    n = pd.read_csv(p / "niveis.csv")
    m = pd.read_csv(p / "modelos.csv")
    n = n[n.carga != "c10"]
    rows = []
    for r in n.itertuples():
        if r.config not in SHOW[src]:
            continue
        base = p / "levels" / r.job
        cands = [d for d in base.glob(f"*/{r.cenário}/rate*/requests.csv")
                 if d.parts[-4] == r.config or (r.config.startswith("A14.8") and d.parts[-4].startswith("A14.8"))]
        if len(cands) != 1:
            raise RuntimeError(f"{r.job} {r.config} {r.cenário}: {cands}")
        req = pd.read_csv(cands[0])
        w = m[(m.job == r.job) & (m.config == r.config) & (m.carga == r.carga)].set_index("modelo").pesos_gb.to_dict()
        rows.append({"config": r.config, "carga": r.carga, "job": r.job, **level_metrics(req, w)})
    return pd.DataFrame(rows)


def cell(v, d=2):
    v = [x for x in v if pd.notna(x) and math.isfinite(x)]
    if not v:
        return "—"
    f = lambda x: f"{x:.{d}f}".replace(".", ",")
    return f(np.mean(v)) if len(v) == 1 or max(v) - min(v) < 10 ** -d / 2 else f"{f(np.mean(v))} [{f(min(v))}–{f(max(v))}]"


def main():
    L = ["# Métricas candidatas: tempo de resposta + justiça entre modelos", "",
         "Gerado por `polyaxon/f14_metric_candidates.py`. Apdex por modelo com limiar T = k × o tempo de trazer o modelo "
         "(satisfeito ≤ T, tolerando ≤ 4T, frustrado acima ou não atendido); agregado entre os modelos. Média [mín–máx] "
         "sobre as execuções.", ""]
    for src in ("r12", "n32", "d76"):
        x = collect(src)
        x.to_csv(D / "apresentacao" / f"metricas_{src}.csv", index=False)
        for k in (1, 2):
            L += [f"## {TITLE[src]} — T = {k}× troca", "",
                  "| Política | Apdex por requisição | Apdex médio dos modelos | Apdex do pior modelo | Média geométrica (justiça proporcional) | p90 do esticamento, pior modelo |",
                  "| --- | --- | --- | --- | --- | --- |"]
            for a in SHOW[src]:
                y = x[x.config == a]
                if y.empty:
                    continue
                L.append(f"| {NAME[a]} | {cell(y[f'req{k}'])} | {cell(y[f'mean{k}'])} | {cell(y[f'min{k}'])} | "
                         f"{cell(y[f'geo{k}'])} | {cell(y.stretch_max, 1) if k == 1 else '—'} |")
            L.append("")
    pathlib.Path(sys.argv[1]).write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
