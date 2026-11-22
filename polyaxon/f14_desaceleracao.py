#!/usr/bin/env python3
"""F14 slowdown metrics (2026-11-19): per-model slowdown against running alone, aggregated per run as ANTT, Hmean of
speedups and maximum slowdown; tables per popularity scenario, written into a presentation between markers.

Usage:
  /mnt/scratch/scheduler/opt-env/bin/python polyaxon/f14_desaceleracao.py <tabelas.md> [<apresentação.md>]

Definitions (from the literature, nothing new):
  slowdown_m = mean response time of model m's requests in the shared run / mean response time of the same model with
               the same requests alone on a GPU (dedicated baseline, latencia_ded.json `servico_medio_s`, same scenario)
               - response time = arrival to last token; an unserved request counts until the end of the run (lower bound)
  ANTT       = mean of slowdown_m over the models with requests (Eyerman & Eeckhout, IEEE Micro 2008); lower is better
  Hmean      = harmonic mean of the speedups 1/slowdown_m (Luo, Gummaraju & Franklin, ISPASS 2001) = 1/ANTT;
               higher is better, 1 = as fast as alone
  max        = largest slowdown_m in the run, the worst-treated model (Themis finish-time fairness, NSDI 2020, max rho)
  TTFT p90/p99 over all requests sent (Gabriel 2026-11-19: always shown); an unserved request counts until the end
               of the run (lower bound), as in the slowdown
Per scenario, each cell is the mean [min–max] over the repetitions. Sources: the f14_analysis.py level extracts of the
first campaign with the 32B (apresentacao/r12), the new campaign with the 32B (apresentacao/d76_parcial) and the
no-32B campaign (n32/analise); the no-32B runs use the 15-model dedicated baselines (D77, declared limitation).
"""
import json
import pathlib
import re
import sys

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "reports" / "data" / "F14"
SRC = {"r12": D / "apresentacao" / "r12", "d76": D / "apresentacao" / "d76_parcial", "n32": D / "n32" / "analise",
       "d82": D / "d82" / "analise", "d84": D / "d84" / "analise", "d85": D / "d85" / "analise"}  # D82 base: f14_analysis.py reports/data/F14/d82/analise <validador>/*.csv
SRC = {k: v for k, v in SRC.items() if (v / "niveis.csv").exists()}
DED = json.load(open(ROOT / "reports" / "registro" / "latencia_ded.json"))
NAME = {"A0.2_A1": "Idle eviction 10 s", "A0.4": "Throughput swap", "A2.1": "EDF", "A9.2": "Residency-aware VLT",
        "A0.2_A1_R0": "Idle eviction 10 s + reserva k = 0", "A0.2_A1_R2": "Idle eviction 10 s + reserva k = 2",
        "A0.4_BF": "Throughput swap + Best-fit victims", "A9.2_BF": "Residency-aware VLT + Best-fit victims",
        "A2.1_S6k2": "EDF (prazo 2× troca)", "A14.3_S6k2": "EDF with swap-time slack",
        "A9.2_S6k2": "Residency-aware VLT (prazo 2× troca)", "A14.2_S6k2": "Size-aware residency-aware VLT",
        "A14.8_S5_v3": "Starvation-aware Throughput swap", "A14.9": "Max-slowdown swap",
        "A0.1_A1": "Idle eviction 50 s", "A2.1_S6k2_RA": "EDF + re-arm",
        "A14.3_S6k2_RA": "EDF with swap-time slack + re-arm", "A9.2_S6k2_RA": "Residency-aware VLT + re-arm",
        "A14.9_RA": "Max-slowdown swap + re-arm",
        "A9.2_S6k2_RA_HA": "Residency-aware VLT + re-arm + KV hold (arbiter)",
        "A9.2_S6k2_RA_HF": "Residency-aware VLT + re-arm + KV hold (file)"}
KIND = {"A0.2_A1": "base (Prism)", "A0.4": "base", "A2.1": "base", "A9.2": "base", "A2.1_S6k2": "base",
        "A9.2_S6k2": "base"}
