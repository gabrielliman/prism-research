#!/usr/bin/env python3
"""Tables and figures of the report "2026-11-23 Desaceleração por modelo, reservas presas e re-arm (SGLang)" (D82, D84,
D85, D86). Everything comes from outputs already in the repo (and the raw runs for the reservation and TPOT counts):

  reports/data/F14/apresentacao/desaceleracao_execucoes.csv   per-run ANTT / worst model / TTFT p90, p99
                                                              (polyaxon/f14_desaceleracao.py)
  reports/data/F14/{d82,d84}/analise/niveis.csv               SLO columns, deactivations (polyaxon/f14_analysis.py)
  /mnt/scratch/scheduler/prism-raw/F14/{d82,d84}/.../decisions.jsonl, requests.json   reservations, TPOT anchor
  reports/data/F14/d85/compara.md                             D85 table (polyaxon/d85_compara.py)
  reports/data/F14/{d82,d84}/analise/levels/<job>/<arm>/...   timelines (polyaxon/ovl_plots.py)

Usage: /mnt/scratch/scheduler/opt-env/bin/python polyaxon/rel_desaceleracao_reservas.py <data dir> <figure dir> [<report.md>]
Writes <data dir>/tabelas.md (one "## <key>" section per table) and <figure dir>/linha_*.png; with <report.md>, fills its
"<!-- tabela:<key> -->" ... "<!-- /tabela -->" blocks with the tables.
"""
import re
import collections
import glob
import json
import os
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = pathlib.Path(__file__).resolve().parent.parent
F14 = ROOT / "reports/data/F14"
RAW = pathlib.Path("/mnt/scratch/scheduler/prism-raw/F14")
OUT, FIG = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

BASE = {"A0.2_A1": "Idle eviction 10 s", "A0.1_A1": "Idle eviction 50 s", "A0.4": "Throughput swap",
        "A2.1_S6k2": "EDF", "A9.2_S6k2": "Residency-aware VLT", "A14.3_S6k2": "EDF with swap-time slack",
        "A14.9": "Max-slowdown swap"}


def arm_name(src, cfg):
    n = BASE[cfg.replace("_RA", "")] + (" + re-arm" if cfg.endswith("_RA") else "")
    return n + (f" ({src.upper()})" if cfg == "A0.4" else "")


ORDER = ["Residency-aware VLT + re-arm", "Residency-aware VLT", "Max-slowdown swap + re-arm", "Max-slowdown swap",
         "EDF with swap-time slack + re-arm", "EDF with swap-time slack", "EDF + re-arm", "EDF",
         "Throughput swap (D84)", "Throughput swap (D82)", "Idle eviction 10 s", "Idle eviction 50 s"]
WN = {"g09": "g09 (grandes populares, moderado)", "g21": "g21 (grandes populares, extremo)",
      "g09b": "g09b (grandes populares, com rajadas)", "real": "real (popularidade real)",
      "c1n10": "C1n10 (10 × 8B)", "t1": "T1 (12 × 8B)"}
G32, G8 = ["g09", "g21", "g09b", "real"], ["c1n10", "t1"]

R = pd.read_csv(F14 / "apresentacao/desaceleracao_execucoes.csv")
R = R[R.src.isin(["d82", "d84"])]
N = pd.concat(pd.read_csv(F14 / f"{c}/analise/niveis.csv").assign(src=c) for c in ("d82", "d84"))
R = R.merge(N, on=["src", "job", "config", "carga"], how="left", suffixes=("", "_niveis"))  # TTFT: all sent requests
R["arm"] = [arm_name(s, c) for s, c in zip(R.src, R.config)]


def num(x, d=1):
    return "—" if pd.isna(x) else f"{x:.{d}f}".replace(".", ",")


def rng(v, d=1, unit=""):
    v = [x for x in v if pd.notna(x)]
    if not v:
        return "—"
    s = num(np.mean(v), d) + unit
    if len(v) > 1 and max(v) - min(v) >= 10 ** -d / 2:
        s += f" [{num(min(v), d)}–{num(max(v), d)}]"
    return s


