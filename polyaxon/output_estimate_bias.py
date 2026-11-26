#!/usr/bin/env python3
"""D104 option a, offline: how far the controller's expected output (no oracle) is from the real one.

At every controller cycle t of a level (decisions.jsonl) and every model with waiting requests, the estimate the policy
would use (SimpleGlobalPolicy._expected_output): the mean output of the model's last N requests finished before t; before
its first, the mean over every model's last N finished requests (pooled); before any finished, 0. It is compared with
the real mean output of the model's requests waiting at t (requests.json output_len: the load generator forces it with
ignore_eos, so it is what they will generate). Finished = server_finish ≤ t.

Writes DIR/vies_niveis.csv (one row per level: cycles × models, share by source own/global/zero, median and p10/p90 of
estimate / real, median absolute error in tokens) and prints the per-workload × config summary.

Usage: python output_estimate_bias.py --campaign /mnt/scratch/scheduler/prism-raw/F15 --out reports/data/F15/vies_saida
"""
import argparse
import csv
import glob
import json
import os
from collections import defaultdict, deque

import numpy as np


def level_dirs(campaign):
    return sorted(os.path.dirname(p) for p in glob.glob(os.path.join(campaign, "*", "outputs", "*", "*", "*",
                                                                      "decisions.jsonl")))


def analyse(level, n_hist):
    dec = [json.loads(l) for l in open(os.path.join(level, "decisions.jsonl")) if l.strip()]
    reqs = json.load(open(os.path.join(level, "requests.json")))
    by_model = defaultdict(list)
    finishes = []
    for r in reqs:
        a = r.get("server_arrival")
        if a is None:
            continue
        pf = r.get("server_prefill_finish") or float("inf")
        fin = r.get("server_finish")
        by_model[r["model"]].append((a, pf, float(r.get("output_len") or 0)))
        if fin is not None and r.get("status") == "ok":
            finishes.append((fin, r["model"], float(r.get("generated") or r.get("output_len") or 0)))
    finishes.sort()
    own = defaultdict(lambda: deque(maxlen=n_hist))
    i = 0
    rows = []
    for c in dec:
        t = c["t"]
        while i < len(finishes) and finishes[i][0] <= t:
            _, m, g = finishes[i]
            own[m].append(g)
            i += 1
        pooled = [g for q in own.values() for g in q]
        for m, mv in c.get("models", {}).items():
            if not mv.get("waiting"):
                continue
            real = [o for a, pf, o in by_model.get(m, ()) if a <= t < pf]
            if not real:
                continue
            if own[m]:
                est, src = sum(own[m]) / len(own[m]), "own"
            elif pooled:
                est, src = sum(pooled) / len(pooled), "global"
            else:
                est, src = 0.0, "zero"
            rows.append((src, est, float(np.mean(real))))
    return rows


def summarise(rows):
    if not rows:
        return None
    src = [r[0] for r in rows]
    est = np.array([r[1] for r in rows])
    real = np.array([r[2] for r in rows])
    ratio = est / np.maximum(real, 1.0)
    out = {"n": len(rows)}
    for s in ("own", "global", "zero"):
        out["frac_" + s] = round(src.count(s) / len(rows), 3)
    nz = [k for k, s in enumerate(src) if s != "zero"]
    r = ratio[nz] if nz else np.array([np.nan])
    out.update({"ratio_p10": round(float(np.nanpercentile(r, 10)), 3), "ratio_med": round(float(np.nanmedian(r)), 3),
                "ratio_p90": round(float(np.nanpercentile(r, 90)), 3),
                "abs_err_med_tok": round(float(np.median(np.abs(est - real))), 1),
                "real_med_tok": round(float(np.median(real)), 1)})
    for s in ("own", "global"):
        k = [j for j, x in enumerate(src) if x == s]
        out["ratio_med_" + s] = round(float(np.median(ratio[k])), 3) if k else None
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--campaign", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--hist", type=int, default=20, help="PRISM_KV_HIST_N")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    out_rows = []
    groups = defaultdict(list)
    for lv in level_dirs(a.campaign):
        try:
            rows = analyse(lv, a.hist)
        except (OSError, ValueError, KeyError) as e:
            print(f"skip {lv}: {e}")
            continue
        s = summarise(rows)
        if s is None:
            continue
        parts = lv.rstrip("/").split("/")
        job, cfg = parts[-5], parts[-3]
        s.update({"job": job, "config": cfg, "level": lv})
        out_rows.append(s)
        wl = job.replace("f15-", "").rsplit("-r", 1)[0]
        groups[(wl, cfg)].extend(rows)
    keys = ["job", "config"] + [k for k in out_rows[0] if k not in ("job", "config", "level")] + ["level"]
    with open(os.path.join(a.out, "vies_niveis.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(out_rows)
    print(f"{'carga/config':28s} {'n':>6s} own  glob zero  p10   med   p90  med_own med_glob err_med real_med")
    for (wl, cfg), rows in sorted(groups.items()):
        s = summarise(rows)
        print(f"{wl + '/' + cfg:28s} {s['n']:6d} {s['frac_own']:.2f} {s['frac_global']:.2f} {s['frac_zero']:.2f} "
              f"{s['ratio_p10']:5.2f} {s['ratio_med']:5.2f} {s['ratio_p90']:5.2f} {str(s['ratio_med_own']):>7s} "
              f"{str(s['ratio_med_global']):>8s} {s['abs_err_med_tok']:7.1f} {s['real_med_tok']:8.1f}")


if __name__ == "__main__":
    main()
