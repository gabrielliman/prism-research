#!/usr/bin/env python3
"""A1.1 KV reserve study (2026-11-25): how many model loads the activation reserve blocks, and the GPU memory split.

The A1.1 gate (policy/structural.py) activates a model m on a GPU only if
    available = free − pending activations  ≥  W_m + max(1 GB, K_min(m)) + floor
with K_min(m) = b requests × mean size (prompt + output of m's queued + running requests, 1024 if none) × KV bytes per
token (PRISM_KV_RESERVE_REQS = b, 4 in F14/F15) and floor = 5% of the GPU, the part kvcached never maps for KV
(kvcached slab_allocator._physical_free_size). Without A1.1 (R2.1, Prism + activation accounting) the gate is W + 1 GB.

For every controller cycle of a level (decisions.jsonl) and every model with waiting requests that is INACTIVE (not
being activated), the model is classified on the GPU with most available memory:
    needs_evict   available < W + 1 GB: would not fit even without A1.1 (only an eviction makes room)
    blk_floor     W + 1 GB ≤ available < W + 1 GB + floor: blocked by kvcached's floor
    blk_kmin      W + 1 GB + floor ≤ available < W + max(1 GB, K_min) + floor: blocked by the b-request part
    fits_idle     fits the actual gate, yet not loaded this cycle (policy choice, residency, budget, a hold)
A "blocked load" is an episode: consecutive cycles in blk_floor/blk_kmin for one model (a gap of one cycle closes it).

Counterfactual sweep (static: same trajectory, only the gate changes, so it ranks the variants; the real effect needs
runs): model-cycles a variant blocks that R2.1 would let in, for b ∈ {0 (floor only), 1, 2, 4, 8} (b × the mean of
prompt + output_len: the oracle the F4-F15 rule uses) and SGLang's own admission rule (structural.kbatch_gb), `head`
(first waiting request) or `batch` (the first prefill batch), with each request's output estimated without the oracle:
prompt (0), maxnew (the client's max_new_tokens: in these runs equal to output_len, since the load generator sends
ignore_eos with max_new_tokens = output_len, so it is the best case of a client with a tight cap), cap4096 (a client
sending max_tokens ≥ 4096: SGLang reserves 4096, the worst case), hist (mean generated tokens of the model's last 20
requests finished before t).

GPU memory split per cycle (GB): weights (ACTIVE + DEACTIVATING models), loading (full weights of ACTIVATING
models: an upper bound, the copy may be partial), kv_used (tokens of the running requests,
prompt + generated so far from requests.json, × KV bytes per token; SGLang's "#token" is not used: under kvcached its
available size is the GPU's physical free memory, so other engines' memory counts as used), other = used − weights −
kv_used − loading (CUDA contexts, CUDA graphs, activations, memory still being released, and the KV kvcached keeps mapped without a
token: free pages it holds back, up to 10 pages × layers × K/V per worker), free = floor + usable. With
PRISM_DECISION_LOG from this commit on, `gpus.<g>.kv_mapped_gb` is kvcached's own mapped KV (shm), and other is split
into kv_mapped − kv_used (mapped, unused) and the rest.

Usage:
  python kv_reserve_analysis.py --out DIR [--plots] [--b 4] LEVEL_DIR...   # LEVEL_DIR holds decisions.jsonl
  python kv_reserve_analysis.py --out DIR --campaign /mnt/scratch/scheduler/prism-raw/F15 [--plots-max 6]
Writes DIR/niveis.csv (one row per level), DIR/contrafactual.csv, DIR/series/<job>__<cfg>__<step>.csv and, with
--plots, DIR/figs/<job>__<cfg>__<step>.png.
"""
import argparse
import csv
import glob
import json
import os
from collections import defaultdict

GB = float(1 << 30)
HF_HUB = os.environ.get("HF_HUB", "/mnt/scratch/global/huggingface_cache/huggingface/hub")
ACT_KV_GB = 1.0          # R2.1 KV at activation (simple_global.ACTIVATION_KV_GB)
FLOOR_FRAC = 0.05        # PRISM_KV_FLOOR_FRAC
DEFAULT_TOKENS = 1024.0  # structural.kmin_gb default
CATS = ["needs_evict", "blk_floor", "blk_kmin", "fits_idle"]
VARIANTS = ["b0", "b1", "b2", "b4", "b8"] + [f"{sc}_{est}" for sc in ("head", "batch")
                                            for est in ("prompt", "maxnew", "cap4096", "hist")]
