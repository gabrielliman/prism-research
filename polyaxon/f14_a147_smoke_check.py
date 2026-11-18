#!/usr/bin/env python3
"""A14.7 smoke check (D74 item 4): per level, from decisions.jsonl, whether every granted planned reservation evicted its
victim set in the grant cycle, how long reservations held, how they ended, and how many plans were infeasible.

Usage: /mnt/scratch/scheduler/opt-env/bin/python polyaxon/f14_a147_smoke_check.py <job raw dir>
"""
import collections
import glob
import json
import statistics
import sys


def level(path):
    rows = [json.loads(line) for line in open(path)]
    start, holds, ends = {}, [], collections.Counter()
    granted = same_cycle = no_victims = infeasible = gated = 0
    nvict = []
    for d in rows:
        evicted = {a["model"] for a in d["actions"]
                   if a.get("kind") == "deactivate" and (a.get("reason") or "").startswith("planned reservation for")}
        for n in d["notes"]:
            if n["kind"] == "reservation_plan":
                if not n.get("feasible"):
                    infeasible += 1
                elif not n.get("granted"):
                    gated += 1
                else:
                    granted += 1
                    v = n.get("victims") or []
                    nvict.append(len(v))
                    if not v:
                        no_victims += 1
                    elif set(v) <= evicted:
                        same_cycle += 1
            elif n["kind"] == "reservation":
                if n["frm"] == "none":
                    start[n["model"]] = d["t"]
                elif n["to"] == "none" and n["model"] in start:
                    holds.append(d["t"] - start.pop(n["model"]))
                    ends[n["why"]] += 1
    return dict(granted=granted, victims_same_cycle=same_cycle, granted_without_victims=no_victims,
                infeasible_plans=infeasible, gated=gated,
                victims_mean=round(statistics.mean(nvict), 2) if nvict else None,
                hold_p50_s=round(statistics.median(holds), 1) if holds else None,
                hold_p90_s=round(sorted(holds)[int(0.9 * (len(holds) - 1))], 1) if holds else None,
                ends=dict(ends), open_at_end=len(start))


def main():
    for p in sorted(glob.glob(f"{sys.argv[1]}/outputs/*/ovl_*/rate*/decisions.jsonl")):
        print(p.split("/outputs/")[1].split("/")[0], json.dumps(level(p)))


if __name__ == "__main__":
    main()
