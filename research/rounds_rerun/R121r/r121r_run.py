#!/usr/bin/env python3
"""Rerun 121r runner (prereg rounds_rerun/R121r/PREREG121R_LEAF_TURN_FIXED_NULL.md, issue #738).

Stages (independent jobs, 4 workers, appended to results121r/work/<stage>.jsonl, skipped on restart):
  main      ZL / IT / RF full book + Hands 1-3 with the fixed detector (lib_r10.leafturn) and the original
            scripts150 function; lib10 10b (R150's corpus) at R150's call (300 perms, seed 1500) and at 5,000
  ctrl      seven controls x 30 seeds (ZL skeleton; full book on the full skeleton, hands on their own skeleton),
            fixed detector, 1,000 perms; the original function on the shuffled control (defect demonstration)
  power     planted leaf-turn coupling (rerun AAr's r121_plant), q in PLANT_Q x 30 seeds, full book and hands
`python3 r121r_run.py all` runs main, ctrl, power; `assemble121r.py` writes results121r/eval_121r.json.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import json
import multiprocessing as mp
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parents[1]
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE / "rounds_rerun" / "RAAr"))
import aar_run as A  # noqa: E402  (texts, controls in folio order, planted coupling; AAr code unchanged)
from lib_r10 import leafturn as LT, fixhash  # noqa: E402

WORK = BASE / "results121r" / "work"
TIDS = ("zl", "it", "rf")
HANDS = ("1", "2", "3")
CELLS = ("all",) + HANDS
N_PERM_MAIN = {"all": {"zl": 5000, "it": 2000, "rf": 2000}, "hand": 2000}
N_PERM_CTRL = 1000
N_SEEDS = 30
SEED = 150
CONTROLS = A.CONTROLS
PLANT_Q = (0.0, 0.005, 0.01, 0.02, 0.04, 0.08, 0.16)
KEEP = LT.SUMMARY + ("_obs_turn", "_obs_facing")


def cell_tokens(text, c):
    return text.tokens if c == "all" else text.subset(text.hand_pages(c))


def slim(r, draws=False):
    out = {k: r[k] for k in LT.SUMMARY}
    for k in ("_obs_turn", "_obs_facing"):
        if k in r:
            out[k] = r[k]
    if draws:
        out["_null_turn"] = r["_null_turn"]
        out["_null_facing"] = r["_null_facing"]
    return out


def job_main(job):
    kind = job[0]
    if kind == "voy":
        tid, c = job[1:]
        V = A.voynich(tid)
        toks = cell_tokens(V, c)
        n = N_PERM_MAIN["all"][tid] if c == "all" else N_PERM_MAIN["hand"]
        new = LT.eval_r121_leaf_turn(toks, n_perm=n, seed=SEED)
        old = LT.original(toks, n_perm=n, seed=SEED)
        return {"fixed": slim(new, draws=True), "original": slim(old), "n_perm": n, "n_tokens": len(toks),
                "duplicated_pages": LT.page_list_duplicates(toks)}
    if kind == "voy1000":               # ADDENDUM121R_A: Voynich reference for INV at the controls' 1,000 perms
        c = job[1]
        toks = cell_tokens(A.voynich("zl"), c)
        return {"fixed": slim(LT.eval_r121_leaf_turn(toks, n_perm=N_PERM_CTRL, seed=SEED)),
                "original": slim(LT.original(toks, n_perm=N_PERM_CTRL, seed=SEED))}
    if kind == "lib10":                 # R150 / R154 voynich_full_r121: L107.voynich(), seed 1500
        n = job[1]
        sys.path.insert(0, str(BASE / "scripts107"))
        import lib107 as L107
        toks = L107.voynich()
        new = LT.eval_r121_leaf_turn(toks, n_perm=n, seed=1500)
        old = LT.original(toks, n_perm=n, seed=1500)
        return {"fixed": slim(new, draws=n >= 1000), "original": slim(old), "n_perm": n,
                "duplicated_pages": LT.page_list_duplicates(toks)}
    raise KeyError(kind)


def job_ctrl(job):
    name, s = job[1:]
    out = {}
    for c in CELLS:
        X = A.ctrl_text(name, "all" if c == "all" else f"H{c}", s)
        toks = A.folio_order(cell_tokens(X, c) if c == "all" else X.tokens)
        r = LT.eval_r121_leaf_turn(toks, n_perm=N_PERM_CTRL, seed=SEED)
        rec = slim(r, draws=(s == 0))
        if name == "voynich_shuffled":
            rec["original"] = slim(LT.original(toks, n_perm=N_PERM_CTRL, seed=SEED))
        out[c] = rec
    return out


def job_power(job):
    c, q, s = job[1:]
    V = A.voynich("zl")
    rng = fixhash.stable_rng("121r", "plant", c, q, s)
    toks = A.r121_plant(cell_tokens(V, c), q, rng)
    return slim(LT.eval_r121_leaf_turn(toks, n_perm=N_PERM_CTRL, seed=SEED))


def main_jobs():
    jobs = [("voy", tid, c) for tid in TIDS for c in CELLS]
    jobs += [("lib10", 300), ("lib10", 5000)]
    jobs += [("voy1000", c) for c in CELLS]
    return jobs


def ctrl_jobs():
    return [("ctrl", name, s) for name in CONTROLS for s in range(N_SEEDS)]


def power_jobs():
    return [("power", c, q, s) for c in CELLS for q in PLANT_Q for s in range(N_SEEDS)]


def _run_one(args):
    fn, job = args
    t0 = time.time()
    res = {"main": job_main, "ctrl": job_ctrl, "power": job_power}[fn](job)
    return {"job": list(job), "res": res, "sec": round(time.time() - t0, 2)}


def run_stage(name, jobs, workers=4):
    path = WORK / f"{name}.jsonl"
    done = set()
    if path.exists():
        done = {json.dumps(json.loads(l)["job"]) for l in open(path) if l.strip()}
    todo = [j for j in jobs if json.dumps(list(j)) not in done]
    print(name, len(todo), "of", len(jobs), "jobs to run", flush=True)
    t0 = time.time()
    with mp.Pool(workers) as pool, open(path, "a") as fh:
        for k, r in enumerate(pool.imap_unordered(_run_one, [(name, j) for j in todo], chunksize=1), 1):
            fh.write(json.dumps(r) + "\n")
            fh.flush()
            if k % 20 == 0 or k == len(todo):
                print(name, k, "/", len(todo), f"{time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    os.nice(10)
    WORK.mkdir(parents=True, exist_ok=True)
    stage = sys.argv[1]
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    if stage in ("main", "all"):
        run_stage("main", main_jobs(), workers)
    if stage in ("ctrl", "all"):
        run_stage("ctrl", ctrl_jobs(), workers)
    if stage in ("power", "all"):
        run_stage("power", power_jobs(), workers)
