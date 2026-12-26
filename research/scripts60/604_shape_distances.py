#!/usr/bin/env python3
"""Round 60 T4 (PREREG60 section 3, shape variant): distance computation only (no statistic).
- every unordered pair of the 357 objects: composite in 5 geometries vs 488 Hudd marks x 8 orientations, round-45 combined metric
- planted positive control (f = 0.25, disjoint observed pairs, mark halves with jitter) vs all objects
- 2,000 chimera marks (seed 6003) vs the observed neighbour pairs (threshold 0.20)
Writes results60/shape_dist.npz.  CPU only.  Usage: python3 scripts60/604_shape_distances.py [--workers N]"""
import glob, json, sys, time
import multiprocessing as mp
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib60 import (BASE, OUT, GEOMS, DB, Shape, orient, crop_mask, mark_mask, composite, dist_to_db, split_mask, jitter, trim, CANVAS)

WORKERS = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 10
T0 = time.time()
def log(*a): print("[%6.0fs]" % (time.time() - T0), *a, flush=True)

G = {}  # globals shared with forked workers

def best_vs(db, A, B, ncol_group=8):
    """-> per geometry: (min distance, argmin column)"""
    out = []
    for g in GEOMS:
        d = dist_to_db(db, composite(A, B, g))
        if d is None: out.append((np.inf, -1)); continue
        k = int(d.argmin()); out.append((float(d[k]), k))
    return out

def work_pairs(chunk):
    M = G["masks"]; res = []
    for i, j in chunk:
        r = best_vs(G["db"], M[i], M[j]); res.append((i, j, r))
    return res

def work_chim(chunk):
    M = G["masks"]; res = []
    for i, j in chunk:
        row = np.full(G["nchim"], np.inf, np.float32)
        for g in GEOMS:
            d = dist_to_db(G["dbc"], composite(M[i], M[j], g))
            if d is None: continue
            row = np.minimum(row, d.reshape(-1, 8).min(1))
        res.append((i, j, row))
    return res

def run(fn, items, chunk=40):
    chunks = [items[k:k + chunk] for k in range(0, len(items), chunk)]
    out = []
    with mp.get_context("fork").Pool(WORKERS) as p:
        for n, r in enumerate(p.imap_unordered(fn, chunks)):
            out.extend(r)
            if n % 50 == 0: log(fn.__name__, len(out), "/", len(items))
    return out

def main():
    pj = json.load(open(OUT / "pairs.json"))
    objs = pj["objects"]; ids = [o["id"] for o in objs]; idx = {k: i for i, k in enumerate(ids)}
    obs = [(idx[p["a"]], idx[p["b"]]) for p in pj["pairs"]["0.20"]]
    masks = [crop_mask(BASE / "data56/objects/crops" / (k + ".png")) for k in ids]
    assert all(m is not None for m in masks)
    marks = sorted(Path(p).stem for p in glob.glob(str(BASE / "data31/merchant_marks/marks/*.svg")))
    mm = [mark_mask(n) for n in marks]
    log("objects", len(masks), "marks", len(mm))
    db = DB([Shape(orient(m, o)) for m in mm for o in range(8)]); log("mark db", db.n)

    # planted positive control: 43 disjoint observed pairs (f = 0.25 of 171 non-f76v pairs) get mark halves
    rng = np.random.default_rng(6004)
    cand = [k for k, p in enumerate(pj["pairs"]["0.20"]) if not p["f76v"]]
    order = rng.permutation(cand); used = set(); chosen = []
    K = round(0.25 * len(cand))
    for k in order:
        i, j = obs[k]
        if i in used or j in used: continue
        chosen.append(int(k)); used |= {i, j}
        if len(chosen) == K: break
    planted_src = []; pmasks = {}
    for k in chosen:
        i, j = obs[k]
        while True:
            mi = int(rng.integers(len(mm))); ax = int(rng.integers(2))
            h1, h2 = split_mask(mm[mi], ax)
            if h1 is not None and h2 is not None and h1.sum() > 30 and h2.sum() > 30: break
        a, b = jitter(h1, rng), jitter(h2, rng)
        if rng.random() < 0.5: a, b = b, a
        pmasks[i], pmasks[j] = a, b
        planted_src.append(dict(pair=int(k), a=ids[i], b=ids[j], mark=marks[mi], axis=["top/bottom", "left/right"][ax]))
    log("planted pairs", len(chosen))

    # chimera pool
    rng3 = np.random.default_rng(6003); chim = []; chim_src = []
    while len(chim) < 2000:
        i, j = rng3.choice(len(mm), 2, replace=False); ax = int(rng3.integers(2))
        a1, _ = split_mask(mm[i], ax); _, b2 = split_mask(mm[j], ax)
        if a1 is None or b2 is None: continue
        cv = composite(a1, b2, "A_over_B" if ax == 0 else "A_left_B")
        chim.append(trim(cv)); chim_src.append((marks[i], marks[j], ax))
    dbc = DB([Shape(orient(m, o)) for m in chim for o in range(8)]); log("chimera db", dbc.n)

    allm = masks + [None] * 0
    n = len(masks)
    # real x real
    G.update(masks=masks, db=db, dbc=dbc, nchim=len(chim))
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    R = run(work_pairs, pairs)
    S = np.full((n, n, len(GEOMS)), np.inf, np.float32); C = np.full((n, n, len(GEOMS)), -1, np.int32)
    for i, j, r in R:
        for g, (d, k) in enumerate(r): S[i, j, g] = S[j, i, g] = d; C[i, j, g] = C[j, i, g] = k
    log("real pairs done")
    # chimera vs observed pairs (real masks)
    RC = run(work_chim, obs, chunk=5)
    CH = np.full((len(obs), len(chim)), np.inf, np.float32); pos = {p: k for k, p in enumerate(obs)}
    for i, j, row in RC: CH[pos[(i, j)]] = row
    log("chimera done")
    # planted: masks with replacements, pairs touching a replaced slot
    pm = [pmasks.get(i, masks[i]) for i in range(n)]
    G.update(masks=pm)
    rep = sorted(pmasks)
    ppairs = sorted({tuple(sorted((i, j))) for i in rep for j in range(n) if j != i})
    RP = run(work_pairs, ppairs)
    SP = S.copy(); CP = C.copy()
    for i, j, r in RP:
        for g, (d, k) in enumerate(r): SP[i, j, g] = SP[j, i, g] = d; CP[i, j, g] = CP[j, i, g] = k
    log("planted done")
    np.savez_compressed(OUT / "shape_dist.npz", S=S, C=C, SP=SP, CP=CP, CH=CH, obs=np.array(obs), ids=np.array(ids),
                        marks=np.array(marks), geoms=np.array(GEOMS), chim_src=np.array([list(map(str, c)) for c in chim_src]))
    json.dump(dict(planted=planted_src, K=K, note="planted pairs for the T4 positive control (f=0.25)"), open(OUT / "shape_planted.json", "w"), indent=1)
    log("saved")

if __name__ == "__main__":
    main()
