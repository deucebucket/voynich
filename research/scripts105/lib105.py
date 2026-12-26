#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 105 shared code (prereg scripts105/PREREG105_INK_REPLICATION.md).

Ink instrument (identical for the Voynich and for every image control):
  1. strokes of one written line (stroketrace centrelines with widths; Voynich: the per-page book run,
     results96/stroketrace/pages; controls: tools.stroketrace run on the line image),
  2. densified to 1 px steps, put in the page's deskewed frame,
  3. a local line centre (median y per 150 px window, smoothed) and an x-height core band from the
     row profile of the ink (rows holding >= CORE_FRAC of the peak density, contiguous around the peak),
  4. horizontal projection of the ink inside the core band -> maximal ink runs ("pieces") and the blank
     runs between them ("gaps"),
  5. a space-blind monotone alignment of the line's written units (word spaces removed) to the pieces,
     by piece widths only (gaps never enter it), solved by forward-backward; for every junction between
     two units: P(at the boundary after piece k), expected gap, MAP posterior.
G = gap in px / (line scale s x median unit width), s = sum(piece widths) / sum(expected unit widths).

Nothing here reads a gap width before the alignment is finished, and nothing reads a word space at all
except the label attached to a junction afterwards.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "2")
import collections
import json
import math
import pathlib
import random
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE / "scripts10"))
sys.path.insert(0, str(BASE))
import lib10 as L  # noqa: E402

MAIN = main_root()
ST_PAGES = MAIN / "results96" / "stroketrace" / "pages"
RES = BASE / "results105"
DATA = BASE / "data105"
SEED = 20261122
N_NULL = 30
N_SPLITS = 10
CORE_FRAC = 0.40
MIN_PIECE_PX = 2          # pieces narrower than this with tiny ink are specks
SIGMA = 0.30              # sd of log(piece width / expected width) in the alignment
FONT = BASE / "results95" / "font_v3" / "fonts"
SPLIT = {"qo": ["q", "o"], "pch": ["p", "ch"], "tch": ["t", "ch"], "fch": ["f", "ch"], "dch": ["d", "ch"],
         "sch": ["s", "ch"]}
