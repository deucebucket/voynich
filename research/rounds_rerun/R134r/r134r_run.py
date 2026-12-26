#!/usr/bin/env python3
"""Round 134r: section omnibus contrast with hand held fixed (prereg PREREG134R_SECTION_OMNIBUS_RERUN.md).

    nice -n 10 python3 rounds_rerun/R134r/r134r_run.py --workers 4 [--scale ci --out /scratch/x.json]

Stage 1 (controls) runs before stage 2 (Voynich) in the same job list order; the gates are computed from
the control runs only.  Per-job outputs are cached as JSON lines in --work so an interrupted run resumes.
"""
import argparse
import json
import math
import os
import pathlib
import sys
import time
from multiprocessing import Pool

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO))
import r134r_lib as RL  # noqa: E402
import c8  # noqa: E402
from lib_r10 import nulls as N, power as P, results as W  # noqa: E402
from lib_r10.gates import GateSet  # noqa: E402

ROUND = "134r"
PREREG = "rounds_rerun/R134r/PREREG134R_SECTION_OMNIBUS_RERUN.md"
SCALES = {"full": dict(R=2000, R_page=1000, R_det=200, n_seeds=30, pilot=False),
          "ci": dict(R=40, R_page=40, R_det=20, n_seeds=3, pilot=True)}
LE = (0.05, 0.10, 0.25, 0.50, 1.00)
VOC = (0.05, 0.10, 0.25)
NEG = ("NC-SINGLE-TABLE", "NC-TIMM-SKELETON", "latin_bede", "latin_caesar", "italian_dante", "italian_prose",
       "latin_encrypted", "timm_generated")
DIAG = ("voynich_shuffled",)
POOL_PAIRS = [("biological_B", "herbal_A"), ("biological_B", "stars_B"), ("herbal_A", "stars_B")]


def stream_seed(kind, s):
    return (1345000 if kind == "NC-TIMM-SKELETON" else 1340000) + s


# ------------------------------------------------------------------ jobs
def control_jobs(cfg_scale):
    jobs = []
    for cfg in RL.CONFIGS:
        for s in range(cfg_scale["n_seeds"]):
            for e in LE:
                jobs.append(("ctl", cfg, "PC-LE", e, s))
            for e in VOC:
                jobs.append(("ctl", cfg, "PC-VOC", e, s))
            for k in NEG + DIAG:
                jobs.append(("ctl", cfg, k, 0.0, s))
    return jobs


def voynich_jobs():
    jobs = []
    for tid in ("zl", "it", "rf"):
        jobs.append(("voy", tid, "H2", 1000, 1, "bif", "primary"))
        for b in (1, 2):
            jobs.append(("voy", tid, "POOL5000", 5000, b, "bif", "primary"))
            jobs.append(("voy", tid, "POOL1000", 1000, b, "bif", "primary"))
    jobs += [("voy", "zl", "H2", 1000, 2, "bif", "descriptive"),
             ("voy", "zl", "H1", 1000, 1, "bif", "descriptive"), ("voy", "zl", "H1", 1000, 2, "bif", "descriptive"),
             ("voy", "zl", "H3a", 1000, 1, "bif", "descriptive"), ("voy", "zl", "H3b", 1000, 1, "bif", "descriptive")]
    for arm in ("H1", "H2", "H3a", "H3b"):
        jobs.append(("voy", "zl", arm, 500, 1, "page", "exploratory"))
    for cell in ("h1:herbal_A", "h2:herbal_B", "h2:biological_B", "h3:stars_B", "pool:biological_B", "pool:stars_B"):
        for b in (1, 2):
            jobs.append(("vhalf", "zl", cell, 1000, b))
    return jobs


ARMS = {"H1": ("1", "herbal_A", "pharmaceutical_A"), "H2": ("2", "herbal_B", "biological_B"),
        "H3a": ("3", "stars_B", "herbal_B"), "H3b": ("3", "stars_A", "stars_B")}

SC = {}


def init(scale):
    SC.update(scale)


