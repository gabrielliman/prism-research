#!/usr/bin/env python3
"""F14.0: popularity x model size for the heterogeneous (H) workloads.

1. LMSYS-Chat-1M (T2 source): conversations per model -> parameter size (published model cards) -> size class of the
   Prism paper's Table 3 (1-3B, 4-8B, 9-30B, 31-70B). Proprietary models (no published size) are left out and their
   share is reported. Only aggregate counts are written (the LMSYS paper publishes them in its Fig. 1); no text.
2. Candidate model mixes for one H200: weights (BF16, GiB = params x 2 bytes / 2^30, same convention as model_info /
   c_rot.json), rho_mem = sum W / 140.4 GB, and the traffic share per size class under each H workload:
   H-unif, H-G-a / H-P-a (rate of rank i proportional to i^-a, as in MuxServe's gen_power_law_dis and DeltaZip's
   Zipf-a; ranks ordered by decreasing / increasing size, ties by the fixed list order), H-real (LMSYS class shares;
   inside a class, our models take the class's top-n LMSYS models' counts, renormalized; a class with fewer LMSYS
   models than ours splits the rest equally).

Usage:
  /mnt/scratch/scheduler/opt-env/bin/python polyaxon/f14_popularity.py \
      --lmsys /mnt/scratch/scheduler/datasets/lmsys_chat_1m/data --pqlib <dir with pyarrow> \
      --out reports/data/F14/f140
  (without --lmsys it reads the counts cached in <out>/lmsys_counts.json)
"""
import argparse, glob, json, os, sys

import numpy as np

M_GPU = 140.4  # GB, H200 total memory in nvidia-smi (cargas.md)

# Parameter counts (billions) from the model cards / papers; None = proprietary, size not published.
LMSYS_SIZE_B = {
    "vicuna-13b": 13, "koala-13b": 13, "alpaca-13b": 13, "chatglm-6b": 6.2, "llama-13b": 13, "vicuna-33b": 33,
    "llama-2-13b-chat": 13, "oasst-pythia-12b": 12, "fastchat-t5-3b": 3, "dolly-v2-12b": 12, "vicuna-7b": 7,
    "wizardlm-13b": 13, "RWKV-4-Raven-14B": 14, "mpt-7b-chat": 6.7, "guanaco-33b": 33, "stablelm-tuned-alpha-7b": 7,
    "mpt-30b-chat": 30, "gpt4all-13b-snoozy": 13, "llama-2-7b-chat": 7,
    "claude-1": None, "gpt-3.5-turbo": None, "gpt-4": None, "palm-2": None, "claude-instant-1": None, "claude-2": None,
}
CLASSES = [("1-3B", 0, 3.5), ("4-8B", 3.5, 8.5), ("9-30B", 8.5, 30.5), ("31-70B", 30.5, 75)]

# Our candidate models: (name, params B). Weights in GiB = params x 2 / 2^30 (Llama-3.2-3B 5.95 and 8B 14.96 match
# model_info; 14B 27.5 and 32B 61.0 match c_rot.json keys).
MODELS = {
    "Llama-3.2-1B": 1.24, "Llama-3.2-3B": 3.21, "Llama-3.1-8B": 8.03, "Qwen2.5-7B": 7.62,
    "Mistral-Nemo-12B": 12.25, "Qwen2.5-14B": 14.77, "Qwen2.5-32B": 32.76,
}
MIXES = {
    # plan 5.3 example: 12 models, Table 3 proportions without Mistral-Nemo
    "mix12": [("Llama-3.2-1B", 4), ("Llama-3.2-3B", 4), ("Llama-3.1-8B", 1), ("Qwen2.5-7B", 1),
              ("Qwen2.5-14B", 1), ("Qwen2.5-32B", 1)],
    # proposal: 15 models, all 7 distinct models, rho_mem ~1.3 (as C10)
    "mix15": [("Llama-3.2-1B", 5), ("Llama-3.2-3B", 5), ("Llama-3.1-8B", 1), ("Qwen2.5-7B", 1),
              ("Mistral-Nemo-12B", 1), ("Qwen2.5-14B", 1), ("Qwen2.5-32B", 1)],
    # D71: Prism Table 3 (58 models: 43 / 8 / 3 / 4 by class) scaled to 15 instances by largest remainder:
    # 11.1 / 2.1 / 0.8 / 1.0 -> 11 / 2 / 1 / 1; the 11th small one is a 3B (more memory pressure than a 1B)
    "mix15p": [("Llama-3.2-1B", 5), ("Llama-3.2-3B", 6), ("Llama-3.1-8B", 1), ("Qwen2.5-7B", 1),
               ("Qwen2.5-14B", 1), ("Qwen2.5-32B", 1)],
}
H_MIX = "mix15p"  # the mix of the H workloads (D71; mix15 until F14.3)


