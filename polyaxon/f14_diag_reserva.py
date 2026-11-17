#!/usr/bin/env python3
"""F14 diagnosis (D74): where the memory reservation (A14.5) loses time, from the controller's decision logs.

Usage: /mnt/scratch/scheduler/opt-env/bin/python polyaxon/f14_diag_reserva.py <out.md> <job outputs dir> [...]

For every level of the reservation arms (A0.2_A1_R0, A0.2_A1_R2) in the given jobs (and the A0.2_A1 level of the same
job as a control), per reservation (granted -> admitted / withdrawn / expired / activation_failed):
  - how long it held (s), the reserved model's weights, how it ended;
  - the phases of the hold: (a) waiting for victims to be evicted (memory not yet free), (b) memory free but the model
    not yet active (its load);
  - the GPU memory that sat free and unused while it held (mean of free_gb over the holding cycles);
  - the evictions made for it: how many, and how many of the victims had requests queued or running when evicted;
  - how many other models had requests waiting and could not be activated during the hold (model-seconds blocked).
Summaries per arm and workload, and per model size of the reserved model.
"""
import collections
import glob
import json
import os
import re
import sys

ARMS = ("A0.2_A1_R0", "A0.2_A1_R2")


def level_dirs(root):
    return sorted(glob.glob(os.path.join(root, "*", "ovl_*", "rate*")))


def analyse(path):
    rows = [json.loads(l) for l in open(path)]
    res = []
    cur = {}  # model -> open reservation
    for i, d in enumerate(rows):
        t = d["t"]
        for n in d.get("notes", []):
            if n["kind"] != "reservation":
                continue
            m = n["model"]
            if n["to"] == "holding" and n["frm"] == "none":
                cur[m] = {"model": m, "t0": t, "i0": i, "weights": d["models"].get(m, {}).get("weights_gb"),
                          "evict": 0, "evict_busy": 0, "free_samples": [], "blocked_ms": 0.0, "t_free": None}
            elif n["to"] in ("none",) and m in cur:
                r = cur.pop(m)
                r.update(t1=t, end=n.get("why"), dur=t - r["t0"])
                res.append(r)
            elif n["to"] == "admitting" and m in cur:
                cur[m]["t_admit"] = t
        if not cur:
            continue
        dt = (rows[i + 1]["t"] - t) if i + 1 < len(rows) else 0.0
        free = d["gpus"].get("0", {}).get("free_gb", 0.0)
        for m, r in cur.items():
            r["free_samples"].append(free)
            need = (r["weights"] or 0) + 1.0
            if r["t_free"] is None and free >= need:
                r["t_free"] = t
            blocked = [x for x, s in d["models"].items()
                       if x != m and s.get("lifecycle") == "INACTIVE" and (s.get("waiting") or 0) > 0]
            r["blocked_ms"] += dt * len(blocked) / len(cur)
        for a in d.get("actions", []):
            why = a.get("reason") or ""
            mm = re.match(r"reservation for (\S+)", why)
            if a.get("kind") == "deactivate" and mm and mm.group(1) in cur:
                r = cur[mm.group(1)]
                r["evict"] += 1
                v = d["models"].get(a["model"], {})
                if (v.get("waiting") or 0) + (v.get("running") or 0) > 0:
                    r["evict_busy"] += 1
    end_t = rows[-1]["t"] if rows else 0
    for m, r in cur.items():  # still holding at the end of the log
        r.update(t1=end_t, end="open_at_end", dur=end_t - r["t0"])
        res.append(r)
    run = (rows[-1]["t"] - rows[0]["t"]) if rows else 0
    return res, run


