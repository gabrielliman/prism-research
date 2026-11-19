#!/usr/bin/env python3
"""Per-model slowdown on the equal-size campaigns (F5, F6.0, F6.15, F6.16), D81 item 3.

Usage:
  /mnt/scratch/scheduler/opt-env/bin/python polyaxon/desaceleracao_iguais.py <dest dir>

Same definitions as polyaxon/f14_desaceleracao.py (D81 item 2; R22–R24):
  slowdown_m = mean response time (arrival -> last token) of model m's requests in the shared run / the same for the same
               requests with m alone on a GPU (latencia_ded.json `servico_medio_s`, same scenario); an unserved request
               counts until the end of the run (lower bound)
  ANTT = mean slowdown over models; Hmean = 1/ANTT; max = worst model's slowdown.
A level is used only if the phase analysis kept it (its niveis.csv, so the phase's choice of valid/replacement jobs holds)
and the baseline covers the same requests: every model's request count equals the baseline's `n` for that scenario.
Workloads that fail this check (C6n14, C1n14, ...: N differs from the baseline's N, so each model gets other requests)
are listed in the output and left out; no proxy baseline.

Ranking check against the SLO view of each phase: per campaign x workload, arms are ranked by mean ANTT (lower better)
and by mean SLO attainment (higher better), S1 = TTFT < 1 s and TPOT < 100 ms combined (the column every phase has:
`comb_1s` in F5, `S1_comb` in F6) and, for F6, S3 kA=5 combined (`S3k5_comb`); Spearman's rho between the two orders
and whether the best arm is the same.

Outputs in <dest>: execucoes.csv (per level), modelos.csv (per level x model), excluidos.csv (scenario checks),
tabelas.md (per campaign: per-workload ANTT [min–max] / worst model / SLO, pooled table, ranking agreement).
"""
import collections
import json
import multiprocessing as mp
import pathlib
import re
import sys

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "reports" / "data"
DED = json.load(open(ROOT / "reports" / "registro" / "latencia_ded.json"))
CAMPS = {  # label: (validator dir, phase niveis.csv, SLO columns {label: column})
    "F5": (D / "F05" / "camp" / "validador", D / "F05" / "campanha" / "niveis.csv", {"S1": "comb_1s"}),
    "F6.0": (D / "F06" / "f60" / "validador", D / "F06" / "f60" / "analise" / "niveis.csv",
             {"S1": "S1_comb", "S3k5": "S3k5_comb"}),
    "F6.15": (D / "F06" / "f615" / "validador", D / "F06" / "f615" / "analise" / "niveis.csv",
              {"S1": "S1_comb", "S3k5": "S3k5_comb"}),
    "F6.16": (D / "F06" / "f616" / "validador", D / "F06" / "f616" / "analise" / "niveis.csv",
              {"S1": "S1_comb", "S3k5": "S3k5_comb"}),
}
POL = {"edf": "EDF", "lvf": "VLT", "lvfr": "Residency-aware VLT",
       "lvfp": "Residency-aware VLT + per-swap preemption (A9.4)",
       "pred": "Residency-aware VLT + predictive residency (A2.3)", "loss": "Expected-loss eviction (A3.1)",
       "value": "Value swap (A10.1)"}
BASE = {"A0.1": "Idle eviction 50 s sem A1 (Prism original)", "A0.1_A1": "Idle eviction 50 s", "A0.2_A1": "Idle eviction 10 s",
        "A0.4": "Throughput swap", "A0.4p": "Throughput swap + preemption"}
PRAZO = {"S3k5": "S3 kA=5", "S6k1": "1× troca", "S6k2": "2× troca", "S6k4": "4× troca"}


def name(cfg):
    if cfg in BASE:
        return BASE[cfg]
    m = re.match(r"(\w+?)_(S\dk\d)_(p0|p1|ps)$", cfg)
    if not m:
        return cfg
    pol, lv, p = m.groups()
    return f"{POL.get(pol, pol)}{' + preemption' if p == 'p1' else ''} ({PRAZO.get(lv, lv)})"


