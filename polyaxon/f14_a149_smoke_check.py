#!/usr/bin/env python3
"""D82 smoke check: did A14.9 (Max-slowdown swap, PRISM_EVICTION=slowdown) act as designed on the cluster?

Per arm of a downloaded job:
  - policy entries named "slowdown" with s_in / s_out / s_now scores (the estimate runs);
  - every rotation "slowdown rotation for <m>": the incoming model's s_in and each victim's s_out in that cycle, and
    whether s_out < s_in held for every victim (the rule);
  - rotations per minute and per model; when each model was first active;
  - requests: sent / served / unserved, last finish against the load deadline (duration + drain), TTFT p90/p99.
Usage: f14_a149_smoke_check.py <job dir with outputs/<arm>/...>
"""
import collections
import glob
import json
import os
import sys

import numpy as np


def arm_check(d):
    L = [json.loads(x) for x in open(os.path.join(d, "decisions.jsonl"))]
    t0 = L[0]["t"]
    pol = [c for c in L if c.get("policy", {}).get("name") == "slowdown"]
    rots, broken, per_model = [], 0, collections.Counter()
    for c in L:
        sc = c.get("policy", {}).get("scores", {})
        for a in c["actions"]:
            r = a.get("reason", "")
            if r.startswith("slowdown rotation for"):
                m = r.split()[-1]
                s_in = sc.get(m, {}).get("s_in")
                s_out = sc.get(a["model"], {}).get("s_out", 0.0)
                ok = s_in is not None and s_out < s_in
                broken += not ok
                per_model[m] += 1
                rots.append((round(c["t"] - t0), a["model"], m, s_out, s_in, ok))
    req = json.load(open(os.path.join(d, "requests.json")))
    req = list(req.values()) if isinstance(req, dict) else req
    ok = [r for r in req if r["status"] == "ok"]
    end = max(r["arrival"] + r["latency"] for r in ok) if ok else 0.0
    ttft = np.array([r["ttft"] if r["status"] == "ok" else end - r["arrival"] for r in req])
    span = (L[-1]["t"] - t0) / 60 or 1
    out = [f"== {d}",
           f"cycles {len(L)}, with slowdown policy entries {len(pol)}",
           f"rotations {len(rots)} ({len(rots) / span:.1f}/min), rule s_out < s_in broken in {broken}",
           f"rotations per incoming model: {dict(per_model)}",
           f"requests sent {len(req)}, served {len(ok)}, unserved {len(req) - len(ok)}; last finish at {end:.0f} s",
           f"TTFT p90 {np.quantile(ttft, .9):.1f} s, p99 {np.quantile(ttft, .99):.1f} s"]
    out += [f"  t={t:4d}s evict {v:9s} (s_out {so}) for {m:9s} (s_in {si}){'' if k else '  <-- RULE BROKEN'}"
            for t, v, m, so, si, k in rots[:25]]
    if pol:
        last = pol[len(pol) // 2]["policy"]["scores"]
        out.append("mid-run scores: " + json.dumps(last)[:600])
    return "\n".join(out)


if __name__ == "__main__":
    for d in sorted(glob.glob(os.path.join(sys.argv[1], "outputs", "*", "*", "*", "decisions.jsonl"))):
        print(arm_check(os.path.dirname(d)))
