"""Round 93 test machinery: analysis rows from the catalogue, within-group permutation statistics."""
import collections
import numpy as np
from scipy.stats import rankdata, norm
import common93 as C

GALLOWS_F = ("k", "t", "p", "f", "bench", "split", "composite", "other_gallows")
BAD_Q = ("wrong_place",)


def analysis_rows(cat_rows, require_gallows=True):
    out = []
    for r in cat_rows:
        lab = r.get("lab")
        if not lab or lab.get("Q") in BAD_Q:
            continue
        if require_gallows and lab.get("F") not in GALLOWS_F:
            continue
        out.append(r)
    forms = collections.Counter(r["lab"]["F"] for r in out)
    for r in out:
        f = r["lab"]["F"]
        r["form"] = f if forms[f] >= 5 else "other"
    return out


def tb(v):
    return v is True or v == "true" or v == 1 or v == "yes"


def outcomes(r):
    lab = r["lab"]
    roof = tb(lab.get("R"))
    return dict(
        O1=float(roof),
        O2=(float(lab.get("RL") or 0) if roof else None),
        O3=float(lab.get("LE") not in (None, "none")),
        O4=float(lab.get("AT") not in (None, "none")),
        O5=(float(lab.get("RE") == "curl") if roof else None),
    )


def demean(x, groups):
    x = np.asarray(x, float)
    _, gc = np.unique(np.asarray(groups), return_inverse=True)
    m = np.bincount(gc, weights=x) / np.bincount(gc)
    return x - m[gc]


def corr_within(y, x, groups):
    """correlation of within-group-demeaned ranks (ranks over all rows)"""
    a = demean(rankdata(y), groups)
    b = demean(rankdata(x), groups)
    den = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / den) if den > 0 else 0.0


def perm_within(n_perm, groups, rng):
    """array n_perm x n of permuted indices, permuting within groups (vectorised: sort by group, then by a
    random key; position j of the group-sorted order receives the j-th index of the random order)"""
    g = np.asarray(groups)
    _, gc = np.unique(g, return_inverse=True)
    n = len(g)
    base = np.lexsort((np.arange(n), gc))
    P = np.empty((n_perm, n), dtype=int)
    for k in range(n_perm):
        order = np.lexsort((rng.random(n), gc))
        P[k, base] = order
    return P


def cramer_sum(y, x, strata):
    """sum over strata of n_s * Cramer's V(y, x) / n"""
    y, x, s = np.asarray(y), np.asarray(x), np.asarray(strata)
    tot = 0.0
    for u in np.unique(s):
        m = s == u
        yy, xx = y[m], x[m]
        ys, xs = np.unique(yy), np.unique(xx)
        if len(ys) < 2 or len(xs) < 2:
            continue
        T = np.zeros((len(ys), len(xs)))
        yi = np.searchsorted(ys, yy); xi = np.searchsorted(xs, xx)
        np.add.at(T, (yi, xi), 1)
        n = T.sum()
        E = T.sum(1, keepdims=True) * T.sum(0, keepdims=True) / n
        chi = ((T - E) ** 2 / np.where(E > 0, E, 1)).sum()
        v = np.sqrt(chi / (n * (min(T.shape) - 1)))
        tot += m.sum() * v
    return float(tot / len(s))


def same_word_agreement(y, words, strata, numeric):
    """over pairs sharing stripped word and stratum: share equal (binary) or minus mean |rank diff| (numeric)"""
    y = np.asarray(y, float)
    if numeric:
        y = rankdata(y) / len(y)
    by = collections.defaultdict(list)
    for i, (w, s) in enumerate(zip(words, strata)):
        by[(w, s)].append(i)
    vals = []
    for ii in by.values():
        if len(ii) < 2:
            continue
        for a in range(len(ii)):
            for b in range(a + 1, len(ii)):
                d = abs(y[ii[a]] - y[ii[b]])
                vals.append(-d if numeric else float(d == 0))
    return (float(np.mean(vals)) if vals else float("nan")), len(vals)


def summarize(obs, null, two_sided=False):
    null = np.asarray(null, float)
    null = null[np.isfinite(null)]
    mu, sd = float(null.mean()), float(null.std(ddof=1)) if len(null) > 1 else 0.0
    if two_sided:
        p = (1 + (np.abs(null - mu) >= abs(obs - mu)).sum()) / (len(null) + 1)
    else:
        p = (1 + (null >= obs).sum()) / (len(null) + 1)
    z = (obs - mu) / sd if sd > 0 else None
    return dict(obs=obs, null_mean=mu, null_sd=sd, z=z, ratio=(obs / mu if mu else None), p=float(p), n_perm=len(null))


def p_normal(obs, null, two_sided=False):
    null = np.asarray(null, float)
    mu, sd = null.mean(), null.std(ddof=1)
    if sd <= 0:
        return 1.0
    z = (obs - mu) / sd
    return float(2 * norm.sf(abs(z))) if two_sided else float(norm.sf(z))


def pz(d, two_sided=False):
    """normal-approximation p from a summarize() dict (for simulations with few permutations)"""
    if not d.get("null_sd"):
        return 1.0
    z = (d["obs"] - d["null_mean"]) / d["null_sd"]
    return float(2 * norm.sf(abs(z))) if two_sided else float(norm.sf(z))