def main():
    out, roots = sys.argv[1], sys.argv[2:]
    allr = []
    per_level = []
    for root in roots:
        job = os.path.basename(os.path.dirname(root.rstrip("/"))) if root.rstrip("/").endswith("outputs") else os.path.basename(root)
        for lv in level_dirs(root):
            arm = lv.split(os.sep)[-3]
            if arm not in ARMS:
                continue
            p = os.path.join(lv, "decisions.jsonl")
            if not os.path.exists(p):
                continue
            rs, run = analyse(p)
            held = sum(r["dur"] for r in rs)
            per_level.append({"job": job, "arm": arm, "n": len(rs), "run_s": run, "held_s": held})
            for r in rs:
                r.update(job=job, arm=arm)
                allr.append(r)
    L = ["# F14 — Diagnóstico da reserva de memória (A14.5)", "",
         f"Gerado por `polyaxon/f14_diag_reserva.py` sobre {len(roots)} jobs; {len(allr)} reservas.", ""]
    L += ["## Por braço", "", "| braço | reservas | fração do tempo com reserva | duração p50 (s) | p90 (s) | terminou admitida | "
          "fase 1: esperando vítimas, p50 (s) | fase 2: memória livre até ativar, p50 (s) | memória livre parada p50 (GB) | "
          "vítimas por reserva | vítimas ocupadas | modelo·s bloqueados por reserva, p50 |",
          "| --- |" + " --- |" * 11]

    def pct(xs, q):
        xs = sorted(xs)
        return xs[min(len(xs) - 1, int(q * len(xs)))] if xs else float("nan")
    for arm in ARMS:
        rs = [r for r in allr if r["arm"] == arm]
        lv = [x for x in per_level if x["arm"] == arm]
        if not rs:
            continue
        frac = sum(x["held_s"] for x in lv) / max(1e-9, sum(x["run_s"] for x in lv))
        adm = sum(r["end"] == "admitted" for r in rs) / len(rs)
        ph1 = [((r["t_free"] if r["t_free"] is not None else r["t1"]) - r["t0"]) for r in rs]
        ph2 = [(r["t1"] - r["t_free"]) for r in rs if r["t_free"] is not None]
        idle = [sum(r["free_samples"]) / len(r["free_samples"]) for r in rs if r["free_samples"]]
        ev = sum(r["evict"] for r in rs) / len(rs)
        evb = sum(r["evict_busy"] for r in rs) / max(1, sum(r["evict"] for r in rs))
        L.append(f"| {arm} | {len(rs)} | {100 * frac:.0f}% | {pct([r['dur'] for r in rs], .5):.0f} | {pct([r['dur'] for r in rs], .9):.0f} | "
                 f"{100 * adm:.0f}% | {pct(ph1, .5):.0f} | {pct(ph2, .5):.0f} | {pct(idle, .5):.1f} | {ev:.1f} | {100 * evb:.0f}% | "
                 f"{pct([r['blocked_ms'] for r in rs], .5):.0f} |")
    L += ["", "## Por tamanho do modelo reservado (os dois braços)", "",
          "| pesos (GB) | reservas | duração p50 (s) | fase 1 p50 (s) | fase 2 p50 (s) | admitida | como terminou |",
          "| --- | --- | --- | --- | --- | --- | --- |"]
    by = collections.defaultdict(list)
    for r in allr:
        by[round(r["weights"] or 0, 1)].append(r)
    for w in sorted(by):
        rs = by[w]
        ph1 = [((r["t_free"] if r["t_free"] is not None else r["t1"]) - r["t0"]) for r in rs]
        ph2 = [(r["t1"] - r["t_free"]) for r in rs if r["t_free"] is not None]
        ends = collections.Counter(r["end"] for r in rs)
        L.append(f"| {w} | {len(rs)} | {pct([r['dur'] for r in rs], .5):.0f} | {pct(ph1, .5):.0f} | {pct(ph2, .5):.0f} | "
                 f"{100 * ends['admitted'] / len(rs):.0f}% | {dict(ends)} |")
    open(out, "w").write("\n".join(L) + "\n")
    json.dump(allr, open(os.path.splitext(out)[0] + ".json", "w"), indent=0, default=str)
    print("\n".join(L))


if __name__ == "__main__":
    main()
