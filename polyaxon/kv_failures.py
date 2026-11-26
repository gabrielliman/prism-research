#!/usr/bin/env python3
"""Every failure caused by the KV cache in a level (2026-11-26, Gabriel: "uma análise mais completa de todas as falhas
causadas pelo kv cache").

Sources: decisions.jsonl (controller, every cycle), server_file.log (SGLang engines, pod local time aligned to the
controller clock by the first prefill vs the first request's server_prefill_finish), requests.json.

Per level:
 1 growth denied     a running model needs more KV and gets none
     oom_retracts / retracted_reqs   "Decode out of memory happened. #retracted_reqs: N": requests taken out of the batch,
                                     recomputed from scratch later (their generated tokens are lost)
     single_stall_s / _episodes      "RetractDecode: Only one request in the batch": one request cannot grow, the engine
                                     sleeps and retries (the model is stuck until KV frees elsewhere)
     prefill_postponed               "Prefill postponed": KV counted as free was taken by another engine first
 2 queue blocked by KV   requests waiting in an active model's engine (#queue-req > 0 on its decode lines) while the GPU
                     is full (token usage ≥ 0.95: under kvcached SGLang's usage is the GPU's physical memory) and the
                     engine admits nothing (no prefill of that model in the interval): requests that could be served
                     but have no space. kv_queue_s (model-seconds), kv_queue_req_s (request-seconds). The same with
                     usage < 0.95 is other_queue_* (batch full, not KV).
 3 loaded, not serving   per activation (lifecycle → ACTIVE): seconds to the model's first prefill. slow_starts =
                     first prefill > 15 s after ACTIVE with requests waiting; never_served = deactivated (or level end)
                     with requests waiting and no prefill at all.
 4 load blocked by the gate   kv_reserve_analysis: episodes / seconds of an inactive queued model blocked by the A1.1
                     gate (kvcached's floor or the requests' reserve)
 5 KV held without use   only with the decision log's kv_mapped_models (runs from D104 on): GB·s and mean GB mapped by
                     active models with no running request (idle_held), and mapped − KV of their running requests'
                     tokens for busy ones (busy_slack; prompt + generated so far from requests.json)
 6 last resort       impasse-detector evictions, requests unserved at the deadline (validate_run.last_resort)

Usage: python polyaxon/kv_failures.py --out DIR [--plot SUBSTR ...] RAW_DIR...
  RAW_DIR: a campaign (<job>/outputs/<cfg>/<step>/<rate>) or level directories. Writes DIR/kv_falhas_niveis.csv and,
  for levels matching --plot, DIR/figs/<job>__<cfg>.png (memory, per-model state lanes, failure events); prints the mean
  per (workload, config).
"""
import argparse
import bisect
import csv
import glob
import json
import os
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kv_reserve_analysis as kra  # noqa: E402
from validate_run import last_resort  # noqa: E402

GB = float(1 << 30)
LINE = re.compile(r"^\[(\S+ \S+) GPU=(\d+) Worker \d+ \(([^)]+)\) TP=0\] (.*)$")
DEC = re.compile(r"#running-req: (\d+), #token: ([\d.]+), token usage: ([\d.]+).*#queue-req: (\d+)")
RETR = re.compile(r"#retracted_reqs: (\d+)")
FULL = 0.95
SLOW_START_S = 15.0
STATES = ["servindo", "fila travada por KV", "sem KV p/ crescer", "carregado sem servir", "bloqueado pelo portão",
          "na fila, inativo", "carregando / saindo", "ocioso"]
COLORS = ["#257de0", "#f47230", "#ec4647", "#f2a600", "#6a4ce2", "#bdbdbd", "#84b9f3", "#f2f2f2"]


def parse_engine(level):
    """{model: sorted [(t_local, kind, data)]}, first prefill local time."""
    ev = defaultdict(list)
    first_pre = None
    path = os.path.join(level, "server_file.log")
    if not os.path.exists(path):
        return ev, None
    with open(path, errors="replace") as f:
        for line in f:
            m = LINE.match(line)
            if not m:
                continue
            ts = datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S.%f").replace(tzinfo=timezone.utc).timestamp()
            model, msg = m.group(3), m.group(4)
            if msg.startswith("Prefill batch"):
                first_pre = first_pre or ts
                ev[model].append((ts, "prefill", None))
            elif msg.startswith("Decode batch"):
                d = DEC.search(msg)
                if d:
                    ev[model].append((ts, "decode", (int(d.group(1)), float(d.group(3)), int(d.group(4)))))
            elif msg.startswith("Decode out of memory"):
                r = RETR.search(msg)
                ev[model].append((ts, "oom", int(r.group(1)) if r else 1))
            elif msg.startswith("RetractDecode"):
                ev[model].append((ts, "stall", None))
            elif msg.startswith("Prefill postponed"):
                ev[model].append((ts, "postponed", None))
    return ev, first_pre


