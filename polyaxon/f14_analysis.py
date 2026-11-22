#!/usr/bin/env python3
"""F14.4 analysis (D64, D67, D70, D71, D72): baseline policies and size-aware adaptations on heterogeneous model sizes.

Usage:
  /mnt/scratch/scheduler/opt-env/bin/python polyaxon/f14_analysis.py <dest dir> <validator.csv> [...]

Each validator CSV is one campaign job (polyaxon/f14_suites.sh): one workload x the 8 arms in the same window (rule 3).
A job is used only if all its levels are VALIDA; a later job of the same workload (suffix r1b) replaces an earlier one.
SLO bases: latencia_ded.json (dedicated bases of the mix15p, D71), Ĉ_at (F2.3) and Ĉ_rot of the F14 table
(reports/registro/c_rot_f14.json, current code, without preemption, D68).

Outputs in <dest>:
  niveis.csv    per level (job x arm): D56 standard columns (TTFT-only 1/2/5 s; TPOT-only 2x and 5x the dedicated P95;
                combined TTFT < 1 s and TPOT <= 5xP95; TPOT 100 ms) and the size-relative deadlines S3 kA=5 / S6 kR=1
                (TTFT-only and combined), TTFT p50/p90, served fraction, rotations; fairness between models at S3 kA=5
                TTFT-only: worst model and Jain's index over all models and over the models with >= MIN_REQS requests
                (the "20-request cut", D31), worst size class
  classes.csv   per level and size class (Prism Table 3 classes): request share, GB·s share (weights x resident
                seconds, DRF-style view, D64/R17), served fraction, S3k5 / S6k1 / TTFT 5 s / combined S1Dk5 attainment,
                TTFT p50/p90 of the served requests
  modelos.csv   the same per model
  resumo.md     tables per workload and pooled (mean over workloads, rep 1 only: no CI)
"""
import csv
import json
import math
import multiprocessing as mp
import pathlib
import re
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import slo_metrics as sm  # noqa: E402
from f5_analysis import extract  # noqa: E402

def _crot_f14():
    """The F14 swap-cost table (current code, without preemption; D69/D70) for S6, with overhead_s (the preempted
    exit + controller cycle) of the general table, used only by slo_metrics' TTFT-miss split (S6P base)."""
    base = json.load(open(ROOT / "reports" / "registro" / "c_rot.json"))
    f14 = json.load(open(ROOT / "reports" / "registro" / "c_rot_f14.json"))
    p = pathlib.Path("/tmp") / f"c_rot_f14_merged_{__import__('os').getuid()}.json"
    json.dump({**base, **f14, "overhead_s": f14.get("overhead_s", base["overhead_s"])}, open(p, "w"))
    return p


sm.CROT = _crot_f14()
HW = json.load(open(ROOT / "polyaxon" / "configs" / "h_workloads.json"))["workloads"]
for _f in ("h_workloads.json", "h_workloads_no32b.json"):  # weights of the mix15p models not in model_info.json
    for _w in json.load(open(ROOT / "polyaxon" / "configs" / _f))["workloads"].values():
        for _m in _w["models"]:
            sm.PROFILED.setdefault(_m["path"], _m["weights_gb"])
CLASSES = [("1-3B", 0, 7.0), ("4-8B", 7.0, 17.0), ("9-30B", 17.0, 57.0), ("31-70B", 57.0, 1e9)]  # by weights GB
CLASS_ORDER = [c for c, _, _ in CLASSES]
MIN_REQS = 20
ARMS = ["A0.2_A1", "A0.4", "A9.2", "A2.1", "A0.2_A1_R0", "A0.2_A1_R2", "A0.4_BF", "A9.2_BF",
        # D75-D79: deadline-based at S6 kR=2, their size adaptations, A14.8 by version (v1 D76, v2 D78, v3 D79)
        "A2.1_S6k2", "A14.3_S6k2", "A9.2_S6k2", "A14.2_S6k2", "A14.8_S5_v1", "A14.8_S5_v2", "A14.8_S5_v3",
        "A14.9",  # D82: Max-slowdown swap
        "A0.1_A1", "A2.1_S6k2_RA", "A14.3_S6k2_RA", "A9.2_S6k2_RA", "A14.9_RA"]  # D84
