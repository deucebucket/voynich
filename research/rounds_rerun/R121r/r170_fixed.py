#!/usr/bin/env python3
"""121r use U5: round 170 Arm B (leaf-turn per hand) rerun with the deduplicated page table.

`scripts170/1702_leafturn.py` is imported unchanged; only its `page_data` is replaced by a copy whose page list holds
each page once (lib_r10.leafturn.page_table: same words, same strata).  `permute_within` builds its groups from that
list too, so its control texts are also repaired.  Seeds, permutation counts and plants are round 170's
(real: 2,000 permutations, seed 170001; controls: 30 seeds x 1,000; dose ladder 0.5 / 0.8).  The jobs run per seed
in up to 4 processes, which does not change any number (each analysis has its own seed).
Output: results121r/r170_leafturn_fixed.json (and the original-function real run for comparison).
Usage: python3 r170_fixed.py [workers]
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import collections
import importlib
import json
import multiprocessing as mp
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parents[1]
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE / "scripts170"))
from lib_r10 import leafturn as LT  # noqa: E402

M = importlib.import_module("1702_leafturn")
ORIGINAL_PAGE_DATA = M.page_data
OUT = BASE / "results121r" / "r170_leafturn_fixed.json"


def page_data_fixed(run):
    order, pg_words, strat = LT.page_table(run)
    return order, dict(pg_words), strat


def setup(fixed=True):
    M.page_data = page_data_fixed if fixed else ORIGINAL_PAGE_DATA
    run = M.X.L.voynich()
    order, pg_words, strat = M.page_data(run)
    byst = collections.defaultdict(list)
    byhand = collections.defaultdict(list)
    for p in order:
        byst[strat[p]].append(p)
        byhand[strat[p][1]].append(p)
    return order, pg_words, strat, byst, byhand


def job(args):
    kind, s = args
    t0 = time.time()
    if kind == "real":
        order, pg_words, strat, _, _ = setup(fixed=(s == "fixed"))
        o = M.analyse(order, pg_words, strat)
        o["verdict"] = M.verdict(o)
        o["n_order"] = len(order)
        o["n_unique"] = len(set(order))
        return kind, s, o, time.time() - t0
    order, pg_words, strat, byst, byhand = setup(True)
    if kind == "controls":
        base_nc = M.permute_within(pg_words, byst, 170200 + s)
        r = {"NC-LT": M.analyse(order, base_nc, strat, n_perm=1000, seed=s, unstrat=False),
             "PC-LT-ONE": M.analyse(order, M.plant_coupling(order, base_nc, strat, {"3"}, 0.2, 170300 + s),
                                    strat, n_perm=1000, seed=s, unstrat=False),
             "PC-LT-ALL": M.analyse(order, M.plant_coupling(order, base_nc, strat, {"1", "2", "3"}, 0.2, 170400 + s),
                                    strat, n_perm=1000, seed=s, unstrat=False)}
        hv = M.permute_within(pg_words, byhand, 170600 + s)
        r["PC-POOLED-MIX"] = M.analyse(order, hv, strat, n_perm=1000, seed=s, unstrat=True)
        return kind, s, r, time.time() - t0
    if kind == "ladder":
        r = {}
        for frac in (0.5, 0.8):
            for name, hands in (("ONE", {"3"}), ("ALL", {"1", "2", "3"})):
                base_nc = M.permute_within(pg_words, byst, 170200 + s)
                r[f"PC-LT-{name}@{frac}"] = M.analyse(order, M.plant_coupling(order, base_nc, strat, hands, frac,
                                                                                170300 + s),
                                                       strat, n_perm=1000, seed=s, unstrat=False)
        return kind, s, r, time.time() - t0
    raise KeyError(kind)


def main(workers):
    res = {"real_fixed": None, "real_original": None, "controls": {}, "ladder": {}}
    if OUT.exists():
        res = json.loads(OUT.read_text())
        res["controls"] = {int(k): v for k, v in res["controls"].items()}
        res["ladder"] = {int(k): v for k, v in res["ladder"].items()}
    jobs = []
    if res["real_fixed"] is None:
        jobs.append(("real", "fixed"))
    if res["real_original"] is None:
        jobs.append(("real", "original"))
    jobs += [("controls", s) for s in range(30) if s not in res["controls"]]
    jobs += [("ladder", s) for s in range(30) if s not in res["ladder"]]
    print(len(jobs), "jobs", flush=True)
    with mp.Pool(workers) as pool:
        for k, (kind, s, r, sec) in enumerate(pool.imap_unordered(job, jobs), 1):
            if kind == "real":
                res[f"real_{s}"] = r
            else:
                res[kind][s] = r
            OUT.parent.mkdir(parents=True, exist_ok=True)
            OUT.write_text(json.dumps(res))
            print(k, kind, s, f"{sec:.0f}s", flush=True)


if __name__ == "__main__":
    os.nice(10)
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