def run_job(job):
    t0 = time.time()
    if job[0] == "ctl":
        _, cfg, kind, eff, s = job
        c = RL.CONFIGS[cfg]
        toks = RL.control_tokens(kind, eff, stream_seed(kind, s) if kind.startswith(("PC-", "NC-")) else s, cfg)
        us = RL.config_units(toks, cfg)
        r = RL.omnibus(us, c["N"], [c["pair"]], b=c["b"], R=SC["R_det"], seed=134100 + s)
        pr = r["pairs"]["%s|%s" % c["pair"]]
        return {"job": list(job), "T": pr["T"], "z_M": pr["z_M"], "p_emp": pr["p_emp"], "n_null": pr["n_null"],
                "detected": bool(pr["p_emp"] < 0.05), "n_units": pr["n_units"], "sec": round(time.time() - t0, 1)}
    if job[0] == "vhalf":
        _, tid, cell, Nn, b = job
        where, cname = cell.split(":")
        toks = RL.voynich(tid)
        if where == "pool":
            us = c8.units(toks)
        else:
            us = [u for u in c8.units(toks, by_hand=True) if u["hd"] == where[1:]]
        hu = RL.halves_units(us, cname)
        r = RL.omnibus(hu, Nn, [("h1", "h2")], b=b, R=SC["R"], seed=134400)
        return {"job": list(job), "res": r, "sec": round(time.time() - t0, 1)}
    _, tid, arm, Nn, b, unit, role = job
    toks = RL.voynich(tid)
    if arm.startswith("POOL"):
        us = c8.units(toks)
        pairs = POOL_PAIRS if arm == "POOL5000" else [("herbal_A", "herbal_B")]
    else:
        hd, A, B = ARMS[arm]
        base = c8.units(toks, by_hand=True) if unit == "bif" else c8.page_units(toks)
        us = [u for u in base if u["hd"] == hd and u["cell"] in (A, B)]
        pairs = [(A, B)]
    R = SC["R_page"] if unit == "page" else SC["R"]
    r = RL.omnibus(us, Nn, pairs, b=b, R=R, seed=134900)
    r["n_distinct_labelings"] = c8.distinct_labelings([u["cell"] for u in us], b, n_draws=5000)
    return {"job": list(job), "res": r, "sec": round(time.time() - t0, 1)}


# ------------------------------------------------------------------ assembly
def rec(pr, seed, R):
    s = N.summarize(pr["T"], pr["null_values"], "greater", "label_permutation", seed, min_draws=N.N_PERM)
    s["z_M"] = pr["z_M"]
    s["p_emp_original_rule"] = pr["p_emp"]
    return s


def curve_rows(ctl, cfg, kind, effects):
    rows = []
    for e in effects:
        rs = sorted([r for r in ctl if r["job"][1] == cfg and r["job"][2] == kind and r["job"][3] == e],
                    key=lambda r: r["job"][4])
        seeds = [r["job"][4] for r in rs]
        det = [r["detected"] for r in rs]
        row = P._row(e, seeds, det, [r["z_M"] for r in rs])
        row["p_emp_by_seed"] = [r["p_emp"] for r in rs]
        rows.append(row)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", choices=SCALES, default="full")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--work", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--stage", choices=("all", "controls", "voynich", "assemble"), default="all")
    a = ap.parse_args()
    sc = SCALES[a.scale]
    work = pathlib.Path(a.work or (REPO / "results134r" / "work" / a.scale))
    work.mkdir(parents=True, exist_ok=True)
    done_f = work / "jobs.jsonl"
    done = {}
    if done_f.exists():
        for line in done_f.read_text().splitlines():
            r = json.loads(line)
            done[json.dumps(r["job"])] = r
    t0 = time.time()
    if a.stage in ("all", "controls", "voynich"):
        ok, ref, mine = RL.selftest(R=30)
        print("selftest", ok, flush=True)
        if not ok:
            raise SystemExit("omnibus does not reproduce common134.analyze_omnibus")
        jobs = []
        if a.stage in ("all", "controls"):
            jobs += control_jobs(sc)
        if a.stage in ("all", "voynich"):
            jobs += voynich_jobs()
        todo = [j for j in jobs if json.dumps(list(j)) not in done]
        print(f"{len(jobs)} jobs, {len(todo)} to run", flush=True)
        with Pool(a.workers, initializer=init, initargs=(sc,)) as pool, open(done_f, "a") as fh:
            for i, r in enumerate(pool.imap_unordered(run_job, todo, chunksize=1)):
                fh.write(json.dumps(r) + "\n")
                fh.flush()
                done[json.dumps(r["job"])] = r
                if i % 50 == 0:
                    print(f"[{time.time() - t0:7.0f}s] {i + 1}/{len(todo)} {r['job']} {r['sec']}s", flush=True)
    if a.stage not in ("all", "assemble"):
        return
    assemble(sc, done, a, time.time() - t0)