NAMES = {"A0.2_A1": "A0.2+A1 (Idle eviction 10 s)", "A0.4": "A0.4 (Throughput swap)", "A9.2": "A9.2 (Residency-aware VLT)",
         "A2.1": "A2.1 (EDF)", "A0.2_A1_R0": "A0.2+A1 + A14.5 Reservation kF=0", "A0.2_A1_R2": "A0.2+A1 + A14.5 Reservation kF=2",
         "A0.4_BF": "A0.4 + A14.6 Best-fit victims", "A9.2_BF": "A9.2 + A14.6 Best-fit victims",
         "A2.1_S6k2": "A2.1 (EDF) S6 kR=2", "A14.3_S6k2": "A14.3 (EDF with swap-time slack) S6 kR=2",
         "A9.2_S6k2": "A9.2 (Residency-aware VLT) S6 kR=2", "A14.2_S6k2": "A14.2 (Size-aware residency-aware VLT) S6 kR=2",
         "A14.8_S5_v1": "A14.8 v1 (Starvation-aware Throughput swap) S=5",
         "A14.8_S5_v2": "A14.8 v2 (Starvation-aware Throughput swap) S=5",
         "A14.8_S5_v3": "A14.8 v3 (Starvation-aware Throughput swap) S=5",
         "A14.9": "A14.9 (Max-slowdown swap)",
         "A0.1_A1": "A0.1+A1 (Idle eviction 50 s)", "A2.1_S6k2_RA": "A2.1 (EDF) S6 kR=2 + re-arm",
         "A14.3_S6k2_RA": "A14.3 (EDF with swap-time slack) S6 kR=2 + re-arm",
         "A9.2_S6k2_RA": "A9.2 (Residency-aware VLT) S6 kR=2 + re-arm", "A14.9_RA": "A14.9 (Max-slowdown swap) + re-arm"}
ORDER = ["unif", "g09", "g21", "p09", "p21", "real", "g09b", "c10", "c1n10", "t1"]
NOT_H = {"c10", "c1n10", "t1"}  # D82: C1n10 (10 x 8B) and T1 (12 x 8B) are equal-size workloads, not H
WNAME = {"unif": "H-unif", "g09": "H-G-0,9", "g21": "H-G-2,1", "p09": "H-P-0,9", "p21": "H-P-2,1", "real": "H-real",
         "g09b": "H-G-0,9 rajadas", "c10": "C10", "c1n10": "C1n10 (10 × 8B)", "t1": "T1 (12 × 8B)"}
SPECS = {"t1": "S1:ttft=1,tpot=1000", "t2": "S1:ttft=2,tpot=1000", "t5": "S1:ttft=5,tpot=1000",
         "S1Dk2": "S1D:ttft=1,kD=2", "S1Dk5": "S1D:ttft=1,kD=5", "S1": "S1:ttft=1,tpot=0.1",
         "S3k5": "S3:kA=5,kD=5", "S6k1": "S6:kR=1,kD=5", "S6k2": "S6:kR=2,kD=5"}


def job_workload(job):
    """(workload, rep, suffix) from the job name; workload None for jobs holding several workloads (f14n32v2/v3:
    one line per workload, the workload is taken from each level's step)."""
    m = re.match(r"f14(?:p|r2|n32|d76|d82|d84|d85)-(\w+?)-r(\d+)([a-z]?)$", job)
    if m:
        return (m.group(1), int(m.group(2)), m.group(3))
    m = re.match(r"f14n32v\d-r(\d+)$", job)
    return (None, int(m.group(1)), "") if m else None


def arm_of(job, cfg):
    """Arm label: A14.8 by version (f14n32-* = v1 (D76); f14n32v2 = v2 (D78); f14n32v3 and f14d76-* = v3 (D79)), the
    workload suffix of the f14n32v2/v3 line names dropped."""
    if not cfg.startswith("A14.8_S5"):
        return cfg
    v = "v2" if job.startswith("f14n32v2") else "v3" if job.startswith(("f14n32v3", "f14d76")) else "v1"
    return f"A14.8_S5_{v}"


def step_workload(step):
    return "c10" if step == "ovl_sizes" else step.replace("ovl_h_", "")


def size_class(w):
    return next(c for c, lo, hi in CLASSES if lo <= w < hi)


