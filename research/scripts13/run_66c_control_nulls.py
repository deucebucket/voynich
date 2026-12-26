#!/usr/bin/env python3
"""#66 follow-up: order-2 single-model null for every positive control, so that the
detection statistic (k=2 held-out gain MINUS the gain of a single-model resample) is
calibrated on corpora with known strata.  Markov mixture only, k = 1, 2.
-> results13/strata66_control_nulls.json"""
import sys, json, multiprocessing as mp
from hybrid.common import L, CORPORA, RES, save, summ, N_SEEDS
from hybrid import markovmix as M, nullgen as G
import run_66_strata as R


def job(args):
    name, units, seed = args
    nu, _ = G.matched_null(units, 2, seed)
    return name, M.select_k(nu, (1, 2), restarts=1)["gain"][2]


def main():
    n_seeds = int(sys.argv[1]) if len(sys.argv) > 1 else N_SEEDS
    n_proc = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    corp = {c: L.load_corpus(c, latin_fold=True) for c in CORPORA}
    data = {c: R.table_of(t) for c, t in corp.items()}
    sets = R.control_sets(corp, data)
    real = json.loads((RES / "strata66.json").read_text())["controls"]
    jobs = [(name, v[0], 13000 + s) for name, v in sets.items() for s in range(n_seeds)]
    with mp.Pool(n_proc) as pool:
        rows = pool.map(job, jobs, chunksize=1)
    out = {name: summ(real[name]["mm"]["gain"]["2"], [g for n, g in rows if n == name]) for name in sets}
    save("strata66_control_nulls.json", out)
    for k, v in out.items():
        print(k, round(v["real"], 3), round(v["null_mean"], 3), round(v["null_sd"], 4), v["z"])


if __name__ == "__main__":
    main()
