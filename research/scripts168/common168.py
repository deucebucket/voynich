#!/usr/bin/env python3
"""Round 168 shared code: a genuinely random stratified bifolium half-split generator and the sd_half_v2 estimator.

The R119 builder (`scripts119/1191_r107v2_wave3_ac.build_equal_token_bifolium_split`) assigns bifolia greedily in
descending token order, so its seed only breaks ties (round 167 Addendum A: 2 distinct running-text splits from 30
seeds).  This generator randomises the assignment itself:

  * strata = (section, Currier) of the bifolium's majority running tokens (page strata from `lib107.page_meta`,
    hand dropped);
  * inside every stratum the bifolia are put in a uniformly random order and the first floor(n/2) go to FIT, the
    rest to EVAL; for an odd n the extra bifolium goes to FIT or EVAL by a fair coin (so every stratum is split as
    evenly as its bifolium count allows, in bifolium count, not in tokens);
  * label-only bifolia (no running tokens) go to FIT/EVAL by a fair coin each;
  * the whole draw is rejected and redrawn (same rng stream) until the global running-token imbalance
    |n_FIT - n_EVAL| <= TOL tokens (TOL = 200 = R119's max_imbalance, about 0.57% of the 35,070 running tokens), at most
    MAX_TRIES draws.  (The prereg PR #613 merged TOL = 700 here by mistake; prereg text says 200; fixed before any
    battery ran, PREREG168_ADDENDUM_A.md.)

No bifolium is ever split across halves.  Pure page bookkeeping: no metric is computed here.
"""
from __future__ import annotations

import collections
import math
import random

import numpy as np

TOL = 200
MAX_TRIES = 20000


def strata(L107):
    """bifolium -> (pages, running tokens, majority (section, Currier) stratum)."""
    order, meta = L107.page_meta()
    pc = collections.Counter(t["pg"] for t in L107.voynich())
    pages = collections.defaultdict(list)
    tok = collections.Counter()
    votes = collections.defaultdict(collections.Counter)
    for p in order:
        (se, cu, _hd), b = meta[p]
        pages[b].append(p)
        tok[b] += pc[p]
        votes[b][(se, cu)] += pc[p]
    st = {b: (votes[b].most_common(1)[0][0] if tok[b] else None) for b in pages}
    return pages, tok, st


def build_random_stratified_split(L107, seed, tol=TOL):
    """Return (side: page -> 'fit'/'eval', n_fit, n_eval, n_tries)."""
    pages, tok, st = strata(L107)
    by = collections.defaultdict(list)
    for b in sorted(pages, key=str):
        if tok[b]:
            by[st[b]].append(b)
    keys = sorted(by, key=str)
    labonly = [b for b in sorted(pages, key=str) if not tok[b]]
    rng = random.Random(seed)
    for tries in range(1, MAX_TRIES + 1):
        side_b = {}
        for k in keys:
            bs = by[k][:]
            rng.shuffle(bs)
            n_fit = len(bs) // 2 + (1 if (len(bs) % 2 and rng.random() < 0.5) else 0)
            for i, b in enumerate(bs):
                side_b[b] = "fit" if i < n_fit else "eval"
        for b in labonly:
            side_b[b] = "fit" if rng.random() < 0.5 else "eval"
        nf = sum(tok[b] for b, s in side_b.items() if s == "fit")
        ne = sum(tok[b] for b, s in side_b.items() if s == "eval")
        if abs(nf - ne) <= tol:
            side = {p: side_b[b] for b in pages for p in pages[b]}
            return side, nf, ne, tries
    raise RuntimeError(f"no split within tol={tol} after {MAX_TRIES} draws (seed {seed})")


def running_fit_key(L107, side):
    run_pages = {t["pg"] for t in L107.voynich()}
    return frozenset(p for p, h in side.items() if h == "fit" and p in run_pages)


def sd_half_from_diffs(diffs_by_metric, metrics):
    """R119 semantics (compute_bifolium_null_scale): sd_half_m = sqrt(mean_k d_k^2), d_k = metric_FIT - metric_EVAL
    over the splits where both are finite (an RMS of the FIT-EVAL difference, NOT divided by sqrt(2); z = (x -
    target) / sd_half compares a text to one half on the scale of a half-vs-half difference); floor 1e-6."""
    out = {}
    for m in metrics:
        a = np.asarray([d for d in diffs_by_metric.get(m, []) if d is not None and math.isfinite(d)], float)
        out[m] = max(float(np.sqrt(np.mean(a ** 2))), 1e-6) if len(a) else 1.0
    return out
