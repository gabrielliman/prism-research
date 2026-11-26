#!/usr/bin/env python3
"""KV reserve test (D104, Gabriel 2026-11-26): the A1.1 reserve for the waiting requests, 4 arms on the configurations
where the F15 data showed the impasse detector firing or models running out of KV right after loading
(reports/data/F15/kv_reserva/ultimo_recurso_f15.txt, kv_cheio_por_residencia.txt).

Arms (policy/structural.py A1.1; all with kvcached's 5% floor and the first pages per model, no output_len anywhere):
  pages    PRISM_KV_RESERVE_MODE=none                          weights + first pages + floor (no reserve for requests)
  head_p   PRISM_KV_RESERVE_MODE=head  PRISM_KV_OUTPUT_EST=prompt  + the first waiting request's prompt
  head_h   PRISM_KV_RESERVE_MODE=head  PRISM_KV_OUTPUT_EST=hist    + its prompt and expected output (history)
  batch_h  PRISM_KV_RESERVE_MODE=batch PRISM_KV_OUTPUT_EST=hist    + SGLang's first prefill batch (history)
The rest of each line is the F15 arm's environment (polyaxon/configs/f15_base/, copied from the F15 suites), so the
arms differ only by the reserve. One job = one workload × base configs × 4 arms, interleaved; the arm order rotates
between repetitions. C1n14 runs alone on the node (D48: suite names with _C1n14_ match F4_EXCLUSIVE).

Usage: python polyaxon/kvres_suites.py [reps]   -> polyaxon/configs/kvres_<W>_r<rep>_suite.tsv + kvres_queue.tsv
Run:   F4_QUEUE=polyaxon/configs/kvres_queue.tsv F4_STATE=reports/data/F15/kv_reserva/jobs.tsv \\
       F4_RAW=/mnt/scratch/scheduler/prism-raw/KVRES F4_VAL=reports/data/F15/kv_reserva/validador F4_TIMEOUT=14400 \\
       F4_EXCLUSIVE='_C1n14_' polyaxon/f4_driver.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "configs", "f15_base")
ARMS = [("pages", "PRISM_KV_RESERVE_MODE=none PRISM_KV_OUTPUT_EST=prompt"),
        ("head_p", "PRISM_KV_RESERVE_MODE=head PRISM_KV_OUTPUT_EST=prompt"),
        ("head_h", "PRISM_KV_RESERVE_MODE=head PRISM_KV_OUTPUT_EST=hist"),
        ("batch_h", "PRISM_KV_RESERVE_MODE=batch PRISM_KV_OUTPUT_EST=hist")]
# workload tag -> (base suite, base configs to take)
JOBS = [("C1n12idle", "f15_E2_C1n12_r1_suite.tsv", ("idle1", "idle5")),
        ("C1n12vlt", "f15_E0_C1n12_r1_suite.tsv", ("vlt_k1",)),
        ("T3", "f15_E1_T3_r1_suite.tsv", ("prism50",)),
        ("C1n14", "f15_E3_C1n14_r1_suite.tsv", ("prism50",))]


def base_lines(suite, keep):
    out = {}
    for line in open(os.path.join(BASE, suite)):
        if line.strip() and not line.startswith("#"):
            name, env = line.rstrip("\n").split("\t", 1)
            if name in keep:
                out[name] = env
    missing = set(keep) - set(out)
    assert not missing, (suite, missing)
    return [(k, out[k]) for k in keep]


def main():
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    queue = ["# KV reserve test (D104; polyaxon/kvres_suites.py): suffix<TAB>suite"]
    for rep in range(1, reps + 1):
        for tag, suite, keep in JOBS:
            arms = [(f"{cfg}_{arm}", f"{env} {extra}") for cfg, env in base_lines(suite, keep) for arm, extra in ARMS]
            k = (rep - 1) % len(arms)
            arms = arms[k:] + arms[:k]
            wl = "C1n14" if tag == "C1n14" else tag
            path = os.path.join(HERE, "configs", f"kvres_{wl}_r{rep}_suite.tsv")
            with open(path, "w") as f:
                f.write(f"# KV reserve test (D104), {tag} rep {rep}, from {suite}: {len(arms)} arms interleaved, "
                        f"order rotated by {k} (polyaxon/kvres_suites.py)\n")
                for name, env in arms:
                    f.write(f"{name}\t{env}\n")
            queue.append(f"kvres-{tag.lower()}-r{rep}\tpolyaxon/configs/{os.path.basename(path)}")
    with open(os.path.join(HERE, "configs", "kvres_queue.tsv"), "w") as f:
        f.write("\n".join(queue) + "\n")
    print("\n".join(queue))


if __name__ == "__main__":
    main()
