"""Summaries and the statistics named in METHOD23.md."""
import math
import numpy as np

T975 = {5: 2.776, 10: 2.262, 20: 2.093, 30: 2.045, 40: 2.023, 60: 2.001}


def ari(a, b):
    """Adjusted Rand index of two labelings."""
    a, b = np.asarray(a), np.asarray(b)
    n = len(a)
    if n < 2:
        return float("nan")
    _, ai = np.unique(a, return_inverse=True)
    _, bi = np.unique(b, return_inverse=True)
    C = np.zeros((ai.max() + 1, bi.max() + 1))
    np.add.at(C, (ai, bi), 1)
    c2 = lambda x: x * (x - 1) / 2
    s, sa, sb, tot = c2(C).sum(), c2(C.sum(1)).sum(), c2(C.sum(0)).sum(), c2(n)
    exp = sa * sb / tot
    den = (sa + sb) / 2 - exp
    return float((s - exp) / den) if den > 0 else 0.0


def msd(x):
    x = np.asarray([v for v in x if v is not None and not math.isnan(v)], dtype=float)
    if len(x) == 0:
        return {"mean": None, "sd": None, "n": 0}
    return {"mean": float(x.mean()), "sd": float(x.std(ddof=1)) if len(x) > 1 else 0.0, "n": int(len(x))}


def z_pooled(real, null):
    """(mean_real - mean_null) / sqrt(sd_real^2 + sd_null^2)."""
    r, q = msd(real), msd(null)
    if not r["n"] or not q["n"]:
        return None
    den = math.sqrt(r["sd"] ** 2 + q["sd"] ** 2)
    diff = r["mean"] - q["mean"]
    return float(diff / den) if den > 0 else (0.0 if diff == 0 else math.copysign(float("inf"), diff))


def paired_ci(x, y):
    """95% t-interval of mean(x - y) for seed-paired lists."""
    d = np.asarray(x, dtype=float) - np.asarray(y, dtype=float)
    d = d[~np.isnan(d)]
    n = len(d)
    if n < 2:
        return None
    t = T975[min(T975, key=lambda k: abs(k - n))] if n not in T975 else T975[n]
    h = t * d.std(ddof=1) / math.sqrt(n)
    return {"mean": float(d.mean()), "lo": float(d.mean() - h), "hi": float(d.mean() + h), "n": int(n)}


def saturated(real_mean, null_mean):
    return (real_mean > 0.98 and null_mean > 0.98) or (real_mean < 0.02 and null_mean < 0.02)
