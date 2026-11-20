#!/usr/bin/env python3
"""Swap reservations of the deadline-style arms (D82 diagnosis, D84 fix): per workload and arm, reservations that lapsed
(ran into the 120 s bound without activation), reservations re-armed (D84, PRISM_SWAP_REARM), the seconds during which
a swap reservation was in flight with its model still not placed, and deactivations.
Throughput swap logs its holds elsewhere (hold notes), so its "held" column is 0 and not comparable.

Usage: /mnt/scratch/scheduler/opt-env/bin/python polyaxon/d82_reservas_presas.py [<raw campaign dir>]
       (default /mnt/scratch/scheduler/prism-raw/F14/d82; e.g. .../F14/d84)
"""
import collections
import glob
import json
import sys

base = sys.argv[1] if len(sys.argv) > 1 else "/mnt/scratch/scheduler/prism-raw/F14/d82"
rows = collections.defaultdict(lambda: [0, 0, 0.0, 0])
for f in sorted(glob.glob(base + "/*/outputs/*/*/*/decisions.jsonl")):
    parts = f.split("/")
    job, arm = parts[-6], parts[-4]
    r = rows[(job.split("-")[1], arm)]
    prev = None
    for line in open(f):
        c = json.loads(line)
        r[0] += sum(1 for n in c["notes"] if n["kind"] == "reservation_lapsed")
        r[1] += sum(1 for n in c["notes"] if n["kind"] == "reservation_rearmed")
        pol = c.get("policy", {})
        stuck = pol.get("in_flight", 0) and any(s.get("hold_gb") for s in pol.get("scores", {}).values())
        if stuck and prev is not None:
            r[2] += c["t"] - prev
        prev = c["t"]
        r[3] += sum(1 for a in c["actions"] if a["kind"] == "deactivate")
print(f"{'workload':8s} {'arm':15s} lapsed rearmed  held-without-fit(s)  deactivations")
for (w, a), (n, ra, s, d) in sorted(rows.items()):
    print(f"{w:8s} {a:15s} {n:6d} {ra:7d}  {s:19.0f}  {d:13d}")
