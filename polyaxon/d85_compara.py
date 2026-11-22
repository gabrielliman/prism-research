#!/usr/bin/env python3
"""D85 short test: Residency-aware VLT on g09 without any fix (D82), with re-arm (D84 and D85, same job as the others),
and with the KV hold through the memory arbiter (_HA, expensive) or a lock-free file read (_HF, cheap).
Per arm, mean over runs [min–max]: ANTT, worst model, TTFT p90/p99, served requests, TPOT p50 (node speed: the arbiter's
cost shows here), deactivations; from the decision logs, per run: seconds with a swap reservation in flight and its model
still not placed, re-arms, lapsed reservations (120 s bound), seconds with a KV hold published (> 0); from the job logs,
the arbiter's lock time (Arbiter stats lines, summed over the engines; _HA only).

Usage: /mnt/scratch/scheduler/opt-env/bin/python polyaxon/d85_compara.py [<out.md>]
Inputs: reports/data/F14/apresentacao/desaceleracao_execucoes.csv (polyaxon/f14_desaceleracao.py),
reports/data/F14/{d82,d84,d85}/analise/niveis.csv (polyaxon/f14_analysis.py), raw runs in prism-raw/F14/{d82,d84,d85}.
"""
import glob
import json
import pathlib
import re
import sys

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = pathlib.Path("/mnt/scratch/scheduler/prism-raw/F14")
ARMS = [("d82", "A9.2_S6k2", "no fix (D82)"), ("d84", "A9.2_S6k2_RA", "re-arm (D84)"),
        ("d85", "A9.2_S6k2_RA", "re-arm (D85)"), ("d85", "A9.2_S6k2_RA_HA", "re-arm + KV hold, arbiter (expensive)"),
        ("d85", "A9.2_S6k2_RA_HF", "re-arm + KV hold, file (cheap)")]
R = pd.read_csv(ROOT / "reports/data/F14/apresentacao/desaceleracao_execucoes.csv")
R = R[(R.carga == "g09")]
N = pd.concat(pd.read_csv(ROOT / f"reports/data/F14/{c}/analise/niveis.csv").assign(src=c)
              for c in ("d82", "d84", "d85") if (ROOT / f"reports/data/F14/{c}/analise/niveis.csv").exists())
R = R.merge(N[["src", "job", "config", "atendidas", "enviadas", "tpot_p50", "trocas_desativacoes"]],
            on=["src", "job", "config"], how="left")


def logs(camp, job, arm):
    """Per run: (seconds held without fit, re-arms, lapsed, seconds with a KV hold > 0, arbiter lock ms)."""
    held = rearm = lapsed = kvh = 0.0
    for f in glob.glob(str(RAW / camp / job / "outputs" / arm / "*" / "*" / "decisions.jsonl")):
        prev, hold_on = None, False
        for line in open(f):
            c = json.loads(line)
            notes = c["notes"]
            rearm += sum(n["kind"] == "reservation_rearmed" for n in notes)
            lapsed += sum(n["kind"] == "reservation_lapsed" for n in notes)
            pol = c.get("policy", {})
            stuck = pol.get("in_flight", 0) and any(s.get("hold_gb") for s in pol.get("scores", {}).values())
            if prev is not None:
                held += (c["t"] - prev) if stuck else 0.0
                kvh += (c["t"] - prev) if hold_on else 0.0
            for n in notes:
                if n["kind"] == "kv_hold":
                    hold_on = n.get("held_gb", 0) > 0
            prev = c["t"]
    lock_ms = 0.0
    log = RAW / camp / job / "outputs" / "run.log"
    if log.exists():  # the last "Arbiter stats" line of each engine pid in this arm's section is its running total
        section, last = None, {}
        for line in open(log, errors="replace"):
            m = re.match(r"======== suite: (\S+) \(", line)
            if m:
                section = m.group(1)
            m = re.search(r"Arbiter stats GPU \d+ pid (\d+): locks \d+, wait ([\d.]+) ms .*hold ([\d.]+) ms", line)
            if m and section == arm:
                last[m.group(1)] = float(m.group(2)) + float(m.group(3))
        lock_ms = sum(last.values())
    return held, rearm, lapsed, kvh, lock_ms


def cell(v, d=1, unit=""):
    v = [x for x in v if pd.notna(x)]
    if not v:
        return "—"
    s = f"{np.mean(v):.{d}f}{unit}"
    if len(v) > 1 and max(v) - min(v) >= 10 ** -d / 2:
        s += f" [{min(v):.{d}f}–{max(v):.{d}f}]"
    return s.replace(".", ",")


rows = []
for camp, arm, label in ARMS:
    x = R[(R.src == camp) & (R.config == arm)]
    if x.empty:
        continue
    lg = [logs(camp, j, arm) for j in x.job]
    rows.append([label, f"{len(x)}", cell(x.antt), cell(x["max"]), cell(x.ttft_p90, 0), cell(x.ttft_p99, 0),
                 cell(100 * x.atendidas, 1, "%"), cell(1000 * x.tpot_p50, 1), cell(x.trocas_desativacoes, 0),
                 cell([g[0] for g in lg], 0), cell([g[1] for g in lg], 0), cell([g[2] for g in lg], 0),
                 cell([g[3] for g in lg], 0) if camp == "d85" else "—",
                 cell([g[4] / 1000 for g in lg], 1) if arm.endswith("_HA") else "—"])
H = ["arm", "runs", "ANTT", "worst model", "TTFT p90 (s)", "TTFT p99 (s)", "served", "TPOT p50 (ms)", "deactivations",
     "held without fit (s)", "re-arms", "lapsed (120 s)", "KV hold on (s)", "arbiter lock (s, all engines)"]
L = ["# D85 — Residency-aware VLT on g09: re-arm vs KV hold (arbiter / file) (`polyaxon/d85_compara.py`)", "",
     "Mean over runs [min–max]. ANTT = mean of the per-model slowdowns vs the model alone; TTFT over all requests "
     "(unserved counted to the end of the run). Held without fit: seconds with a swap reservation in flight and its model "
     "still not placed. KV hold on: seconds with the controller's hold published (> 0 GB).", "",
     "| " + " | ".join(H) + " |", "|" + " --- |" * len(H)]
L += ["| " + " | ".join(r) + " |" for r in rows]
out = "\n".join(L) + "\n"
print(out)
if len(sys.argv) > 1:
    pathlib.Path(sys.argv[1]).write_text(out)