def assemble(sc, done, a, secs):
    ctl = [r for r in done.values() if r["job"][0] == "ctl"]
    voy = [r for r in done.values() if r["job"][0] == "voy"]
    vh = [r for r in done.values() if r["job"][0] == "vhalf"]
    power, gate_rows = {}, []
    G = GateSet(ROUND)
    for cfg in RL.CONFIGS:
        le = curve_rows(ctl, cfg, "PC-LE", LE)
        voc = curve_rows(ctl, cfg, "PC-VOC", VOC)
        negs = {k: curve_rows(ctl, cfg, k, (0.0,))[0] for k in NEG}
        diag = {k: curve_rows(ctl, cfg, k, (0.0,))[0] for k in DIAG}
        fp = negs["NC-SINGLE-TABLE"]
        power[f"{cfg}_PC-LE"] = {"target_power": 0.9, "fpr_max": 0.10, "n_seeds": sc["n_seeds"], "curve": le,
                                 "false_positive": fp, "negatives": {k: v for k, v in negs.items()},
                                 "min_detectable_effect": min([r["effect"] for r in le if r["rate"] >= 0.9], default=None)}
        power[f"{cfg}_PC-VOC"] = {"target_power": 0.9, "fpr_max": 0.10, "n_seeds": sc["n_seeds"], "curve": voc,
                                  "false_positive": fp,
                                  "min_detectable_effect": min([r["effect"] for r in voc if r["rate"] >= 0.9], default=None)}
        power[f"{cfg}_diagnostic"] = {"n_seeds": sc["n_seeds"], "rows": diag}
        for r in le:
            if r["effect"] in (0.5, 1.0):
                G.record(f"{cfg} PC-LE {r['effect']} detection >= 0.90", r["rate"] >= 0.9, r["rate"], ">= 0.90", cfg)
        r25 = [r for r in voc if r["effect"] == 0.25][0]
        G.record(f"{cfg} PC-VOC 0.25 detection >= 0.90 (power gate)", r25["rate"] >= 0.9, r25["rate"], ">= 0.90", cfg)
        for k, v in negs.items():
            G.record(f"{cfg} {k} FPR <= 0.10", v["rate"] <= 0.10, v["rate"], "<= 0.10", cfg)
    # NC-VHALF gates
    vhalf = {}
    for r in vh:
        _, tid, cell, Nn, b = r["job"]
        pr = r["res"]["pairs"]["h1|h2"]
        vhalf[f"{cell}_b{b}"] = {k: pr[k] for k in ("T", "z_M", "p_emp", "n_null", "n_units", "n_tokens")}
        G.record(f"NC-VHALF {cell} b{b} p_emp >= 0.05", pr["p_emp"] >= 0.05, pr["p_emp"], ">= 0.05", f"zl b{b}")
    gv = G.verdict()
    # Voynich cells
    cells = []
    for r in sorted(voy, key=lambda r: json.dumps(r["job"])):
        _, tid, arm, Nn, b, unit, role = r["job"]
        res = r["res"]
        for pk, pr in res["pairs"].items():
            base = {"transcription": tid, "carving": "glyph", "spaces": "split", "view": "running",
                    "stratum": {"H1": "hand=1", "H2": "hand=2", "H3a": "hand=3", "H3b": "hand=3"}.get(arm, "pooled"),
                    "statistic": f"T_omnibus {pk} N{Nn} b{b} unit={unit}", "arm": arm, "role": role, "unit": unit,
                    "N": Nn, "b": b, "pair": pk, "n_items": sum(pr["n_units"].values()), "n_units": pr["n_units"],
                    "n_tokens": pr["n_tokens"], "n_distinct_labelings": res.get("n_distinct_labelings"),
                    "univariate": pr["univariate"], "n_degenerate": res["n_degenerate"]}
            if pr["n_null"] < 30:
                base["skipped"] = f"not computable: {pr['n_null']} non-degenerate null draws (one-unit cell)"
                base["observed"] = pr["T"]
                cells.append(base)
                continue
            base.update(rec(pr, res["seed"], res["R"]))
            nl = base["n_distinct_labelings"] or 0
            base["exact_floor"] = (2.0 / nl if (nl and len(set(pr["n_units"].values())) == 1) else (1.0 / nl if nl else None))
            cells.append(base)
    fam = [c for c in cells if c["transcription"] == "zl" and c["role"] == "primary" and not c.get("skipped")]
    adj = N.holm([c["p_emp"] for c in fam])
    for c, p in zip(fam, adj):
        c["p_holm"], c["holm_family_size"] = p, len(fam)
    # verdict pieces
    def cellp(tid, arm, pk, Nn, b):
        for c in cells:
            if c["transcription"] == tid and c["arm"] == arm and c["pair"] == pk and c["N"] == Nn and c["b"] == b \
                    and c["unit"] == "bif" and not c.get("skipped"):
                return c
    def repl(arm, pk, Nn, b):
        z = cellp("zl", arm, pk, Nn, b)
        others = [cellp(t, arm, pk, Nn, b) for t in ("it", "rf")]
        ok_rob = all(o and o["p_emp"] < 0.05 and (o["z"] or 0) * (z["z"] or 0) > 0 for o in others)
        return {"cell": f"{arm} {pk} N{Nn} b{b}", "z": z["z"], "p_emp": z["p_emp"], "p_holm": z.get("p_holm"),
                "pass_holm": bool(z.get("p_holm") is not None and z["p_holm"] < 0.05),
                "it": {k: others[0][k] for k in ("z", "p_emp")}, "rf": {k: others[1][k] for k in ("z", "p_emp")},
                "transcriptions_replicate": ok_rob}
    pooled = [repl("POOL5000", "%s|%s" % p, 5000, b) for p in POOL_PAIRS for b in (1, 2)] + \
             [repl("POOL1000", "herbal_A|herbal_B", 1000, b) for b in (1, 2)]
    h2 = repl("H2", "herbal_B|biological_B", 1000, 1)
    gates = gv["gates"]
    def gate_ok(prefix, power_gate=False):
        ks = [k for k in gates if k.startswith(prefix) and ("power gate" in k) == power_gate]
        return all(gates[k]["passed"] for k in ks)
    vh_ok_h2 = all(gates[k]["passed"] for k in gates if k.startswith("NC-VHALF h2:"))
    vh_ok_pool = all(gates[k]["passed"] for k in gates if k.startswith("NC-VHALF") and ("pool:" in k or "h1:" in k or "h3:" in k))
    h2_valid = gate_ok("H2 ") and vh_ok_h2
    if h2["pass_holm"] and h2["transcriptions_replicate"] and h2_valid:
        v_h2 = "REPLICATES"
    elif not h2["pass_holm"] and h2_valid and gate_ok("H2 ", True):
        v_h2 = "DOES_NOT_REPLICATE"
    else:
        v_h2 = "BLIND" if not h2_valid else ("NARROWER" if h2["pass_holm"] else "BLIND")
    pool_valid = gate_ok("POOL-b1 ") and gate_ok("POOL-b2 ") and vh_ok_pool
    n_ok = sum(1 for p in pooled if p["pass_holm"] and p["transcriptions_replicate"])
    if not pool_valid:
        v_pool = "BLIND"
    elif n_ok == len(pooled):
        v_pool = "REPLICATES"
    elif n_ok > 0:
        v_pool = "NARROWER"
    else:
        v_pool = "DOES_NOT_REPLICATE" if gate_ok("POOL-b1 ", True) else "BLIND"
    if v_pool == "BLIND":
        v = "BLIND"
    elif v_pool == "REPLICATES" and v_h2 == "REPLICATES":
        v = "REPLICATES"
    elif v_pool in ("REPLICATES", "NARROWER"):
        v = "NARROWER"
    else:
        v = v_pool
    doc = W.document(ROUND, PREREG, cells, config={"scale": a.scale, **sc, "configs": RL.CONFIGS, "LE": LE, "VOC": VOC},
                     power=power, gates=gv, pilot=sc["pilot"], runtime={"seconds": round(secs, 1)},
                     extra={"verdict": {"round": v, "pooled": v_pool, "hand2": v_h2, "pooled_cells": pooled,
                                        "hand2_cell": h2, "pooled_valid": pool_valid, "hand2_valid": h2_valid},
                            "nc_vhalf": vhalf})
    out = a.out or (REPO / "results134r" / "eval_134r.json")
    print("wrote", W.write(out, doc, overwrite=a.scale == "ci"))
    print(json.dumps(doc["verdict"], indent=1, default=str)[:3000])


if __name__ == "__main__":
    main()