HIST_N = 20  # PRISM_KV_HIST_N
MAX_PREFILL_TOKENS, CLIP_MAX_NEW_TOKENS = 16384.0, 4096.0  # SGLang defaults (structural.py)

_cell_cache = {}


def cell_bytes(model_path):
    """KV bytes per token: 2 (K, V) × layers × KV heads × head_dim × 2 bytes (bf16)."""
    if model_path in _cell_cache:
        return _cell_cache[model_path]
    val = 131072.0  # Llama-3.1-8B
    for c in glob.glob(os.path.join(HF_HUB, "models--" + model_path.replace("/", "--"), "snapshots", "*",
                                    "config.json")):
        cfg = json.load(open(c))
        heads = cfg.get("num_key_value_heads", cfg["num_attention_heads"])
        hd = cfg.get("head_dim") or cfg["hidden_size"] // cfg["num_attention_heads"]
        val = float(2 * cfg["num_hidden_layers"] * heads * hd * 2)
        break
    _cell_cache[model_path] = val
    return val


def model_cells(level_dir):
    """model_name -> KV bytes per token, from the step's server config (<cfg>/configs/<step>.json)."""
    step = os.path.basename(os.path.dirname(level_dir.rstrip("/")))
    cfg_dir = os.path.dirname(os.path.dirname(level_dir.rstrip("/")))
    out = {}
    for path in [os.path.join(cfg_dir, "configs", step + ".json")] + glob.glob(os.path.join(cfg_dir, "configs", "*.json")):
        if os.path.exists(path):
            try:
                for m in json.load(open(path)):
                    out.setdefault(m["model_name"], cell_bytes(m["model_path"]))
            except (ValueError, KeyError, TypeError):
                pass
            if out:
                break
    return out


def load_level(level_dir):
    dec = [json.loads(l) for l in open(os.path.join(level_dir, "decisions.jsonl")) if l.strip()]
    reqs = json.load(open(os.path.join(level_dir, "requests.json"))) if os.path.exists(
        os.path.join(level_dir, "requests.json")) else []
    total_gb = None
    gpu_csv = os.path.join(level_dir, "gpu.csv")
    if os.path.exists(gpu_csv):
        with open(gpu_csv) as f:
            next(f, None)
            for line in f:
                parts = [p.strip() for p in line.split(",")]
                if len(parts) >= 3 and parts[2].isdigit():
                    total_gb = int(parts[2]) / 1024.0
                    break
    return dec, reqs, total_gb


class Queues:
    """Per-model requests as (server_arrival, prefill_finish, finish, tokens) to rebuild queues at any time t."""

    def __init__(self, reqs):
        self.by_model = defaultdict(list)
        for r in reqs:
            a = r.get("server_arrival")
            if a is None:
                continue
            tok = float((r.get("prompt_len") or 0) + (r.get("output_len") or 0))
            self.by_model[r["model"]].append((a, r.get("server_prefill_finish") or float("inf"),
                                              r.get("server_finish") or float("inf"), tok,
                                              float(r.get("prompt_len") or 0), float(r.get("output_len") or 0),
                                              r.get("tpot") or 0.0))
        for v in self.by_model.values():
            v.sort()

    def waiting_po(self, model, t):
        """(prompt, output) of the waiting requests at t, in arrival order."""
        return [(p, o) for a, pf, fin, tok, p, o, _ in self.by_model.get(model, ()) if a <= t < pf]

    def hist_output(self, model, t, n=HIST_N):
        """Mean output of the model's last n requests finished before t (None before the first)."""
        done = sorted((fin, o) for a, pf, fin, tok, p, o, _ in self.by_model.get(model, ()) if fin <= t)
        last = [o for _, o in done[-n:]]
        return sum(last) / len(last) if last else None

    def at(self, model, t):
        """(waiting token sizes in arrival order, running token sizes)."""
        w, run = [], []
        for a, pf, fin, tok, *_ in self.by_model.get(model, ()):
            if a > t:
                break
            if t < pf:
                w.append(tok)
            elif t < fin:
                run.append(tok)
        return w, run

    def kv_tokens(self, model, t):
        """Tokens in the KV of the model's running requests at t: prompt + tokens generated so far (from the prefill end
        at the request's mean TPOT, capped at its output length). Logical KV: excludes the radix cache's leftovers."""
        n = 0.0
        for a, pf, fin, tok, p, o, tpot in self.by_model.get(model, ()):
            if a > t:
                break
            if pf <= t < fin:
                gen = o if not tpot else min(o, (t - pf) / tpot)
                n += p + gen
        return n