ARMS = {"r12": ["A0.2_A1", "A0.4", "A2.1", "A9.2", "A0.2_A1_R0", "A0.2_A1_R2", "A0.4_BF", "A9.2_BF"],
        "d76": ["A0.2_A1", "A0.4", "A2.1_S6k2", "A9.2_S6k2", "A14.3_S6k2", "A14.2_S6k2", "A14.8_S5_v3"],
        "n32": ["A0.2_A1", "A0.4", "A2.1_S6k2", "A9.2_S6k2", "A14.3_S6k2", "A14.2_S6k2", "A14.8_S5_v3"],
        "d82": ["A0.2_A1", "A0.4", "A2.1_S6k2", "A9.2_S6k2", "A14.3_S6k2", "A14.9"],
        "d84": ["A0.1_A1", "A0.4", "A2.1_S6k2_RA", "A9.2_S6k2_RA", "A14.3_S6k2_RA", "A14.9_RA"],
        "d85": ["A9.2_S6k2_RA", "A9.2_S6k2_RA_HA", "A9.2_S6k2_RA_HF"]}
CAMP = {"r12": "primeira campanha", "d76": "campanha nova", "n32": "sem o 32B", "d82": "base D82",
        "d84": "D84 (re-arm, Idle eviction 50 s)", "d85": "D85 (KV hold: arbiter / file)"}
WN = {"unif": "Uniforme", "g09": "Grandes populares, moderado", "g21": "Grandes populares, extremo",
      "p09": "Pequenos populares, moderado", "p21": "Pequenos populares, extremo", "real": "Popularidade real",
      "g09b": "Grandes populares, com rajadas", "c10": "Controle (8 modelos)", "c1n10": "C1n10 (10 × 8B)",
      "t1": "T1 (12 × 8B)"}
SIZE = {2.3: "1B", 6.0: "3B", 14.2: "7B", 15.0: "8B", 27.5: "14B", 61.0: "32B"}
CLS = [("1–3B", 0, 7), ("4–8B", 7, 17), ("14B", 17, 57), ("32B", 57, 1e9)]


