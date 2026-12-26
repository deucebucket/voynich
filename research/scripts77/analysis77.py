#!/usr/bin/env python3
"""Round 77: one comparison of cells at equal N against the bifolium-block label-permutation null.
`analyze(units, N, ...)` is used for the Voynich cells and for every control (prereg scripts77/PREREG77_SECTION_SCALING.md)."""
import sys, math, random, itertools, collections
import numpy as np
import common77 as C


def _mean(vals, m):
    a = [v[m] for v in vals if m in v and not (isinstance(v[m], float) and math.isnan(v[m]))]
    return float(np.mean(a)) if a else float("nan")


def _sd(vals, m):
    a = [v[m] for v in vals if m in v and not (isinstance(v[m], float) and math.isnan(v[m]))]
    return float(np.std(a, ddof=1)) if len(a) > 1 else float("nan")


def analyze(units, N, pairs=None, lines=True, b=2, R=1000, d_obs=200, d_null=10, seed=7701, min_factor=None,
            progress=None):
    labels = [u["cell"] for u in units]
    ctoks = C.cells_from_units(units, labels)
    mf = C.MIN_CELL_FACTOR if min_factor is None else min_factor
    names = sorted(k for k, v in ctoks.items() if len(v) >= mf * N and k != "other")
    if pairs is None:
        pairs = list(itertools.combinations(names, 2))
    else:
        pairs = [(a, c) for a, c in pairs if a in names and c in names]
    use = sorted({x for p in pairs for x in p})
    mets = [m for m in C.ALL_M if lines or m not in C.LINE_M]
    rng = random.Random(seed + N)
    cells = {k: C.Cell(ctoks[k]) for k in use}
    # ---- observed
    draws = {k: C.draw_metrics(cells[k], N, d_obs, rng, lines=lines) for k in use}
    obs_cell = {k: {m: {"mean": _mean(draws[k], m), "sd": _sd(draws[k], m)} for m in mets} for k in use}
    obs = {}
    for a, c in pairs:
        S = C.shared_lexicon(cells[a], cells[c])
        ra = C.draw_restricted(cells[a], S, N, d_obs, rng)
        rc = C.draw_restricted(cells[c], S, N, d_obs, rng)
        d = {m: _mean(draws[a], m) - _mean(draws[c], m) for m in mets}
        for m in C.RESTR_M:
            d["r_" + m] = (_mean(ra, m) - _mean(rc, m)) if len(ra) >= 10 and len(rc) >= 10 else float("nan")
        obs[(a, c)] = {"delta": d, "n_shared_types": len(S), "n_restricted_draws": [len(ra), len(rc)]}
    # ---- null
    null = {p: collections.defaultdict(list) for p in pairs}
    usz = {id(u): len(u['toks']) for u in units}
    skipped = 0
    done = 0
    for rep in range(R):
        ok = False
        for _try in range(1000):        # condition the null on the same inclusion rule as the observed cells
            labs = C.block_perm_labels(labels, b, rng)
            sz = collections.Counter()
            for u, lab in zip(units, labs):
                sz[lab] += usz[id(u)]
            if all(sz[k] >= N for k in use):
                ok = True
                break
            skipped += 1
        if not ok:
            continue
        pt = C.cells_from_units(units, labs)
        pc = {k: C.Cell(pt[k]) for k in use}
        dm = {k: C.draw_metrics(pc[k], N, d_null, rng, lines=lines) for k in use}
        for a, c in pairs:
            S = C.shared_lexicon(pc[a], pc[c])
            ra = C.draw_restricted(pc[a], S, N, d_null, rng)
            rc = C.draw_restricted(pc[c], S, N, d_null, rng)
            for m in mets:
                null[(a, c)][m].append(_mean(dm[a], m) - _mean(dm[c], m))
            for m in C.RESTR_M:
                if ra and rc:
                    null[(a, c)]["r_" + m].append(_mean(ra, m) - _mean(rc, m))
        done += 1
        if progress and done % 100 == 0:
            progress(rep + 1, done)
    # ---- z, p, Holm, class
    tests = []
    for p in pairs:
        for m in mets + ["r_" + x for x in C.RESTR_M]:
            nv = np.array([v for v in null[p].get(m, []) if not math.isnan(v)])
            dobs = obs[p]["delta"][m]
            if len(nv) < 30 or math.isnan(dobs) or nv.std(ddof=1) == 0:
                tests.append((p, m, dobs, float("nan"), float("nan"), float("nan"), len(nv)))
                continue
            mu, sd = nv.mean(), nv.std(ddof=1)
            z = (dobs - mu) / sd
            pe = (1 + np.sum(np.abs(nv - mu) >= abs(dobs - mu))) / (len(nv) + 1)
            tests.append((p, m, dobs, z, C.norm_p(z), float(pe), len(nv)))
    valid = [i for i, t in enumerate(tests) if not math.isnan(t[4])]
    rej = C.holm([tests[i][4] for i in valid])
    sig = {i: r for i, r in zip(valid, rej)}
    res = {"N": N, "b": b, "R": R, "reps_used": done, "permutations_rejected_for_size": skipped, "cells": {k: len(ctoks[k]) for k in use},
           "cell_metrics": obs_cell, "n_tests": len(valid), "pairs": {}}
    # normality check of the null: share of |z| >= 1.96 among null values
    for p in pairs:
        nm = {}
        for m in mets:
            nv = np.array(null[p].get(m, []))
            if len(nv) > 30 and nv.std(ddof=1) > 0:
                zz = np.abs((nv - nv.mean()) / nv.std(ddof=1))
                nm[m] = float((zz >= 1.96).mean())
        res["pairs"]["%s|%s" % p] = {"n_shared_types": obs[p]["n_shared_types"], "n_restricted_draws": obs[p]["n_restricted_draws"],
                                       "null_tail_share_gt1.96": nm, "metrics": {}}
    for i, (p, m, dobs, z, pn, pe, nn) in enumerate(tests):
        res["pairs"]["%s|%s" % p]["metrics"][m] = {"delta": dobs, "z": z, "p_norm": pn, "p_emp": pe, "holm_sig": bool(sig.get(i, False)),
                                                    "null_n": nn}
    for p in pairs:
        row = res["pairs"]["%s|%s" % p]["metrics"]
        s = {m for m in mets if row[m]["holm_sig"]}
        sr = {m for m in C.RESTR_M if row["r_" + m]["holm_sig"]}
        res["pairs"]["%s|%s" % p]["class"] = C.classify(s, sr)
        res["pairs"]["%s|%s" % p]["sig"] = sorted(s)
        res["pairs"]["%s|%s" % p]["sig_restricted"] = sorted(sr)
    return res