def level_paths(vdir):
    """(job, config) -> raw level dir, from the validator CSVs (VALIDA only)."""
    out = {}
    for f in sorted(vdir.glob("*.csv")):
        for r in pd.read_csv(f).itertuples():
            if r.status != "VALIDA" or not str(r.level).startswith("outputs/"):
                continue
            cfg = r.level.split("/")[1]
            out[(f.stem, cfg)] = pathlib.Path(r.root) / r.level
    return out


def one(args):
    camp, job, carga, rep, cfg, scen, path, slo = args
    req = json.load(open(path / "requests.json"))
    ded = DED.get(scen, {})
    cnt = collections.Counter(x["model"] for x in req)
    dn = {m: v["n"] for m, v in ded.items() if m.startswith("model")}
    if dict(cnt) != dn:
        return None, None, {"campanha": camp, "carga": carga, "cenário": scen, "job": job, "config": cfg,
                            "modelos": len(cnt), "modelos_base": len(dn),
                            "motivo": "contagens por modelo diferentes da base dedicada"}
    end = max(x["arrival"] + (x["latency"] if x["status"] == "ok" else 0) for x in req)
    t = collections.defaultdict(list)
    for x in req:
        t[x["model"]].append(x["latency"] if x["status"] == "ok" else end - x["arrival"])
    sl = {m: float(np.mean(v)) / ded[m]["servico_medio_s"] for m, v in t.items()}
    ttft = np.array([x["ttft"] if x["status"] == "ok" else end - x["arrival"] for x in req])  # unserved: lower bound
    s = pd.Series(sl)
    row = {"campanha": camp, "job": job, "carga": carga, "rep": rep, "config": cfg, "política": name(cfg),
           "cenário": scen, "antt": s.mean(), "ttft_p90": float(np.quantile(ttft, 0.9)),
           "ttft_p99": float(np.quantile(ttft, 0.99)), "hmean": len(s) / s.sum(), "max": s.max(), "pior": s.idxmax(),
           "nao_atendidas": sum(x["status"] != "ok" for x in req), **slo}
    mods = [{"campanha": camp, "job": job, "carga": carga, "config": cfg, "modelo": m, "n": cnt[m], "slowdown": v}
            for m, v in sl.items()]
    return row, mods, None


def tasks():
    for camp, (vdir, niv, slo_cols) in CAMPS.items():
        paths = level_paths(vdir)
        n = pd.read_csv(niv)
        for r in n.itertuples(index=False):
            r = r._asdict()
            p = paths.get((r["job"], r["config"]))
            if p is None:
                print(f"{camp}: no VALIDA raw level for {r['job']} {r['config']}", file=sys.stderr)
                continue
            yield (camp, r["job"], r["carga"], int(r["rep"]), r["config"], r["cenário"], p,
                   {k: r[c] for k, c in slo_cols.items()})