def num(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


def cell(v, d=1, unit=""):
    v = [x for x in v if pd.notna(x)]
    if not v:
        return "—"
    m = float(np.mean(v))
    if len(v) == 1 or max(v) - min(v) < 10 ** -d / 2:
        return f"{num(m, d)}{unit}"
    return f"{num(m, d)}{unit} [{num(min(v), d)}–{num(max(v), d)}]"


def runs(src):
    """One row per run (level) and one per (run, model)."""
    n = pd.read_csv(SRC[src] / "niveis.csv")
    mods = pd.read_csv(SRC[src] / "modelos.csv")
    R, M = [], []
    for r in n.itertuples():
        if r.config not in ARMS[src]:
            continue
        base = SRC[src] / "levels" / r.job
        req_f = [p for p in base.glob(f"*/{r.cenário}/*/requests.csv")
                 if p.parts[-4] == r.config or (r.config.startswith("A14.8") and p.parts[-4].startswith("A14.8"))]
        assert len(req_f) == 1, (r.job, r.config, req_f)
        req = pd.read_csv(req_f[0])
        end = float((req.arrival + req.latency.where(req.status == "ok", 0)).max())
        req["t"] = req.latency.where(req.status == "ok", end - req.arrival)
        ttft = req.ttft.where(req.status == "ok", end - req.arrival)  # unserved: until the end of the run (lower bound)
        ded = DED[r.cenário]
        w = mods[(mods.job == r.job) & (mods.config == r.config) & (mods.carga == r.carga)].set_index("modelo").pesos_gb
        sl = {}
        for m, x in req.groupby("model"):
            sl[m] = x.t.mean() / ded[m]["servico_medio_s"]
            M.append({"src": src, "job": r.job, "config": r.config, "carga": r.carga, "modelo": m,
                      "pesos": round(float(w[m]), 1), "n": len(x), "slowdown": sl[m]})
        s = pd.Series(sl)
        worst = s.idxmax()
        R.append({"src": src, "job": r.job, "config": r.config, "carga": r.carga, "antt": s.mean(),
                  "ttft_p90": float(ttft.quantile(0.9)), "ttft_p99": float(ttft.quantile(0.99)),
                  "hmean": len(s) / s.sum(), "max": s.max(), "pior": SIZE.get(round(float(w[worst]), 1), worst)})
    return pd.DataFrame(R), pd.DataFrame(M)


HEAD = ("| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | "
        "TTFT p90 (s) | TTFT p99 (s) | "
        "1–3B | 4–8B | 14B | 32B |")


def scenario_table(R, M, src, w):
    head = HEAD if src != "n32" else HEAD.replace(" | 32B |", " |")
    L = [head, "|" + " --- |" * (head.count("|") - 1)]
    for a in ARMS[src]:
        x = R[(R.src == src) & (R.config == a) & (R.carga == w)]
        if x.empty:
            continue
        y = M[(M.src == src) & (M.config == a) & (M.carga == w)]
        per_run = y.groupby(["job"])  # class mean of slowdown per run, then mean [min–max] over runs
        cls = []
        for lab, lo, hi in (CLS if src != "n32" else CLS[:3]):
            v = [g[(g.pesos >= lo) & (g.pesos < hi)].slowdown.mean() for _, g in per_run]
            cls.append(cell([u for u in v if pd.notna(u)]) + ("×" if any(pd.notna(u) for u in v) else ""))
        worst = "/".join(sorted(set(x.pior), key=list(SIZE.values()).index))
        L.append(f"| {NAME[a]} | {KIND.get(a, 'modificada')} | {cell(x.antt)}× | {cell(x.hmean, 2)} | "
                 f"{cell(x['max'])}× ({worst}) | "
                 f"{cell(x.ttft_p90, 0)} | {cell(x.ttft_p99, 0)} | " + " | ".join(cls) + " |")
    return "\n".join(L)


def overview(R, src, loads):
    """Policies x scenarios, ANTT."""
    L = ["| Política | Tipo | " + " | ".join(WN[w] for w in loads) + " |", "|" + " --- |" * (len(loads) + 2)]
    for a in ARMS[src]:
        cells = [cell(R[(R.src == src) & (R.config == a) & (R.carga == w)].antt) for w in loads]
        if all(c == "—" for c in cells):
            continue
        L.append(f"| {NAME[a]} | {KIND.get(a, 'modificada')} | " + " | ".join(c + ("×" if c != "—" else "") for c in cells) + " |")
    return "\n".join(L)


def main():
    Rs, Ms = zip(*(runs(s) for s in SRC))
    R, M = pd.concat(Rs), pd.concat(Ms)
    R.to_csv(D / "apresentacao" / "desaceleracao_execucoes.csv", index=False)
    M.to_csv(D / "apresentacao" / "desaceleracao_modelos.csv", index=False)
    T = {}
    for src in SRC:
        loads = [w for w in WN if w in set(R[R.src == src].carga)]
        for w in loads:
            T[f"{src}_{w}"] = scenario_table(R, M, src, w)
        T[f"{src}_resumo"] = overview(R, src, loads)
    out = pathlib.Path(sys.argv[1])
    out.write_text("# Desaceleração por modelo (`polyaxon/f14_desaceleracao.py`)\n\n"
                   + "\n\n".join(f"## {k}\n\n{v}" for k, v in T.items()) + "\n")
    if len(sys.argv) > 2:
        p = pathlib.Path(sys.argv[2])
        s = p.read_text()
        used = []

        def rep(mo):
            used.append(mo.group(2))
            return mo.group(1) + T[mo.group(2)] + mo.group(3)
        p.write_text(re.sub(r"(<!-- tabela:(\w+) -->\n).*?(\n<!-- /tabela -->)", rep, s, flags=re.S))
        print(f"{p.name}: {len(used)} tables; not used: {sorted(set(T) - set(used))}")


if __name__ == "__main__":
    main()