# alignment moves (units, pieces) and prior penalties (nats); re-estimated by EM (space-blind)
MOVES = [(1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (1, 2), (1, 3), (0, 1), (1, 0)]
PEN0 = {(1, 1): 0.0, (2, 1): 0.7, (3, 1): 1.6, (4, 1): 2.6, (5, 1): 3.6, (1, 2): 1.0, (1, 3): 2.2,
        (0, 1): 3.0, (1, 0): 3.0}


def jdump(obj, path):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


def written(units):
    out = []
    for u in units:
        out += SPLIT.get(u, [u])
    return out


# ------------------------------------------------------------------ font v3 widths
_FW = {}


def font_widths(hand):
    """Advance widths (em/1000) of the font v3 family for this hand (unified for hands without a family)."""
    key = str(hand) if str(hand) in ("1", "2", "3", "5") else ""
    if key in _FW:
        return _FW[key]
    from fontTools.ttLib import TTFont
    fam = f"VoynichWorkshop-Hand{key}" if key else "VoynichWorkshop"
    f = TTFont(str(FONT / fam / f"{fam}.ttf"))
    cmap, hm = f.getBestCmap(), f["hmtx"]
    w = {}
    for ch in "abcdefghiklmnopqrstuvxyz":
        g = cmap.get(ord(ch))
        if g:
            w[ch] = hm[g][0] / 1000.0
    for lig in ("ch", "sh", "cth", "ckh", "cph", "cfh"):
        w[lig] = hm[f"lig_{lig}"][0] / 1000.0
    w["@"] = float(np.median(list(w.values())))
    _FW[key] = w
    return w


def unit_width(u, W):
    if u in W:
        return W[u]
    if u.startswith("@") or len(u) != 1:
        return W.get("@", 0.5)
    return W.get(u, 0.5)


# ------------------------------------------------------------------ ink of one line
def densify(pts, w, step=1.0):
    pts = np.asarray(pts, float)
    w = np.asarray(w, float)
    if len(pts) == 1:
        return pts, w
    out, ow = [], []
    for a, b, wa, wb in zip(pts[:-1], pts[1:], w[:-1], w[1:]):
        n = max(1, int(math.ceil(np.hypot(*(b - a)) / step)))
        t = np.arange(n) / n
        out.append(a[None] + t[:, None] * (b - a)[None])
        ow.append(wa + t * (wb - wa))
    out.append(pts[-1:])
    ow.append(w[-1:])
    return np.concatenate(out), np.concatenate(ow)


def to_frame(xy, theta, ty):
    c, s = math.cos(theta), math.sin(theta)
    return np.stack([xy[:, 0] * c + xy[:, 1] * s, -xy[:, 0] * s + xy[:, 1] * c + ty], 1)


def core_pieces(P, Wd, cy0, pitch, x_lo=None, x_hi=None):
    """P: (N,2) deskewed points of one line's strokes, Wd widths. Returns dict with pieces [(x0,x1)],
    gaps (px), core half-heights, or None.  Local centre per 150 px window; core from the row profile."""
    if len(P) < 20:
        return None
    m = np.abs(P[:, 1] - cy0) <= 0.5 * pitch
    if x_lo is not None:
        m &= (P[:, 0] >= x_lo) & (P[:, 0] <= x_hi)
    P, Wd = P[m], Wd[m]
    if len(P) < 20:
        return None
    xs = P[:, 0]
    edges = np.arange(xs.min(), xs.max() + 150.0, 150.0)
    rx, ry = [], []
    for a, b in zip(edges[:-1], edges[1:]):
        q = P[(xs >= a) & (xs < b), 1]
        rx.append(0.5 * (a + b))
        ry.append(float(np.median(q)) if len(q) >= 30 else np.nan)
    ry = np.array(ry)
    if not np.isfinite(ry).any():
        return None
    ok = np.isfinite(ry)
    ry = np.interp(rx, np.array(rx)[ok], ry[ok])
    if len(ry) >= 3:
        ry = np.convolve(np.pad(ry, 1, mode="edge"), np.ones(3) / 3, "valid")
    yrel = P[:, 1] - np.interp(xs, rx, ry)
    # row profile (1 px bins, weighted by width)
    half = int(0.5 * pitch)
    bins = np.arange(-half, half + 2)
    h, _ = np.histogram(yrel, bins=bins, weights=Wd)
    if len(h) >= 3:
        h = np.convolve(np.pad(h, 1, mode="edge"), np.ones(3) / 3, "valid")
    pk = int(np.argmax(h))
    thr = CORE_FRAC * h[pk]
    lo = pk
    while lo > 0 and h[lo - 1] >= thr:
        lo -= 1
    hi = pk
    while hi < len(h) - 1 and h[hi + 1] >= thr:
        hi += 1
    top, bot = bins[lo], bins[hi + 1]
    xh = float(bot - top)
    inside = (yrel >= top) & (yrel <= bot)
    if inside.sum() < 10:
        return None
    x = xs[inside]
    w = Wd[inside]
    a0 = np.floor(x - w / 2).astype(int)
    a1 = np.ceil(x + w / 2).astype(int)
    off = int(a0.min())
    n = int(a1.max()) - off + 2
    cov = np.zeros(n + 1, int)
    np.add.at(cov, a0 - off, 1)
    np.add.at(cov, a1 - off, -1)
    occ = np.cumsum(cov)[:n] > 0
    runs = []
    i = 0
    while i < n:
        if occ[i]:
            j = i
            while j + 1 < n and occ[j + 1]:
                j += 1
            runs.append([i + off, j + 1 + off])
            i = j + 1
        else:
            i += 1
    # merge sub-pixel splits, drop specks (narrow and holding few points)
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < 1:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    keep = []
    for r in merged:
        npts = int(((x >= r[0]) & (x <= r[1])).sum())
        if r[1] - r[0] < MIN_PIECE_PX and npts < 4:
            continue
        keep.append(r)
    if not keep:
        return None
    pieces = [(float(a), float(b)) for a, b in keep]
    gaps = [pieces[k + 1][0] - pieces[k][1] for k in range(len(pieces) - 1)]
    return {"pieces": pieces, "gaps": gaps, "xh": xh, "core": [float(top), float(bot)],
            "centre": [rx, [float(v) for v in ry]]}


# ------------------------------------------------------------------ alignment (space-blind)
def _emit_vec(cpw, cew, s, i0, i1, dk, m, ls2):
    """Emission log-score for moving from (i0, k-dk) to (i1, k), as a vector over k = 0..m."""
    k = np.arange(m + 1)
    out = np.full(m + 1, -np.inf)
    ok = k - dk >= 0
    a = np.zeros(m + 1)
    a[ok] = cpw[k[ok]] - cpw[k[ok] - dk]
    if i1 == i0:                                  # spurious piece: should be small
        out[ok] = -0.5 * (a[ok] / (s * 0.35)) ** 2
        return out
    if dk == 0:                                   # unit without ink
        out[:] = 0.0
        return out
    e = s * (cew[i1] - cew[i0])
    out[ok] = -(np.log(np.maximum(a[ok], 0.5) / max(e, 1e-6)) ** 2) / ls2
    return out


def align(pw, ew, pen, sigma=SIGMA):
    """pw: piece widths (px), ew: expected unit widths.  Forward-backward over monotone groupings
    (moves in MOVES).  Returns dict: post[j] = {k: P(junction after unit j coincides with the boundary
    after piece k)}, j = 1..n-1; expected move counts; 1:1 width samples; logZ; scale s."""
    m, n = len(pw), len(ew)
    if m == 0 or n == 0:
        return None
    s = sum(pw) / max(sum(ew), 1e-9)
    cpw = np.concatenate([[0.0], np.cumsum(pw)])
    cew = np.concatenate([[0.0], np.cumsum(ew)])
    ls2 = 2 * sigma * sigma
    NEG = -np.inf
    lp = {mv: -pen[mv] for mv in MOVES}
    vmoves = [mv for mv in MOVES if mv[0] > 0]
    E = {}

    def em(i0, i1, dk):
        key = (i0, i1, dk)
        v = E.get(key)
        if v is None:
            v = _emit_vec(cpw, cew, s, i0, i1, dk, m, ls2)
            E[key] = v
        return v
    A = np.full((n + 1, m + 1), NEG)
    for i in range(n + 1):
        row = np.full(m + 1, NEG)
        if i == 0:
            row[0] = 0.0
        for (di, dk) in vmoves:
            i0 = i - di
            if i0 < 0:
                continue
            prev = np.full(m + 1, NEG)
            if dk == 0:
                prev = A[i0].copy()
            else:
                prev[dk:] = A[i0, :m + 1 - dk]
            row = np.logaddexp(row, prev + lp[(di, dk)] + em(i0, i, dk))
        e01 = em(i, i, 1)
        for k in range(1, m + 1):              # (0, 1): extra piece inside the same unit row
            row[k] = np.logaddexp(row[k], row[k - 1] + lp[(0, 1)] + e01[k])
        A[i] = row
    Z = A[n, m]
    if not np.isfinite(Z):
        return None
    B = np.full((n + 1, m + 1), NEG)
    for i in range(n, -1, -1):
        row = np.full(m + 1, NEG)
        if i == n:
            row[m] = 0.0
        for (di, dk) in vmoves:
            i1 = i + di
            if i1 > n:
                continue
            ev = em(i, i1, dk)                   # indexed by destination k1
            nxt = np.full(m + 1, NEG)
            if dk == 0:
                nxt = B[i1] + ev
            else:
                nxt[:m + 1 - dk] = (B[i1] + ev)[dk:]
            row = np.logaddexp(row, nxt + lp[(di, dk)])
        e01 = em(i, i, 1)
        for k in range(m - 1, -1, -1):
            row[k] = np.logaddexp(row[k], row[k + 1] + lp[(0, 1)] + e01[k + 1])
        B[i] = row
    PST = A + B - Z
    post = {}
    for j in range(1, n):
        v = PST[j]
        ks = np.where(v > -12)[0]
        post[j] = {int(k): float(np.exp(v[k])) for k in ks}
    mvc = collections.Counter()
    one = []
    for (di, dk) in MOVES:
        for i in range(n + 1 - di):
            i1 = i + di
            ev = em(i, i1, dk)
            if dk == 0:
                v = A[i] + lp[(di, dk)] + ev + B[i1] - Z
            else:
                v = np.full(m + 1, NEG)
                v[dk:] = A[i, :m + 1 - dk] + lp[(di, dk)] + ev[dk:] + B[i1, dk:]
                v = v - Z
            pr = np.exp(v[np.isfinite(v)])
            mvc[(di, dk)] += float(pr.sum())
            if (di, dk) == (1, 1):
                for k1 in np.where(np.exp(np.where(np.isfinite(v), v, -50)) > 0.5)[0]:
                    one.append((i, float(pw[k1 - 1] / s), float(np.exp(v[k1]))))
    return {"post": post, "logZ": float(Z), "s": float(s), "moves": mvc, "one": one}


def junction_values(res, gaps, n_units):
    """Per junction j=1..n-1: expected gap (px; 0 inside a piece or at a line-end boundary),
    P(at an interior piece boundary), MAP state and its posterior."""
    m = len(gaps) + 1
    out = []
    for j in range(1, n_units):
        d = res["post"].get(j, {})
        eg, pb = 0.0, 0.0
        best_k, best_p = None, 0.0
        for k, p in d.items():
            if 1 <= k <= m - 1:
                eg += p * gaps[k - 1]
                pb += p
            if p > best_p:
                best_k, best_p = k, p
        p_in = max(0.0, 1.0 - sum(d.values()))
        if p_in > best_p:
            best_k, best_p = "in", p_in
        g_map = gaps[best_k - 1] if isinstance(best_k, int) and 1 <= best_k <= m - 1 else 0.0
        out.append({"eg": eg, "pb": pb, "map": best_k, "pmap": best_p, "g_map": g_map})
    return out


# ------------------------------------------------------------------ statistics (round 81 definitions)
def auc(pos, neg):
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    if len(pos) == 0 or len(neg) == 0:
        return None
    allv = np.concatenate([pos, neg])
    from scipy.stats import rankdata
    r = rankdata(allv)
    rp = r[:len(pos)].sum()
    return float((rp - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def f1(pred, true):
    pred, true = np.asarray(pred, bool), np.asarray(true, bool)
    tp = (pred & true).sum()
    p = tp / max(pred.sum(), 1)
    r = tp / max(true.sum(), 1)
    return float(2 * p * r / (p + r)) if p + r > 0 else 0.0


def best_threshold(g, y):
    g, y = np.asarray(g, float), np.asarray(y, bool)
    cand = np.unique(np.quantile(g, np.linspace(0.02, 0.98, 193)))
    best = (-1, None)
    for t in cand:
        sc = f1(g > t, y)
        if sc > best[0]:
            best = (sc, float(t))
    return best[1], best[0]


def nullstat(real, vals):
    vals = np.asarray([v for v in vals if v is not None], float)
    mu, sd = float(vals.mean()), float(vals.std(ddof=1))
    return dict(real=real, null_mean=mu, null_sd=sd, z=(real - mu) / sd if sd > 0 else None,
                ratio=real / mu if mu else None, n_seeds=len(vals))


def gmm_fit(x, seed=SEED):
    from sklearn.mixture import GaussianMixture
    x = np.clip(np.asarray(x, float), -1, 6).reshape(-1, 1)
    g1 = GaussianMixture(1, random_state=seed).fit(x)
    g2 = GaussianMixture(2, n_init=10, random_state=seed).fit(x)
    mu = g2.means_.ravel()
    sd = np.sqrt(g2.covariances_.ravel())
    w = g2.weights_.ravel()
    o = mu.argsort()
    mu, sd, w = mu[o], sd[o], w[o]
    grid = np.linspace(mu[0], mu[1], 2001)
    pdf = lambda k: w[k] * np.exp(-0.5 * ((grid - mu[k]) / sd[k]) ** 2) / sd[k]  # noqa: E731
    diff = pdf(0) - pdf(1)
    idx = np.where(np.diff(np.sign(diff)) != 0)[0]
    theta = float(grid[idx[0]]) if len(idx) else float((mu[0] + mu[1]) / 2)
    return dict(n=int(len(x)), dbic_per_1000=float((g1.bic(x) - g2.bic(x)) / len(x) * 1000),
                means=mu.tolist(), sds=sd.tolist(), weights=w.tolist(),
                ashman_d=float(math.sqrt(2) * abs(mu[1] - mu[0]) / math.sqrt(sd[0] ** 2 + sd[1] ** 2)),
                theta_gmm=theta)


def q4_f1(recs, key="g", seeds=N_SPLITS, seed=SEED):
    """Round 81 Q4: ink F1 with threshold fitted on half the pages; one-glyph rule (K43) against the
    transcription and against ink boundaries."""
    recs = [r for r in recs if r["lab"] in ("S", "U", "N")]
    pages = sorted({r["page"] for r in recs})
    out = collections.defaultdict(list)
    thetas = []
    if len(pages) < 2:
        return None
    for s_ in range(seeds):
        rng = random.Random(seed + s_)
        pp = pages[:]
        rng.shuffle(pp)
        half = set(pp[:len(pp) // 2])
        for d in (0, 1):
            tr = [r for r in recs if (r["page"] in half) != bool(d)]
            te = [r for r in recs if (r["page"] in half) == bool(d)]
            if not tr or not te:
                continue
            gt = np.array([r[key] for r in tr])
            yt = np.array([r["lab"] != "N" for r in tr])
            th, _ = best_threshold(gt, yt)
            thetas.append(th)
            ge = np.array([r[key] for r in te])
            ye = np.array([r["lab"] != "N" for r in te])
            out["ink_f1"].append(f1(ge > th, ye))
            inkt = gt > th
            c, bt, bi = collections.Counter(), collections.Counter(), collections.Counter()
            for r, yb, ib in zip(tr, yt, inkt):
                c[r["left"]] += 1
                bt[r["left"]] += yb
                bi[r["left"]] += ib
            rt = {u for u in c if bt[u] / c[u] > 0.5}
            ri = {u for u in c if bi[u] / c[u] > 0.5}
            out["onegly_trans_f1"].append(f1([r["left"] in rt for r in te], ye))
            out["onegly_ink_f1"].append(f1([r["left"] in ri for r in te], ge > th))
    res = {k: dict(mean=float(np.mean(v)), sd=float(np.std(v, ddof=1)) if len(v) > 1 else 0.0, n_fits=len(v))
           for k, v in out.items()}
    res["theta_median"] = float(np.median(thetas))
    return res


def neg_controls(recs, key="g", seeds=N_NULL, seed=SEED):
    """Labels permuted within line; fake boundaries at random word-internal positions (round 81)."""
    recs = [r for r in recs if r["lab"] in ("S", "U", "N")]
    byline = collections.defaultdict(list)
    for r in recs:
        byline[r["key"]].append(r)
    real = auc([r[key] for r in recs if r["lab"] == "S"], [r[key] for r in recs if r["lab"] == "N"])
    perm, fake = [], []
    for s_ in range(seeds):
        rng = random.Random(seed + 100 + s_)
        pS, pN, fS, fN = [], [], [], []
        for _, rs in byline.items():
            labs = [r["lab"] for r in rs]
            rng.shuffle(labs)
            for r, lb in zip(rs, labs):
                if lb == "S":
                    pS.append(r[key])
                elif lb == "N":
                    pN.append(r[key])
            ns = sum(r["lab"] == "S" for r in rs)
            nn = [r for r in rs if r["lab"] == "N"]
            k = min(ns, len(nn) // 2)
            pick = set(rng.sample(range(len(nn)), k)) if k else set()
            for i, r in enumerate(nn):
                (fS if i in pick else fN).append(r[key])
        perm.append(auc(pS, pN))
        fake.append(auc(fS, fN))
    return dict(auc_S_vs_N=real, label_permuted=nullstat(real, perm),
                fake_internal_boundaries=dict(mean=float(np.mean(fake)), sd=float(np.std(fake, ddof=1)),
                                              n_seeds=seeds))


# ------------------------------------------------------------------ rows rebuilt from the trace
STRIP = 160.0


def page_points(strokes, max_len_pitch=6.0, pitch=60.0):
    """Densified points (x, y, w, stroke index) of all short strokes (text or other) of a page."""
    P, W, I = [], [], []
    for i, s in enumerate(strokes):
        if s["length"] > max_len_pitch * pitch or len(s["pts"]) < 1:
            continue
        p, w = densify(s["pts"], s["w"])
        P.append(p)
        W.append(w)
        I.append(np.full(len(p), i))
    if not P:
        return np.zeros((0, 2)), np.zeros(0), np.zeros(0, int)
    return np.concatenate(P), np.concatenate(W), np.concatenate(I)


def estimate_pitch(P, W, lo=30, hi=140, prior=None):
    """Text-row pitch from the autocorrelation of the y-profile in vertical strips (median over strips)."""
    out = []
    x0, x1 = np.percentile(P[:, 0], [5, 95])
    for a in np.arange(x0, x1, 300.0):
        m = (P[:, 0] >= a) & (P[:, 0] < a + 300)
        if m.sum() < 500:
            continue
        y = P[m, 1]
        h, _ = np.histogram(y, bins=np.arange(y.min(), y.max() + 2), weights=W[m])
        h = h - h.mean()
        ac = np.correlate(h, h, "full")[len(h) - 1:]
        if len(ac) <= hi:
            continue
        if prior:
            lo, hi = int(0.75 * prior), int(1.3 * prior) + 1
            if len(ac) <= hi:
                continue
        seg = ac[lo:hi]
        k = int(np.argmax(seg)) + lo
        if seg.max() > 0:
            out.append(k)
    return float(np.median(out)) if out else (float(prior) if prior else 60.0)


def find_rows(P, W, pitch, x_range=None):
    """Row tracks: per vertical strip, peaks of the smoothed y-profile; peaks linked across strips.
    Returns list of rows: dict(rx, ry) (centre y at strip centres), sorted top to bottom."""
    if x_range is None:
        x_range = np.percentile(P[:, 0], [0.5, 99.5])
    sig = pitch / 6.0
    ker = np.exp(-0.5 * (np.arange(-3 * sig, 3 * sig + 1) / sig) ** 2)
    strips = np.arange(x_range[0], x_range[1], STRIP)
    peaks = []
    ymin, ymax = P[:, 1].min(), P[:, 1].max()
    bins = np.arange(ymin - 3 * sig, ymax + 3 * sig + 2)
    for a in strips:
        m = (P[:, 0] >= a) & (P[:, 0] < a + STRIP)
        if m.sum() < 30:
            peaks.append([])
            continue
        h, _ = np.histogram(P[m, 1], bins=bins, weights=W[m])
        h = np.convolve(h, ker, "same")
        cand = [i for i in range(1, len(h) - 1) if h[i] >= h[i - 1] and h[i] > h[i + 1] and h[i] > 0.15 * h.max()]
        cand.sort(key=lambda i: -h[i])
        sel = []
        for i in cand:
            if all(abs(i - j) >= 0.6 * pitch for j in sel):
                sel.append(i)
        peaks.append(sorted(float(bins[i] + 0.5) for i in sel))
    # link
    tracks = []          # each: list of (strip index, y)
    open_ = []
    for si, pk in enumerate(peaks):
        used = set()
        new_open = []
        for t in open_:
            last_si, last_y = t[-1]
            if si - last_si > 3:
                continue
            if len(t) >= 3:                       # predict with the track's own slope (last 5 strips)
                tt = np.array(t[-5:], float)
                sl = np.polyfit(tt[:, 0], tt[:, 1], 1)[0] if tt[-1, 0] > tt[0, 0] else 0.0
                sl = float(np.clip(sl, -0.12 * pitch, 0.12 * pitch))
                pred = last_y + sl * (si - last_si)
            else:
                pred = last_y
            best, bd = None, 0.2 * pitch
            for j, y in enumerate(pk):
                if j in used:
                    continue
                if abs(y - pred) < bd:
                    best, bd = j, abs(y - pred)
            if best is not None:
                used.add(best)
                t.append((si, pk[best]))
            new_open.append(t)
        for j, y in enumerate(pk):
            if j not in used:
                t = [(si, y)]
                tracks.append(t)
                new_open.append(t)
        open_ = new_open
    rows = []
    for t in tracks:
        if len(t) < 3:
            continue
        rx = [strips[si] + STRIP / 2 for si, _ in t]
        ry = [y for _, y in t]
        if len(ry) >= 4:                          # rows are near-straight: robust quadratic fit
            deg = 2 if len(ry) >= 6 else 1
            cf = np.polyfit(rx, ry, deg)
            res = np.abs(np.polyval(cf, rx) - np.array(ry))
            keep = res < 0.15 * pitch
            if keep.sum() >= deg + 2:
                cf = np.polyfit(np.array(rx)[keep], np.array(ry)[keep], deg)
            ry = list(np.polyval(cf, rx))
        rows.append({"rx": [float(v) for v in rx], "ry": [float(v) for v in ry]})
    # merge tracks that are the same row (overlap-free continuation, centre within 0.3 pitch)
    rows.sort(key=lambda r: r["rx"][0])
    merged = []
    for r in rows:
        for q in merged:
            if r["rx"][0] > q["rx"][-1] and r["rx"][0] - q["rx"][-1] <= 4 * STRIP and \
                    abs(r["ry"][0] - q["ry"][-1]) < 0.3 * pitch:
                q["rx"] += r["rx"]
                q["ry"] += r["ry"]
                break
        else:
            merged.append(r)
    merged.sort(key=lambda r: float(np.median(r["ry"])))
    return merged


def find_rows_global(P, W, pitch):
    """Rows in a deskewed frame: peaks of the whole-block y-profile, each refined per strip (median y of
    ink within 0.3 pitch of the running prediction, walking out from the block centre) and fitted with a
    robust quadratic.  Returns rows dict(rx, ry) top to bottom."""
    sig = pitch / 6.0
    ker = np.exp(-0.5 * (np.arange(-3 * sig, 3 * sig + 1) / sig) ** 2)
    bins = np.arange(P[:, 1].min() - 3 * sig, P[:, 1].max() + 3 * sig + 2)
    h, _ = np.histogram(P[:, 1], bins=bins, weights=W)
    h = np.convolve(h, ker, "same")
    cand = [i for i in range(1, len(h) - 1) if h[i] >= h[i - 1] and h[i] > h[i + 1] and h[i] > 0.08 * h.max()]
    cand.sort(key=lambda i: -h[i])
    sel = []
    for i in cand:
        if all(abs(i - j) >= 0.6 * pitch for j in sel):
            sel.append(i)
    x_lo, x_hi = np.percentile(P[:, 0], [0.5, 99.5])
    strips = np.arange(x_lo, x_hi, STRIP)
    xc = strips + STRIP / 2
    mid = int(np.argmin(np.abs(xc - np.median(P[:, 0]))))
    rows = []
    for i in sorted(sel):
        y0 = float(bins[i] + 0.5)
        ys = {}
        for direction in (range(mid, len(strips)), range(mid - 1, -1, -1)):
            pred = y0
            for si in direction:
                a = strips[si]
                m = (P[:, 0] >= a) & (P[:, 0] < a + STRIP) & (np.abs(P[:, 1] - pred) < 0.3 * pitch)
                if m.sum() >= 25:
                    yv = float(np.median(P[m, 1]))
                    ys[si] = yv
                    pred = 0.5 * pred + 0.5 * yv
        if len(ys) < 3:
            continue
        rx = np.array([xc[k] for k in sorted(ys)])
        ry = np.array([ys[k] for k in sorted(ys)])
        deg = 2 if len(ry) >= 6 else 1
        cf = np.polyfit(rx, ry, deg)
        keep = np.abs(np.polyval(cf, rx) - ry) < 0.15 * pitch
        if keep.sum() >= deg + 2:
            cf = np.polyfit(rx[keep], ry[keep], deg)
        rows.append({"rx": [float(v) for v in rx], "ry": [float(v) for v in np.polyval(cf, rx)]})
    rows.sort(key=lambda r: float(np.median(r["ry"])))
    return rows


def row_points(P, W, rows, pitch, reach=0.5):
    """Assign each point to the nearest row centre (by |y - y_row(x)|) inside the row's x-span (+- 1 strip)
    and within reach x pitch.  Returns list of index arrays per row."""
    if not rows:
        return []
    D = np.full((len(P), len(rows)), np.inf)
    for k, r in enumerate(rows):
        cy = np.interp(P[:, 0], r["rx"], r["ry"])
        inx = (P[:, 0] >= r["rx"][0] - STRIP) & (P[:, 0] <= r["rx"][-1] + STRIP)
        D[:, k] = np.where(inx, np.abs(P[:, 1] - cy), np.inf)
    k = np.argmin(D, 1)
    d = D[np.arange(len(P)), k]
    ok = d <= reach * pitch
    return [np.where(ok & (k == j))[0] for j in range(len(rows))]


# ------------------------------------------------------------------ transcription lines
def transcription_lines(tokens):
    """page -> ordered list of lines: dict(ln, units (written, spaces removed), labels per junction
    (S certain space, U uncertain space, N inside a word), word index per unit, tokens, hd, se, cu).
    Lines with a dropped token inside (brk) are flagged."""
    by = collections.OrderedDict()
    for t in tokens:
        by.setdefault(t["pg"], collections.OrderedDict()).setdefault(t["ln"], []).append(t)
    out = {}
    for pg, lines in by.items():
        lst = []
        for ln, ts in lines.items():
            units, labs, widx = [], [], []
            for wi, t in enumerate(ts):
                wu = written(t["u"])
                for j, u in enumerate(wu):
                    if units:
                        if j == 0:
                            prev = ts[wi - 1]
                            labs.append("S" if prev.get("sa") == "certain" else "U" if prev.get("sa") == "uncertain" else "S")
                        else:
                            labs.append("N")
                    units.append(u)
                    widx.append(wi)
            lst.append({"ln": ln, "units": units, "labs": labs, "widx": widx, "words": [t["u"] for t in ts],
                        "brk": any(t.get("brk") for t in ts[1:]), "hd": ts[-1].get("hd"), "se": ts[-1].get("se"),
                        "cu": ts[-1].get("cu"), "lt": ts[0].get("lt"), "pi": bool(ts[0].get("pi"))})
        out[pg] = lst
    return out


# ------------------------------------------------------------------ one page: rows, pieces, line mapping
def compress_from(Q, W, x0, f=0.85):
    """Planted horizontal compression (T3 positive control): ink at x >= x0 scaled by f about x0, stroke
    widths (horizontal extent) scaled by f as well."""
    Q = Q.copy()
    W = W.copy()
    m = Q[:, 0] >= x0
    Q[m, 0] = x0 + f * (Q[m, 0] - x0)
    W[m] = W[m] * f
    return Q, W


def page_rows(strokes, geometry, mods=None):
    """Rows rebuilt from the trace, in the page's deskewed frame (stroketrace theta, ty): strip peaks of
    glyph-sized components' ink inside the text block (x range of the stroketrace line geometry +- 1
    pitch), linked across strips; pieces from all short-stroke ink assigned to the row.  The geometry's
    median pitch is the prior for the pitch search (0.75-1.3 x)."""
    prior = float(np.median([l["pitch"] for l in geometry["lines"]])) if geometry.get("lines") else 60.0
    P, W, I = page_points(strokes, pitch=prior)
    if len(P) < 200:
        return None
    P = to_frame(P, geometry.get("theta", 0.0), geometry.get("ty", 0.0))
    if geometry.get("lines"):
        xlo = float(np.percentile([l["x0"] for l in geometry["lines"]], 10)) - prior
        xhi = float(np.percentile([l["x1"] for l in geometry["lines"]], 90)) + prior
        keep = (P[:, 0] >= xlo) & (P[:, 0] <= xhi)
        P, W, I = P[keep], W[keep], I[keep]
    pitch = estimate_pitch(P, W, prior=prior)
    comps = components(strokes, P, W, I, pitch)
    sel = np.concatenate([c["idx"] for c in comps]) if comps else np.arange(len(P))
    rows = find_rows_global(P[sel], W[sel], pitch)
    idx = row_points(P, W, rows, pitch)
    out = []
    for r, ii in zip(rows, idx):
        if len(ii) < 40:
            continue
        cy = float(np.median(r["ry"]))
        Q = P[ii].copy()
        Q[:, 1] = Q[:, 1] - np.interp(Q[:, 0], r["rx"], r["ry"]) + cy
        Wq = W[ii]
        if mods and len(out) in mods:            # index among kept rows, as in the unmodified run
            Q, Wq = compress_from(Q, Wq, mods[len(out)])
        cp = core_pieces(Q, Wq, cy, pitch)
        if cp is None or len(cp["pieces"]) < 3:
            continue
        cp.update(cy=cy, rx=r["rx"], ry=r["ry"], x0=float(r["rx"][0]), x1=float(r["rx"][-1]),
                  ink=float(sum(b - a for a, b in cp["pieces"])))
        out.append(cp)
    return {"pitch": pitch, "rows": out}


def manifest_rows(strokes, geometry, mods=None):
    """Rows from the stroketrace line geometry that is matched to transcription line ids (round 17/22
    manifest, 90 pages): points of short strokes within half a pitch of the line centre, same core/pieces
    routine.  Returns {line id: row}."""
    prior = float(np.median([l["pitch"] for l in geometry["lines"]]))
    P, W, I = page_points(strokes, pitch=prior)
    P = to_frame(P, geometry["theta"], geometry["ty"])
    out = {}
    for l in geometry["lines"]:
        m = (np.abs(P[:, 1] - l["cy"]) <= 0.5 * l["pitch"]) & (P[:, 0] >= l["x0"] - l["pitch"]) & \
            (P[:, 0] <= l["x1"] + l["pitch"])
        Q, Wq = P[m], W[m]
        if mods and str(l["id"]) in mods:
            Q, Wq = compress_from(Q, Wq, mods[str(l["id"])])
        cp = core_pieces(Q, Wq, l["cy"], l["pitch"])
        if cp is None or len(cp["pieces"]) < 3:
            continue
        cp.update(cy=float(l["cy"]), ink=float(sum(b - a for a, b in cp["pieces"])))
        out[str(l["id"])] = cp
    return out


def map_lines(rows, tlines, W, sig=0.25, skip_row=2.0, skip_line=2.5, iters=3):
    """Monotone DP: transcription lines (top to bottom) to rows (top to bottom) by total ink width vs
    expected width of the line's units (no spaces).  Page scale fitted iteratively.  Returns list of
    (row index, line index, log ratio)."""
    ink = np.array([r["ink"] for r in rows])
    exp_ = np.array([sum(unit_width(u, W) for u in t["units"]) for t in tlines])
    if len(ink) == 0 or len(exp_) == 0:
        return []
    s = float(np.median(ink)) / float(np.median(exp_))
    best = []
    for _ in range(iters):
        R, T = len(ink), len(exp_)
        D = np.full((R + 1, T + 1), np.inf)
        bp = {}
        D[0, 0] = 0.0
        for i in range(R + 1):
            for j in range(T + 1):
                if i == 0 and j == 0:
                    continue
                c = []
                if i > 0 and j > 0:
                    lr = math.log(ink[i - 1] / (s * exp_[j - 1]))
                    c.append((D[i - 1, j - 1] + lr * lr / (2 * sig * sig), "m"))
                if i > 0:
                    c.append((D[i - 1, j] + skip_row, "r"))
                if j > 0:
                    c.append((D[i, j - 1] + skip_line, "l"))
                v, op = min(c)
                D[i, j] = v
                bp[(i, j)] = op
        i, j = R, T
        best = []
        while i > 0 or j > 0:
            op = bp[(i, j)]
            if op == "m":
                best.append((i - 1, j - 1, math.log(ink[i - 1] / (s * exp_[j - 1]))))
                i, j = i - 1, j - 1
            elif op == "r":
                i -= 1
            else:
                j -= 1
        best.reverse()
        if best:
            s = s * math.exp(float(np.median([b[2] for b in best])))
    return best


# ------------------------------------------------------------------ rows by chaining glyph-sized ink components
def components(strokes, P, W, I, pitch):
    """Glyph-sized connected ink components: dict(idx (point indices), x0, x1, yc, h)."""
    comp_of = np.array([strokes[i].get("comp", i) for i in range(len(strokes))])
    cid = comp_of[I]
    order = np.argsort(cid, kind="stable")
    cs = cid[order]
    cuts = np.where(np.diff(cs) != 0)[0] + 1
    out = []
    for grp in np.split(order, cuts):
        if len(grp) < 4:
            continue
        x, y = P[grp, 0], P[grp, 1]
        x0, x1 = float(x.min()), float(x.max())
        y0, y1 = np.percentile(y, [2, 98])
        h = float(y1 - y0)
        if h > 1.6 * pitch or (x1 - x0) > 5 * pitch:
            continue
        out.append({"idx": grp, "x0": x0, "x1": x1, "yc": float(np.median(y)), "h": h,
                    "xc": float(np.median(x))})
    return out


def chain_rows(comps, pitch, dy_tol=0.22, dx_max=2.5, min_comps=4):
    """Link each component to its nearest left neighbour on the same row (|dy| < dy_tol pitch,
    horizontal distance < dx_max pitch), building chains; fit each chain with a robust line; merge chains
    that continue each other.  Returns rows: dict(comps (indices), a, b (y = a + b x), x0, x1)."""
    n = len(comps)
    if n == 0:
        return []
    xs0 = np.array([c["x0"] for c in comps])
    xs1 = np.array([c["x1"] for c in comps])
    yc = np.array([c["yc"] for c in comps])
    order = np.argsort(xs0)
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    has_right = np.zeros(n, bool)
    for i in order:
        cand = np.where((xs1 <= xs0[i] + 0.3 * pitch) & (xs0 < xs0[i]) & (xs0[i] - xs1 <= dx_max * pitch) &
                        (np.abs(yc - yc[i]) < dy_tol * pitch) & ~has_right)[0]
        if len(cand) == 0:
            continue
        d = (xs0[i] - xs1[cand]) / pitch + 3.0 * np.abs(yc[cand] - yc[i]) / pitch
        j = int(cand[np.argmin(d)])
        has_right[j] = True
        parent[find(i)] = find(j)
    groups = collections.defaultdict(list)
    for i in range(n):
        groups[find(i)].append(i)
    frags = []
    for g in groups.values():
        if len(g) < min_comps:
            continue
        x = np.array([comps[i]["xc"] for i in g])
        y = yc[g]
        b, a = np.polyfit(x, y, 1) if len(g) >= 3 else (0.0, float(np.median(y)))
        res = np.abs(y - (a + b * x))
        keep = res < 0.3 * pitch
        if keep.sum() >= 3:
            b, a = np.polyfit(x[keep], y[keep], 1)
        frags.append({"comps": list(g), "a": float(a), "b": float(b), "x0": float(xs0[g].min()),
                      "x1": float(xs1[g].max())})
    # merge fragments that continue each other
    frags.sort(key=lambda f: f["x0"])
    merged = True
    while merged:
        merged = False
        for i in range(len(frags)):
            for j in range(len(frags)):
                if i == j:
                    continue
                f, g = frags[i], frags[j]
                if g["x0"] < f["x1"] - 0.5 * pitch or g["x0"] - f["x1"] > 8 * pitch:
                    continue
                xm = 0.5 * (f["x1"] + g["x0"])
                if abs((f["a"] + f["b"] * xm) - (g["a"] + g["b"] * xm)) < 0.25 * pitch:
                    cc = f["comps"] + g["comps"]
                    x = np.array([comps[k]["xc"] for k in cc])
                    y = yc[cc]
                    b, a = np.polyfit(x, y, 1)
                    frags[i] = {"comps": cc, "a": float(a), "b": float(b), "x0": min(f["x0"], g["x0"]),
                                "x1": max(f["x1"], g["x1"])}
                    del frags[j]
                    merged = True
                    break
            if merged:
                break
    frags.sort(key=lambda f: f["a"] + f["b"] * 0.5 * (f["x0"] + f["x1"]))
    return frags


def page_rows2(strokes, prior_pitch):
    """Rows rebuilt from the trace by component chaining; per row: pieces in the x-height core."""
    P, W, I = page_points(strokes, pitch=prior_pitch)
    if len(P) < 200:
        return None
    pitch = estimate_pitch(P, W, prior=prior_pitch)
    comps = components(strokes, P, W, I, pitch)
    frs = chain_rows(comps, pitch)
    out = []
    for f in frs:
        ii = np.concatenate([comps[k]["idx"] for k in f["comps"]])
        cy = f["a"] + f["b"] * 0.5 * (f["x0"] + f["x1"])
        Q = P[ii].copy()
        Q[:, 1] = Q[:, 1] - (f["a"] + f["b"] * Q[:, 0]) + cy
        cp = core_pieces(Q, W[ii], cy, pitch)
        if cp is None or len(cp["pieces"]) < 3:
            continue
        cp.update(cy=float(cy), a=f["a"], b=f["b"], x0=f["x0"], x1=f["x1"], n_comps=len(f["comps"]),
                  ink=float(sum(b_ - a_ for a_, b_ in cp["pieces"])))
        out.append(cp)
    return {"pitch": pitch, "rows": out}


def map_lines_fit(rows, tlines, W, pen=None, band=4, beta=2.0, sig=0.25):
    """Refined row-to-line mapping: start from the length DP (map_lines), then a monotone DP over
    (row, line) pairs within +-band lines of the length solution, maximising
    sum over matches of [logZ(alignment)/n_units - lr^2/(2 sig^2) + beta]  (lr: log ink / (page scale x
    expected width)); skipping a row or a line costs nothing.  Space-blind: only piece widths and unit
    widths enter.  Returns list of (row index, line index, lr, score)."""
    pen = pen or PEN0
    base = map_lines(rows, tlines, W)
    if not base:
        return []
    exp_ = np.array([sum(unit_width(u, W) for u in t["units"]) for t in tlines])
    ink = np.array([r["ink"] for r in rows])
    s = float(np.median([ink[r] / exp_[t] for r, t, _ in base]))
    # expected line for each row: interpolate the base mapping
    br = np.array([b[0] for b in base], float)
    bt = np.array([b[1] for b in base], float)
    R, T = len(rows), len(tlines)
    cand = {}
    for r in range(R):
        tc = int(round(np.interp(r, br, bt)))
        for t in range(max(0, tc - band), min(T, tc + band + 1)):
            lr = math.log(ink[r] / (s * exp_[t]))
            if abs(lr) > 0.8:
                continue
            ew = [unit_width(u, W) for u in tlines[t]["units"]]
            pw = [b - a for a, b in rows[r]["pieces"]]
            res = align(pw, ew, pen)
            if res is None:
                continue
            cand[(r, t)] = (res["logZ"] / len(ew) - lr * lr / (2 * sig * sig) + beta, lr)
    D = np.full((R + 1, T + 1), -np.inf)
    D[0, :] = 0.0
    D[:, 0] = 0.0
    bp = {}
    for r in range(1, R + 1):
        for t in range(1, T + 1):
            best, op = D[r - 1, t], "r"
            if D[r, t - 1] > best:
                best, op = D[r, t - 1], "l"
            c = cand.get((r - 1, t - 1))
            if c is not None and c[0] > 0 and D[r - 1, t - 1] + c[0] > best:
                best, op = D[r - 1, t - 1] + c[0], "m"
            D[r, t] = best
            bp[(r, t)] = op
    r, t, out = R, T, []
    while r > 0 and t > 0:
        op = bp[(r, t)]
        if op == "m":
            c = cand[(r - 1, t - 1)]
            out.append((r - 1, t - 1, c[1], c[0]))
            r, t = r - 1, t - 1
        elif op == "r":
            r -= 1
        else:
            t -= 1
    return out[::-1]


def map_lines_sp(rows, tlines, W, pitch, sig=0.25, skip_row=1.5, skip_line=2.5, sp_sig=0.2, sp_cap=2.5,
                 iters=3, max_dr=5, max_dt=4):
    """Monotone row-to-line mapping by (a) total ink width vs expected width of the line's units (no
    spaces), page scale fitted iteratively, and (b) vertical spacing: two matched lines t' < t should lie
    (t - t') pitches apart (cost capped, so a paragraph gap or a drawing break costs at most sp_cap).
    Returns list of (row index, line index, log ratio)."""
    ink = np.array([r["ink"] for r in rows])
    cy = np.array([r["cy"] for r in rows])
    exp_ = np.array([sum(unit_width(u, W) for u in t["units"]) for t in tlines])
    R, T = len(ink), len(exp_)
    if R == 0 or T == 0:
        return []
    s = float(np.median(ink)) / float(np.median(exp_))
    best = []
    for _ in range(iters):
        LR = np.log(ink[:, None] / (s * exp_[None, :]))
        M = LR ** 2 / (2 * sig * sig)
        D = np.full((R, T), np.inf)
        bp = {}
        for r in range(R):
            for t in range(T):
                # start: skip all rows before r and lines before t
                v0 = M[r, t] + r * skip_row * 0.3 + t * skip_line
                bv, bb = v0, None
                for r0 in range(max(0, r - max_dr), r):
                    for t0 in range(max(0, t - max_dt), t):
                        if not np.isfinite(D[r0, t0]):
                            continue
                        dt = t - t0
                        sp = min(sp_cap, 0.5 * ((cy[r] - cy[r0] - dt * pitch) / (sp_sig * pitch)) ** 2)
                        v = D[r0, t0] + M[r, t] + (r - r0 - 1) * skip_row + (dt - 1) * skip_line + sp
                        if v < bv:
                            bv, bb = v, (r0, t0)
                D[r, t] = bv
                bp[(r, t)] = bb
        # end: skip remaining rows / lines
        endc = D + (R - 1 - np.arange(R))[:, None] * skip_row * 0.3 + (T - 1 - np.arange(T))[None, :] * skip_line
        r, t = np.unravel_index(int(np.argmin(endc)), endc.shape)
        best = []
        cur = (int(r), int(t))
        while cur is not None:
            best.append((cur[0], cur[1], float(LR[cur])))
            cur = bp[cur]
        best.reverse()
        s = s * math.exp(float(np.median([b[2] for b in best])))
    return best


# ------------------------------------------------------------------ page processing (rows + mapping -> line records)
LR_MAX = 0.30


def _line_rec(row, t, lr):
    return {"ln": t["ln"], "pieces": [[round(a, 1), round(b, 1)] for a, b in row["pieces"]],
            "xh": row["xh"], "cy": row["cy"], "lr": float(lr)}


def tracked_lines(strokes, geometry, tlines, W):
    """Rows rebuilt from the trace and mapped to the transcription lines (map_lines_sp)."""
    pr = page_rows(strokes, geometry)
    if pr is None or not pr["rows"]:
        return None, []
    mp = map_lines_sp(pr["rows"], tlines, W, pr["pitch"])
    recs = []
    for ri, ti, lr in mp:
        rec = _line_rec(pr["rows"][ri], tlines[ti], lr)
        rec["row"] = ri
        recs.append(rec)
    return pr, recs


def shift_check(rows_by_id, tlines, W, shifts=(-2, -1, 0, 1, 2)):
    """Off-by-k check for a manifest page: ink width of manifest line id L against the expected width of
    the transcription line L + k (page scale refitted per k).  Returns {k: (median lr^2, n lines)}."""
    tl = {t["ln"].split(":")[1]: t for t in tlines}
    out = {}
    for k in shifts:
        pairs = []
        for lid, row in rows_by_id.items():
            try:
                tgt = str(int(lid) + k)
            except ValueError:
                continue
            if tgt in tl:
                e = sum(unit_width(u, W) for u in tl[tgt]["units"])
                if e > 0:
                    pairs.append(math.log(row["ink"] / e))
        if len(pairs) < 4:
            continue
        a = np.array(pairs)
        lr = a - np.median(a)
        out[k] = (float(np.median(lr ** 2)), len(a))
    return out