HF_ID = {"Llama-3.2-1B": "meta-llama/Llama-3.2-1B-Instruct", "Llama-3.2-3B": "meta-llama/Llama-3.2-3B-Instruct",
         "Llama-3.1-8B": "meta-llama/Llama-3.1-8B-Instruct", "Qwen2.5-7B": "Qwen/Qwen2.5-7B-Instruct",
         "Mistral-Nemo-12B": "mistralai/Mistral-Nemo-Instruct-2407", "Qwen2.5-14B": "Qwen/Qwen2.5-14B-Instruct",
         "Qwen2.5-32B": "Qwen/Qwen2.5-32B-Instruct"}
# F14.3 workloads (D64): step name -> (popularity rule, alpha, burst size classes)
H_WORKLOADS = {"ovl_h_unif": ("unif", None, ()), "ovl_h_g09": ("G", 0.9, ()), "ovl_h_g21": ("G", 2.1, ()),
               "ovl_h_p09": ("P", 0.9, ()), "ovl_h_p21": ("P", 2.1, ()), "ovl_h_real": ("real", None, ()),
               "ovl_h_g09b": ("G", 0.9, ("1-3B",))}
POOL_GB, ON_BUDGET_GB = 10.0, 100.0  # KV pool per model; initially active: most requested first, W + pool <= budget


def h_workloads(real):
    """{step: {"models": [{name, path, weights_gb, class, share, on, burst}]}} for H_MIX (model_i = i-th entry)."""
    ms = expand(MIXES[H_MIX])
    out = {}
    for step, (how, al, burst_cls) in H_WORKLOADS.items():
        w = shares(ms, how, al, real)
        on, used = set(), 0.0
        for i in sorted(range(len(ms)), key=lambda i: (-w[i], i)):
            need = gib(ms[i][1]) + POOL_GB
            if used + need <= ON_BUDGET_GB:
                on.add(i)
                used += need
        out[step] = {"popularity": how, "alpha": al, "models": [
            {"name": f"model_{i + 1}", "model": n, "path": HF_ID[n.split("#")[0]], "weights_gb": round(gib(b), 3),
             "class": size_class(b), "share": round(float(w[i]), 6), "on": i in on,
             "burst": size_class(b) in burst_cls} for i, (n, b) in enumerate(ms)]}
    return out


def gib(params_b):
    return params_b * 1e9 * 2 / 2**30


def size_class(b):
    return next(c for c, lo, hi in CLASSES if lo < b <= hi)


def lmsys_counts(src, pqlib):
    if pqlib:
        sys.path.insert(0, pqlib)
    import pyarrow.parquet as pq
    c = {}
    files = sorted(glob.glob(os.path.join(src, "*.parquet")))
    for f in files:
        for m in pq.read_table(f, columns=["model"]).column("model").to_pylist():
            c[m] = c.get(m, 0) + 1
    return c, [os.path.basename(f) for f in files]


def zipf(n, a):
    w = np.arange(1, n + 1, dtype=float) ** -a
    return w / w.sum()


def expand(mix):
    out = []
    for name, k in mix:
        out += [(f"{name}#{i + 1}" if k > 1 else name, MODELS[name]) for i in range(k)]
    return out