def kmin_gb(b, sizes, cell):
    if b <= 0:
        return 0.0
    mean = sum(sizes) / len(sizes) if sizes else DEFAULT_TOKENS
    return b * mean * cell / GB


def batch_gb(waiting_po, cell, budget):
    """structural.kbatch_gb: FIFO, the first always, the next while prompts stay within budget; prompt + min(out, 4096)."""
    tokens, prompts, n = 0.0, 0.0, 0
    for p, o in waiting_po:
        if n and prompts + p > budget:
            break
        tokens += p + min(o, CLIP_MAX_NEW_TOKENS)
        prompts += p
        n += 1
    return (tokens if n else DEFAULT_TOKENS) * cell / GB


def analyse_level(level_dir, b_actual=4.0, floor_frac=FLOOR_FRAC):
    dec, reqs, total_gb = load_level(level_dir)
    if not dec:
        return None
    cells = model_cells(level_dir)
    q = Queues(reqs)

    if total_gb is None:
        total_gb = 140.4
    floor = floor_frac * total_gb
    series = []
    episodes = defaultdict(list)   # model -> [[start_t, end_t, cycles, cat_set, waiting_sum]]
    last_blocked_cycle = {}
    counts = defaultdict(int)
    cf = defaultdict(int)          # variant -> model-cycles blocked vs R2.1
    cf_ep = defaultdict(int)       # variant -> episodes
    cf_last = {}
    t0 = dec[0]["t"]
    prev_t = None
    for c in dec:
        t = c["t"]
        dt = (t - prev_t) if prev_t is not None else 0.0
        prev_t = t
        gpus = c.get("gpus", {})
        models = c.get("models", {})
        row = {"t": round(t - t0, 2)}
        for g, gv in gpus.items():
            free = gv.get("free_gb") or 0.0
            w = sum(mv.get("weights_gb") or 0.0 for mv in models.values()
                    if g in [str(x) for x in (mv.get("gpu") or [])] and mv.get("lifecycle") in ("ACTIVE", "DEACTIVATING"))
            loading = sum(mv.get("weights_gb") or 0.0 for mv in models.values()
                          if g in [str(x) for x in (mv.get("gpu") or [])] and mv.get("lifecycle") == "ACTIVATING")
            kv = sum(q.kv_tokens(name, t) * cells.get(name, 131072.0) / GB for name, mv in models.items()
                     if g in [str(x) for x in (mv.get("gpu") or [])])
            used = total_gb - free
            row.update({f"g{g}_free": round(free, 2), f"g{g}_avail": round(gv.get("available_gb") or 0.0, 2),
                        f"g{g}_weights": round(w, 2), f"g{g}_kv_used": round(kv, 2),
                        f"g{g}_loading": round(loading, 2), f"g{g}_other": round(used - w - loading - kv, 2), f"g{g}_floor": round(min(floor, free), 2),
                        f"g{g}_usable": round(max(free - floor, 0.0), 2)})
            if gv.get("kv_mapped_gb") is not None:
                row[f"g{g}_kv_mapped"] = round(gv["kv_mapped_gb"], 2)
        best_avail = max((gv.get("available_gb") or 0.0) for gv in gpus.values()) if gpus else 0.0
        cat_count = {k: 0 for k in CATS}
        n_queue = 0
        for name, mv in models.items():
            if not mv.get("waiting") or mv.get("lifecycle") != "INACTIVE":
                continue
            pend = any(name in (gv.get("pending") or []) for gv in gpus.values())
            if pend:
                continue
            n_queue += 1
            W = mv.get("weights_gb") or 0.0
            cell = cells.get(name, 131072.0)
            waiting, running = q.at(name, t)
            sizes = waiting + running
            base = W + ACT_KV_GB
            need = W + max(ACT_KV_GB, kmin_gb(b_actual, sizes, cell)) + floor
            if best_avail < base:
                cat = "needs_evict"
            elif best_avail < base + floor:
                cat = "blk_floor"
            elif best_avail < need:
                cat = "blk_kmin"
            else:
                cat = "fits_idle"
            cat_count[cat] += 1
            counts[cat] += 1
            counts[cat + "_s"] += dt
            counts[cat + "_req_s"] += dt * mv.get("waiting", 0)
            if cat in ("blk_floor", "blk_kmin"):
                prev = last_blocked_cycle.get(name)
                if prev is not None and c["cycle"] - prev <= 2:
                    ep = episodes[name][-1]
                    ep[1] = t
                    ep[2] += 1
                    ep[3].add(cat)
                    ep[4] += mv.get("waiting", 0)
                else:
                    episodes[name].append([t, t, 1, {cat}, mv.get("waiting", 0)])
                last_blocked_cycle[name] = c["cycle"]
            # counterfactual gates vs R2.1
            if best_avail >= base:
                for v in VARIANTS:
                    if v.startswith(("batch_", "head_")):
                        scope, est = v.split("_")
                        po = q.waiting_po(name, t)
                        if est == "prompt":
                            po = [(p, 0.0) for p, _ in po]
                        elif est == "cap4096":
                            po = [(p, CLIP_MAX_NEW_TOKENS) for p, _ in po]
                        elif est == "hist":
                            h = q.hist_output(name, t) or 0.0
                            po = [(p, h) for p, _ in po]
                        kv_v = batch_gb(po, cell, MAX_PREFILL_TOKENS if scope == "batch" else 0.0)
                    else:
                        kv_v = kmin_gb(float(v[1:]), sizes, cell)
                    if best_avail < W + max(ACT_KV_GB, kv_v) + floor:
                        cf[v] += 1
                        lk = (v, name)
                        if cf_last.get(lk) is None or c["cycle"] - cf_last[lk] > 2:
                            cf_ep[v] += 1
                        cf_last[lk] = c["cycle"]
        row.update({"queue_inactive": n_queue, **cat_count,
                    "n_active": sum(1 for mv in models.values() if mv.get("lifecycle") == "ACTIVE"),
                    "n_activating": sum(1 for mv in models.values() if mv.get("lifecycle") == "ACTIVATING"),
                    "n_running_models": sum(1 for mv in models.values() if mv.get("running"))})
        series.append(row)

    eps = [(m, e) for m, lst in episodes.items() for e in lst]
    dur = max(dec[-1]["t"] - t0, 1e-9)
    summary = {
        "level": level_dir, "cycles": len(dec), "dur_s": round(dur, 1), "total_gb": round(total_gb, 1),
        "floor_gb": round(floor, 2),
        "blocked_episodes": len(eps),
        "blocked_episodes_floor_only": sum(1 for _, e in eps if e[3] == {"blk_floor"}),
        "blocked_episodes_kmin": sum(1 for _, e in eps if "blk_kmin" in e[3]),
        "models_blocked": len(episodes),
        "blocked_s": round(counts["blk_floor_s"] + counts["blk_kmin_s"], 1),
        "blocked_req_s": round(counts["blk_floor_req_s"] + counts["blk_kmin_req_s"], 1),
        "blocked_frac_queue_time": round((counts["blk_floor_s"] + counts["blk_kmin_s"]) /
                                         max(sum(counts[k + "_s"] for k in CATS), 1e-9), 3),
    }
    for k in CATS:
        summary[k + "_cycles"] = counts[k]
        summary[k + "_s"] = round(counts[k + "_s"], 1)
    for v in VARIANTS:
        summary["cf_" + v + "_cycles"] = cf[v]
        summary["cf_" + v + "_episodes"] = cf_ep[v]
    for k in ("weights", "loading", "kv_used", "other", "usable"):
        vals = [r[f"g0_{k}"] for r in series if f"g0_{k}" in r]
        summary["g0_" + k + "_mean"] = round(sum(vals) / len(vals), 2) if vals else None
    return summary, series


