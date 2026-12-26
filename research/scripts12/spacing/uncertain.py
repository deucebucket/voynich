"""Uncertain-space analysis (Voynich `sa` field): do pairs across an uncertain space
behave like within-word glyph transitions or like certain spaces?"""
import math
from collections import Counter

import numpy as np

from .common import L
from .stats import _mi, encode


def space_arrays(tokens):
    """For each usable same-line adjacency i -> i+1: last unit code, first unit code,
    and whether the space is uncertain.  Also the within-word pair codes."""
    codes, idx = encode(tokens)
    m = L.pair_mask(tokens, 1, within="line")
    ii = np.nonzero(m)[0]
    last = np.array([codes[i][-1] for i in ii])
    first = np.array([codes[i + 1][0] for i in ii])
    unc = np.array([tokens[i].get("sa") == "uncertain" for i in ii])
    wx, wy = [], []
    for c in codes:
        wx.extend(c[:-1])
        wy.extend(c[1:])
    return ii, last, first, unc, np.array(wx), np.array(wy), len(idx)


def matched_mi(tokens, n_seeds=30, seed0=0):
    """MI of (left unit, right unit) across uncertain spaces, and across certain spaces
    and inside words subsampled to the same number of pairs (30 seeded subsamples), so
    the plug-in bias is equal in all three."""
    ii, last, first, unc, wx, wy, k = space_arrays(tokens)
    n = int(unc.sum())
    raw_u, mm_u = _mi(last[unc], first[unc], k)
    cl, cf = last[~unc], first[~unc]
    out = {"n_uncertain": n, "n_certain": int((~unc).sum()), "n_within": len(wx),
           "uncertain_raw": raw_u, "uncertain_mm": mm_u,
           "certain_full_mm": _mi(cl, cf, k)[1], "within_full_mm": _mi(wx, wy, k)[1]}
    rng = np.random.default_rng(seed0)
    cs, ws = [], []
    for _ in range(n_seeds):
        a = rng.choice(len(cl), n, replace=False)
        b = rng.choice(len(wx), n, replace=False)
        cs.append(_mi(cl[a], cf[a], k)[0])
        ws.append(_mi(wx[b], wy[b], k)[0])
    for name, v in (("certain_sub_raw", cs), ("within_sub_raw", ws)):
        out[name + "_mean"] = float(np.mean(v))
        out[name + "_sd"] = float(np.std(v, ddof=1))
        out[name + "_min"], out[name + "_max"] = float(np.min(v)), float(np.max(v))
    return out


def transition_classifier(tokens, n_folds=5, seed=0):
    """Score every pair with log2 P_within(a,b) / P_certain(a,b) (add-0.5 smoothed joint
    bigram tables, 5-fold held out for the two training classes; uncertain pairs are
    never used for training).  Returns the share scored within-like (> 0) per class."""
    ii, last, first, unc, wx, wy, k = space_arrays(tokens)
    rng = np.random.default_rng(seed)
    cl, cf = last[~unc], first[~unc]
    fold_c = rng.integers(0, n_folds, len(cl))
    fold_w = rng.integers(0, n_folds, len(wx))

    def table(x, y):
        t = np.full((k, k), 0.5)
        np.add.at(t, (x, y), 1)
        return np.log2(t / t.sum())
    sc_c, sc_w, sc_u = [], [], np.zeros(int(unc.sum()))
    for f in range(n_folds):
        tw = table(wx[fold_w != f], wy[fold_w != f])
        tc = table(cl[fold_c != f], cf[fold_c != f])
        d = tw - tc
        sc_c.append(d[cl[fold_c == f], cf[fold_c == f]])
        sc_w.append(d[wx[fold_w == f], wy[fold_w == f]])
        sc_u += d[last[unc], first[unc]] / n_folds
    sc_c, sc_w = np.concatenate(sc_c), np.concatenate(sc_w)
    return {"share_within_like": {"within_word_pairs": float((sc_w > 0).mean()),
                                  "certain_spaces": float((sc_c > 0).mean()),
                                  "uncertain_spaces": float((sc_u > 0).mean())},
            "mean_score_bits": {"within_word_pairs": float(sc_w.mean()),
                                "certain_spaces": float(sc_c.mean()),
                                "uncertain_spaces": float(sc_u.mean())}}


def joined_attested(tokens):
    """Share of spaces whose joined form (left word + right word) occurs as a written
    word type of the corpus, for uncertain and certain spaces; plus the token-weighted
    mean count of the joined form."""
    types = Counter(t["w"] for t in tokens)
    m = L.pair_mask(tokens, 1, within="line")
    r = {"uncertain": [0, 0, 0], "certain": [0, 0, 0]}
    for i in np.nonzero(m)[0]:
        key = "uncertain" if tokens[i].get("sa") == "uncertain" else "certain"
        c = types.get(tokens[i]["w"] + tokens[i + 1]["w"], 0)
        r[key][0] += 1
        r[key][1] += c > 0
        r[key][2] += c
    return {f"{k}_share": v[1] / v[0] for k, v in r.items()} | \
           {f"{k}_mean_count": v[2] / v[0] for k, v in r.items()}


def joined_stat(tokens):
    """stat_fn for lib10.null_dist (within_line shuffle moves the words; the `sa` flags
    stay with the positions, so the null is 'any two words of this line at this space')."""
    return joined_attested(tokens)


def pair_counts(tokens):
    """Counter of adjacent same-line word pairs, and how many sit on uncertain spaces."""
    m = L.pair_mask(tokens, 1, within="line")
    c, u = Counter(), Counter()
    for i in np.nonzero(m)[0]:
        p = (tokens[i]["w"], tokens[i + 1]["w"])
        c[p] += 1
        u[p] += tokens[i].get("sa") == "uncertain"
    return c, u


def top_collocations(tokens, n_seeds=30, min_count=8, top=25, seed0=1000):
    """Pairs with count >= min_count ranked by lift over the mean count in n_seeds
    within-line shuffles (lib10.shuffle_tokens)."""
    c, u = pair_counts(tokens)
    keep = [p for p, n in c.items() if n >= min_count]
    null = Counter()
    for s in range(n_seeds):
        cs, _ = pair_counts(L.shuffle_tokens(tokens, "within_line", seed0 + s))
        for p in keep:
            null[p] += cs.get(p, 0)
    types = Counter(t["w"] for t in tokens)
    rows = []
    for p in keep:
        exp = null[p] / n_seeds
        rows.append({"pair": " ".join(p), "count": c[p], "uncertain": u[p],
                     "null_mean": exp, "lift": c[p] / max(exp, 1.0 / n_seeds),
                     "joined_count": types.get(p[0] + p[1], 0)})
    rows.sort(key=lambda r: -r["lift"])
    return {"n_pairs_ge_min": len(keep), "min_count": min_count,
            "uncertain_share_of_top": sum(r["uncertain"] for r in rows[:top]) /
            max(1, sum(r["count"] for r in rows[:top])),
            "top": rows[:top]}
