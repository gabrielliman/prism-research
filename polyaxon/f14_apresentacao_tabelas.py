#!/usr/bin/env python3
"""Tables of the F14 presentation (2026-11-19 restructure), written into the presentation between markers.

Usage:
  /mnt/scratch/scheduler/opt-env/bin/python polyaxon/f14_apresentacao_tabelas.py <tabelas.md> [<apresentação.md>]

With the presentation path, every block between `<!-- tabela:<name> -->` and `<!-- /tabela -->` is replaced by the
table <name>; the rest of the file is untouched. All tables are also written to <tabelas.md>.

Inputs (f14_analysis.py outputs, with the S6 kR=2 column):
  reports/data/F14/apresentacao/r12         first campaign with the 32B (7 H workloads + C10, reps 1-2; jobs f14p-*)
  reports/data/F14/apresentacao/d76_parcial new campaign with the 32B, the workloads finished so far (jobs f14d76-*)
  reports/data/F14/n32/analise              no-32B campaign (D77: uniform, large popular 0.9, small popular 0.9;
                                            jobs f14n32-*, f14n32v2-r1, f14n32v3-r1)
Main deadline: S6 kR=2 (first token within 2 x the model's measured swap time Ĉ_rot, TTFT only).
Every averaged cell is "mean [min–max]" over the runs (levels) it averages; a cell over one run is the bare value.
"Pior modelo" = the lowest per-model S6 kR=2 attainment in a run (models with requests); "modelos a 0%" = models with
requests and none within the deadline in a run (D74 goal: none); "execuções com modelo a 0%" = runs with at least one.
"""
import pathlib
import re
import sys

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "reports" / "data" / "F14"
SRC = {"r12": D / "apresentacao" / "r12", "d76": D / "apresentacao" / "d76_parcial", "n32": D / "n32" / "analise"}
NAME = {"A0.2_A1": "Idle eviction 10 s", "A0.4": "Throughput swap", "A2.1": "EDF", "A9.2": "Residency-aware VLT",
        "A0.2_A1_R0": "Idle eviction 10 s + reserva k = 0", "A0.2_A1_R2": "Idle eviction 10 s + reserva k = 2",
        "A0.4_BF": "Throughput swap + Best-fit victims", "A9.2_BF": "Residency-aware VLT + Best-fit victims",
        "A2.1_S6k2": "EDF (prazo 2× troca)", "A14.3_S6k2": "EDF with swap-time slack",
        "A9.2_S6k2": "Residency-aware VLT (prazo 2× troca)", "A14.2_S6k2": "Size-aware residency-aware VLT",
        "A14.8_S5_v1": "Starvation-aware Throughput swap v1", "A14.8_S5_v2": "Starvation-aware Throughput swap v2",
        "A14.8_S5_v3": "Starvation-aware Throughput swap"}
WN = {"unif": "Uniforme", "g09": "Grandes populares, moderado", "g21": "Grandes populares, extremo",
      "p09": "Pequenos populares, moderado", "p21": "Pequenos populares, extremo", "real": "Popularidade real",
      "g09b": "Grandes populares, com rajadas", "c10": "Controle (8 modelos)"}
CLS = ["1-3B", "4-8B", "9-30B", "31-70B"]
CLS_LABEL = {"1-3B": "1–3B", "4-8B": "4–8B", "9-30B": "14B", "31-70B": "32B"}
H7 = ["unif", "g09", "g21", "p09", "p21", "real", "g09b"]