def residency(ev, cfg, t_end):
    """Resident seconds per model: from t = 0 (initially active) or act_ok, to deact_ok (or the end of the run)."""
    on = {m["model_name"]: (0.0 if any(p.get("on") for p in m["init_placements"]) else None) for m in cfg}
    res = {m: 0.0 for m in on}
    for e in sorted(ev, key=lambda e: float(e["t"])):
        m, t = e["model"], float(e["t"])
        if m not in on:
            continue
        if e["kind"] == "act_ok" and on[m] is None:
            on[m] = t
        elif e["kind"] == "deact_ok" and on[m] is not None:
            res[m] += max(0.0, t - on[m])
            on[m] = None
    for m, t0 in on.items():
        if t0 is not None:
            res[m] += max(0.0, t_end - t0)
    return res


def jain(xs):
    xs = [x for x in xs if not math.isnan(x)]
    return sum(xs) ** 2 / (len(xs) * sum(x * x for x in xs)) if xs and any(xs) else math.nan


def level(args):
    v, dest = args
    refs = sm.Refs()
    out, cfg_name, step, lvl = extract(v, dest)
    job = pathlib.Path(v["root"]).name
    w = job_workload(job)[0] or step_workload(step)
    cfg_name = arm_of(job, cfg_name)
    reqs, ev, conf = sm.load_level(out)
    sc = sm.ded_scenario(out)
    path = {m["model_name"]: m["model_path"] for m in conf}
    weights = {m: refs.weights[p] for m, p in path.items()}
    cls = {m: size_class(wt) for m, wt in weights.items()}
    ev_all = list(csv.DictReader(open(out / "events.csv"))) if (out / "events.csv").exists() else []
    t_end = max((r["arrival"] + (r["latency"] if r["status"] == "ok" else 0)) for r in reqs)
    res = residency(ev_all, conf, t_end)
    gbs = {m: weights[m] * res[m] for m in path}
    ev_res = {k: sm.evaluate(reqs, ev, conf, spec, refs, True, sc) for k, spec in SPECS.items()}
    n = len(reqs)
    srv = [r for r in reqs if r["status"] == "ok"]
    key = {"job": job, "carga": w, "config": cfg_name, "cenário": step, "uuid": v["uuid"]}
    row = {**key, "enviadas": n, "atendidas": len(srv) / n,
           "ttft_p50": float(np.percentile([r["ttft"] for r in srv], 50)) if srv else math.nan,
           "ttft_p90": float(np.percentile([r["ttft"] for r in srv], 90)) if srv else math.nan,
           "rotacoes": sum(e["kind"] == "evict_swap" for e in ev_all),
           "trocas_desativacoes": sum(e["kind"] == "deact_ok" for e in ev_all)}
    for k in ("t1", "t2", "t5"):
        row[f"ttft_{k[1]}s"] = ev_res[k]["so_ttft"]
    row |= {"tpot_2xP95": ev_res["S1Dk2"]["so_tpot"], "tpot_5xP95": ev_res["S1Dk5"]["so_tpot"],
            "comb_1s_5xP95": ev_res["S1Dk5"]["comb"], "tpot_100ms": ev_res["S1"]["so_tpot"], "tpot_p50": ev_res["S1"]["tpot_p50"],
            "S3k5_ttft": ev_res["S3k5"]["so_ttft"], "S3k5_comb": ev_res["S3k5"]["comb"],
            "S6k1_ttft": ev_res["S6k1"]["so_ttft"], "S6k1_comb": ev_res["S6k1"]["comb"],
            "S6k2_ttft": ev_res["S6k2"]["so_ttft"], "S6k2_comb": ev_res["S6k2"]["comb"]}
    pm = ev_res["S3k5"]["por_modelo"]
    att = {m: pm[m]["so_ttft"] for m in pm}
    big = [m for m in pm if pm[m]["enviadas"] >= MIN_REQS]
    row |= {"pior_modelo_S3k5": min(att.values()), "jain_S3k5": jain(list(att.values())),
            f"pior_modelo_S3k5_n{MIN_REQS}": min(att[m] for m in big) if big else math.nan,
            f"jain_S3k5_n{MIN_REQS}": jain([att[m] for m in big]), f"modelos_n{MIN_REQS}": len(big)}
    tot_gbs = sum(gbs.values()) or 1.0
    models, classes = [], []
    for m in sorted(path, key=lambda s: int(s.split("_")[-1])):
        mr = [r for r in reqs if r["model"] == m]
        ms = [r["ttft"] for r in mr if r["status"] == "ok"]
        models.append({**key, "modelo": m, "caminho": path[m], "pesos_gb": round(weights[m], 2), "classe": cls[m],
                       "enviadas": len(mr), "fracao_req": len(mr) / n, "residente_s": res[m],
                       "fracao_gbs": gbs[m] / tot_gbs, "atendidas": len(ms) / len(mr) if mr else math.nan,
                       "S3k5_ttft": pm[m]["so_ttft"] if m in pm else math.nan,
                       "S6k1_ttft": ev_res["S6k1"]["por_modelo"].get(m, {}).get("so_ttft", math.nan),
                       "S6k2_ttft": ev_res["S6k2"]["por_modelo"].get(m, {}).get("so_ttft", math.nan),
                       "ttft_5s": ev_res["t5"]["por_modelo"].get(m, {}).get("so_ttft", math.nan),
                       "comb_1s_5xP95": ev_res["S1Dk5"]["por_modelo"].get(m, {}).get("comb", math.nan),
                       "ttft_p50": float(np.percentile(ms, 50)) if ms else math.nan,
                       "ttft_p90": float(np.percentile(ms, 90)) if ms else math.nan})
    for c in CLASS_ORDER:
        mm = [x for x in models if x["classe"] == c]
        if not mm:
            continue
        cr = [r for r in reqs if cls[r["model"]] == c]
        cs = [r["ttft"] for r in cr if r["status"] == "ok"]
        ne = sum(x["enviadas"] for x in mm)

        def wavg(k):
            return sum(x[k] * x["enviadas"] for x in mm if not math.isnan(x[k])) / ne if ne else math.nan
        classes.append({**key, "classe": c, "modelos": len(mm), "enviadas": ne, "fracao_req": ne / n,
                        "fracao_gbs": sum(x["fracao_gbs"] for x in mm), "atendidas": len(cs) / ne if ne else math.nan,
                        "S3k5_ttft": wavg("S3k5_ttft"), "S6k1_ttft": wavg("S6k1_ttft"), "S6k2_ttft": wavg("S6k2_ttft"), "ttft_5s": wavg("ttft_5s"),
                        "comb_1s_5xP95": wavg("comb_1s_5xP95"),
                        "ttft_p50": float(np.percentile(cs, 50)) if cs else math.nan,
                        "ttft_p90": float(np.percentile(cs, 90)) if cs else math.nan})
    row["pior_classe_S3k5"] = min((x["S3k5_ttft"] for x in classes if x["enviadas"]), default=math.nan)
    return row, classes, models