T = {}

# 1. per workload: every arm of D82 and D84
for w in G32 + G8:
    x = R[R.carga == w]
    L = ["| política | ANTT | pior modelo | TTFT p90 (s) | TTFT p99 (s) | desativações |", "|" + " --- |" * 6]
    for a in ORDER:
        y = x[x.arm == a]
        if y.empty:
            continue
        L.append(f"| {a} | {rng(y.antt)}× | {rng(y['max'])}× ({'/'.join(sorted(set(y.pior)))}) | {rng(y.ttft_p90, 0)} | "
                 f"{rng(y.ttft_p99, 0)} | {rng(y.trocas_desativacoes, 0)} |")
    T[f"carga_{w}"] = "\n".join(L)

# 2. groups: mean per workload (2 reps), then over the group's workloads
SLO = [("ttft_1s", "TTFT < 1 s"), ("ttft_2s", "< 2 s"), ("ttft_5s", "< 5 s"), ("tpot_2xP95", "TPOT ≤ 2×P95"),
       ("tpot_5xP95", "≤ 5×P95"), ("comb_1s_5xP95", "1 s e 5×P95"), ("tpot_100ms", "TPOT < 100 ms")]
for g, loads in (("g32", G32), ("g8", G8)):
    x = R[R.carga.isin(loads)].groupby(["arm", "carga"])[
        ["antt", "max", "ttft_p90", "ttft_p99", "trocas_desativacoes"] + [k for k, _ in SLO]].mean()
    t = x.groupby("arm").mean()
    per = x.antt.unstack()[loads]
    arms = [a for a in ORDER if a in t.index]
    L = ["| política | ANTT | pior modelo | TTFT p90 (s) | TTFT p99 (s) | desativações | "
         + " | ".join(f"ANTT {WN[w].split(' ')[0]}" for w in loads) + " |", "|" + " --- |" * (6 + len(loads))]
    for a in sorted(arms, key=lambda a: t.loc[a, "antt"]):
        r = t.loc[a]
        L.append(f"| {a} | {num(r.antt)}× | {num(r['max'])}× | {num(r.ttft_p90, 0)} | {num(r.ttft_p99, 0)} | "
                 f"{num(r.trocas_desativacoes, 0)} | " + " | ".join(f"{num(per.loc[a, w])}×" for w in loads) + " |")
    T[f"grupo_{g}"] = "\n".join(L)
    L = ["| política | " + " | ".join(lab for _, lab in SLO) + " |", "|" + " --- |" * (1 + len(SLO))]
    for a in sorted(arms, key=lambda a: t.loc[a, "antt"]):
        L.append(f"| {a} | " + " | ".join(num(100 * t.loc[a, k]) for k, _ in SLO) + " |")
    T[f"padrao_{g}"] = "\n".join(L)

# 3. Throughput swap anchor: ANTT and median TPOT per workload in both campaigns
STEP = {"g09": "ovl_h_g09", "g21": "ovl_h_g21", "g09b": "ovl_h_g09b", "real": "ovl_h_real", "c1n10": "ovl_mem",
        "t1": "ovl_trace_big"}
L = ["| carga | ANTT D82 | ANTT D84 | TPOT p50 D82 (ms) | TPOT p50 D84 (ms) | ΔTPOT |", "|" + " --- |" * 6]
for w in G32 + G8:
    tp, an = {}, {}
    for c in ("d82", "d84"):
        v = []
        for f in glob.glob(str(RAW / c / f"f14{c}-{w}-r*" / "outputs/A0.4" / STEP[w] / "*/requests.json")):
            q = pd.DataFrame(json.load(open(f)))
            v.append(q[q.status == "ok"].tpot.median() * 1000)
        tp[c] = np.mean(v) if v else np.nan
        an[c] = R[(R.src == c) & (R.config == "A0.4") & (R.carga == w)].antt.mean()
    L.append(f"| {WN[w].split(' ')[0]} | {num(an['d82'])}× | {num(an['d84'])}× | {num(tp['d82'])} | {num(tp['d84'])} | "
             f"{100 * (tp['d84'] / tp['d82'] - 1):+.0f}% |".replace(".", ","))
