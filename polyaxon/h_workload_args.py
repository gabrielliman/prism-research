#!/usr/bin/env python3
"""F14.3: arguments of an H workload step (ovl_h_*) for run_examples.sh, from polyaxon/configs/h_workloads.json
(written by polyaxon/f14_popularity.py). Prints three lines:
  1. the ovl_sizes-style groups "path:1:on ..." (one entry per model, model_i = i-th entry)
  2. the popularity shares "model_i=share ..." (workloads.py --model-shares)
  3. the models in on/off bursts (workloads.py --burst-models; empty line if none)
Usage: python3 polyaxon/h_workload_args.py <h_workloads.json> <step>"""
import json
import sys


def main():
    d = json.load(open(sys.argv[1]))["workloads"][sys.argv[2]]["models"]
    print(" ".join(f"{m['path']}:1:{int(m['on'])}" for m in d))
    print(" ".join(f"{m['name']}={m['share']}" for m in d))
    print(" ".join(m["name"] for m in d if m["burst"]))


if __name__ == "__main__":
    main()
