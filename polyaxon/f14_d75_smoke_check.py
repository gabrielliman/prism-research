#!/usr/bin/env python3
"""D75/D76 smoke check (2026-11-18): did the new code paths act on the cluster?

Per arm of a downloaded job: swap targets and hold notes (P18: no hold for a model that was never a swap target),
A14.8 starving swaps, deadline-policy rotations, per-model TTFT deadline of the requests (S6 = k_R × Ĉ_rot of the F14
table), and when the 32B (model_15) was first active.
Usage: f14_d75_smoke_check.py <job dir with outputs/<arm>/...>
"""
import collections
import glob
import json
import os
import sys


def arm_check(d):
    L = [json.loads(x) for x in open(os.path.join(d, "decisions.jsonl"))]
    t0 = L[0]["t"]
    targets, holds, starving, rot, notes = collections.Counter(), collections.Counter(), [], collections.Counter(), collections.Counter()
    first_active = {}
    for c in L:
        for a in c["actions"]:
            r = a.get("reason", "")
            if r.startswith("throughput swap for"):
                targets[r.split()[-1]] += 1
            if "rotation for" in r:
                rot[r.split()[-1]] += 1
        for n in c["notes"]:
            notes[n["kind"]] += 1
            if n["kind"] == "hold":
                holds[n["model"]] += 1
            if n["kind"] == "starving_swap":
                starving.append((round(c["t"] - t0), n["model"], n.get("sigma"), n.get("victims")))
        for m, s in c["models"].items():
            if s["lifecycle"] == "ACTIVE" and m not in first_active:
                first_active[m] = round(c["t"] - t0)
    leak = sorted(m for m in holds if m not in targets and m not in rot)
    req = json.load(open(os.path.join(d, "requests.json")))
    req = list(req.values()) if isinstance(req, dict) else req
    slo = collections.defaultdict(set)
    served = collections.Counter()
    sent = collections.Counter()
    for r in req:
        slo[r.get("model")].add(round(r.get("slo_ttft") or r.get("slo") or -1, 2))
        sent[r.get("model")] += 1
        served[r.get("model")] += bool(r.get("ttft") is not None or r.get("success"))
    return {"swap targets": dict(targets), "rotations for": dict(rot), "hold notes": dict(holds),
            "holds without being a target (P18 leak)": leak, "starving swaps": starving,
            "note kinds": dict(notes), "32B first active (s)": first_active.get("model_15"),
            "deadline per model": {m: sorted(v) for m, v in sorted(slo.items(), key=lambda x: int(x[0].split("_")[-1]))},
            "32B sent/served": (sent.get("model_15"), served.get("model_15"))}


if __name__ == "__main__":
    for d in sorted(glob.glob(os.path.join(sys.argv[1], "outputs", "*", "ovl_*", "rate*"))):
        print("==", d.split("/outputs/")[1])
        for k, v in arm_check(d).items():
            print(f"  {k}: {v}")