def write_csv(p, rows):
    with open(p, "w", newline="") as f:
        wr = csv.DictWriter(f, list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)


def fmt(x, pct=True):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "—"
    return f"{100 * x:.1f}" if pct else f"{x:.1f}"


def report(dest, rows, classes):
    L = [f"# F14 — Resumo ({', '.join(sorted({r['job'] for r in rows}))})", "",
         "Gerado por `polyaxon/f14_analysis.py`. Uma repetição: sem intervalo de confiança (triagem, D70). Atendimento "
         "em % de todas as requisições enviadas; TTFT em s das atendidas.", ""]
    cols = [("ttft_1s", "TTFT<1s", 1), ("ttft_2s", "<2s", 1), ("ttft_5s", "<5s", 1), ("tpot_2xP95", "TPOT 2×P95", 1),
            ("tpot_5xP95", "TPOT 5×P95", 1), ("comb_1s_5xP95", "comb 1s+5×P95", 1), ("tpot_100ms", "TPOT 100ms", 1),
            ("S3k5_ttft", "S3 kA5", 1), ("S6k1_ttft", "S6 kR1", 1), ("S6k2_ttft", "S6 kR2", 1), ("pior_classe_S3k5", "pior classe S3", 1),
            (f"pior_modelo_S3k5_n{MIN_REQS}", f"pior modelo S3 (≥{MIN_REQS})", 1), ("pior_modelo_S3k5", "pior modelo S3 (todos)", 1),
            ("ttft_p50", "TTFT p50", 0), ("ttft_p90", "TTFT p90", 0), ("trocas_desativacoes", "desativações", 0)]

    def table(rs, title):
        L.extend([f"## {title}", "", "| braço | " + " | ".join(c[1] for c in cols) + " |",
                  "| --- |" + " --- |" * len(cols)])
        for a in ARMS:
            ar = [r for r in rs if r["config"] == a]
            if not ar:
                continue
            vals = [fmt(float(np.nanmean([r[k] for r in ar])), bool(p)) for k, _, p in cols]
            L.append(f"| {NAMES[a]} | " + " | ".join(vals) + " |")
        L.append("")
    hs = [r for r in rows if r["carga"] not in NOT_H]
    # pooled means only over workloads where every arm ran (a cut campaign leaves some arms without some workloads)
    arms_all = {r["config"] for r in hs}
    full = sorted(w for w in {r["carga"] for r in hs} if {r["config"] for r in hs if r["carga"] == w} == arms_all)
    part = sorted({r["carga"] for r in hs} - set(full))
    nota = f"; fora da média, sem todos os braços: {', '.join(WNAME[w] for w in part)}" if part else ""
    hs = [r for r in hs if r["carga"] in full]
    table(hs, f"Média das {len(full)} cargas H com todos os braços{nota}")
    for w in ORDER:
        table([r for r in rows if r["carga"] == w], WNAME[w])
    L.extend([f"## Por classe de tamanho, média das {len(full)} cargas H com todos os braços (S3 kA=5 TTFT; fração de GB·s contra fração de requisições)", "",
              "| braço | " + " | ".join(f"{c} S3 | {c} GB·s/req" for c in CLASS_ORDER) + " |",
              "| --- |" + " --- | --- |" * len(CLASS_ORDER)])
    for a in ARMS:
        cells = []
        for c in CLASS_ORDER:
            cc = [x for x in classes if x["config"] == a and x["classe"] == c and x["carga"] in full and x["enviadas"]]
            s3 = float(np.mean([x["S3k5_ttft"] for x in cc])) if cc else math.nan
            ratio = float(np.mean([x["fracao_gbs"] / x["fracao_req"] for x in cc if x["fracao_req"] > 0])) if cc else math.nan
            cells += [fmt(s3), f"{ratio:.2f}" if not math.isnan(ratio) else "—"]
        L.append(f"| {NAMES[a]} | " + " | ".join(cells) + " |")
    L.append("")
    open(dest / "resumo.md", "w").write("\n".join(L) + "\n")
    print("\n".join(L))