def plot_level(series, summary, path, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    t = [r["t"] for r in series]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(11, 6.5), sharex=True, gridspec_kw={"height_ratios": [3, 2]})
    stack = [("g0_weights", "pesos", "#257de0"), ("g0_loading", "pesos em carga (ATIVANDO, teto)", "#84b9f3"),
             ("g0_kv_used", "KV em uso", "#00b894"),
             ("g0_other", "outros (contextos CUDA, grafos, KV mapeado sem token)", "#f2a600"),
             ("g0_floor", "livre: piso do kvcached (5%)", "#ec4647"), ("g0_usable", "livre utilizável", "#d9d9d9")]
    ys = [[max(r.get(k, 0.0), 0.0) for r in series] for k, _, _ in stack]
    a1.stackplot(t, *ys, labels=[l for _, l, _ in stack], colors=[c for _, _, c in stack],
                 edgecolor="white", linewidth=0.4)
    a1.plot(t, [r.get("g0_avail", 0) for r in series], color="#222222", lw=1.2, label="disponível p/ o controlador")
    a1.set_ylabel("memória da GPU 0 (GB)")
    a1.set_ylim(0, summary["total_gb"] * 1.02)
    a1.legend(loc="upper left", fontsize=7.5, ncol=3, frameon=False, bbox_to_anchor=(0, 1.22))
    a1.grid(axis="y", color="#eeeeee")
    qcats = [("blk_floor", "bloqueado pelo piso", "#ec4647"), ("blk_kmin", "bloqueado pelas b requisições", "#6a4ce2"),
             ("fits_idle", "cabe, não carregado", "#00b894"), ("needs_evict", "só cabe com despejo", "#9c9c9c")]
    a2.stackplot(t, *[[r[k] for r in series] for k, _, _ in qcats], labels=[l for _, l, _ in qcats],
                 colors=[c for _, _, c in qcats], step="post", edgecolor="white", linewidth=0.3)
    a2.set_ylabel("modelos inativos\ncom fila")
    a2.set_xlabel("tempo (s)")
    a2.legend(loc="upper right", fontsize=7.5, ncol=2, frameon=False)
    a2.grid(axis="y", color="#eeeeee")
    fig.suptitle(f"{title}\ncarregamentos bloqueados: {summary['blocked_episodes']} "
                 f"(piso {summary['blocked_episodes_floor_only']}, b req. {summary['blocked_episodes_kmin']}), "
                 f"{summary['blocked_s']:.0f} s modelo·tempo", fontsize=9.5, y=0.995)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def level_dirs(campaign):
    return sorted(os.path.dirname(p) for p in glob.glob(os.path.join(campaign, "*", "outputs", "*", "*", "*",
                                                                      "decisions.jsonl")))