def shares(models, how, alpha=None, real=None):
    n = len(models)
    if how == "unif":
        return np.full(n, 1 / n)
    if how in ("G", "P"):
        order = sorted(range(n), key=lambda i: (-models[i][1] if how == "G" else models[i][1], i))
        w = np.zeros(n)
        for r, i in enumerate(order):
            w[i] = zipf(n, alpha)[r]
        return w
    if how == "real":  # real = {class: (class_share, [counts of LMSYS models in the class, descending])}
        w = np.zeros(n)
        for c, (cs, cnts) in real.items():
            idx = [i for i in range(n) if size_class(models[i][1]) == c]
            if not idx:
                continue
            top = list(cnts[:len(idx)])
            rest = len(idx) - len(top)
            if rest:  # fewer LMSYS models than ours in this class: the remainder splits the smallest count equally
                top += [top[-1] if top else 1.0] * rest
            top = np.array(top, float) / sum(top)
            for i, s in zip(idx, top):
                w[i] = cs * s
        return w / w.sum()
    raise ValueError(how)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lmsys", default="")
    ap.add_argument("--pqlib", default="")
    ap.add_argument("--out", default="reports/data/F14/f140")
    ap.add_argument("--h-json", default="polyaxon/configs/h_workloads.json")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    cache = os.path.join(a.out, "lmsys_counts.json")
    if a.lmsys:
        counts, files = lmsys_counts(a.lmsys, a.pqlib)
        json.dump({"source": "LMSYS-Chat-1M (lmsys/lmsys-chat-1m)", "files": files, "counts": counts},
                  open(cache, "w"), indent=1, sort_keys=True)
    counts = json.load(open(cache))["counts"]
    tot = sum(counts.values())
    unknown = [m for m in counts if m not in LMSYS_SIZE_B]
    assert not unknown, f"models without a size rule: {unknown}"
    open_ = {m: n for m, n in counts.items() if LMSYS_SIZE_B[m] is not None}
    tot_open = sum(open_.values())
    L = ["# F14.0 — Popularidade × tamanho (LMSYS-Chat-1M) e cargas H candidatas", "",
         f"Gerado por `polyaxon/f14_popularity.py`. Fonte: LMSYS-Chat-1M, {tot} conversas, {len(counts)} modelos.", "",
         "## LMSYS-Chat-1M por modelo", "", "| modelo | parâmetros (B) | classe | conversas | fração do total |"
         " fração dos abertos |", "| --- | --- | --- | --- | --- | --- |"]
    for m, n in sorted(counts.items(), key=lambda x: -x[1]):
        b = LMSYS_SIZE_B[m]
        L.append(f"| {m} | {b if b else 'proprietário'} | {size_class(b) if b else '—'} | {n} | {n / tot:.4f} | "
                 f"{(n / tot_open) if b else float('nan'):.4f} |")
    real = {}
    L += ["", f"Proprietários (sem tamanho publicado), fora da regra: {(tot - tot_open) / tot:.2%} das conversas.", "",
          "## Por classe de tamanho (só modelos abertos)", "", "| classe | modelos | conversas | fração |",
          "| --- | --- | --- | --- |"]
    for c, _, _ in CLASSES:
        ms = sorted([m for m in open_ if size_class(LMSYS_SIZE_B[m]) == c], key=lambda m: -open_[m])
        n = sum(open_[m] for m in ms)
        real[c] = (n / tot_open, [open_[m] for m in ms])
        L.append(f"| {c} | {len(ms)} | {n} | {n / tot_open:.4f} |")
    for mix, spec in MIXES.items():
        ms = expand(spec)
        W = sum(gib(b) for _, b in ms)
        L += ["", f"## Mistura `{mix}`: {len(ms)} modelos, pesos {W:.1f} GB, ρ_mem (pesos) = {W / M_GPU:.2f}", "",
              "| modelo | pesos (GB) | classe |", "| --- | --- | --- |"]
        L += [f"| {n} | {gib(b):.2f} | {size_class(b)} |" for n, b in ms]
        L += ["", "Fração do tráfego por classe de tamanho em cada carga (e do modelo mais pedido):", "",
              "| carga | " + " | ".join(c for c, _, _ in CLASSES) + " | maior modelo (32B) | top-20% dos modelos |",
              "| --- " * 7 + "|"]
        cases = [("H-unif", "unif", None)] + [(f"H-{o}-{al}", o, al) for o in ("G", "P") for al in (0.9, 1.5, 2.1)] \
            + [("H-real", "real", None)]
        for lab, how, al in cases:
            w = shares(ms, how, al, real)
            cls = [sum(w[i] for i in range(len(ms)) if size_class(ms[i][1]) == c) for c, _, _ in CLASSES]
            big = w[[i for i in range(len(ms)) if ms[i][0] == "Qwen2.5-32B"][0]]
            k = max(1, round(0.2 * len(ms)))
            L.append(f"| {lab} | " + " | ".join(f"{x:.1%}" for x in cls) + f" | {big:.1%} | {np.sort(w)[::-1][:k].sum():.1%} |")
    hw = h_workloads(real)
    json.dump({"source": "polyaxon/f14_popularity.py (D62, D64)", "pool_gb": POOL_GB, "on_budget_gb": ON_BUDGET_GB,
               "workloads": hw}, open(a.h_json, "w"), indent=1)
    L += ["", "## Cargas H da F14.3 (`" + a.h_json + "`): ativos no início", "",
          "| passo | ativos no início | pesos ativos (GB) | modelos em rajadas |", "| --- | --- | --- | --- |"]
    for step, d in hw.items():
        on = [m for m in d["models"] if m["on"]]
        L.append(f"| {step} | {', '.join(m['model'] for m in on)} | {sum(m['weights_gb'] for m in on):.1f} | "
                 f"{sum(m['burst'] for m in d['models'])} |")
    p = os.path.join(a.out, "popularidade.md")
    open(p, "w").write("\n".join(L) + "\n")
    print(p)


if __name__ == "__main__":
    main()
