#!/usr/bin/env python3
"""Round 82 step 2: M1-M6 for every text (page position-stratified null, 200 seeds; page-flip null for
direction).  Voynich also: bifolium null + bifolium flip, the three powered cells, drawing-gap pair sets.
-> results82/measures.json
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, pickle, pathlib, time
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common82 as K

CELLS = [("herbal", "A"), ("stars", "B"), ("biological", "B")]


def job(arg):
    tag, lines, kw = arg
    t = time.time()
    r = K.measure(lines, **kw)
    print(tag, "lag1", r["n_lag1"], "across", r["n_across"], round(time.time() - t, 1), flush=True)
    return tag, r


def main():
    T = pickle.load(open(K.RES / "texts.pkl", "rb"))
    voy = T["voynich"][1]
    bif = {l["pg"]: l["bif"] for l in voy}
    jobs = [(n, ls, {}) for n, (g, ls) in T.items() if n != "voynich"]
    jobs.append(("voynich:full", voy, {"extra_pairs": K.drawing_pairs(voy), "flip_group": bif}))
    jobs.append(("voynich:full_bif", voy, {"block": "bif", "boot": False}))
    first = {}
    for l in voy:
        first.setdefault((l["pg"], l["par"]), (l["se"], l["cu"]))
    for se, cu in CELLS:
        sub = [l for l in voy if first[(l["pg"], l["par"])] == (se, cu)]
        jobs.append((f"voynich:{se}_{cu}", sub, {}))
    with Pool(3) as pool:
        res = dict(pool.map(job, jobs, chunksize=1))
    out = {"groups": {n: g for n, (g, _) in T.items()}, "results": res}
    K.jdump(out, K.RES / "measures.json")


if __name__ == "__main__":
    main()