def tag(level_dir):
    parts = level_dir.rstrip("/").split("/")
    # .../<job>/outputs/<cfg>/<step>/<rate>
    return f"{parts[-5]}__{parts[-3]}__{parts[-2]}_{parts[-1]}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("levels", nargs="*")
    ap.add_argument("--campaign")
    ap.add_argument("--out", required=True)
    ap.add_argument("--b", type=float, default=4.0, help="PRISM_KV_RESERVE_REQS of the runs")
    ap.add_argument("--plots", action="store_true", help="plot every level")
    ap.add_argument("--plot", action="append", default=[], help="substring of levels to plot")
    args = ap.parse_args()
    levels = list(args.levels) + (level_dirs(args.campaign) if args.campaign else [])
    os.makedirs(os.path.join(args.out, "series"), exist_ok=True)
    os.makedirs(os.path.join(args.out, "figs"), exist_ok=True)
    rows = []
    for lv in levels:
        try:
            res = analyse_level(lv, args.b)
        except Exception as e:  # noqa: BLE001 - a broken level should not stop the campaign
            print(f"skip {lv}: {e}")
            continue
        if res is None:
            continue
        summary, series = res
        tg = tag(lv)
        summary["tag"] = tg
        rows.append(summary)
        keys = sorted({k for r in series for k in r}, key=lambda k: (k != "t", k))
        with open(os.path.join(args.out, "series", tg + ".csv"), "w", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=keys)
            wr.writeheader()
            wr.writerows(series)
        if args.plots or any(s in tg for s in args.plot):
            plot_level(series, summary, os.path.join(args.out, "figs", tg + ".png"), tg)
    if rows:
        keys = ["tag"] + [k for k in rows[0] if k not in ("tag", "level")] + ["level"]
        with open(os.path.join(args.out, "niveis.csv"), "w", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=keys)
            wr.writeheader()
            wr.writerows(rows)
    print(f"{len(rows)} levels -> {args.out}/niveis.csv")


if __name__ == "__main__":
    main()
