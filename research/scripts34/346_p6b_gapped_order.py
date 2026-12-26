#!/usr/bin/env python3
"""Round 34, P6b (EXPLORATORY refinement of P6, requested 2026-11-21, not part of the
verdict rule): weekday markers in an ORDERED sequence with gaps allowed.  Real logs skip
days (Sundays, feast days) and sometimes have two entries on one day, so the test asks
whether consecutive first markers step FORWARD in some 7-step cyclic order by a small
amount, not whether they step by exactly one.

Markers: the 7 most frequent first markers (P6 definition: initial of the first word in
the line that opens with a candidate qo o ch sh d y s e; rank-matched letters for the
language controls).  Lines whose first marker is outside the 7 are dropped from the
sequence (treated as gaps).  For each of the 720 cyclic orders of the 7 markers
(direction counted), step(a, b) = (pos b - pos a) mod 7.
  S_incl  max over orders of the share of consecutive pairs with step in {0,1,2,3}
          ("equal or later, up to two skipped days").  Same-marker repeats count, so
          local drift raises it.
  S_fwd   max over orders of the share of steps in {1,2,3} among pairs whose marker
          changes.  Drift (repeats) cannot raise it; random order gives about 1/2.
Each statistic is maximised over orders in the real data and in every null draw.
Held-out check: the S_fwd order learned on Currier A is scored, fixed, on B and vice
versa (one shared calendar order would carry over).
Nulls (1000): within-section order shuffle; 3-line block shuffle (keeps local drift).
Controls: sim with a gapped planted week (Sundays and ~10% feast days skipped, 15% of
lines a second same-day entry) must detect; the sim without weekday markers, Bede and
Italian must not; Timm is reported.
Writes results34/p6b_gapped.json.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, pathlib, itertools, collections, multiprocessing as mp
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common34 as C  # noqa: E402
from importlib import import_module  # noqa: E402
P5 = import_module("342_p5_moon")
P6 = import_module("345_p6_weekday")
L = C.L
NP = C.N_PERM

# all cyclic orders with marker 0 fixed at position 0: 6! = 720 (both directions)
ORDERS = np.array([(0,) + p for p in itertools.permutations(range(1, 7))])
POS = np.argsort(ORDERS, axis=1)                         # POS[o, marker] = position
STEP = (POS[:, None, :] - POS[:, :, None]) % 7           # STEP[o, a, b]
INCL = np.isin(STEP, [0, 1, 2, 3]).astype(float)
FWD = np.isin(STEP, [1, 2, 3]).astype(float)
CHG = (STEP != 0).astype(float)


def scores(m, ok):
    T = np.zeros((7, 7))
    np.add.at(T, (m[:-1][ok], m[1:][ok]), 1)
    tot = T.sum()
    s_incl = (INCL * T).sum((1, 2)) / tot
    s_fwd = (FWD * T).sum((1, 2)) / (CHG * T).sum((1, 2))
    io, fo = int(s_incl.argmax()), int(s_fwd.argmax())
    return s_incl[io], s_fwd[fo], io, fo


def run(args):
    name, cell, seed = args
    toks = C.split_cells(CORP[name], C.IS_LANG.get(name, False))[cell]
    cand = P6.candidates(name, CORP[name])
    M, S = P6.first_markers(toks, cand, "line")
    o = np.argsort(S, kind="stable")
    M, S = M[o], S[o]
    top = [k for k, _ in collections.Counter(M.tolist()).most_common(7)]
    keep = np.isin(M, top)
    remap = {k: i for i, k in enumerate(top)}
    m = np.array([remap[x] for x in M[keep]])
    s = S[keep]
    ok = s[1:] == s[:-1]
    rng = np.random.default_rng(seed)
    ri, rf, io, fo = scores(m, ok)
    ns, nb = np.empty((NP, 2)), np.empty((NP, 2))
    for k in range(NP):
        ns[k] = scores(m[C.within_perm(s, rng)], ok)[:2]
        nb[k] = scores(m[P5.block_perm(s, rng)], ok)[:2]
    names7 = [cand[k] for k in top] + ["-"] * (7 - len(top))   # fewer than 7 markers seen

    def summ(real, null):
        return {"real": float(real), "null_mean": float(null.mean()), "null_sd": float(null.std(ddof=1)),
                "z": float((real - null.mean()) / null.std(ddof=1)),
                "p": float(((null >= real).sum() + 1) / (NP + 1))}
    return (name, cell), {
        "markers7": names7, "n_seq": int(len(m)), "n_pairs": int(ok.sum()),
        "best_order_incl": [names7[i] for i in ORDERS[io]], "best_order_fwd": [names7[i] for i in ORDERS[fo]],
        "S_incl_shuffle": summ(ri, ns[:, 0]), "S_incl_block3": summ(ri, nb[:, 0]),
        "S_fwd_shuffle": summ(rf, ns[:, 1]), "S_fwd_block3": summ(rf, nb[:, 1])}


CORP = None


def init():
    global CORP
    v = C.voynich()
    CORP = {"voynich": v, "sim_week_gaps": C.sim_log(v, week="gaps"), "sim": C.sim_log(v),
            "timm": C.timm_tokens(v, C.SEED),
            "bede": L.load_corpus("latin_bede", version=C.VERSION),
            "italian": L.load_corpus("italian_prose", version=C.VERSION)}
    C.IS_LANG.update({"sim_week_gaps": False})


def heldout(name, train, test, seed):
    """fix the best S_fwd order learned on `train` cell, score it on `test` cell with no
    re-optimisation; nulls: within-section shuffle and block shuffle of the test sequence"""
    cells = C.split_cells(CORP[name], C.IS_LANG.get(name, False))
    cand = P6.candidates(name, CORP[name])

    def seq(cell):
        M, S = P6.first_markers(cells[cell], cand, "line")
        o = np.argsort(S, kind="stable")
        return M[o], S[o]
    Mt, St = seq(train)
    top = [k for k, _ in collections.Counter(Mt.tolist()).most_common(7)]
    remap = {k: i for i, k in enumerate(top)}
    keep = np.isin(Mt, top)
    mt, stt = np.array([remap[x] for x in Mt[keep]]), St[keep]
    fo = scores(mt, stt[1:] == stt[:-1])[3]
    Me, Se = seq(test)
    keep = np.isin(Me, top)
    me, se = np.array([remap[x] for x in Me[keep]]), Se[keep]
    ok = se[1:] == se[:-1]

    def fixed(m):
        T = np.zeros((7, 7))
        np.add.at(T, (m[:-1][ok], m[1:][ok]), 1)
        return float((FWD[fo] * T).sum() / (CHG[fo] * T).sum())
    rng = np.random.default_rng(seed)
    real = fixed(me)
    ns = np.array([fixed(me[C.within_perm(se, rng)]) for _ in range(NP)])
    nb = np.array([fixed(me[P5.block_perm(se, rng)]) for _ in range(NP)])
    names7 = [cand[k] for k in top] + ["-"] * (7 - len(top))
    return {"train": train, "test": test, "order": [names7[i] for i in ORDERS[fo]], "S_fwd": real,
            "shuffle_mean": float(ns.mean()), "p_shuffle": float(((ns >= real).sum() + 1) / (NP + 1)),
            "block_mean": float(nb.mean()), "p_block": float(((nb >= real).sum() + 1) / (NP + 1))}


def main():
    init()
    names = ["sim_week_gaps", "sim", "bede", "italian", "timm", "voynich"]
    jobs = [(n, c, 346000 + i) for i, (n, c) in enumerate((n, c) for n in names for c in ("A", "B", "all"))]
    with mp.Pool(14, initializer=init) as pool:
        res = pool.map(run, jobs)
    out = {"n_perm": NP, "steps_incl": [0, 1, 2, 3], "steps_fwd": [1, 2, 3], "cells": {}}
    for (n, c), v in res:
        out["cells"].setdefault(n, {})[c] = v
    out["heldout"] = {n: [heldout(n, "A", "B", 346500), heldout(n, "B", "A", 346501)]
                      for n in names}
    C.dump(out, "p6b_gapped.json")
    for n, hs in out["heldout"].items():
        for h in hs:
            print("heldout", n, h["train"], "->", h["test"], " ".join(h["order"]),
                  f"S_fwd {h['S_fwd']:.3f} sh {h['shuffle_mean']:.3f} p {h['p_shuffle']:.3f} "
                  f"blk {h['block_mean']:.3f} p {h['p_block']:.3f}")
    for n in names:
        for c in ("A", "B", "all"):
            v = out["cells"][n][c]
            a, b, f, g = v["S_incl_shuffle"], v["S_incl_block3"], v["S_fwd_shuffle"], v["S_fwd_block3"]
            print(f"{n:14s} {c:3s} pairs {v['n_pairs']:5d} | S_incl {a['real']:.3f} sh {a['null_mean']:.3f} p {a['p']:.3f}"
                  f" blk {b['null_mean']:.3f} p {b['p']:.3f} | S_fwd {f['real']:.3f} sh {f['null_mean']:.3f} p {f['p']:.3f}"
                  f" blk {g['null_mean']:.3f} p {g['p']:.3f} | {' '.join(v['best_order_fwd'])}")


if __name__ == "__main__":
    main()
