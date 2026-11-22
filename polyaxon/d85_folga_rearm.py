#!/usr/bin/env python3
"""D85: at each re-arm (reservation_rearmed), free memory minus the re-armed model's need (negative shortfall = it already
fits). Usage: /mnt/scratch/scheduler/opt-env/bin/python polyaxon/d85_folga_rearm.py (raw runs in prism-raw/F14/{d84,d85})."""
import glob, json
B = "/mnt/scratch/scheduler/prism-raw/F14"
for camp, arm in [("d84", "A9.2_S6k2_RA"), ("d85", "A9.2_S6k2_RA"), ("d85", "A9.2_S6k2_RA_HA"), ("d85", "A9.2_S6k2_RA_HF")]:
    short, freed_vs_need, rot_free = [], [], []
    for f in glob.glob(f"{B}/{camp}/*g09-r*/outputs/{arm}/ovl_h_g09/*/decisions.jsonl"):
        cyc = [json.loads(l) for l in open(f)]
        last_rot = {}  # model -> (free at the rotation cycle, victims' weights GB)
        for x in cyc:
            pol = x.get("policy", {})
            for name in pol.get("rotated_for", []) or []:
                vict = [a for a in x["notes"] if a["kind"] == "deactivate" and str(a.get("reason", "")).endswith(name)]
                last_rot[name] = (x["gpus"]["0"]["free_gb"], vict)
            for n in x["notes"]:
                if n["kind"] != "reservation_rearmed":
                    continue
                name = n["model"]
                need = None
                for y in reversed(cyc[:cyc.index(x) + 1]):
                    s = y.get("policy", {}).get("scores", {}).get(name, {})
                    if "hold_gb" in s:
                        need = s["hold_gb"]
                        break
                if need is not None:
                    short.append(need - x["gpus"]["0"]["free_gb"])
                    if name in last_rot:
                        rot_free.append(last_rot[name][0])
                        freed_vs_need.append(need)
    short.sort()
    q = lambda v, p: sorted(v)[int(p * (len(v) - 1))] if v else float("nan")
    print(f"{camp} {arm}: n={len(short)} shortfall GB p25/p50/p75 {q(short, .25):.1f}/{q(short, .5):.1f}/{q(short, .75):.1f}; "
          f"need p50 {q(freed_vs_need, .5):.1f}; free at the rotation p50 {q(rot_free, .5):.1f}")
