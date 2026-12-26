#!/usr/bin/env python3
"""Round 90 shared run logic: one ring = unperturbed run + 10 perturbed runs (V2) + permuted-width
alignments (validity, step 7). Used identically for synthetic and real rings."""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import collections
import numpy as np
import lib90 as V

N_PERTURB = 10
N_PERM = 20


def ring_lines(merge=False):
    toks = V.L.load_corpus("voynich_all", version="10b")
    if merge:
        toks = V.L.merge_uncertain_spaces(toks, version="10b")
    rings = collections.OrderedDict()
    for t in toks:
        if V.G.layout_of(t) == "RING":
            r = rings.setdefault(t["ln"], dict(ln=t["ln"], pg=t["pg"], loc=t["loc"], w=[], u=[]))
            r["w"].append(t["w"]); r["u"].append(list(t["u"]))
    return rings


def eligible(rings):
    return [r for r in rings.values() if len(r["w"]) >= 5 and r["ln"] not in V.G.EXCLUDED_RINGS]


def full_ring(im, cx, cy, th0, r0, weights, prm, seed, n_perturb=N_PERTURB, n_perm=N_PERM, tall=None, mirror=False):
    """Returns base run (with validity) and the perturbed start indices; stable / locked flags."""
    rng = np.random.default_rng(seed)
    base = V.run_ring(im, cx, cy, th0, r0, weights, prm, n_perm=n_perm, rng=rng, tall=tall, mirror=mirror)
    starts = []
    for _ in range(n_perturb):
        d = rng.uniform(0, 0.015) * r0; a = rng.uniform(0, 2 * np.pi)
        p2 = dict(prm); p2["tau"] = prm["tau"] * rng.uniform(0.85, 1.18)
        bs = rng.uniform(0.85, 1.18)
        try:
            o = V.run_ring(im, cx + d * np.cos(a), cy + d * np.sin(a), th0, r0 + rng.uniform(-4, 4), weights, p2,
                           bin_scale=bs, tall=tall, mirror=mirror)
            starts.append(o["start"])
        except Exception as e:  # a failed perturbed run counts as a disagreement
            starts.append(-1)
    agree = sum(1 for s in starts if s == base["start"])
    base["perturbed_starts"] = starts
    base["n_agree"] = agree
    base["stable"] = bool(agree >= 8)
    base["locked"] = bool(base["stable"] and base.get("valid", True) and np.isfinite(base["cost"]))
    return base
