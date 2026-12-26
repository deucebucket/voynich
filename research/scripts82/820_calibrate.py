#!/usr/bin/env python3
"""Round 82 step 1: build texts, calibrate copy rate and drift sigma to Voynich's round-80 lag-1 coupling.

Uses round 80's own analyze() (LEX/ED1 L1 z, page position-stratified null, 200 seeds) on the
gsc3rp rate ladder and the drift sigma ladder; Voynich's targets are read from results80/voynich.json.
Writes results82/calibration.json and results82/texts.pkl (the built texts, reused by 821).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, pickle, pathlib, time, collections
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common82 as K
C = K.C


def job(arg):
    name, lines = arg
    t = time.time()
    r = C.analyze(lines, "pg", True)
    m = r["measures"]
    out = {k: m[k]["stats"]["L1"]["z"] for k in ("LEX", "ED1")}
    out.update({f"{k}_L{j}": m[k]["profile"][j - 1]["z"] for k in ("LEX", "ED1") for j in (2, 3)})
    print(name, {k: round(v, 2) for k, v in out.items()}, round(time.time() - t, 1), flush=True)
    return name, out


def main():
    T = K.build_texts()
    pickle.dump(dict(T), open(K.RES / "texts.pkl", "wb"))
    man = {n: {"group": g, "lines": len(ls), "pages": len({l["pg"] for l in ls}),
               "paragraphs": len({(l["pg"], l["par"]) for l in ls})} for n, (g, ls) in T.items()}
    v80 = json.load(open(K.BASE / "results80" / "voynich.json"))["voynich:full"]["page"]["measures"]
    target = {k: v80[k]["stats"]["L1"]["z"] for k in ("LEX", "ED1")}
    ladder = [n for n in T if n.startswith(("gsc3rp", "drift"))] + ["LG_gscL_rp_s0", "shuffled"]
    with Pool(3) as pool:
        res = dict(pool.map(job, [(n, T[n][1]) for n in ladder]))

    def dist(n):
        return ((res[n]["LEX"] - target["LEX"]) ** 2 + (res[n]["ED1"] - target["ED1"]) ** 2) ** 0.5
    cal = {"copy": min([n for n in res if n.startswith("gsc3rp")], key=dist),
           "drift": min([n for n in res if n.startswith("drift")], key=dist)}
    out = {"target_voynich_round80": target, "ladder": res, "distance": {n: dist(n) for n in res},
           "calibrated": cal, "manifest": man}
    K.jdump(out, K.RES / "calibration.json")
    print("calibrated", cal, flush=True)


if __name__ == "__main__":
    main()
