"""Shuffle nulls (>= 30 seeds everywhere; default 1000)."""
import numpy as np
from . import config as C


def within_page_shuffle(groups, n_seeds=1000, seed=C.SEED):
    """groups: list of (flag array, value array) per page.  Statistic: sum over pages of
    sum((flag - mean flag) * (value - mean value)), i.e. do flagged lines carry more ghost than
    the other lines OF THE SAME PAGE.  Null: flags permuted among the lines of each page."""
    rng = np.random.default_rng(seed)
    groups = [(np.asarray(f, float), np.asarray(v, float)) for f, v in groups if len(f) >= 2]
    groups = [(f, v - v.mean()) for f, v in groups if f.std() > 0]
    if not groups:
        return {"n_pages": 0, "n_flagged": 0, "obs": 0.0, "null_mean": 0.0, "null_sd": 0.0, "z": 0.0, "p_upper": 1.0}
    obs = sum(float((f * v).sum()) for f, v in groups)
    null = np.zeros(n_seeds)
    for f, v in groups:
        for k in range(n_seeds):
            null[k] += float((rng.permutation(f) * v).sum())
    sd = float(null.std() + 1e-12)
    return {"n_pages": len(groups), "n_flagged": float(sum(f.sum() for f, _ in groups)),
            "n_lines": int(sum(len(f) for f, _ in groups)), "obs": obs,
            "null_mean": float(null.mean()), "null_sd": sd, "z": (obs - float(null.mean())) / sd,
            "p_upper": float((1 + (null >= obs).sum()) / (1 + n_seeds)), "n_seeds": n_seeds}


def _rank(x):
    x = np.asarray(x, float)
    r = np.empty(len(x))
    o = np.argsort(x, kind="mergesort")
    r[o] = np.arange(len(x))
    for v in np.unique(x):                      # average ties
        m = x == v
        if m.sum() > 1:
            r[m] = r[m].mean()
    return r


def spearman_perm(x, y, n_seeds=1000, seed=C.SEED):
    rng = np.random.default_rng(seed)
    rx, ry = _rank(x), _rank(y)
    rx, ry = rx - rx.mean(), ry - ry.mean()
    den = np.sqrt((rx ** 2).sum() * (ry ** 2).sum()) + 1e-12
    obs = float((rx * ry).sum() / den)
    null = np.array([float((rng.permutation(rx) * ry).sum() / den) for _ in range(n_seeds)])
    return {"n": len(x), "rho": obs, "null_sd": float(null.std()), "z": obs / float(null.std() + 1e-12),
            "p_upper": float((1 + (null >= obs).sum()) / (1 + n_seeds)), "n_seeds": n_seeds}


def subset_mean_perm(values, is_member, n_seeds=10000, seed=C.SEED):
    """Is the mean rank of a small subset (the retouched folios) higher than random subsets?"""
    rng = np.random.default_rng(seed)
    r = _rank(values)
    m = np.asarray(is_member, bool)
    k = int(m.sum())
    if k == 0:
        return {"k": 0}
    obs = float(r[m].mean())
    null = np.array([r[rng.choice(len(r), k, replace=False)].mean() for _ in range(n_seeds)])
    return {"k": k, "n": len(r), "mean_rank_pct": obs / (len(r) - 1), "null_sd": float(null.std()),
            "z": (obs - float(null.mean())) / float(null.std() + 1e-12),
            "p_upper": float((1 + (null >= obs).sum()) / (1 + n_seeds)), "n_seeds": n_seeds}
