#!/usr/bin/env python3
"""Tables of the F14 presentation (2026-11-19 restructure): baselines, problems, fixes, results, with and without the 32B.

Usage: /mnt/scratch/scheduler/opt-env/bin/python polyaxon/f14_apresentacao_tabelas.py <out.md>

Inputs (f14_analysis.py outputs, all with the S6 kR=2 column):
  reports/data/F14/apresentacao/r12         old campaign with the 32B (7 H workloads + C10, reps 1-2; jobs f14p-*)
  reports/data/F14/apresentacao/d76_parcial D76 campaign with the 32B, the workloads finished so far (jobs f14d76-*)
  reports/data/F14/n32/analise              no-32B campaign (D77; uniform, large popular 0.9, small popular 0.9;
                                            jobs f14n32-*, f14n32v2-r1, f14n32v3-r1)
Main deadline: S6 kR=2 (first token within 2 x the model's measured swap time Ĉ_rot, TTFT only), the deadline the
D75/D76 policies target. Every cell is the mean over workloads (and reps) of the per-level value. "0% models" = models
with requests in the level and none served within the deadline (D74 goal: none), mean per level (run).
"""
import pathlib
import sys

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "reports" / "data" / "F14"
SRC = {"r12": D / "apresentacao" / "r12", "d76": D / "apresentacao" / "d76_parcial", "n32": D / "n32" / "analise"}
NAME = {"A0.2_A1": "Idle eviction 10 s", "A0.4": "Throughput swap", "A2.1": "EDF", "A9.2": "Residency-aware VLT",
        "A0.2_A1_R0": "Idle eviction 10 s + Memory reservation k=0", "A0.2_A1_R2": "Idle eviction 10 s + Memory reservation k=2",
        "A0.4_BF": "Throughput swap + Best-fit victims", "A9.2_BF": "Residency-aware VLT + Best-fit victims",
        "A2.1_S6k2": "EDF (prazo 2× troca)", "A14.3_S6k2": "EDF with swap-time slack",
        "A9.2_S6k2": "Residency-aware VLT (prazo 2× troca)", "A14.2_S6k2": "Size-aware residency-aware VLT",
        "A14.8_S5_v1": "Starvation-aware Throughput swap v1", "A14.8_S5_v2": "Starvation-aware Throughput swap v2",
        "A14.8_S5_v3": "Starvation-aware Throughput swap v3"}
WN = {"unif": "Uniforme", "g09": "Grandes populares 0,9", "g21": "Grandes populares 2,1", "p09": "Pequenos populares 0,9",
      "p21": "Pequenos populares 2,1", "real": "Popularidade real", "g09b": "Grandes populares 0,9 com rajadas", "c10": "Controle (8 modelos)"}
CLS = ["1-3B", "4-8B", "9-30B", "31-70B"]


def load(k):
    p = SRC[k]
    n, c, m = (pd.read_csv(p / f) for f in ("niveis.csv", "classes.csv", "modelos.csv"))
    for x in (n, c, m):
        x["fonte"] = k
    return n, c, m


def pct(x):
    return "—" if pd.isna(x) else f"{100 * x:.1f}".replace(".", ",")


def sec(x):
    return "—" if pd.isna(x) else f"{x:.1f}".replace(".", ",")


def zeros(m, lv):
    """Models with requests and 0 within S6 kR=2, per level -> Series indexed like lv."""
    z = m[(m.enviadas > 0) & (m.S6k2_ttft == 0)].groupby(["job", "config"]).size()
    return lv.apply(lambda r: int(z.get((r.job, r.config), 0)), axis=1)


