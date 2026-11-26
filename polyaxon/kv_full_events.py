#!/usr/bin/env python3
"""KV-full events in SGLang (Decode out of memory / RetractDecode) by how long the model had been resident (2026-11-25).

For every level of a campaign: the engine lines "Decode out of memory" and "RetractDecode" of server_file.log (one
episode per model per 2 s), aligned to the controller clock (first prefill line vs the first request's
server_prefill_finish, rounded to 15 min: the log is in the pod's local time), and the time since that model last became
ACTIVE in decisions.jsonl. A load reserve can only prevent the first bins (a model just loaded running out of KV); later
ones are the residents' KV growth.

Usage: python polyaxon/kv_full_events.py [CAMPAIGN_DIR]   (default /mnt/scratch/scheduler/prism-raw/F15)
"""
import glob
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone

RE = re.compile(r"^\[(\S+ \S+) GPU=\d+ Worker \d+ \(([^)]+)\) TP=0\] (Prefill batch|Decode out of memory|RetractDecode)")
BINS = ("<15s", "15-60s", "60-300s", ">300s")


def level_events(log):
    """[(age_bin, model)] of one level, or None when it cannot be aligned."""
    lv = log.rsplit("/", 1)[0]
    try:
        dec = [json.loads(l) for l in open(lv + "/decisions.jsonl")]
        reqs = json.load(open(lv + "/requests.json"))
    except (OSError, ValueError):
        return None
    ev, first_pre = [], None
    for line in open(log, errors="replace"):
        m = RE.match(line)
        if not m:
            continue
        ts = datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S.%f").replace(tzinfo=timezone.utc).timestamp()
        if m.group(3) == "Prefill batch":
            first_pre = first_pre or ts
        else:
            ev.append((ts, m.group(2)))
    pf = [r["server_prefill_finish"] for r in reqs if r.get("server_prefill_finish")]
    if not ev or not first_pre or not pf:
        return None
    off = round((min(pf) - first_pre) / 900) * 900
    act, prev = {}, {}
    for c in dec:
        for m, mv in c["models"].items():
            if mv.get("lifecycle") == "ACTIVE" and prev.get(m) != "ACTIVE":
                act.setdefault(m, []).append(c["t"])
            prev[m] = mv.get("lifecycle")
    out, last = [], {}
    for ts, m in sorted(ev):
        t = ts + off
        if t - last.get(m, -1e9) < 2:
            continue
        last[m] = t
        a = [x for x in act.get(m, []) if x <= t + 5]
        age = t - a[-1] if a else 1e9
        out.append((BINS[0] if age < 15 else BINS[1] if age < 60 else BINS[2] if age < 300 else BINS[3], m))
    return out


def main():
    campaign = sys.argv[1] if len(sys.argv) > 1 else "/mnt/scratch/scheduler/prism-raw/F15"
    ages, per, nlev = Counter(), Counter(), 0
    for log in sorted(glob.glob(campaign + "/*/outputs/*/*/*/server_file.log")):
        evs = level_events(log)
        if not evs:
            continue
        nlev += 1
        lv = log.rsplit("/", 1)[0]
        key = lv.split("/outputs/")[0].rsplit("/", 1)[1].rsplit("-r", 1)[0] + "/" + lv.split("/outputs/")[1].split("/")[0]
        for b, _ in evs:
            ages[b] += 1
            per[key, b] += 1
    total = sum(ages.values())
    print(f"levels with KV-full events: {nlev}; episodes: {total}")
    print("by residency of the model that ran out of KV: " +
          ", ".join(f"{b} {ages[b]} ({ages[b] / max(total, 1):.0%})" for b in BINS))
    tot = Counter()
    for (k, _), n in per.items():
        tot[k] += n
    print("\nworkload/config: episodes  " + "  ".join(BINS))
    for k, n in tot.most_common():
        print(f"{k}: {n}  " + "  ".join(str(per[k, b]) for b in BINS))


if __name__ == "__main__":
    main()
