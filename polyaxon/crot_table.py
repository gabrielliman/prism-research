#!/usr/bin/env python3
"""F14.2: swap-cost table per model size (c_rot.json format, read by estimators.load_rotation_table) from the
rotations measured by swap_cost.py (<dest>/rotacoes.csv): median C_rot (decision -> incoming model ready) of the `ok`
rotations, by the incoming model's weights, without preemption (mode finish) and with it (mode preempt). The lapse
rate per size is kept next to it (a lapsed rotation has no C_rot: the median is over successful ones only).

Usage: /mnt/scratch/scheduler/opt-env/bin/python polyaxon/crot_table.py <rotacoes.csv> <out.json> "<source text>"
"""
import csv
import json
import sys

import numpy as np


def main():
    rot, out, fonte = sys.argv[1:4]
    by = {}
    for r in csv.DictReader(open(rot)):
        if r["pesos_gb"] in ("", "–"):
            continue
        mode = "preempt" if r["modo"] == "preempt" else "finish"
        k = by.setdefault((mode, round(float(r["pesos_gb"]), 1)), {"ok": [], "n": 0})
        k["n"] += 1
        if r["resultado"] == "ok" and r["c_rot"] not in ("", "–"):
            k["ok"].append(float(r["c_rot"]))

    def table(mode):
        t = {}
        for (m, w), v in sorted(by.items()):
            if m != mode or not v["ok"]:
                continue
            t[f"{w:.1f}"] = {"c_rot": round(float(np.median(v["ok"])), 3), "p90": round(float(np.percentile(v["ok"], 90)), 3),
                             "n": len(v["ok"]), "lapsed_frac": round(1 - len(v["ok"]) / v["n"], 3)}
        return t

    d = {"formula": "C_rot(m) = median measured decision -> incoming model ready over the `ok` rotations, by weights",
         "fonte": fonte, "por_pesos_gb": table("preempt"),
         "sem_preempcao": {"formula": "same, victims finish their batch (no preemption)", "fonte": fonte,
                           "por_pesos_gb": table("finish")}}
    json.dump(d, open(out, "w"), indent=1, ensure_ascii=False)
    print(json.dumps(d["sem_preempcao"]["por_pesos_gb"], indent=1))


if __name__ == "__main__":
    main()
