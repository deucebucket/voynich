#!/usr/bin/env python3
"""Round 70 seeded controls (prereg C2-C5), 30 seeds each, 300 permutations per seed, Gaussian p.

C2  prose (6 texts) + synthetic Voynich-like edge rules calibrated on Voynich FIT   seeds 7100-7129
C3  closed-line Voynich (non-first lines of each paragraph reordered)              seeds 7200-7229
C4  closed-line prose generator (Bede skeleton lines refilled from random offsets) + edge rules  7300-7329
C5  shuffled Voynich (within page)                                                 seeds 7400-7429
-> results70/controls.json
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time, pathlib, importlib.util
from multiprocessing import Pool

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("es70", HERE / "701_edge_stripped.py")
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)

N_PERM = 300
SEEDS = 30
_STATE = {}


def _init():
    voy = M.K.with_par(M.K.voynich())
    _STATE["voy"] = voy
    _STATE["cal"] = M.calibrate(voy)
    _STATE["prose"] = {n: M.prose(n) for n in M.ALL_PROSE}


def job(args):
    cond, name, seed = args
    voy, cal = _STATE["voy"], _STATE["cal"]
    if cond == "C2":
        tok, kind = M.apply_edge_rules(_STATE["prose"][name], cal, seed), "prose"
    elif cond == "C3":
        tok, kind = M.closed_lines(voy, seed), "voynich"
    elif cond == "C4":
        tok, kind = M.apply_edge_rules(M.closed_prose(_STATE["prose"]["latin_bede"], seed), cal, seed), "prose"
    elif cond == "C5":
        tok, kind = M.K.with_par(M.L.shuffle_tokens(M.K.voynich(), "within_page", seed)), "voynich"
    else:
        raise ValueError(cond)
    r = M.run_corpus(tok, kind, n_perm=N_PERM, seed=seed, ref=False, gaussian_p=True)
    slim = {op: {m: {k: r["ops"][op]["break"][m].get(k) for k in ("n", "obs", "z", "p")} for m in M.MEASURES}
            for op in M.OPS}
    return cond, name, seed, {"n_breaks": r["n_breaks"], "ops": slim, "holm": r["holm"]}


def main():
    t0 = time.time()
    jobs = []
    for name in M.ALL_PROSE:
        jobs += [("C2", name, 7100 + s) for s in range(SEEDS)]
    jobs += [("C3", "voynich", 7200 + s) for s in range(SEEDS)]
    jobs += [("C4", "latin_bede", 7300 + s) for s in range(SEEDS)]
    jobs += [("C5", "voynich", 7400 + s) for s in range(SEEDS)]
    out = {"n_perm": N_PERM, "seeds": SEEDS}
    with Pool(4, initializer=_init) as pool:
        for k, (cond, name, seed, r) in enumerate(pool.imap_unordered(job, jobs)):
            out.setdefault(cond, {}).setdefault(name, {})[str(seed)] = r
            if k % 20 == 0:
                print(k, len(jobs), cond, name, seed, round(time.time() - t0), flush=True)
    _init()
    out["calibration"] = _STATE["cal"]
    M.jdump(out, M.RES / "controls.json")
    print("done", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