def summary(n, m, arms, loads, title, L):
    lv = n[n.config.isin(arms) & n.carga.isin(loads)].copy()
    lv["zeros"] = zeros(m, lv)
    L += [f"### {title}", "",
          "| Política | Prazo 2× troca | TTFT < 1 s | TTFT < 5 s | 1 s e geração 5×P95 | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 | Desativações | Níveis |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for a in arms:
        x = lv[lv.config == a]
        if x.empty:
            continue
        L.append(f"| {NAME[a]} | {pct(x.S6k2_ttft.mean())} | {pct(x.ttft_1s.mean())} | {pct(x.ttft_5s.mean())} | "
                 f"{pct(x.comb_1s_5xP95.mean())} | {pct(worst(m, x))} | "
                 f"{sec(x.zeros.mean())} | {sec(x.ttft_p50.mean())} s | {sec(x.ttft_p90.mean())} s | {x.trocas_desativacoes.mean():.0f} | {len(x)} |")
    L.append("")


def worst(m, lv):
    """Mean over levels of the worst model within S6 kR=2 (models with requests)."""
    mm = m[m.enviadas > 0]
    w = [mm[(mm.job == r.job) & (mm.config == r.config)].S6k2_ttft.min() for r in lv.itertuples()]
    return sum(w) / len(w) if w else float("nan")


def by_class(c, arms, loads, title, L):
    x = c[c.config.isin(arms) & c.carga.isin(loads) & (c.enviadas > 0)]
    L += [f"### {title}", "", "| Política | " + " | ".join(CLS) + " |", "| --- |" + " --- |" * len(CLS)]
    for a in arms:
        y = x[x.config == a]
        if y.empty:
            continue
        L.append(f"| {NAME[a]} | " + " | ".join(pct(y[y.classe == k].S6k2_ttft.mean()) for k in CLS) + " |")
    L.append("")


def by_load_model(m, arms, loads, weights, title, L):
    """One model size (weights GB) per workload, S6 kR=2, mean over reps."""
    x = m[m.config.isin(arms) & m.carga.isin(loads) & (m.pesos_gb.round(1) == weights) & (m.enviadas > 0)]
    L += [f"### {title}", "", "| Cenário (% das requisições para ele) | " + " | ".join(NAME[a] for a in arms) + " |",
          "| --- |" + " --- |" * len(arms)]
    for w in loads:
        y = x[x.carga == w]
        if y.empty:
            continue
        share = y.fracao_req.mean()
        L.append(f"| {WN[w]} ({pct(share)}%) | " + " | ".join(pct(y[y.config == a].S6k2_ttft.mean()) for a in arms) + " |")
    L.append("")


def per_load(n, arms, loads, title, L):
    x = n[n.config.isin(arms) & n.carga.isin(loads)]
    L += [f"### {title}", "", "| Cenário | " + " | ".join(NAME[a] for a in arms) + " |", "| --- |" + " --- |" * len(arms)]
    for w in loads:
        y = x[x.carga == w]
        if not y.empty:
            L.append(f"| {WN[w]} | " + " | ".join(pct(y[y.config == a].S6k2_ttft.mean()) for a in arms) + " |")
    L.append("")


def main():
    out = pathlib.Path(sys.argv[1])
    (rn, rc, rm), (dn, dc, dm), (nn, nc, nm) = load("r12"), load("d76"), load("n32")
    H7 = ["unif", "g09", "g21", "p09", "p21", "real", "g09b"]
    D3 = sorted(set(dn.carga), key=list(WN).index)
    N3 = sorted(set(nn.carga), key=list(WN).index)
    BASE_OLD = ["A0.2_A1", "A0.4", "A2.1", "A9.2"]
    L = ["# Tabelas da apresentação da F14 (geradas por `polyaxon/f14_apresentacao_tabelas.py`)", "",
         f"Cargas com o 32B na campanha da D76 até agora: {', '.join(WN[w] for w in D3)}.", ""]
    L.append("## A. Linhas de base")
    summary(rn, rm, BASE_OLD, H7, "A1. Com o 32B, 7 cenários (campanha F14, 2 repetições; EDF e VLT 1 repetição, prazo interno S3)", L)
    by_class(rc, BASE_OLD, H7, "A2. Por classe de tamanho, com o 32B (prazo 2× troca)", L)
    by_load_model(rm, BASE_OLD, H7, 61.0, "A3. O 32B por cenário (prazo 2× troca)", L)
    by_load_model(rm, BASE_OLD, H7, 27.5, "A4. O 14B por cenário (prazo 2× troca)", L)
    summary(nn, nm, ["A0.2_A1", "A0.4", "A2.1_S6k2", "A9.2_S6k2"], N3, "A5. Sem o 32B, 3 cenários (1 repetição)", L)
    by_class(nc, ["A0.2_A1", "A0.4", "A2.1_S6k2", "A9.2_S6k2"], N3, "A6. Sem o 32B, por classe (prazo 2× troca)", L)
    by_load_model(nm, ["A0.2_A1", "A0.4", "A2.1_S6k2", "A9.2_S6k2"], N3, 27.5, "A7. Sem o 32B: o 14B por cenário", L)
    per_load(nn, ["A0.2_A1", "A0.4", "A2.1_S6k2", "A9.2_S6k2"], N3, "A8. Sem o 32B, total por cenário (prazo 2× troca)", L)

    L.append("## B. Reserva de memória (Idle eviction 10 s)")
    arms = ["A0.2_A1", "A0.2_A1_R0", "A0.2_A1_R2"]
    summary(rn, rm, arms, H7, "B1. Com o 32B, 7 cenários, 2 repetições", L)
    by_class(rc, arms, H7, "B2. Por classe", L)
    by_load_model(rm, arms, H7, 61.0, "B3. O 32B por cenário", L)

    L.append("## C. Best-fit victims (campanha F14, repetição 1)")
    arms = ["A0.4", "A0.4_BF", "A9.2", "A9.2_BF"]
    summary(rn[rn.job.str.contains("-r1")], rm[rm.job.str.contains("-r1")], arms, H7, "C1. Com o 32B, 7 cenários, repetição 1", L)

    L.append("## D. Throughput swap com a retenção corrigida (P18) e Starvation-aware Throughput swap")
    d_arms = ["A0.2_A1", "A0.4", "A14.8_S5_v3"]
    summary(rn, rm, ["A0.2_A1", "A0.4"], D3, "D1. Antes (campanha F14), mesmos cenários da D76", L)
    summary(dn, dm, d_arms, D3, "D2. Depois (campanha D76), com o 32B", L)
    by_load_model(dm, d_arms, D3, 61.0, "D3. D76: o 32B por cenário", L)
    by_load_model(dm, d_arms, D3, 27.5, "D4. D76: o 14B por cenário", L)
    n_arms = ["A0.2_A1", "A0.4", "A14.8_S5_v1", "A14.8_S5_v2", "A14.8_S5_v3"]
    summary(nn, nm, n_arms, N3, "D5. Sem o 32B (v2 e v3 em jobs à parte)", L)
    by_class(nc, n_arms, N3, "D6. Sem o 32B, por classe", L)
    per_load(nn, n_arms, N3, "D7. Sem o 32B, total por cenário", L)

    L.append("## E. Políticas por prazo com o prazo de troca e as adaptações ao tamanho")
    e_arms = ["A2.1_S6k2", "A14.3_S6k2", "A9.2_S6k2", "A14.2_S6k2"]
    summary(rn, rm, ["A2.1", "A9.2"], D3, "E1. Antes (prazo S3, campanha F14), mesmos cenários da D76", L)
    summary(dn, dm, e_arms, D3, "E2. Depois (D76), com o 32B", L)
    summary(nn, nm, e_arms, N3, "E3. Sem o 32B", L)
    by_class(nc, e_arms, N3, "E4. Sem o 32B, por classe", L)

    L.append("## F. Tabela final: linhas de base contra as estratégias modificadas")
    allm = ["A0.2_A1", "A0.4", "A2.1_S6k2", "A9.2_S6k2", "A14.3_S6k2", "A14.2_S6k2", "A14.8_S5_v1", "A14.8_S5_v2", "A14.8_S5_v3"]
    summary(nn, nm, allm, N3, "F1. Sem o 32B (3 cenários)", L)
    summary(dn, dm, ["A0.2_A1", "A0.4", "A2.1_S6k2", "A9.2_S6k2", "A14.3_S6k2", "A14.2_S6k2", "A14.8_S5_v3"], D3,
            f"F2. Com o 32B, campanha D76 ({len(D3)} cenários até agora)", L)
    summary(rn, rm, ["A0.2_A1", "A0.4", "A2.1", "A9.2", "A0.2_A1_R0", "A0.2_A1_R2", "A0.4_BF", "A9.2_BF"], D3,
            "F3. Com o 32B, campanha F14, os mesmos cenários", L)
    out.write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
