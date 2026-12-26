#!/usr/bin/env python3
"""Round 90 real rings (prereg 'Real rings and tests'): every eligible ring with an assigned band in
data78/ring_bands.json is aligned unperturbed, 10 times perturbed and 20 times with permuted widths.
Reads the frozen results90/params.json (refuses to run without it).

    python3 scripts90/902_real_rings.py [--procs 2] [--merge-uncertain] [--out real_rings.json]"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import argparse, json, time
from multiprocessing import Pool
import numpy as np
import lib90 as V
import common90 as C

ap = argparse.ArgumentParser()
ap.add_argument("--procs", type=int, default=2)
ap.add_argument("--merge-uncertain", action="store_true")
ap.add_argument("--out", default="real_rings.json")
args = ap.parse_args()

assert (V.RES / "params.json").exists(), "freeze results90/params.json first (900_tune.py)"
PRM = V.load_params()
RINGS = {r["ln"]: r for r in C.eligible(C.ring_lines(merge=args.merge_uncertain))}
RB = json.load(open(V.G.DAT / "ring_bands.json"))
DIAG = json.load(open(V.G.RES / "diagrams.json"))


def jobs():
    js = {}
    for key, spec in RB.items():
        if key.startswith("_"):
            continue
        for bi, ((th0, r0), ln) in enumerate(zip(spec["bands"], spec["lines"])):
            if ln is None or ln not in RINGS:
                continue
            js.setdefault(ln, []).append((key, bi, th0, r0))
    return js


_IM = {}


def image(key):
    d = DIAG[key]
    if d["image"] not in _IM:
        _IM.clear(); _IM[d["image"]] = V.G.load_gray(d["image"])
    return _IM[d["image"]]


def one(item):
    ln, bands = item
    r = RINGS[ln]
    w = [V.word_weight(u) for u in r["u"]]; tl = [V.word_tall(u) for u in r["u"]]
    seed = 90700 + list(RINGS).index(ln)
    t0 = time.time()
    # fRos: choose among candidate bands by base cost per word
    best = None
    for key, bi, th0, r0 in bands:
        spec = RB[key]; cx, cy = spec.get("centre", DIAG[key]["centre"])
        o = V.run_ring(image(key), cx, cy, th0, r0, w, PRM, tall=tl)
        if best is None or o["cost_per_word"] < best[0]:
            best = (o["cost_per_word"], key, bi, th0, r0, cx, cy)
    _, key, bi, th0, r0, cx, cy = best
    res = C.full_ring(image(key), cx, cy, th0, r0, w, PRM, seed=seed, tall=tl)
    s = res["start"]; n = len(w)
    return dict(ln=ln, pg=r["pg"], band=f"{key}#{bi}", n=n, words=r["w"], start=s, start_word=r["w"][s],
                start_gap=res["start_gap"], start_crowd=res["start_crowd"], start_disc=res["start_disc"],
                start_mark=res["start_mark"], stable=res["stable"], valid=res.get("valid"), locked=res["locked"],
                n_agree=res["n_agree"], perturbed_starts=res["perturbed_starts"], cost=res["cost"],
                perm_costs=res.get("perm_costs"), centre=res["centre"], R=res["R"], b=res["b"], N=res["N"],
                bin_px=res["bin_px"], S=res["S"], ev=res["ev"], empty_share=res["empty_share"],
                drawing_runs=res["drawing_runs"], gap_runs=res["gap_runs"], secs=time.time() - t0)


def main():
    js = jobs()
    items = sorted(js.items(), key=lambda kv: kv[1][0][0])  # group by diagram (image cache)
    with Pool(args.procs) as p:
        out = p.map(one, items, chunksize=2)
    missing = [ln for ln in RINGS if ln not in js]
    json.dump(dict(params=PRM, merge_uncertain=args.merge_uncertain, rings=out, not_assigned=missing),
              open(V.RES / args.out, "w"), indent=1, default=float)
    print("rings", len(out), "locked", sum(o["locked"] for o in out), "stable", sum(o["stable"] for o in out),
          "valid", sum(bool(o["valid"]) for o in out), "not assigned", missing)


if __name__ == "__main__":
    main()