T["ancora"] = "\n".join(L)

# 4. stuck reservations of the deadline-style arms, per run (mean over the 2 reps), by group
rows = collections.defaultdict(lambda: collections.defaultdict(list))
for c in ("d82", "d84"):
    for f in sorted(glob.glob(str(RAW / c / "*/outputs/*/*/*/decisions.jsonl"))):
        p = f.split("/")
        job, cfg = p[-6], p[-4]
        if cfg.replace("_RA", "") not in ("A2.1_S6k2", "A9.2_S6k2", "A14.3_S6k2", "A14.9"):
            continue
        w = job.split("-")[1]
        lapsed = rearm = held = 0.0
        prev = None
        for line in open(f):
            x = json.loads(line)
            lapsed += sum(n["kind"] == "reservation_lapsed" for n in x["notes"])
            rearm += sum(n["kind"] == "reservation_rearmed" for n in x["notes"])
            pol = x.get("policy", {})
            if prev is not None and pol.get("in_flight", 0) and any(s.get("hold_gb") for s in pol.get("scores", {}).values()):
                held += x["t"] - prev
            prev = x["t"]
        rows[(arm_name(c, cfg), "g32" if w in G32 else "g8")][w].append((lapsed, rearm, held))
L = ["| política | grupo | reservas que bateram 120 s (por execução) | re-arms (por execução) | "
     "s com reserva em voo e o modelo sem caber (por execução) |", "|" + " --- |" * 5]
for a in [o for o in ORDER if any(k[0] == o for k in rows)]:
    for g in ("g32", "g8"):
        per_w = rows.get((a, g))
        if not per_w:
            continue
        m = [np.mean([v[i] for v in vals]) for i in range(3) for vals in [sum(per_w.values(), [])]]
        L.append(f"| {a} | {'com o 32B' if g == 'g32' else '8B iguais'} | {num(m[0], 2)} | {num(m[1], 0)} | {num(m[2], 0)} |")
T["reservas"] = "\n".join(L)

T["d85"] = (F14 / "d85/compara.md").read_text().split("\n\n", 2)[2].strip()
(OUT / "tabelas.md").write_text("# Tabelas (`polyaxon/rel_desaceleracao_reservas.py`)\n\n"
                                + "\n\n".join(f"## {k}\n\n{v}" for k, v in T.items()) + "\n")
print(f"wrote {OUT / 'tabelas.md'}: {', '.join(T)}")
if len(sys.argv) > 3:
    rep = pathlib.Path(sys.argv[3])
    used = []

    def fill(mo):
        used.append(mo.group(2))
        return mo.group(1) + T[mo.group(2)] + "\n" + mo.group(3)
    # a block is the start marker, any lines that are not a marker (the previous fill, or none), the end marker
    block = r"(<!-- tabela:(\w+) -->\n)(?:(?!<!-- )[^\n]*\n)*(<!-- /tabela -->)"
    rep.write_text(re.sub(block, fill, rep.read_text()))
    print(f"{rep.name}: {len(used)} tables filled; not used: {sorted(set(T) - set(used))}")

# 5. timelines: the D82 stall on real (Max-slowdown swap, model_6's reservation ran into the 120 s bound) and the same arm
# with re-arm in D84
import ovl_plots as op  # noqa: E402

for tag, d, title in [
        ("d82_real_r1_max_slowdown", F14 / "d82/analise/levels/f14d82-real-r1/A14.9/ovl_h_real/rate4",
         "D82 · real · Max-slowdown swap (sem re-arm)"),
        ("d84_real_r1_max_slowdown_rearm", F14 / "d84/analise/levels/f14d84-real-r1/A14.9_RA/ovl_h_real/rate4",
         "D84 · real · Max-slowdown swap + re-arm")]:
    lv = op.nivel(d)
    op.linha_do_tempo(lv, title, out=FIG / f"linha_{tag}.png")
    print(f"wrote {FIG / f'linha_{tag}.png'}")