def num(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


def cell(vals, scale=100.0, d=1, unit=""):
    """mean [min–max] over the runs; bare value for one run or no spread; — for none."""
    v = [scale * x for x in vals if pd.notna(x)]
    if not v:
        return "—"
    mean = sum(v) / len(v)
    if len(v) == 1 or max(v) - min(v) < 10 ** -d / 2:
        return f"{num(mean, d)}{unit}"
    return f"{num(mean, d)}{unit} [{num(min(v), d)}–{num(max(v), d)}]"


def jain(s):
    """Jain's fairness index over the models' attainment in one run: (Σx)² / (n·Σx²); 1 = all equal, 1/n = one model
    takes everything; NaN if nobody was served (R16 VTC / R17 DRF use max-min; Jain is the usual scalar summary)."""
    x = [v for v in s if pd.notna(v)]
    q = sum(v * v for v in x)
    return sum(x) ** 2 / (len(x) * q) if x and q > 0 else float("nan")


class Data:
    def __init__(self):
        self.n, self.c, self.m = {}, {}, {}
        for k, p in SRC.items():
            n, c, m = (pd.read_csv(p / f) for f in ("niveis.csv", "classes.csv", "modelos.csv"))
            mm = m[m.enviadas > 0]
            per = mm.groupby(["job", "config", "carga"]).agg(pior=("S6k2_ttft", "min"),
                                                     zeros=("S6k2_ttft", lambda s: int((s == 0).sum())),
                                                     jain=("S6k2_ttft", jain))
            self.n[k], self.c[k], self.m[k] = n.join(per, on=["job", "config", "carga"]), c, m

    def runs(self, src, arm, loads, rep1=False):
        n = self.n[src]
        x = n[(n.config == arm) & n.carga.isin(loads)]
        return x[x.job.str.contains("-r1")] if rep1 else x


HEAD = ("| Política | No prazo (2× troca) | TTFT < 1 s | TTFT < 5 s | 1 s e tpot | Pior modelo | Justiça (Jain) | "
        "Modelos a 0% por execução | Execuções com modelo a 0% | TTFT p50 | TTFT p90 | Desativações |")


def summary(d, rows, tipo=False):
    """rows: [(label, src, arm, loads, rep1, tipo_label)]."""
    head = HEAD.replace("| Política |", "| Política | Tipo |") if tipo else HEAD
    L = [head, "|" + " --- |" * (head.count("|") - 1)]
    for label, src, arm, loads, rep1, kind in rows:
        x = d.runs(src, arm, loads, rep1)
        if x.empty:
            continue
        cells = [cell(x.S6k2_ttft), cell(x.ttft_1s), cell(x.ttft_5s), cell(x.comb_1s_5xP95), cell(x.pior),
                 cell(x.jain, 1.0, 2), cell(x.zeros, 1.0), f"{int((x.zeros > 0).sum())} de {len(x)}",
                 cell(x.ttft_p50, 1.0, 1, " s"), cell(x.ttft_p90, 1.0, 0, " s"), cell(x.trocas_desativacoes, 1.0, 0)]
        L.append(f"| {label} | " + (f"{kind} | " if tipo else "") + " | ".join(cells) + " |")
    return "\n".join(L)


def by_class(d, rows, classes=CLS):
    """Per size class, S6 kR=2: mean [min–max] over the runs (each run's class attainment)."""
    L = ["| Política | " + " | ".join(CLS_LABEL[k] for k in classes) + " |", "|" + " --- |" * (len(classes) + 1)]
    for label, src, arm, loads, rep1 in rows:
        c = d.c[src]
        x = c[(c.config == arm) & c.carga.isin(loads) & (c.enviadas > 0)]
        if rep1:
            x = x[x.job.str.contains("-r1")]
        if not x.empty:
            L.append(f"| {label} | " + " | ".join(cell(x[x.classe == k].S6k2_ttft) for k in classes) + " |")
    return "\n".join(L)


def by_class_gbs(d, rows, classes=CLS):
    """Fair share by memory (DRF view, R17): per class, its share of the GPU memory × time (weights × resident
    seconds) over its share of the requests, mean [min–max] over the runs; 1 = memory in proportion to demand."""
    L = ["| Política | " + " | ".join(CLS_LABEL[k] for k in classes) + " |", "|" + " --- |" * (len(classes) + 1)]
    for label, src, arm, loads, rep1 in rows:
        c = d.c[src]
        x = c[(c.config == arm) & c.carga.isin(loads) & (c.fracao_req > 0)]
        if rep1:
            x = x[x.job.str.contains("-r1")]
        if not x.empty:
            L.append(f"| {label} | " + " | ".join(
                cell(x[x.classe == k].fracao_gbs / x[x.classe == k].fracao_req, 1.0, 2) for k in classes) + " |")
    return "\n".join(L)


def by_scenario(d, loads, cols, weights=None):
    """Rows = scenarios, columns = (label, src, arm); cell = mean [min–max] over the reps of the S6 kR=2 attainment of
    the model with these weights (GB), or of the whole run (weights None)."""
    first = "Cenário (% das requisições para ele)" if weights else "Cenário"
    L = [f"| {first} | " + " | ".join(c[0] for c in cols) + " |", "|" + " --- |" * (len(cols) + 1)]
    for w in loads:
        cells, share = [], []
        for label, src, arm in cols:
            if weights is None:
                x = d.n[src]
                vals = x[(x.config == arm) & (x.carga == w)].S6k2_ttft
            else:
                m = d.m[src]
                y = m[(m.config == arm) & (m.carga == w) & (m.pesos_gb.round(1) == weights) & (m.enviadas > 0)]
                vals = y.S6k2_ttft
                share += list(y.fracao_req)
            cells.append(cell(vals))
        if all(c == "—" for c in cells):
            continue
        name = WN[w] + (f" ({num(100 * sum(share) / len(share))}%)" if weights and share else "")
        L.append(f"| {name} | " + " | ".join(cells) + " |")
    return "\n".join(L)


SIZE_LABEL = {2.3: "1B", 6.0: "3B", 14.2: "7B", 15.0: "8B", 27.5: "14B", 61.0: "32B"}


def per_load_detail(d, src, arm, loads, classes=CLS):
    """One policy, one row per scenario sorted by total (hardest first): request share per class, total and per-class
    attainment (S6 kR=2), worst model (its size), Jain, models at 0%, TTFT p50/p90, deactivations; mean [min–max] over
    the reps of the scenario."""
    n, c, m = d.n[src], d.c[src], d.m[src]
    rows = []
    for w in loads:
        x = n[(n.config == arm) & (n.carga == w)]
        if x.empty:
            continue
        cx = c[(c.config == arm) & (c.carga == w)]
        mx = m[(m.config == arm) & (m.carga == w) & (m.enviadas > 0)]
        worst = []
        for (job,), y in mx.groupby(["job"]):
            low = y[y.S6k2_ttft == y.S6k2_ttft.min()]
            worst.append("/".join(sorted({SIZE_LABEL.get(round(g, 1), f"{g:.1f} GB") for g in low.pesos_gb},
                                         key=list(SIZE_LABEL.values()).index)))
        sh = [100 * cx[cx.classe == k].fracao_req.mean() for k in classes]
        share = " / ".join(num(v, 1 if v < 1 else 0) for v in sh)
        per_cls = [cell(cx[(cx.classe == k) & (cx.enviadas > 0)].S6k2_ttft) for k in classes]
        rows.append((x.S6k2_ttft.mean(), f"| {WN[w]} | {share} | {cell(x.S6k2_ttft)} | " + " | ".join(per_cls) +
                     f" | {cell(x.pior)} ({', '.join(sorted(set(worst)))}) | {cell(x.jain, 1.0, 2)} | "
                     f"{cell(x.zeros, 1.0)} | {cell(x.ttft_p50, 1.0, 1, ' s')} | {cell(x.ttft_p90, 1.0, 0, ' s')} | "
                     f"{cell(x.trocas_desativacoes, 1.0, 0)} | {len(x)} |"))
    head = ("| Cenário | % das requisições (" + " / ".join(CLS_LABEL[k] for k in classes) + ") | No prazo (2× troca) | "
            + " | ".join(CLS_LABEL[k] for k in classes) + " | Pior modelo (qual) | Justiça (Jain) | Modelos a 0% | "
            "TTFT p50 | TTFT p90 | Desativações | Execuções |")
    return "\n".join([head, "|" + " --- |" * (head.count("|") - 1)] + [r for _, r in sorted(rows)])


def tables(d):
    D3 = sorted(set(d.n["d76"].carga), key=list(WN).index)
    N3 = sorted(set(d.n["n32"].carga), key=list(WN).index)
    S = lambda src, arms, loads, rep1=False: [(NAME[a], src, a, loads, rep1, "") for a in arms]
    C = lambda src, arms, loads, rep1=False: [(NAME[a], src, a, loads, rep1) for a in arms]
    K = lambda src, arms: [(NAME[a], src, a) for a in arms]
    b_old = ["A0.2_A1", "A0.4", "A2.1", "A9.2"]
    b_n32 = ["A0.2_A1", "A0.4", "A2.1_S6k2", "A9.2_S6k2"]
    T = {}
    T["base32"] = summary(d, S("r12", b_old, H7))  # slide 6
    T["base32_classe"] = by_class(d, C("r12", b_old, H7))
    T["base32_gbs"] = by_class_gbs(d, C("r12", b_old, H7))
    T["idle32_cargas"] = per_load_detail(d, "r12", "A0.2_A1", H7 + ["c10"])
    T["idle_n32_cargas"] = per_load_detail(d, "n32", "A0.2_A1", N3, CLS[:3])
    T["base_n32"] = summary(d, S("n32", b_n32, N3))  # slide 7
    T["base_n32_classe"] = by_class(d, C("n32", b_n32, N3), CLS[:3])
    T["base_n32_gbs"] = by_class_gbs(d, C("n32", b_n32, N3), CLS[:3])
    T["base_n32_cenario"] = by_scenario(d, N3, K("n32", b_n32))
    T["p1_32b"] = by_scenario(d, ["unif", "p09", "real", "g09", "g09b", "g21"], K("r12", b_old), 61.0)  # slide 9
    T["p1_14b"] = by_scenario(d, ["g09", "g09b", "g21"], K("r12", b_old), 27.5)
    res = ["A0.2_A1", "A0.2_A1_R0", "A0.2_A1_R2"]  # slide 10
    T["reserva"] = summary(d, S("r12", res, H7))
    T["reserva_classe"] = by_class(d, C("r12", res, H7))
    T["reserva_gbs"] = by_class_gbs(d, C("r12", res, H7))
    T["reserva_32b"] = by_scenario(d, ["unif", "p09", "real", "g09", "g09b", "g21", "p21"], K("r12", res), 61.0)
    T["p2"] = summary(d, [("Throughput swap, antes (primeira campanha)", "r12", "A0.4", D3, False, ""),  # slide 11
                          ("Throughput swap, corrigida (campanha nova)", "d76", "A0.4", D3, False, ""),
                          ("Idle eviction 10 s, primeira campanha (referência)", "r12", "A0.2_A1", D3, False, ""),
                          ("Idle eviction 10 s, campanha nova (referência)", "d76", "A0.2_A1", D3, False, "")])
    pc = [("Throughput swap, antes", "r12", "A0.4"), ("Throughput swap, corrigida", "d76", "A0.4")]
    T["p2_32b"] = by_scenario(d, D3, pc, 61.0)
    T["p2_14b"] = by_scenario(d, D3, pc, 27.5)
    T["bestfit"] = summary(d, S("r12", ["A0.4", "A0.4_BF", "A9.2", "A9.2_BF"], H7, True))  # slide 12
    sa = ["A0.2_A1", "A0.4", "A14.8_S5_v3"]  # slide 13 (one change: the final version, D79)
    T["p4_n32"] = summary(d, S("n32", sa, N3))
    T["p4_n32_classe"] = by_class(d, C("n32", sa, N3), CLS[:3])
    T["p4_n32_gbs"] = by_class_gbs(d, C("n32", sa, N3), CLS[:3])
    T["p4_n32_cenario"] = by_scenario(d, N3, K("n32", sa))
    sa32 = ["A0.2_A1", "A0.4", "A14.8_S5_v3"]
    T["p4_32"] = summary(d, S("d76", sa32, D3))
    T["p4_32_32b"] = by_scenario(d, D3, K("d76", sa32), 61.0)
    T["p4_32_14b"] = by_scenario(d, D3, K("d76", sa32), 27.5)
    T["p5_32"] = summary(d, [("EDF, antes (prazo 5× a carga)", "r12", "A2.1", D3, False, ""),  # slide 14
                             (NAME["A2.1_S6k2"], "d76", "A2.1_S6k2", D3, False, ""),
                             (NAME["A14.3_S6k2"], "d76", "A14.3_S6k2", D3, False, ""),
                             ("Residency-aware VLT, antes (prazo 5× a carga)", "r12", "A9.2", D3, False, ""),
                             (NAME["A9.2_S6k2"], "d76", "A9.2_S6k2", D3, False, ""),
                             (NAME["A14.2_S6k2"], "d76", "A14.2_S6k2", D3, False, "")])
    dl = ["A2.1_S6k2", "A14.3_S6k2", "A9.2_S6k2", "A14.2_S6k2"]
    T["p5_n32"] = summary(d, S("n32", dl, N3))
    T["p5_n32_classe"] = by_class(d, C("n32", dl, N3), CLS[:3])
    T["p5_n32_gbs"] = by_class_gbs(d, C("n32", dl, N3), CLS[:3])
    B, M, BP = "base", "modificada", "base (Prism)"  # slide 15
    T["final_n32"] = summary(d, [(NAME["A0.2_A1"], "n32", "A0.2_A1", N3, False, BP),
                                 (NAME["A0.4"], "n32", "A0.4", N3, False, B),
                                 (NAME["A2.1_S6k2"], "n32", "A2.1_S6k2", N3, False, B),
                                 (NAME["A9.2_S6k2"], "n32", "A9.2_S6k2", N3, False, B),
                                 (NAME["A14.3_S6k2"], "n32", "A14.3_S6k2", N3, False, M),
                                 (NAME["A14.2_S6k2"], "n32", "A14.2_S6k2", N3, False, M),
                                 (NAME["A14.8_S5_v3"] + " ¹", "n32", "A14.8_S5_v3", N3, False, M)], tipo=True)
    T["final_d76"] = summary(d, [(NAME["A0.2_A1"], "d76", "A0.2_A1", D3, False, BP),
                                 (NAME["A0.4"], "d76", "A0.4", D3, False, B + " ²"),
                                 (NAME["A2.1_S6k2"], "d76", "A2.1_S6k2", D3, False, B),
                                 (NAME["A9.2_S6k2"], "d76", "A9.2_S6k2", D3, False, B),
                                 (NAME["A14.3_S6k2"], "d76", "A14.3_S6k2", D3, False, M),
                                 (NAME["A14.2_S6k2"], "d76", "A14.2_S6k2", D3, False, M),
                                 (NAME["A14.8_S5_v3"], "d76", "A14.8_S5_v3", D3, False, M)], tipo=True)
    old = [(NAME["A0.2_A1"], "A0.2_A1", BP), ("Throughput swap (com o vazamento)", "A0.4", B), (NAME["A2.1"], "A2.1", B),
           (NAME["A9.2"], "A9.2", B), (NAME["A0.2_A1_R0"], "A0.2_A1_R0", M + " (retirada)"),
           (NAME["A0.2_A1_R2"], "A0.2_A1_R2", M + " (retirada)"), (NAME["A0.4_BF"], "A0.4_BF", M),
           (NAME["A9.2_BF"], "A9.2_BF", M)]
    T["final_r12"] = summary(d, [(lab, "r12", a, D3, False, k) for lab, a, k in old], tipo=True)
    T["final_r12_h7"] = summary(d, [(lab, "r12", a, H7, False, k) for lab, a, k in old], tipo=True)
    return T


def apply(path, T):
    s = path.read_text()
    pat = re.compile(r"(<!-- tabela:(\w+) -->\n).*?(\n<!-- /tabela -->)", re.S)
    used = []

    def rep(mo):
        used.append(mo.group(2))
        return mo.group(1) + T[mo.group(2)] + mo.group(3)
    path.write_text(pat.sub(rep, s))
    print(f"{path.name}: {len(used)} tables replaced; not used: {sorted(set(T) - set(used))}")


def main():
    d = Data()
    T = tables(d)
    out = pathlib.Path(sys.argv[1])
    out.write_text("# Tabelas da apresentação da F14 (`polyaxon/f14_apresentacao_tabelas.py`)\n\n"
                   "Cada célula: média [mín–máx] sobre as execuções; prazo principal = 2× o tempo de troca.\n\n"
                   + "\n\n".join(f"## {k}\n\n{v}" for k, v in T.items()) + "\n")
    if len(sys.argv) > 2:
        apply(pathlib.Path(sys.argv[2]), T)


if __name__ == "__main__":
    main()
