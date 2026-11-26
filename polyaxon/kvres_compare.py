#!/usr/bin/env python3
"""KV reserve test (D104; polyaxon/kvres_suites.py): the four reserve arms side by side, per base configuration.

Per level (<raw>/<job>/outputs/<cfg>_<arm>/<step>/<rate>): last-resort counters (validate_run.last_resort: impasse-
detector evictions, requests unserved at the deadline), loads blocked by the A1.1 gate (kv_reserve_analysis), KV-full
episodes of a model resident < 15 s and in total (kv_full_events), TTFT p50/p90/p99 with unserved requests counted until
the deadline (duration + drain), TPOT p50 and TTFT-only SLO at 1/2/5 s (share of all requests).
Prints the mean over repetitions per (base config, arm) and writes <out>/kvres_niveis.csv.

Usage: python polyaxon/kvres_compare.py /mnt/scratch/scheduler/prism-raw/KVRES [--out reports/data/F15/kv_reserva]
"""
import csv
import glob
import json
import os
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kv_full_events  # noqa: E402
import kv_reserve_analysis  # noqa: E402
from validate_run import last_resort  # noqa: E402

ARMS = ("pages", "head_p", "head_h", "batch_h", "pages_fix", "pages_off", "head_fix")  # + D105 test (kvfix)


def split_cfg(cfg):
    for arm in ARMS:
        if cfg.endswith("_" + arm):
            return cfg[:-len(arm) - 1], arm
    return cfg, None


def level_row(lv):
    reqs = json.load(open(os.path.join(lv, "requests.json")))
    summ = json.load(open(os.path.join(lv, "summary.json")))
    args = summ.get("args", {})
    deadline = float(args.get("duration") or 0) + float(args.get("drain") or 0)
    ttft, tpot = [], []
    for r in reqs:
        if r.get("status") == "ok" and r.get("ttft") is not None:
            ttft.append(r["ttft"])
            if r.get("tpot"):
                tpot.append(r["tpot"])
        elif r.get("status") == "unserved":
            ttft.append(max(deadline - float(r.get("arrival") or 0), 0.0))
    t = np.array(ttft) if ttft else np.array([np.nan])
    lr = last_resort(lv, reqs)
    res = kv_reserve_analysis.analyse_level(lv)
    blocked = res[0]["blocked_episodes"] if res else None
    evs = kv_full_events.level_events(os.path.join(lv, "server_file.log")) or []
    return {"n": len(reqs), "impasses": lr["deadlock_breaks"], "nao_atendidas_limite": lr["unserved_at_limit"],
            "carreg_bloq": blocked, "kv_cheio_lt15s": sum(1 for b, _ in evs if b == "<15s"), "kv_cheio": len(evs),
            "ttft_p50": float(np.nanpercentile(t, 50)), "ttft_p90": float(np.nanpercentile(t, 90)),
            "ttft_p99": float(np.nanpercentile(t, 99)), "tpot_p50": float(np.median(tpot)) if tpot else None,
            "slo_ttft_1s": float(np.mean(t <= 1.0)), "slo_ttft_2s": float(np.mean(t <= 2.0)),
            "slo_ttft_5s": float(np.mean(t <= 5.0))}


def main():
    raw = sys.argv[1]
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
    rows = []
    for req in sorted(glob.glob(os.path.join(raw, "*", "outputs", "*", "*", "*", "requests.json"))):
        lv = os.path.dirname(req)
        parts = lv.rstrip("/").split("/")
        job, cfg = parts[-5], parts[-3]
        base, arm = split_cfg(cfg)
        if arm is None:
            continue
        try:
            r = level_row(lv)
        except (OSError, ValueError, KeyError) as e:
            print(f"skip {lv}: {e}")
            continue
        rows.append({"job": job, "base": base, "arm": arm, **r, "level": lv})
    if not rows:
        print("no levels")
        return
    if out:
        with open(os.path.join(out, "kvres_niveis.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    cols = ["impasses", "nao_atendidas_limite", "carreg_bloq", "kv_cheio_lt15s", "kv_cheio", "ttft_p50", "ttft_p90",
            "ttft_p99", "tpot_p50", "slo_ttft_1s", "slo_ttft_2s", "slo_ttft_5s"]
    g = defaultdict(list)
    for r in rows:
        g[(r["job"].rsplit("-r", 1)[0], r["base"], r["arm"])].append(r)
    print("workload / base / arm  reps  " + "  ".join(cols))
    for (wl, base, arm), rs in sorted(g.items(), key=lambda kv: (kv[0][0], kv[0][1], ARMS.index(kv[0][2]))):
        vals = []
        for c in cols:
            xs = [x[c] for x in rs if x[c] is not None]
            v = sum(xs) / len(xs) if xs else None
            vals.append("—" if v is None else (f"{v:.3f}" if c.startswith(("ttft", "tpot", "slo")) else f"{v:.1f}"))
        print(f"{wl} / {base} / {arm}  {len(rs)}  " + "  ".join(vals))


if __name__ == "__main__":
    main()
