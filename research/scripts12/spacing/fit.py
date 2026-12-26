"""Bands, detection and joint distance (criteria in spacing/criteria.py)."""
import numpy as np

from .criteria import BAND, DETECT_Z


def band(v):
    return float(np.percentile(v, BAND[0])), float(np.percentile(v, BAND[1]))


def detects(base, trans):
    """Criterion 'detect' for one statistic on one language."""
    b, t = np.asarray(base, float), np.asarray(trans, float)
    (bl, bh), (tl, th) = band(b), band(t)
    pooled = np.sqrt((b.var(ddof=1) + t.var(ddof=1)) / 2)
    z = abs(t.mean() - b.mean()) / pooled if pooled > 1e-12 else (np.inf if abs(t.mean() - b.mean()) > 1e-12 else 0.0)
    return bool((tl > bh or th < bl) and z > DETECT_Z), float(z)


def reference(grid_none, stats, langs):
    """Per-language means and the pooled scale s_k (sd over all untransformed samples)."""
    mu = {l: {k: float(np.mean(grid_none[l][k])) for k in stats} for l in langs}
    sd = {k: float(np.std(np.concatenate([grid_none[l][k] for l in langs]), ddof=1)) for k in stats}
    return mu, sd


def distance(x, mu, sd, stats):
    return float(np.sqrt(np.mean([((x[k] - mu[k]) / sd[k]) ** 2 for k in stats])))


def nearest_language(x, mu, sd, stats, exclude=()):
    d = {l: distance(x, mu[l], sd, stats) for l in mu if l not in exclude}
    best = min(d, key=d.get)
    return d[best], best
