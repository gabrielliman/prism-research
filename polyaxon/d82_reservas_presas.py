"""Per arm and workload of the D82 runs: reservations that lapsed (ran into the 120 s bound without activation) and the
seconds during which a swap reservation was in flight with its model still not placed."""
import collections
import glob
import json

rows = collections.defaultdict(lambda: [0, 0.0, 0])
for f in sorted(glob.glob("/mnt/scratch/scheduler/prism-raw/F14/d82/*/outputs/*/*/*/decisions.jsonl")):
    parts = f.split("/")
    job, arm = parts[-6], parts[-4]
    L = [json.loads(x) for x in open(f)]
    prev = None
    for c in L:
        lapsed = sum(1 for n in c["notes"] if n["kind"] == "reservation_lapsed")
        stuck = c.get("policy", {}).get("in_flight", 0) and any(
            s.get("hold_gb") for s in c.get("policy", {}).get("scores", {}).values())
        r = rows[(job.split("-")[1], arm)]
        r[0] += lapsed
        if stuck and prev is not None:
            r[1] += c["t"] - prev
        prev = c["t"]
        r[2] += sum(1 for a in c["actions"] if a["kind"] == "deactivate")
print(f"{'workload':8s} {'arm':12s} lapsed  held-without-fit(s)  deactivations")
for (w, a), (n, s, d) in sorted(rows.items()):
    print(f"{w:8s} {a:12s} {n:6d}  {s:19.0f}  {d:13d}")
