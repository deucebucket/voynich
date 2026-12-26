"""Round 116 gold metrics (prereg section 4): one-glyph share, boundary F1, type accuracy; window bootstrap.

A method's output on a window = list of (x0, x1, type) in frame x.  Gold = list of (x0, x1, type) in frame x.
Counted segments: centre inside the labelled span [min gold x0, max gold x1].
"""
import numpy as np

TOL = 0.15      # boundary match tolerance, pitches
MERGE = 0.05    # edges closer than this merge, pitches


def _merge(xs, d):
    xs = sorted(xs)
    out = []
    for x in xs:
        if out and x - out[-1][-1] <= d:
            out[-1].append(x)
        else:
            out.append([x])
    return [float(np.mean(g)) for g in out]


def _match(a, b, tol):
    pairs = sorted((abs(x - y), i, j) for i, x in enumerate(a) for j, y in enumerate(b) if abs(x - y) <= tol)
    ua, ub, n = set(), set(), 0
    for _, i, j in pairs:
        if i not in ua and j not in ub:
            ua.add(i); ub.add(j); n += 1
    return n


def ov(a0, a1, b0, b1):
    return max(0.0, min(a1, b1) - max(a0, b0))


def window_counts(segs, gold, p):
    """per-window counts: dict(tp, npred, ngold, one, nseg, tok, tn, ...)."""
    if not gold:
        return None
    s0 = min(g[0] for g in gold)
    s1 = max(g[1] for g in gold)
    S = [s for s in segs if s0 <= (s[0] + s[1]) / 2 <= s1 and s[1] > s[0]]
    gb = _merge([g[0] for g in gold] + [g[1] for g in gold], MERGE * p)
    sb = _merge([s[0] for s in S] + [s[1] for s in S], MERGE * p)
    tp = _match(sb, gb, TOL * p)
    one = 0
    tok = tn = 0
    for s in S:
        ws = s[1] - s[0]
        hit = None
        bad = False
        for gi, g in enumerate(gold):
            wg = max(g[1] - g[0], 1e-6)
            o = ov(s[0], s[1], g[0], g[1])
            if o >= 0.7 * wg and o >= 0.5 * ws and hit is None:
                hit = gi
            elif o >= 0.3 * wg:
                bad = True
        if hit is not None:
            # a second glyph with >= 0.3 of itself inside disqualifies
            others = [g for gi, g in enumerate(gold) if gi != hit and ov(s[0], s[1], g[0], g[1]) >= 0.3 * max(g[1] - g[0], 1e-6)]
            if not others:
                one += 1
                gt = gold[hit][2]
                if gt not in (None, "?", "other") and len(s) > 2 and s[2] is not None:
                    tn += 1
                    tok += int(s[2] == gt)
        _ = bad
    return dict(tp=tp, npred=len(sb), ngold=len(gb), one=one, nseg=len(S), tok=tok, tn=tn, nglyph=len(gold))


def summarize(counts):
    c = {k: sum(x[k] for x in counts) for k in counts[0]}
    P = c["tp"] / max(1, c["npred"])
    R = c["tp"] / max(1, c["ngold"])
    F = 2 * P * R / max(1e-9, P + R)
    return dict(F1=F, P=P, R=R, one=c["one"] / max(1, c["nseg"]), type_acc=c["tok"] / max(1, c["tn"]) if c["tn"] else None,
                nseg=c["nseg"], ngold_b=c["ngold"], nglyph=c["nglyph"], type_n=c["tn"])


def bootstrap(counts_by_method, B=2000, seed=116116):
    """window-cluster bootstrap; counts_by_method: {m: [per-window counts]} (same window order).
    Returns {m: {metric: [lo, hi]}} and paired differences vs every other method for F1 and one."""
    rng = np.random.default_rng(seed)
    ms = list(counts_by_method)
    n = len(counts_by_method[ms[0]])
    keys = ["tp", "npred", "ngold", "one", "nseg", "tok", "tn"]
    arr = {m: np.array([[c[k] for k in keys] for c in counts_by_method[m]], float) for m in ms}
    draws = {m: {"F1": [], "one": [], "type_acc": []} for m in ms}
    for _ in range(B):
        idx = rng.integers(0, n, n)
        for m in ms:
            s = arr[m][idx].sum(0)
            P = s[0] / max(1, s[1]); R = s[0] / max(1, s[2])
            draws[m]["F1"].append(2 * P * R / max(1e-9, P + R))
            draws[m]["one"].append(s[3] / max(1, s[4]))
            draws[m]["type_acc"].append(s[5] / s[6] if s[6] else np.nan)
    ci = {m: {k: [float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))] for k, v in d.items()}
          for m, d in draws.items()}
    diffs = {}
    for a in ms:
        for b in ms:
            if a < b:
                for k in ("F1", "one"):
                    dd = np.array(draws[a][k]) - np.array(draws[b][k])
                    diffs[f"{a}-{b}:{k}"] = [float(np.percentile(dd, 2.5)), float(np.percentile(dd, 97.5))]
    return ci, diffs
