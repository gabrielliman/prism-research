#!/usr/bin/env python3
"""F14 diagnosis (D74): how much of each memory reservation (A14.5) is spent stalled, from the decision logs.

Usage: /mnt/scratch/scheduler/opt-env/bin/python polyaxon/f14_diag_stall.py <campaign raw dir> <out.md>

Per reservation (granted -> none) of the A0.2_A1_R0 / A0.2_A1_R2 levels of the F14 campaign jobs (reps 1 and 2):
  dur        how long it held (s)
  stall      seconds in which the memory available on the GPU was below the reserved model's need (its no_fit
             need_gb, which includes the KV room and the kvcached floor), no activation was pending and no model was
             evicted for it: the reservation held memory and nothing was moving it forward
  ev         models evicted for it
  blocked    model-seconds in which another model with requests queued, inactive, whose own need fitted in the
             available memory, was kept out (the cost the reservation imposes on the others)
  stall_nl   (A14.7, D75) stall seconds in which, also, no model was DEACTIVATING on the GPU: with the planned
             reservation (PRISM_RESERVE_PLAN) the victims are evicted in the grant cycle and then leave over the next
             cycles, which is progress, not a stall; the same stricter definition is applied to every arm
Summaries for large (14B, 32B) and small (1B-8B) reserved models.

Other jobs/arms (A14.7): f14_diag_stall.py <raw dir> <out.md> --jobs j1,j2 --arms A,B (any job dir under <raw dir>).
"""
import collections
import glob
import json
import re
import sys

JOBS = (["f14p-g09-r1b", "f14p-g21-r1b", "f14p-real-r1b"] + [f"f14p-{w}-r1" for w in "unif p09 p21 g09b c10".split()]
        + [f"f14p-{w}-r2" for w in "g09 g21 real g09b unif p09 p21 c10".split()])
ARMS = ("A0.2_A1_R0", "A0.2_A1_R2")
RES = re.compile(r"reservation for (\S+)")


def level(path):
    rows = [json.loads(line) for line in open(path)]
    cur, done = {}, []
    for i, d in enumerate(rows):
        dt = (rows[i + 1]["t"] - d["t"]) if i + 1 < len(rows) else 0.0
        for n in d["notes"]:
            if n["kind"] != "reservation":
                continue
            m = n["model"]
            if n["frm"] == "none":
                cur[m] = {"w": d["models"][m]["weights_gb"], "need": None, "dur": 0.0, "stall": 0.0, "ev": 0,
                          "blocked": 0.0, "stall_nl": 0.0}
            elif n["to"] == "none" and m in cur:
                r = cur.pop(m)
                r["end"] = n["why"]
                done.append(r)
        need = {n["model"]: n["need_gb"] for n in d["notes"] if n["kind"] == "no_fit"}
        evfor = collections.Counter()
        for a in d["actions"]:
            mm = RES.search(a.get("reason") or "")  # A14.5 "reservation for", A14.7 "planned reservation for"
            if a.get("kind") == "deactivate" and mm:
                evfor[mm.group(1)] += 1
        g = d["gpus"]["0"]
        av, pending = g["available_gb"], bool(g["pending"])
        leaving = any(s.get("lifecycle") == "DEACTIVATING" for s in d["models"].values())
        for m, r in cur.items():
            r["need"] = r["need"] or need.get(m)
            r["dur"] += dt
            r["ev"] += evfor.get(m, 0)
            if r["need"] and av < r["need"] and not evfor.get(m) and not pending:
                r["stall"] += dt
                if not leaving:
                    r["stall_nl"] += dt
            fits = [x for x, s in d["models"].items() if x != m and s.get("lifecycle") == "INACTIVE"
                    and (s.get("waiting") or 0) > 0 and need.get(x) and need[x] <= av]
            r["blocked"] += dt * len(fits) / len(cur)
    for r in cur.values():
        r["end"] = "open_at_end"
        done.append(r)
    return done


def main():
    raw, out = sys.argv[1], sys.argv[2]
    opts = dict(zip(sys.argv[3::2], sys.argv[4::2]))
    jobs = opts["--jobs"].split(",") if "--jobs" in opts else JOBS
    arms = opts["--arms"].split(",") if "--arms" in opts else ARMS
    stats = collections.defaultdict(list)
    for j in jobs:
        for arm in arms:
            for p in glob.glob(f"{raw}/{j}/outputs/{arm}/ovl_*/rate*/decisions.jsonl"):
                stats[arm] += level(p)
    L = ["# F14 — Reservas paradas (A14.5, A14.7)", "", "Gerado por `polyaxon/f14_diag_stall.py`. Médias por reserva. "
         "\"sem saída\" = parada e nenhum modelo saindo da GPU (DEACTIVATING).", "",
         "| braço | reservado | reservas | duração (s) | parada (s) | % parada | % parada sem saída | vítimas | modelo·s bloqueados (cabiam) | como terminou |",
         "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for arm in arms:
        for lab, sel in (("14B/32B", lambda r: r["w"] > 20), ("1B–8B", lambda r: r["w"] <= 20)):
            rs = [r for r in stats[arm] if sel(r)]
            if not rs:
                continue
            dur = sum(r["dur"] for r in rs)
            st = sum(r["stall"] for r in rs)
            snl = sum(r["stall_nl"] for r in rs)
            L.append(f"| {arm} | {lab} | {len(rs)} | {dur / len(rs):.1f} | {st / len(rs):.1f} | {100 * st / max(dur, 1e-9):.0f}% | "
                     f"{100 * snl / max(dur, 1e-9):.0f}% | "
                     f"{sum(r['ev'] for r in rs) / len(rs):.2f} | {sum(r['blocked'] for r in rs) / len(rs):.0f} | "
                     f"{dict(collections.Counter(r['end'] for r in rs))} |")
    open(out, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