def num(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


def cell(v, d=1):
    v = [x for x in v if pd.notna(x)]
    if not v:
        return "—"
    m = float(np.mean(v))
    if len(v) == 1 or max(v) - min(v) < 10 ** -d / 2:
        return num(m, d)
    return f"{num(m, d)} [{num(min(v), d)}–{num(max(v), d)}]"


def spearman(a, b):
    ra, rb = pd.Series(a).rank(), pd.Series(b).rank()
    return float(np.corrcoef(ra, rb)[0, 1]) if len(a) > 2 else float("nan")


def tables(R, X):
    L = ["# Desaceleração por modelo nas campanhas com modelos de tamanho igual (`polyaxon/desaceleracao_iguais.py`)", "",
         "ANTT = média das desacelerações por modelo contra o modelo sozinho (menor é melhor); pior = maior desaceleração; "
         "TTFT p90/p99 de todas as requisições enviadas (não atendida conta até o fim da execução); SLO S1 = TTFT < 1 s e TPOT < 100 ms, % das requisições enviadas; S3k5 = prazo S3 kA=5 combinado (F6). "
         "Cada célula: média [mín–máx] das repetições. Ordem das linhas: ANTT média.", ""]
    if not X.empty:
        ex = X.groupby(["campanha", "carga", "cenário"]).agg(niveis=("job", "size"), modelos=("modelos", "max"),
                                                              base=("modelos_base", "max")).reset_index()
        L += ["## Fora da análise (a base dedicada não cobre as mesmas requisições)", "",
              "| campanha | carga | cenário | níveis | modelos na execução | modelos na base |", "| --- | --- | --- | --- | --- | --- |"]
        L += [f"| {r.campanha} | {r.carga} | {r.cenário} | {r.niveis} | {r.modelos} | {r.base} |" for r in ex.itertuples()]
        L.append("")
    agree = []
    for camp in CAMPS:
        C = R[R.campanha == camp]
        if C.empty:
            continue
        slos = [k for k in ("S1", "S3k5") if k in C and C[k].notna().any()]
        loads = list(dict.fromkeys(C.carga))
        L += [f"## {camp}", ""]
        for w in loads + ["média"]:
            if w == "média":  # pooled: mean over workloads of the per-workload means; only arms present in all loads
                g = C.groupby(["config", "carga"]).agg(antt=("antt", "mean"), mx=("max", "mean"), p90=("ttft_p90", "mean"),
                                                       p99=("ttft_p99", "mean"),
                                                       **{s: (s, "mean") for s in slos}).reset_index()
                full = g.groupby("config").carga.nunique() == len(loads)
                g = g[g.config.isin(full[full].index)]
                T = g.groupby("config").agg(antt=("antt", "mean"), mx=("mx", "mean"), p90=("p90", "mean"),
                                            p99=("p99", "mean"), **{s: (s, "mean") for s in slos})
                T = T.sort_values("antt")
                L += [f"### Média das {len(loads)} cargas ({', '.join(loads)})", "",
                      "| política | código | ANTT | pior modelo | TTFT p90 (s) | TTFT p99 (s) | "
                      + " | ".join(f"SLO {s}" for s in slos) + " |", "|" + " --- |" * (6 + len(slos))]
                for cfg, r in T.iterrows():
                    L.append(f"| {name(cfg)} | {cfg} | {num(r.antt)}× | {num(r.mx)}× | {num(r.p90, 0)} | {num(r.p99, 0)} | "
                             + " | ".join(f"{100 * r[s]:.1f}" for s in slos) + " |")
            else:
                W = C[C.carga == w]
                T = W.groupby("config").agg(antt=("antt", "mean"), **{s: (s, "mean") for s in slos}).sort_values("antt")
                L += [f"### {w} ({W.cenário.iloc[0]}, {W.rep.nunique()} rep.)", "",
                      "| política | código | ANTT | Hmean | pior modelo | TTFT p90 (s) | TTFT p99 (s) | "
                      + " | ".join(f"SLO {s}" for s in slos) + " |", "|" + " --- |" * (7 + len(slos))]
                for cfg in T.index:
                    x = W[W.config == cfg]
                    L.append(f"| {name(cfg)} | {cfg} | {cell(x.antt)}× | {cell(x.hmean, 2)} | {cell(x['max'])}× | "
                             f"{cell(x.ttft_p90, 0)} | {cell(x.ttft_p99, 0)} | "
                             + " | ".join(cell(100 * x[s]) for s in slos) + " |")
            for s in slos:
                b_antt, b_slo = T.antt.idxmin(), T[s].idxmax()
                agree.append({"campanha": camp, "carga": w, "slo": s, "braços": len(T),
                              "spearman": spearman(T.antt, -T[s]), "melhor_antt": b_antt, "melhor_slo": b_slo,
                              "pior_antt": T.antt.idxmax(), "pior_slo": T[s].idxmin()})
            L.append("")
    A = pd.DataFrame(agree)
    L += ["## Concordância entre a ordem por ANTT e a ordem por SLO", "",
          "ρ de Spearman entre as duas ordens (1 = mesma ordem; o SLO entra com sinal trocado, maior é melhor).", "",
          "| campanha | carga | SLO | braços | ρ | melhor por ANTT | melhor por SLO | pior por ANTT | pior por SLO |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in A.itertuples():
        L.append(f"| {r.campanha} | {r.carga} | {r.slo} | {r.braços} | {num(r.spearman, 2)} | {name(r.melhor_antt)} | "
                 f"{name(r.melhor_slo)} | {name(r.pior_antt)} | {name(r.pior_slo)} |")
    # the same without the idle-eviction arms (they win the SLO by starving models): do the swapping policies agree?
    L += ["", "Só as políticas que trocam (sem as *Idle eviction*), média das cargas:", "",
          "| campanha | SLO | braços | ρ |", "| --- | --- | --- | --- |"]
    for camp in CAMPS:
        C = R[(R.campanha == camp) & ~R.config.str.startswith(("A0.1", "A0.2"))]
        loads = list(dict.fromkeys(C.carga))
        for s in [k for k in ("S1", "S3k5") if k in C and C[k].notna().any()]:
            g = C.groupby(["config", "carga"])[["antt", s]].mean().reset_index()
            full = g.groupby("config").carga.nunique() == len(loads)
            T = g[g.config.isin(full[full].index)].groupby("config")[["antt", s]].mean()
            L.append(f"| {camp} | {s} | {len(T)} | {num(spearman(T.antt, -T[s]), 2)} |")
    # paired difference against Throughput swap: same job = same window (rule 3); 95% t interval over the jobs
    rng = np.random.default_rng(1)

    def boot(d, carga, B=10000):
        """Stratified bootstrap of the mean over the jobs, by workload (as polyaxon/f615_compare.py)."""
        groups = [d[carga == w].to_numpy() for w in carga.unique()]
        s = sum(g[rng.integers(0, len(g), (B, len(g)))].sum(1) for g in groups) / len(d)
        return d.mean(), np.quantile(s, 0.025), np.quantile(s, 0.975)
    L += ["", "## Diferença pareada de ANTT contra a *Throughput swap* (mesmo job), IC 95% por bootstrap estratificado por carga", "",
          "Negativo = menos desaceleração que a *Throughput swap*; \\* = IC não cruza zero. Com 2 rep. por carga (F6.0, F6.16) o IC é frágil.", "",
          "| campanha | política | código | jobs | Δ ANTT (×) | IC 95% | Δ pior modelo (×) | IC 95% |",
          "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    P = []
    for camp in CAMPS:
        C = R[R.campanha == camp]
        base = C[C.config == "A0.4"].set_index("job")
        for cfg in sorted(set(C.config) - {"A0.4"}):
            x = C[C.config == cfg].set_index("job")
            j = x.index.intersection(base.index)
            if len(j) < 2:
                continue
            row = {"campanha": camp, "config": cfg, "jobs": len(j)}
            for k in ("antt", "max"):
                d = (x.loc[j, k] - base.loc[j, k]).astype(float)
                row[f"d_{k}"], row[f"lo_{k}"], row[f"hi_{k}"] = boot(d, x.loc[j, "carga"])
            P.append(row)
    P = pd.DataFrame(P).sort_values(["campanha", "d_antt"])
    for r in P.itertuples():
        def ci(k):
            lo, hi = getattr(r, f"lo_{k}"), getattr(r, f"hi_{k}")
            return f"{num(getattr(r, f'd_{k}'))}{'*' if lo > 0 or hi < 0 else ''}", f"[{num(lo)}; {num(hi)}]"
        a, b = ci("antt"), ci("max")
        L.append(f"| {r.campanha} | {name(r.config)} | {r.config} | {r.jobs} | {a[0]} | {a[1]} | {b[0]} | {b[1]} |")
    return "\n".join(L) + "\n", A


def main():
    dest = pathlib.Path(sys.argv[1])
    dest.mkdir(parents=True, exist_ok=True)
    with mp.Pool(16) as pool:
        res = pool.map(one, list(tasks()), chunksize=4)
    R = pd.DataFrame([r for r, _, _ in res if r])
    M = pd.DataFrame([m for _, ms, _ in res if ms for m in ms])
    X = pd.DataFrame([x for _, _, x in res if x])
    R.to_csv(dest / "execucoes.csv", index=False)
    M.to_csv(dest / "modelos.csv", index=False)
    X.to_csv(dest / "excluidos.csv", index=False)
    md, A = tables(R, X)
    A.to_csv(dest / "concordancia.csv", index=False)
    (dest / "tabelas.md").write_text(md)
    print(f"{len(R)} levels used, {len(X)} excluded; tables in {dest / 'tabelas.md'}")


if __name__ == "__main__":
    main()
