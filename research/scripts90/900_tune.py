#!/usr/bin/env python3
"""Round 90 tuning record and freeze (prereg: tuning on synthetic seeds 90000-90099 only).
Parameters were explored on the tuning seeds during development (synthetic only; no real ring was
aligned). This script runs the chosen parameter set on the full tuning set, records its accuracy and
writes results90/params.json, which 901/902 read.

    python3 scripts90/900_tune.py '{"param": value, ...}' [--procs 2]"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import argparse, datetime, json, time
from multiprocessing import Pool
import numpy as np
import lib90 as V
import common90 as C

ap = argparse.ArgumentParser()
ap.add_argument("params", nargs="?", default="{}")
ap.add_argument("--procs", type=int, default=2)
args = ap.parse_args()
PRM = dict(V.DEFAULT_PARAMS); PRM.update(json.loads(args.params))
LINES = [r["u"] for r in C.eligible(C.ring_lines())]


def one(seed):
    rng = np.random.default_rng(seed)
    wu = LINES[rng.integers(len(LINES))]; n = len(wu); rot = int(rng.integers(n))
    im, tr, (cx, cy, th0, r0) = V.synth_case(wu, rot, seed)
    w = [V.word_weight(u) for u in wu]; tl = [V.word_tall(u) for u in wu]
    o = V.run_ring(im, cx, cy, th0, r0, w, PRM, tall=tl)
    return dict(seed=seed, n=n, crowd=tr["crowd"], d=V.cyc_dist(o["start"], rot, n),
                d_gap=V.cyc_dist(o["start_gap"], rot, n), d_crowd=V.cyc_dist(o["start_crowd"], rot, n))


def main():
    t = time.time()
    with Pool(args.procs) as p:
        res = p.map(one, range(90000, 90100), chunksize=1)
    acc = lambda k, sub=res: float(np.mean([r[k] <= 1 for r in sub]))
    summ = dict(n=len(res), within1=acc("d"), within1_gap_only=acc("d_gap"), within1_crowd_only=acc("d_crowd"),
                within1_gap_cases=acc("d", [r for r in res if not r["crowd"]]),
                within1_crowd_cases=acc("d", [r for r in res if r["crowd"]]))
    json.dump(dict(params=PRM, frozen=datetime.datetime.now().isoformat(timespec="seconds"),
                   tuning_set="synthetic seeds 90000-90099", tuning_result=summ, cases=res),
              open(V.RES / "params.json", "w"), indent=1)
    print(json.dumps(summ), "%.0fs" % (time.time() - t))


if __name__ == "__main__":
    main()