def episodes(times, gap=2.0):
    """[(start, end)] merging events closer than gap seconds."""
    out = []
    for t in sorted(times):
        if out and t - out[-1][1] <= gap:
            out[-1][1] = t
        else:
            out.append([t, t])
    return out


def analyse(level):
    dec = [json.loads(l) for l in open(os.path.join(level, "decisions.jsonl")) if l.strip()]
    reqs = json.load(open(os.path.join(level, "requests.json")))
    eng, first_pre = parse_engine(level)
    pf = [r["server_prefill_finish"] for r in reqs if r.get("server_prefill_finish")]
    off = round((min(pf) - first_pre) / 900.0) * 900.0 if (first_pre and pf) else 0.0
    eng = {m: [(t + off, k, d) for t, k, d in lst] for m, lst in eng.items()}
    t_end = dec[-1]["t"] if dec else 0.0
    res = {}

    # 1 growth denied
    res["oom_retracts"] = sum(1 for lst in eng.values() for _, k, _ in lst if k == "oom")
    res["retracted_reqs"] = sum(d for lst in eng.values() for _, k, d in lst if k == "oom")
    stall_eps = {m: episodes([t for t, k, _ in lst if k == "stall"]) for m, lst in eng.items()}
    res["single_stall_episodes"] = sum(len(v) for v in stall_eps.values())
    res["single_stall_s"] = round(sum(e - s for v in stall_eps.values() for s, e in v), 1)
    res["prefill_postponed"] = sum(len(episodes([t for t, k, _ in lst if k == "postponed"])) for lst in eng.values())

    # 2 queue blocked by KV (between consecutive decode lines of a model with queue > 0 and no prefill in between)
    kvq = defaultdict(list)  # model -> [(t0, t1)] KV-blocked intervals, for the lanes
    kq_s = kq_rs = oq_s = oq_rs = 0.0
    for m, lst in eng.items():
        pre = [t for t, k, _ in lst if k == "prefill"]
        dl = [(t, d) for t, k, d in lst if k == "decode"]
        for (t0, d0), (t1, _) in zip(dl, dl[1:]):
            run, usage, q = d0
            if q <= 0 or t1 - t0 > 30:
                continue
            i = bisect.bisect_right(pre, t0)
            if i < len(pre) and pre[i] < t1:
                continue  # it admitted something in the interval
            if usage >= FULL:
                kq_s += t1 - t0
                kq_rs += (t1 - t0) * q
                kvq[m].append((t0, t1))
            else:
                oq_s += t1 - t0
                oq_rs += (t1 - t0) * q
    res.update(kv_queue_s=round(kq_s, 1), kv_queue_req_s=round(kq_rs, 1), other_queue_s=round(oq_s, 1),
               other_queue_req_s=round(oq_rs, 1))

    # 3 loaded, not serving
    prefills = {m: [t for t, k, _ in lst if k == "prefill"] for m, lst in eng.items()}
    starts, slow, never, n_act = [], 0, 0, 0
    prev = {}
    act_at, waited = {}, {}
    for c in dec:
        for m, mv in c.get("models", {}).items():
            lc = mv.get("lifecycle")
            if lc == "ACTIVE" and prev.get(m) != "ACTIVE" and prev.get(m) is not None:
                act_at[m] = c["t"]
                waited[m] = bool(mv.get("waiting"))
                n_act += 1
            if lc != "ACTIVE" and prev.get(m) == "ACTIVE" and m in act_at:
                p = [t for t in prefills.get(m, []) if act_at[m] <= t <= c["t"]]
                if not p and waited[m]:
                    never += 1
                act_at.pop(m)
            prev[m] = lc
    for m, t0 in list(act_at.items()):
        pass
    # time to first prefill for every activation with requests waiting
    prev = {}
    for c in dec:
        for m, mv in c.get("models", {}).items():
            lc = mv.get("lifecycle")
            if lc == "ACTIVE" and prev.get(m) not in (None, "ACTIVE") and mv.get("waiting"):
                p = prefills.get(m, [])
                i = bisect.bisect_left(p, c["t"] - 1.0)
                if i < len(p):
                    dt = p[i] - c["t"]
                    starts.append(max(dt, 0.0))
                    slow += dt > SLOW_START_S
            prev[m] = lc
    res.update(activations=n_act, slow_starts=slow, never_served=never,
               first_prefill_p50_s=round(sorted(starts)[len(starts) // 2], 1) if starts else None,
               first_prefill_max_s=round(max(starts), 1) if starts else None)

    # 4 load blocked by the gate
    ga = kra.analyse_level(level)
    gate_series = ga[1] if ga else []
    if ga:
        res.update(gate_blocked_episodes=ga[0]["blocked_episodes"], gate_blocked_s=ga[0]["blocked_s"])

    # 5 KV held without use (needs kv_mapped_models)
    q = kra.Queues(reqs)
    cells = kra.model_cells(level)
    idle_gbs = busy_slack_gbs = 0.0
    n_mapped = 0
    prev_t = None
    for c in dec:
        t = c["t"]
        dt = (t - prev_t) if prev_t is not None else 0.0
        prev_t = t
        for g, gv in c.get("gpus", {}).items():
            km = gv.get("kv_mapped_models")
            if km is None:
                continue
            n_mapped += 1
            for m, gb in km.items():
                mv = c["models"].get(m, {})
                if not mv.get("running"):
                    idle_gbs += gb * dt
                else:
                    used = q.kv_tokens(m, t) * cells.get(m, 131072.0) / GB
                    busy_slack_gbs += max(gb - used, 0.0) * dt
    dur = max(t_end - (dec[0]["t"] if dec else 0.0), 1e-9)
    res.update(kv_measured=n_mapped > 0,
               idle_held_gb_mean=round(idle_gbs / dur, 2) if n_mapped else None,
               busy_slack_gb_mean=round(busy_slack_gbs / dur, 2) if n_mapped else None)

    # 6 last resort
    lr = last_resort(level, reqs)
    res.update(impasses=lr["deadlock_breaks"], unserved_at_limit=lr["unserved_at_limit"])
    return res, dict(dec=dec, eng=eng, kvq=kvq, stall=stall_eps, gate=gate_series)


def lanes(ctx):
    """[(model, [(t0, t1, state_index)])] per decision cycle."""
    dec, eng, kvq, stall = ctx["dec"], ctx["eng"], ctx["kvq"], ctx["stall"]
    t0 = dec[0]["t"]
    gate_cat = {}  # (cycle index, model) -> gate category, from kv_reserve_analysis series is per GPU only: recompute
    out = defaultdict(list)
    oom = {m: sorted(t for t, k, _ in lst if k == "oom") for m, lst in eng.items()}
    pre = {m: sorted(t for t, k, _ in lst if k == "prefill") for m, lst in eng.items()}
    for a, b in zip(dec, dec[1:] + [None]):
        ta, tb = a["t"], (b["t"] if b else a["t"] + 1.0)
        best = max((gv.get("available_gb") or 0.0) for gv in a.get("gpus", {}).values()) if a.get("gpus") else 0.0
        for m, mv in a.get("models", {}).items():
            lc = mv.get("lifecycle")

            def hit(iv):
                return any(s < tb and e >= ta for s, e in iv)
            if lc in ("ACTIVATING", "DEACTIVATING"):
                st = 6
            elif lc == "ACTIVE":
                o = oom.get(m, [])
                i = bisect.bisect_left(o, ta)
                if hit(stall.get(m, [])) or (i < len(o) and o[i] < tb):
                    st = 2
                elif hit(kvq.get(m, [])):
                    st = 1
                elif mv.get("running"):
                    st = 0
                elif mv.get("waiting"):
                    p = pre.get(m, [])
                    j = bisect.bisect_left(p, ta)
                    st = 0 if (j < len(p) and p[j] < tb) else 3
                else:
                    st = 7
            else:
                if not mv.get("waiting"):
                    continue
                w = mv.get("weights_gb") or 0.0
                blocked = w + 0.625 <= best < w + 0.625 + 7.02  # first pages (8B) + floor: the gate's floor band
                st = 4 if blocked else 5
            out[m].append((ta - t0, tb - t0, st))
    return sorted(out.items(), key=lambda kv: int(re.sub(r"\D", "", kv[0]) or 0))


def plot(level, res, ctx, path, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    series = ctx["gate"]
    ln = lanes(ctx)
    fig, (a1, a2, a3) = plt.subplots(3, 1, figsize=(12, 3.2 + 0.28 * len(ln) + 3.4), sharex=True,
                                     gridspec_kw={"height_ratios": [3, max(2, 0.28 * len(ln)), 1]})
    if series:
        t = [r["t"] for r in series]
        stack = [("g0_weights", "pesos", "#257de0"), ("g0_loading", "pesos em carga", "#84b9f3"),
                 ("g0_kv_used", "KV em uso", "#00b894")]
        has_map = any("g0_kv_mapped" in r for r in series)
        if has_map:
            for r in series:
                r["kv_unused"] = max(r.get("g0_kv_mapped", 0.0) - r.get("g0_kv_used", 0.0), 0.0)
                r["other2"] = max(r.get("g0_other", 0.0) - r["kv_unused"], 0.0)
            stack += [("kv_unused", "KV mapeado sem uso", "#f47230"), ("other2", "outros", "#f2a600")]
        else:
            stack += [("g0_other", "outros (inclui KV mapeado sem uso)", "#f2a600")]
        stack += [("g0_floor", "piso do kvcached", "#ec4647"), ("g0_usable", "livre utilizável", "#d9d9d9")]
        a1.stackplot(t, *[[max(r.get(k, 0.0), 0.0) for r in series] for k, _, _ in stack],
                     labels=[l for _, l, _ in stack], colors=[c for _, _, c in stack], edgecolor="white", linewidth=0.3)
        a1.legend(loc="upper left", fontsize=7, ncol=4, frameon=False, bbox_to_anchor=(0, 1.25))
    a1.set_ylabel("GPU (GB)")
    for y, (m, segs) in enumerate(ln):
        for s, e, st in segs:
            a2.barh(y, e - s, left=s, height=0.8, color=COLORS[st], linewidth=0)
    a2.set_yticks(range(len(ln)))
    a2.set_yticklabels([m for m, _ in ln], fontsize=7)
    a2.invert_yaxis()
    a2.legend(handles=[Patch(color=c, label=l) for c, l in zip(COLORS, STATES)], loc="upper left", fontsize=7,
              ncol=4, frameon=False, bbox_to_anchor=(0, 1.32))
    t0 = ctx["dec"][0]["t"]
    kinds = [("oom", "retirada por falta de KV", "#ec4647"), ("stall", "requisição sem KV p/ crescer", "#6a4ce2"),
             ("postponed", "prefill adiado", "#f2a600")]
    for y, (k, lab, col) in enumerate(kinds):
        ts = [t - t0 for lst in ctx["eng"].values() for t, kk, _ in lst if kk == k]
        a3.plot(ts, [y] * len(ts), "|", color=col, markersize=10, label=f"{lab} ({len(ts)})")
    dl = [c["t"] - t0 for c in ctx["dec"] for n in c.get("notes", []) if n.get("kind") == "deadlock"]
    a3.plot(dl, [3] * len(dl), "v", color="#222222", markersize=7, label=f"detector de impasse ({len(dl)})")
    a3.set_yticks([])
    a3.set_ylim(-0.7, 3.7)
    a3.legend(loc="upper left", fontsize=7, ncol=4, frameon=False, bbox_to_anchor=(0, 1.45))
    a3.set_xlabel("tempo (s)")
    fig.suptitle(f"{title}\nretiradas {res['oom_retracts']} ({res['retracted_reqs']} req.), travadas "
                 f"{res['single_stall_s']:.0f} s, fila travada por KV {res['kv_queue_req_s']:.0f} req·s, carregou e "
                 f"não serviu {res['never_served']}, portão {res.get('gate_blocked_episodes')}, impasse "
                 f"{res['impasses']}", fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def level_dirs(roots):
    out = []
    for r in roots:
        if os.path.exists(os.path.join(r, "decisions.jsonl")):
            out.append(r)
        else:
            out += sorted(os.path.dirname(p) for p in glob.glob(os.path.join(r, "**", "decisions.jsonl"),
                                                               recursive=True))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("roots", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--plot", action="append", default=[])
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "figs"), exist_ok=True)
    rows = []
    for lv in level_dirs(a.roots):
        parts = lv.rstrip("/").split("/")
        job, cfg = parts[-5], parts[-3]
        try:
            res, ctx = analyse(lv)
        except (OSError, ValueError, KeyError, IndexError) as e:
            print(f"skip {lv}: {e}")
            continue
        rows.append({"job": job, "config": cfg, **res, "level": lv})
        tag = f"{job}__{cfg}"
        if any(s in tag for s in a.plot):
            plot(lv, res, ctx, os.path.join(a.out, "figs", tag + ".png"), tag)
    if not rows:
        print("no levels")
        return
    keys = list(rows[0])
    with open(os.path.join(a.out, "kv_falhas_niveis.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    cols = ["oom_retracts", "retracted_reqs", "single_stall_s", "prefill_postponed", "kv_queue_req_s",
            "other_queue_req_s", "slow_starts", "never_served", "first_prefill_p50_s", "gate_blocked_episodes",
            "idle_held_gb_mean", "busy_slack_gb_mean", "impasses", "unserved_at_limit"]
    g = defaultdict(list)
    for r in rows:
        g[(re.sub(r"-r\d+b?$", "", r["job"]), r["config"])].append(r)
    print("workload/config  n  " + "  ".join(cols))
    for (wl, cfg), rs in sorted(g.items()):
        vals = []
        for c in cols:
            xs = [x[c] for x in rs if x.get(c) is not None]
            vals.append("—" if not xs else f"{sum(xs) / len(xs):.1f}")
        print(f"{wl}/{cfg}  {len(rs)}  " + "  ".join(vals))


if __name__ == "__main__":
    main()