def main():
    dest = pathlib.Path(sys.argv[1])
    dest.mkdir(parents=True, exist_ok=True)
    jobs = {}
    for p in sys.argv[2:]:
        job = pathlib.Path(p).stem
        jw = job_workload(job)
        rows = list(csv.DictReader(open(p)))
        if not jw or not rows:
            continue
        if not all(r["status"] == "VALIDA" for r in rows):
            print(f"skipped {job}: {sum(r['status'] != 'VALIDA' for r in rows)} invalid levels")
            continue
        w, rep, suf = jw
        w = w or job  # several workloads in one job: keep it as its own entry
        if (w, rep) not in jobs or suf > jobs[(w, rep)][0]:
            jobs[(w, rep)] = (suf, job, rows)
    tasks = [(v, dest) for _, _, rows in jobs.values() for v in rows]
    print(f"{len(jobs)} jobs, {len(tasks)} levels: {sorted(j for _, j, _ in jobs.values())}")
    with mp.Pool(16) as pool:
        res = pool.map(level, tasks, chunksize=1)
    rows = [r for r, _, _ in res]
    classes = [c for _, cs, _ in res for c in cs]
    models = [m for _, _, ms in res for m in ms]
    key = lambda r: (ORDER.index(r["carga"]), ARMS.index(r["config"]) if r["config"] in ARMS else 99)
    rows.sort(key=key)
    classes.sort(key=lambda r: key(r) + (CLASS_ORDER.index(r["classe"]),))
    models.sort(key=lambda r: key(r) + (int(r["modelo"].split("_")[-1]),))
    write_csv(dest / "niveis.csv", rows)
    write_csv(dest / "classes.csv", classes)
    write_csv(dest / "modelos.csv", models)
    report(dest, rows, classes)


if __name__ == "__main__":
    main()
