#!/usr/bin/env python3
"""F14.2 (D63, option (a) of O4): GPU memory a model takes beyond its weights when it is activated, per model size.

For each activation (act_req -> act_ok of the GPU scheduler, extracted by extract_ovl.py into <level>/events.csv) that
no other activation or deactivation overlaps within +-ISOLATION_S, the footprint is
    used_gb(t_ok + AFTER_S) - used_gb(t_req - BEFORE_S) - weights_gb(model)
from the level's gpu.csv (nvidia-smi, 1 s). Positive values are what the activation check must reserve beyond the
weights (CUDA/runtime buffers of the loaded model, plus the KV pages its first requests allocate right away).

Usage: /mnt/scratch/scheduler/opt-env/bin/python polyaxon/activation_footprint.py <levels root> <h_workloads.json> <out.md>
  (<levels root>: swap_cost.py's <dest>/levels, one dir per level with events.csv, gpu.csv)
"""
import csv
import glob
import json
import os
import sys

import numpy as np

ISOLATION_S, BEFORE_S, AFTER_S = 3.0, 1.0, 1.0


def at(samples, t):
    """used_gb of the sample closest to t (samples: sorted [(t, used)])."""
    ts = np.array([s[0] for s in samples])
    return samples[int(np.argmin(np.abs(ts - t)))][1]


def main():
    root, hw_path, out = sys.argv[1:4]
    hw = json.load(open(hw_path))["workloads"]
    rows = []
    for ev_path in sorted(glob.glob(os.path.join(root, "**", "events.csv"), recursive=True)):
        lvl = os.path.dirname(ev_path)
        step = next((p for p in lvl.split(os.sep) if p.startswith("ovl_h_")), None)
        if step is None:
            continue
        weights = {m["name"]: (m["weights_gb"], m["class"], m["model"].split("#")[0]) for m in hw[step]["models"]}
        ev = sorted(csv.DictReader(open(ev_path)), key=lambda e: float(e["t"]))
        gpu = sorted((float(r["t"]), float(r["used_gb"])) for r in csv.DictReader(open(os.path.join(lvl, "gpu.csv"))))
        trans = [(float(e["t"]), e["kind"], e["model"]) for e in ev if e["kind"] in ("act_req", "act_ok", "deact_ok")]
        for i, (t, kind, m) in enumerate(trans):
            if kind != "act_req" or m not in weights:
                continue
            t_ok = next((t2 for t2, k2, m2 in trans[i + 1:] if k2 == "act_ok" and m2 == m), None)
            if t_ok is None:
                continue
            others = [x for x in trans if x[2] != m and t - ISOLATION_S <= x[0] <= t_ok + ISOLATION_S]
            if others:
                continue
            w, cls, name = weights[m]
            rows.append((name, cls, w, at(gpu, t_ok + AFTER_S) - at(gpu, t - BEFORE_S) - w, t_ok - t))
    by = {}
    for name, cls, w, extra, load in rows:
        by.setdefault((w, name, cls), []).append((extra, load))
    L = ["# F14.2 — Memória além dos pesos na ativação, por modelo", "",
         f"Gerado por `polyaxon/activation_footprint.py` sobre `{root}`. Ativações isoladas (nenhuma outra ativação ou "
         f"desativação a ±{ISOLATION_S:.0f} s); extra = usado(ok + {AFTER_S:.0f} s) − usado(pedido − {BEFORE_S:.0f} s) − pesos.", "",
         "| modelo | classe | pesos (GB) | n | extra mín (GB) | extra p10 (GB) | extra p50 (GB) | extra p90 (GB) | extra máx (GB) | carga p50 (s) |",
         "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    summary = {}
    for (w, name, cls), v in sorted(by.items()):
        e = np.array([x[0] for x in v]); ld = np.array([x[1] for x in v])
        L.append(f"| {name} | {cls} | {w:.2f} | {len(v)} | {e.min():.2f} | {np.percentile(e, 10):.2f} | {np.percentile(e, 50):.2f} | {np.percentile(e, 90):.2f} | "
                 f"{e.max():.2f} | {np.percentile(ld, 50):.1f} |")
        summary[name] = {"weights_gb": w, "n": len(v), "extra_min_gb": round(float(e.min()), 3), "extra_p10_gb": round(float(np.percentile(e, 10)), 3), "extra_p50_gb": round(float(np.percentile(e, 50)), 3),
                         "extra_p90_gb": round(float(np.percentile(e, 90)), 3), "extra_max_gb": round(float(e.max()), 3)}
    open(out, "w").write("\n".join(L) + "\n")
    json.dump(summary, open(os.path.splitext(out)[0] + ".json", "w"), indent=1)
    print("\n".join(L))


if __name__ == "__main__":
    main()
