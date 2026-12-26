"""Hit scoring, landing classes and the two pre-registered nulls.  Works on plain records
(dicts) so that real paragraphs and synthetic controls go through the same code."""
import numpy as np
from . import config as C


def usable(recs, need_stroke=True, tiers=("count",), max_noise=C.MAX_NOISE):
    """Records that enter the primary test (criteria.json: population, as tightened by
    criteria_amendment_1.json): mapping tier 'count', a traced stroke, a clean zone."""
    out = []
    for r in recs:
        if not (r.get("seg_ok") and r.get("tier") in tiers and r.get("n_valid", 0) >= 2 and "g2" in r):
            continue
        if need_stroke and not r.get("stroke"):
            continue
        if need_stroke and max_noise is not None and r["stroke"].get("noise", 0) > max_noise:
            continue
        out.append(r)
    return out


def view(r):
    """The few numbers the tests need, from one record."""
    st = r["stroke"]
    nv = r["n_valid"]
    line_end = max(r["geo"]["x1"], r["blobs"][-1][1])
    return dict(leg=st["leg"], xr=st["xr"], p=r["p"], L=(st["xr"] - st["leg"]) / r["p"], g2=tuple(r["g2"]),
                blobs=r["blobs"][:nv], glyphs=r["glyphs"][:nv], line_end=line_end, nv=nv,
                firsts=[tuple(r["g2"])] + [tuple(g[0]) for g in r["glyphs"][2:nv]])


def is_hit(x, g2, tol=C.TOL_PX):
    return (g2[0] - tol) <= x <= (g2[1] + tol)


def landing(v, x, tol=C.TOL_PX):
    """Where an endpoint x lies on the line (classes are mutually exclusive, checked in this order)."""
    if is_hit(x, v["g2"], tol):
        return "next word: first glyph"
    for k, f in enumerate(v["firsts"][1:], start=3):
        if is_hit(x, f, tol):
            return "later word: first glyph"
    b = v["blobs"]
    if x < b[0][0]:
        return "left of the gallows word"
    for k, (a, e) in enumerate(b):
        if a <= x < e:
            gl = v["glyphs"][k]
            j = next((i for i, (ga, gb) in enumerate(gl) if x < gb), len(gl) - 1)
            if k == 0:
                return "gallows word: last glyph" if j == len(gl) - 1 else "gallows word: inner glyph"
            return ("next word" if k == 1 else "later word") + (": last glyph" if j == len(gl) - 1 else ": inner glyph")
        if k + 1 < len(b) and e <= x < b[k + 1][0]:
            return "gap after the gallows word" if k == 0 else "later gap"
    return "beyond the checked words"


def null_a(views, n=C.N_PERM, seed=C.SEED, tol=C.TOL_PX):
    """Endpoint uniform between leg + shortest observed length and the end of the line.
    Returns (hit counts per draw, expected hit rate)."""
    rng = np.random.default_rng(seed)
    lmin = min(v["L"] for v in views)
    counts = np.zeros(n, int)
    exp = 0.0
    for v in views:
        lo = v["leg"] + lmin * v["p"]
        hi = max(lo + 1.0, v["line_end"])
        u = rng.uniform(lo, hi, n)
        h = (u >= v["g2"][0] - tol) & (u <= v["g2"][1] + tol)
        counts += h
        exp += max(0.0, min(hi, v["g2"][1] + tol) - max(lo, v["g2"][0] - tol)) / (hi - lo)
    return counts, exp / len(views)


def null_b(views, n=C.N_PERM, seed=C.SEED + 1, tol=C.TOL_PX, strata=None, score=None):
    """Lengths (in line heights) swapped between paragraphs, re-applied from each one's own leg.
    strata: optional list of labels; swaps then stay inside a label.  score: optional
    function(view, x) -> bool replacing the primary hit rule.  Returns hit counts per permutation."""
    rng = np.random.default_rng(seed)
    L = np.array([v["L"] for v in views])
    leg = np.array([v["leg"] for v in views], float)
    p = np.array([v["p"] for v in views], float)
    groups = [np.arange(len(views))] if strata is None else [
        np.array([i for i, s in enumerate(strata) if s == u]) for u in sorted(set(map(str, strata)))]
    strata = None if strata is None else list(map(str, strata))
    if strata is not None:
        groups = [np.array([i for i, s in enumerate(strata) if s == u]) for u in sorted(set(strata))]
    counts = np.zeros(n, int)
    for t in range(n):
        perm = np.arange(len(views))
        for gidx in groups:
            perm[gidx] = rng.permutation(gidx)
        x = leg + L[perm] * p
        if score is None:
            counts[t] = sum(is_hit(x[i], views[i]["g2"], tol) for i in range(len(views)))
        else:
            counts[t] = sum(bool(score(views[i], x[i])) for i in range(len(views)))
    return counts


def p_upper(obs, null):
    null = np.asarray(null)
    return float((1 + (null >= obs).sum()) / (1 + len(null)))


def summarise(views, n=C.N_PERM, tol=C.TOL_PX, strata=None, seed=C.SEED):
    """Observed hit rate against both nulls."""
    if not views:
        return dict(n=0)
    obs = sum(is_hit(v["xr"], v["g2"], tol) for v in views)
    a, exp_a = null_a(views, n, seed, tol)
    b = null_b(views, n, seed + 1, tol, strata)
    return dict(n=len(views), hits=int(obs), hit_rate=obs / len(views), tol_px=tol,
                null_a_rate=float(a.mean() / len(views)), null_a_expected=float(exp_a), p_a=p_upper(obs, a),
                null_b_rate=float(b.mean() / len(views)), p_b=p_upper(obs, b),
                null_a_95=[float(np.percentile(a, 2.5) / len(views)), float(np.percentile(a, 97.5) / len(views))],
                null_b_95=[float(np.percentile(b, 2.5) / len(views)), float(np.percentile(b, 97.5) / len(views))])


def verdict(s):
    if s.get("n", 0) == 0:
        return "NO DATA"
    if s["p_a"] < C.ALPHA and s["p_b"] < C.ALPHA:
        return "PASS"
    if s["p_a"] >= 0.05 or s["p_b"] >= 0.05:
        return "FAIL"
    return "INCONCLUSIVE"
