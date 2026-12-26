#!/usr/bin/env python3
"""Round 90 shared code (prereg scripts90/PREREG90_RING_STARTS.md): ring strip, ink profile, cyclic
DP aligner, start evidence, synthetic ring renderer, Poisson-binomial tests.

The aligner never looks at which word the transcription lists first: its cost is a function of the
cyclic word sequence, and the start evidence is read off the image and the alignment only."""
import collections, json, math, pathlib, re, sys
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts78"))
import lib78 as G  # noqa: E402

L = G.L
RES = BASE / "results90"; RES.mkdir(exist_ok=True)
ARC = 1.5      # px per strip column
HALF = 45      # strip rows: offsets -HALF..HALF about the tracked band radius

# fixed per-glyph width weights (prereg step 4; a priori, never fitted to real rings)
GLYPH_W = {"i": 0.45, "e": 0.6, "c": 0.7, "a": 0.9, "o": 0.9, "y": 0.9, "d": 1.0, "l": 0.8, "r": 0.9,
           "s": 0.9, "n": 0.9, "m": 1.2, "g": 1.0, "q": 0.9, "x": 1.0, "v": 1.0, "j": 1.0, "u": 0.9,
           "k": 1.3, "t": 1.4, "p": 1.6, "f": 1.6, "ch": 1.4, "sh": 1.6, "qo": 1.8,
           "cth": 2.2, "ckh": 2.2, "cph": 2.5, "cfh": 2.5, "tch": 2.0, "pch": 2.4, "fch": 2.4,
           "dch": 2.0, "sch": 2.0, "b": 1.0, "h": 1.0, "w": 1.3, "z": 1.0}
LETTER_W = collections.defaultdict(lambda: 1.0, {"i": 0.5, "l": 0.55, "m": 1.4, "w": 1.4})

DEFAULT_PARAMS = dict(tau=0.35, lam=4.0, sigma=0.35, gamma=0.8, draw_in=0.30, draw_out=0.25,
                      bin_px=3.0, max_bins=1400, low=0.30, w_gap=1.0, w_crowd=1.0, w_disc=0.5, w_mark=2.0,
                      span_lo=0.35, span_hi=2.6, zclip=4.0, mu=3.0, ink_min=0.5, eta=1.0, asc_floor=0.5, dmax=40, start_step=3, w_gshrink=0.5)


TALL = {"k", "t", "p", "f", "cth", "ckh", "cph", "cfh", "tch", "pch", "fch"}
TALL_LETTERS = {"b", "d", "f", "h", "k", "l", "t"}


def word_tall(units, letters=False):
    """number of glyphs with an ascender (gallows for EVA; b d f h k l t for letter texts)."""
    return float(sum(1 for u in units if u in (TALL_LETTERS if letters else TALL)))


def word_weight(units, letters=False):
    if letters:
        return float(sum(LETTER_W[u] for u in units))
    return float(sum(GLYPH_W.get(u, 1.0) for u in units))


# ------------------------------------------------------------------ strip and ink
def track(im, cx, cy, th0, r0):
    rc, diag = G.track_ring(im, cx, cy, th0, r0, half=HALF)
    return rc, diag


def strip(im, cx, cy, rc):
    """Strip at constant arc step: rows = offsets -HALF..HALF, cols clockwise from 12 o'clock."""
    R = float(np.mean(rc))
    M = int(round(2 * np.pi * R / ARC))
    th = (np.arange(M) + 0.5) / M * 2 * np.pi
    thc = (np.arange(len(rc)) + 0.5) * G.DTH * np.pi / 180
    rr = np.interp(th, thc, rc, period=2 * np.pi)
    off = np.arange(-HALF, HALF + 1)
    Rm = rr[None, :] + off[:, None]
    X = cx + np.sin(th)[None, :] * Rm; Y = cy - np.cos(th)[None, :] * Rm
    ok = (X >= 0) & (X < im.shape[1] - 1) & (Y >= 0) & (Y < im.shape[0] - 1)
    P = im[np.clip(np.round(Y), 0, im.shape[0] - 1).astype(int), np.clip(np.round(X), 0, im.shape[1] - 1).astype(int)]
    P = P.astype(float)
    fill = np.nanmedian(np.where(ok, P, np.nan))
    P[~ok] = fill
    return P, off, R


def ink_layers(P, off, prm):
    """dark mask relative to a local background; text rows; drawing columns."""
    H, M = P.shape
    blk = 40
    nb = max(1, M // blk)
    cols = np.array_split(np.arange(M), nb)
    bgb = np.stack([np.percentile(P[:, c], 90, axis=1) for c in cols], 1)  # (H, nb)
    centres = np.array([c.mean() for c in cols])
    bg = np.empty_like(P)
    xs = np.arange(M)
    for r in range(H):
        bg[r] = np.interp(xs, centres, bgb[r], period=M)
    p2 = np.percentile(P, 2)
    lvl = (bg - P) / np.maximum(bg - p2, 1.0)
    dark = lvl > prm["tau"]
    rows, binfo = G.band_rows(P, off)
    lo, hi = binfo["lo"], binfo["hi"]
    inner_out = off < lo - 3
    outer_out = off > hi + 3
    ink_in = dark[rows].mean(0)
    din = dark[inner_out].mean(0) if inner_out.any() else np.zeros(M)
    dout = dark[outer_out].mean(0) if outer_out.any() else np.zeros(M)
    drawing = (ink_in > prm["draw_in"]) & (din > prm["draw_out"]) & (dout > prm["draw_out"])
    # ascender profile: the x-height core is the contiguous run of rows around the darkest row whose
    # ink share is at least half the maximum; ascenders = up to 0.8 x core height beyond the core on
    # the side with more ink (gallows), descenders on the other side.
    rp = dark[:, ~drawing].mean(1) if (~drawing).sum() > 10 else dark.mean(1)
    rmax = int(np.argmax(rp)); thr = 0.5 * rp[rmax]
    a = rmax
    while a > 0 and rp[a - 1] >= thr: a -= 1
    z = rmax
    while z < H - 1 and rp[z + 1] >= thr: z += 1
    hgt = z - a + 1; ext = max(4, int(0.8 * hgt))
    up = dark[max(0, a - ext):max(0, a - 1)]
    dn = dark[min(H, z + 2):min(H, z + 1 + ext)]
    su = up[:, ~drawing].mean() if up.size else 0.0
    sd = dn[:, ~drawing].mean() if dn.size else 0.0
    asc = (up if su >= sd else dn).mean(0) if (up.size or dn.size) else np.zeros(M)
    binfo = dict(binfo, core=[int(a), int(z)], asc_side=("low" if su >= sd else "high"))
    return ink_in, drawing, binfo, asc


def binned(ink, drawing, R, prm, bin_scale=1.0, asc=None):
    M = len(ink)
    circ = 2 * np.pi * R
    bpx = max(prm["bin_px"], circ / prm["max_bins"]) * bin_scale
    k = max(1, int(round(bpx / ARC)))
    N = M // k
    ink_b = ink[:N * k].reshape(N, k).mean(1)
    dr_b = drawing[:N * k].reshape(N, k).mean(1) > 0.5
    if asc is not None:
        return ink_b, dr_b, k * ARC, asc[:N * k].reshape(N, k).mean(1)
    return ink_b, dr_b, k * ARC


# ------------------------------------------------------------------ cyclic DP aligner
def candidates(g, dr_b):
    """Boundary candidates: local minima of the smoothed ink profile, centres of low runs, and the
    edges and centre of drawing runs."""
    N = len(g)
    w = np.stack([np.roll(g, k) for k in (-2, -1, 1, 2)])
    c = set(np.where((g <= w.min(0)) & ~dr_b)[0].tolist())
    low = g < 0.3
    st = np.where(low & ~np.roll(low, 1))[0]
    for a in st:
        z = a
        while low[(z + 1) % N] and z - a < N: z += 1
        c.add((a + (z - a) // 2) % N)
    for arr in (dr_b,):
        if arr.any() and not arr.all():
            st = np.where(arr & ~np.roll(arr, 1))[0]; en = np.where(arr & ~np.roll(arr, -1))[0]
            for a in st:
                z = en[(en - a) % N == ((en - a) % N).min()][0]
                ln = (z - a) % N
                c.update({(a - 1) % N, (z + 1) % N, (a + ln // 2) % N})
    return np.array(sorted(c))


def align(ink_b, dr_b, weights, prm, rng=None, asc_b=None, tall=None):
    """Cyclic alignment of the word sequence (weights) to the binned ink profile by DP over boundary
    candidates; the first boundary is searched over every candidate and the last closes the circle.
    Returns dict with boundaries b[0..n-1] (bin of the boundary before word i) and cost."""
    N = len(ink_b); n = len(weights)
    clean = ink_b[~dr_b] if (~dr_b).sum() > 10 else ink_b
    q = np.percentile(clean, 75) + 1e-6
    g = np.minimum(ink_b / q, 1.5)
    g = np.convolve(np.r_[g[-1:], g, g[:1]], np.ones(3) / 3, mode="valid")
    g = np.where(dr_b, 0.3, g)
    tw = np.asarray(weights, float) + prm["gamma"]
    free = N - dr_b.sum()
    exp_span = free * tw / tw.sum()
    lam, sigma = prm["lam"], prm["sigma"]
    cand = candidates(g, dr_b)
    K = len(cand)
    U = np.r_[cand, cand + N, cand + 2 * N]                  # unwrapped positions, index m
    dcum = np.r_[0, np.cumsum(np.r_[dr_b, dr_b, dr_b])]     # drawing count before position p
    gt = np.where(dr_b, 0.0, np.minimum(ink_b / q, 1.5))
    gcum = np.r_[0, np.cumsum(np.r_[gt, gt, gt])]            # ink before position p
    use_asc = asc_b is not None and tall is not None and prm["eta"] > 0 and np.sum(tall) > 0
    if use_asc:
        at = np.where(dr_b, 0.0, asc_b)
        acum = np.r_[0, np.cumsum(np.r_[at, at, at])]
        tall = np.asarray(tall, float)
        a_unit = at.sum() / max(tall.sum(), 1.0)          # ascender mass per tall glyph
        a_floor = prm["asc_floor"] * a_unit
    gU = lam * g[U % N]
    INF = 1e18
    # spans between unwrapped candidates m-d -> m for d = 1..Dmax
    smax = prm["span_hi"] * exp_span.max()
    Dmax = 1
    while Dmax < K and (U[K + Dmax:2 * K + Dmax] - U[K:2 * K]).min() <= smax:
        Dmax += 1
    Dmax = min(Dmax, K, prm["dmax"])
    m_idx = np.arange(K)[:, None] + np.arange(K + 1)[None, :]     # (start j0, t) -> m
    span = {}
    for d in range(1, Dmax + 1):
        mm = np.arange(d, 3 * K)
        sp = np.full(3 * K, np.nan)
        sp[mm] = U[mm] - U[mm - d]
        dr = np.full(3 * K, 0.0)
        dr[mm] = dcum[U[mm]] - dcum[U[mm - d]]
        ink_in = np.zeros(3 * K)
        ink_in[mm] = (gcum[U[mm]] - gcum[U[mm - d]]) / np.maximum(sp[mm] - dr[mm], 1.0)
        am = None
        if use_asc:
            am = np.zeros(3 * K); am[mm] = acum[U[mm]] - acum[U[mm - d]]
        span[d] = (sp, sp - dr, prm["mu"] * np.maximum(0.0, 1.0 - ink_in / prm["ink_min"]) ** 2, am)

    srange = {d: (np.nanmin(span[d][0][K:2 * K + d]), np.nanmax(span[d][0][K:2 * K + d])) for d in span}

    def dp(starts, want_bp=False):
        B = len(starts)
        mi = m_idx[starts]                      # (B, K+1)
        prev = np.full((B, K + 1), INF); prev[:, 0] = gU[mi[:, 0]]
        bps = []
        for i in range(n):
            e = exp_span[i]
            new = np.full((B, K + 1), INF)
            arg = np.zeros((B, K + 1), np.int16) if want_bp else None
            for d in range(1, Dmax + 1):
                if srange[d][0] > prm["span_hi"] * e:
                    break
                if srange[d][1] < prm["span_lo"] * e:
                    continue
                sp, eff, emp, am = span[d]
                s = sp[mi[:, d:]]
                ef = eff[mi[:, d:]]
                ok = (s >= prm["span_lo"] * e) & (s <= prm["span_hi"] * e)
                c_ = (np.log(np.maximum(ef, 0.5) / e) / sigma) ** 2 + emp[mi[:, d:]]
                if use_asc:
                    obs = am[mi[:, d:]]
                    ex = a_unit * tall[i]
                    c_ = c_ + prm["eta"] * (obs - ex) ** 2 / (a_unit * (ex + a_floor) + 1e-9)
                sc = np.where(ok, c_, INF)
                tot = prev[:, :K + 1 - d] + sc
                better = tot < new[:, d:]
                new[:, d:] = np.where(better, tot, new[:, d:])
                if want_bp:
                    arg[:, d:] = np.where(better, d, arg[:, d:])
            if i < n - 1:
                new = new + gU[mi]
            prev = new
            if want_bp:
                bps.append(arg)
        return prev[:, K], bps

    st = prm["start_step"]
    starts = np.arange(0, K, st)
    tot, _ = dp(starts)
    jb = int(starts[int(np.argmin(tot))])
    if st > 1:
        s1 = np.arange(jb - st + 1, jb + st) % K
        tot1, _ = dp(s1)
        jb = int(s1[int(np.argmin(tot1))])
    j0 = jb
    cost, bps = dp(np.array([j0]), want_bp=True)
    t = K; bnd = [None] * n
    for i in range(n - 1, -1, -1):
        d = int(bps[i][0, t]); t -= d
        bnd[i] = int(U[j0 + t] % N)
    if t != 0 or not np.isfinite(cost[0]) or cost[0] >= INF / 10:
        return dict(b=np.array([int(cand[(j0 + int(k * K / n)) % K]) for k in range(n)]), cost=float("inf"),
                    g=g, exp_span=exp_span, N=N, failed=True)
    return dict(b=np.array(bnd), cost=float(cost[0]), g=g, exp_span=exp_span, N=N, n_cand=K)


def perm_costs(ink_b, dr_b, weights, prm, n_perm, rng, asc_b=None, tall=None):
    out = []
    w = np.asarray(weights, float)
    t = np.asarray(tall, float) if tall is not None else None
    for _ in range(n_perm):
        p = rng.permutation(len(w))
        out.append(align(ink_b, dr_b, w[p], prm, asc_b=asc_b, tall=(t[p] if t is not None else None))["cost"])
    return out


# ------------------------------------------------------------------ start evidence
def _rz(x):
    x = np.asarray(x, float)
    med = np.median(x); mad = np.median(np.abs(x - med)) * 1.4826
    if mad < 1e-9:
        sd = x.std()
        mad = sd if sd > 1e-9 else 1.0
    return (x - med) / mad


def evidence(al, ink_b, dr_b, weights, prm):
    N = al["N"]; b = al["b"]; g = al["g"]; n = len(b)
    low = (g < prm["low"]) & ~dr_b
    gap = np.zeros(n); mark = np.zeros(n); gs = np.zeros(n, int); ge = np.zeros(n, int)
    for i in range(n):
        c = b[i]
        # nearest low bin within +-1
        cc = None
        for d in (0, -1, 1):
            if low[(c + d) % N]:
                cc = (c + d) % N; break
        if cc is None:
            gs[i] = ge[i] = c; gap[i] = 0.0
        else:
            a = cc; k = 0
            while low[(a - 1) % N] and k < N: a -= 1; k += 1
            z = cc; k = 0
            while low[(z + 1) % N] and k < N: z += 1; k += 1
            gs[i] = a; ge[i] = z; gap[i] = z - a + 1
        lo_, hi_ = gs[i] - 2, ge[i] + 2
        mark[i] = float(any(dr_b[j % N] for j in range(lo_, hi_ + 1)))
    # ink width of word i: from the end of the gap at b[i] to the start of the gap at b[i+1]
    inkw = np.zeros(n); dens = np.zeros(n)
    for i in range(n):
        a = ge[i] + 1; z = gs[(i + 1) % n] - 1
        span = (z - a) % N + 1 if ((z - a) % N) < N - 1 else 1
        idx = (a + np.arange(span)) % N
        dd = ~dr_b[idx]
        inkw[i] = max(dd.sum(), 1)
        dens[i] = ink_b[idx][dd].mean() if dd.any() else 0.0
    w = np.asarray(weights, float)
    scale = inkw.sum() / w.sum()
    rho = np.log(inkw / (scale * w))
    lg = np.log1p(gap)
    crowd = np.array([np.mean([rho[(i + k) % n] for k in range(3)]) - np.mean([rho[(i - k) % n] for k in range(1, 4)])
                      + prm["w_gshrink"] * (np.mean([lg[(i + k) % n] for k in range(1, 4)]) - np.mean([lg[(i - k) % n] for k in range(1, 4)]))
                      for i in range(n)])
    disc = np.array([abs(np.mean([dens[(i + k) % n] for k in range(3)]) - np.mean([dens[(i - k) % n] for k in range(1, 4)]))
                     for i in range(n)])
    zg, zc, zd = [np.clip(_rz(v), -prm["zclip"], prm["zclip"]) for v in (np.log1p(gap), crowd, disc)]
    S = prm["w_gap"] * zg + prm["w_crowd"] * zc + prm["w_disc"] * zd + prm["w_mark"] * mark
    return dict(S=S, gap=gap, crowd=crowd, disc=disc, mark=mark, rho=rho,
                start=int(np.argmax(S)), start_gap=int(np.argmax(gap + 1e-6 * zc)),
                start_crowd=int(np.argmax(crowd)), start_disc=int(np.argmax(disc)),
                start_mark=(int(np.argmax(mark + 1e-6 * zg)) if mark.any() else None),
                gap_bins=[[int(x), int(y)] for x, y in zip(gs, ge)])


def run_ring(im, cx, cy, th0, r0, weights, prm, refine=True, bin_scale=1.0, n_perm=0, rng=None, keep=False, tall=None, mirror=False):
    """Full pipeline on one band. weights: per-word width weights in the order given (clockwise)."""
    if refine:
        cx, cy, _ = G.refine_centre(im, cx, cy, max(r0 - 70, 20), r0 + 70, span=40, steps=(8, 3, 1))
    rc, diag = track(im, cx, cy, th0, r0)
    P, off, R = strip(im, cx, cy, rc)
    if mirror:  # anticlockwise text: mirror the strip so the words run left to right in ZL order
        P = P[:, ::-1].copy()
    ink, drawing, binfo, asc = ink_layers(P, off, prm)
    ink_b, dr_b, bpx, asc_b = binned(ink, drawing, R, prm, bin_scale, asc=asc)
    al = align(ink_b, dr_b, weights, prm, asc_b=asc_b, tall=tall)
    ev = evidence(al, ink_b, dr_b, weights, prm)
    out = dict(centre=[float(cx), float(cy)], R=R, bin_px=bpx, N=al["N"], cost=al["cost"],
               cost_per_word=al["cost"] / len(weights), start=ev["start"], start_gap=ev["start_gap"],
               start_crowd=ev["start_crowd"], start_disc=ev["start_disc"], start_mark=ev["start_mark"],
               b=[int(x) for x in al["b"]], empty_share=float((al["g"] < prm["low"]).mean()),
               drawing_share=float(dr_b.mean()), drawing_runs=int(np.sum(dr_b & ~np.roll(dr_b, 1))),
               gap_runs=gap_run_lengths(al["g"] < prm["low"]), closure_err=diag["closure_err"],
               S=[float(x) for x in ev["S"]], rules=binfo["rules"],
               ev=dict(gap=[float(x) for x in ev["gap"]], crowd=[float(x) for x in ev["crowd"]],
                       disc=[float(x) for x in ev["disc"]], mark=[float(x) for x in ev["mark"]]))
    if n_perm:
        pc = perm_costs(ink_b, dr_b, weights, prm, n_perm, rng, asc_b=asc_b, tall=tall)
        out["perm_costs"] = pc
        out["valid"] = bool(al["cost"] < min(pc))
    if keep:
        out["_P"] = P; out["_ink_b"] = ink_b; out["_dr_b"] = dr_b; out["_al"] = al; out["_ev"] = ev
    return out


def gap_run_lengths(low):
    n = len(low)
    if low.all() or not low.any():
        return []
    s0 = int(np.argmin(low)); runs = []; i = 0
    while i < n:
        if low[(s0 + i) % n]:
            j = i
            while j < n and low[(s0 + j) % n]:
                j += 1
            runs.append(j - i); i = j
        else:
            i += 1
    return runs


# ------------------------------------------------------------------ synthetic rings
def _glyph(dw, x, base, xh, w, u, sw, val, letters=False):
    """pseudo-glyph in strip coords: x left edge, base = row of the text baseline (text grows to base-xh)."""
    top = base - xh
    if u in ("i",):
        dw.line([(x + w / 2, top + 0.3 * xh), (x + w / 2, base)], fill=val, width=sw)
    elif u in ("e", "c"):
        dw.arc([x, top + 0.2 * xh, x + w, base], 60, 300, fill=val, width=sw)
    else:
        dw.ellipse([x, top + 0.1 * xh, x + w, base], outline=val, width=sw)
    if letters:
        if u in TALL_LETTERS:
            dw.line([(x + 0.5 * w, top - 0.8 * xh), (x + 0.5 * w, base)], fill=val, width=sw)
        if u in ("g", "p", "q", "y", "j"):
            dw.line([(x + w * 0.7, base), (x + w * 0.5, base + 0.6 * xh)], fill=val, width=sw)
        return
    if u in ("k", "t", "p", "f", "cth", "ckh", "cph", "cfh", "tch", "pch", "fch"):
        dw.line([(x + 0.3 * w, top - 0.9 * xh), (x + 0.3 * w, base)], fill=val, width=sw)
        dw.line([(x + 0.7 * w, top - 0.7 * xh), (x + 0.7 * w, base)], fill=val, width=sw)
        if u in ("p", "f", "cph", "cfh", "pch", "fch"):
            dw.line([(x + 0.3 * w, top - 0.9 * xh), (x + w, top - 0.4 * xh)], fill=val, width=sw)
    if u in ("ch", "sh", "cth", "ckh", "cph", "cfh", "dch", "sch"):
        dw.line([(x, top + 0.15 * xh), (x + w, top + 0.15 * xh)], fill=val, width=sw)
    if u in ("y", "m", "g", "q", "qo"):
        dw.line([(x + w * 0.8, base), (x + w * 0.5, base + 0.6 * xh)], fill=val, width=sw)
    if u in ("d", "sh", "s"):
        dw.line([(x + w * 0.6, top - 0.3 * xh), (x + w * 0.9, top + 0.3 * xh)], fill=val, width=sw)


def render_ring(words_units, rot, rng, R=None, letters=False, plant=None):
    """Render one synthetic ring. words_units: list of unit lists in transcription order; the scribe writes
    words[rot:] + words[:rot] clockwise from a random angle. Returns (image float32, truth dict)."""
    from PIL import Image, ImageDraw
    n = len(words_units)
    R = float(R if R is not None else rng.uniform(250, 1300))
    xh = rng.uniform(12, 20)
    sw = 2 if xh < 16 else 3
    rule = xh * 0.6 + rng.uniform(5, 9)           # rule offset from band centre
    base_off = xh * 0.5                            # baseline offset (text centred on 0)
    C = 2 * np.pi * R
    order = list(range(rot, n)) + list(range(0, rot))
    # per-ring glyph width factors (aligner weights are only approximately right)
    fac = collections.defaultdict(lambda: rng.uniform(0.8, 1.25))
    wfun = (lambda u: LETTER_W[u]) if letters else (lambda u: GLYPH_W.get(u, 1.0))
    items = []  # (kind, width, payload)
    for j, wi in enumerate(order):
        units = words_units[wi]
        gl = []
        split_at = int(rng.integers(1, len(units))) if (len(units) > 2 and rng.random() < 0.05) else -1
        for k, u in enumerate(units):
            if k == split_at:
                gl.append(("sp", xh * rng.uniform(0.3, 0.7), None))
            gw = wfun(u) * fac[u] * rng.uniform(0.9, 1.1) * xh * 0.55
            gl.append(("g", gw, u))
            gl.append(("sp", xh * rng.uniform(0.0, 0.12), None))
        items.append(("word", wi, gl))
        if j < n - 1:
            gap = xh * (rng.uniform(0.0, 0.1) if rng.random() < 0.08 else rng.uniform(0.35, 1.0))
            items.append(("gap", gap, None))
    # distractors: drawing intrusions and extra wide gaps between words (not at the start)
    n_int = rng.poisson(1.0); n_wide = rng.poisson(0.5)
    gap_idx = [i for i, it in enumerate(items) if it[0] == "gap"]
    intr = set(rng.choice(gap_idx, size=min(n_int, len(gap_idx)), replace=False).tolist()) if gap_idx else set()
    wide = set(rng.choice(gap_idx, size=min(n_wide, len(gap_idx)), replace=False).tolist()) if gap_idx else set()
    new = []
    for i, it in enumerate(items):
        if it[0] == "gap":
            gw = it[1]
            if i in wide:
                gw += xh * rng.uniform(1.0, 2.5)
            if i in intr:
                bw = xh * rng.uniform(0.8, 3.0)
                new.append(("gap", gw / 2, None)); new.append(("blob", bw, None)); new.append(("gap", gw / 2, None))
                continue
            new.append(("gap", gw, None))
        else:
            new.append(it)
    items = new

    def length(its):
        t = 0.0
        for it in its:
            t += sum(g[1] for g in it[2]) if it[0] == "word" else it[1]
        return t
    Lnat = length(items)
    F = rng.uniform(0.95, 1.04)
    s = C * F / Lnat
    for k, it in enumerate(items):  # global scale (scribe's size)
        if it[0] == "word":
            items[k] = ("word", it[1], [(g[0], g[1] * s, g[2]) for g in it[2]])
        else:
            items[k] = (it[0], it[1] * s, it[2])
    marker = rng.random() < 0.2
    mk_w = xh * 0.6 if marker else 0.0
    end_gap_normal = xh * rng.uniform(0.35, 1.0)
    total = length(items)
    crowd = False
    if total + end_gap_normal + mk_w <= C:
        start_gap = C - total
    else:
        crowd = True
        start_gap = xh * rng.uniform(0.05, 0.3) + mk_w
        m = int(rng.integers(2, 5))
        widx = [k for k, it in enumerate(items) if it[0] in ("word", "gap")]
        tail = widx[-(2 * m - 1):]
        tl = sum((sum(g[1] for g in items[k][2]) if items[k][0] == "word" else items[k][1]) for k in tail)
        excess = total + start_gap - C
        f = max(0.35, (tl - excess) / tl)
        for k in tail:
            it = items[k]
            items[k] = ("word", it[1], [(g[0], g[1] * f, g[2]) for g in it[2]]) if it[0] == "word" else (it[0], it[1] * f, it[2])
        total = length(items)
        start_gap = C - total
    # ---- draw strip mask
    Hs = 2 * 120 + 1
    cen = 120
    W = int(np.ceil(C)) + 1
    mask = Image.new("L", (W, Hs), 0)
    dw = ImageDraw.Draw(mask)
    x = start_gap / 2.0
    th_start = None
    word_x = {}
    ink_val = rng.uniform(0.45, 0.7)
    alpha = ink_val; redip = rng.integers(6, 16); wc = 0
    base = cen + base_off
    for it in items:
        if it[0] == "word":
            wc += 1
            if wc % redip == 0:
                alpha = ink_val * rng.uniform(0.9, 1.1)
            alpha *= rng.uniform(0.97, 1.0)
            v = int(255 * min(alpha, 1.0))
            word_x[it[1]] = x
            for g in it[2]:
                if g[0] == "g":
                    _glyph(dw, x, base + rng.normal(0, 0.8), xh, g[1], g[2], sw, v, letters)
                x += g[1]
        elif it[0] == "blob":
            pts = []
            for a in np.linspace(0, 2 * np.pi, 9)[:-1]:
                rr = rng.uniform(0.6, 1.0)
                pts.append((x + it[1] / 2 + np.cos(a) * it[1] / 2 * rr, cen + np.sin(a) * (rule + rng.uniform(15, 40)) * rr))
            dw.polygon(pts, fill=int(255 * rng.uniform(0.3, 0.6)), outline=200)
            x += it[1]
        else:
            x += it[1]
    if marker:  # boxed sign in the middle of the start gap (wraps to x near C)
        mx = (C - start_gap / 2.0 - mk_w / 2.0) % C
        dw.rectangle([mx, cen - rule - 6, mx + mk_w, cen + rule + 6], outline=210, width=sw)
        dw.line([(mx, cen), (mx + mk_w, cen)], fill=210, width=sw)
    # rules and neighbour bands
    for o in (-rule, rule):
        dw.line([(0, cen + o), (W, cen + o)], fill=int(255 * rng.uniform(0.25, 0.5)), width=1 + int(rng.random() < 0.5))
    for sgn in (-1, 1):
        if rng.random() < 0.6:
            off2 = sgn * rng.uniform(70, 100)
            xx = 0.0
            while xx < W:
                ww = xh * rng.uniform(1.5, 4.5)
                dw.ellipse([xx, cen + off2 - xh / 2, xx + ww, cen + off2 + xh / 2], outline=150, width=sw)
                xx += ww + xh * rng.uniform(0.3, 1.0)
    A = np.asarray(mask, np.float32) / 255.0
    # ---- warp onto a page image
    th0 = rng.uniform(0, 2 * np.pi)
    a1, p1 = rng.uniform(0, 0.006) * R, rng.uniform(0, 2 * np.pi)
    a2, p2 = rng.uniform(0, 0.005) * R, rng.uniform(0, 2 * np.pi)
    S = int(2 * (R + 200))
    cx = cy = S / 2.0
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    dx = xx - cx; dy = yy - cy
    rad = np.sqrt(dx * dx + dy * dy)
    th = np.mod(np.arctan2(dx, -dy), 2 * np.pi)  # clockwise from 12
    Rth = R + a1 * np.cos(th - p1) + a2 * np.cos(2 * th - p2)
    rowf = rad - Rth + cen
    colf = np.mod(th - th0, 2 * np.pi) / (2 * np.pi) * C
    inb = (rowf >= 0) & (rowf < Hs - 1)
    ink = np.zeros((S, S), np.float32)
    ri = np.clip(np.round(rowf), 0, Hs - 1).astype(int); ci = np.clip(colf.astype(int), 0, W - 1)
    ink[inb] = A[ri[inb], ci[inb]]
    # parchment with stains, ink, noise, blur
    bg = 200 + rng.normal(0, 3)
    lowf = np.zeros((S // 64 + 2, S // 64 + 2), np.float32)
    lowf += rng.normal(0, 10, lowf.shape)
    from PIL import Image as _I
    stain = np.asarray(_I.fromarray(lowf).resize((S, S), _I.BICUBIC), np.float32)
    img = (bg + stain) * (1 - 0.9 * ink)
    img += rng.normal(0, 7, img.shape).astype(np.float32)
    p = np.pad(img, 1, mode="edge")
    img = (p[:-2, 1:-1] + p[1:-1, 1:-1] + p[2:, 1:-1]) / 3.0
    p = np.pad(img, 1, mode="edge")
    img = (p[1:-1, :-2] + p[1:-1, 1:-1] + p[1:-1, 2:]) / 3.0
    truth = dict(R=R, cx=cx, cy=cy, th_start=float(th0), xh=xh, rot=int(rot), crowd=crowd, marker=bool(marker),
                 start_gap_px=float(start_gap), n_intr=int(len(intr)), n_wide=int(len(wide)), F=float(F),
                 word_th={int(k): float((th0 + v / C * 2 * np.pi) % (2 * np.pi)) for k, v in word_x.items()})
    return np.clip(img, 0, 255).astype(np.float32), truth


def synth_case(words_units, rot, seed, letters=False):
    rng = np.random.default_rng(seed)
    im, tr = render_ring(words_units, rot, rng, letters=letters)
    # input centre displaced by up to 2% R, anchor radius off by up to 5 px
    d = rng.uniform(0, 0.02) * tr["R"]; a = rng.uniform(0, 2 * np.pi)
    cx0, cy0 = tr["cx"] + d * np.cos(a), tr["cy"] + d * np.sin(a)
    r0 = tr["R"] + rng.uniform(-5, 5)
    return im, tr, (cx0, cy0, 10.0, r0)


def cyc_dist(a, b, n):
    d = abs(a - b) % n
    return min(d, n - d)


# ------------------------------------------------------------------ tests
def poisbin_upper(ps, k):
    """P(X >= k) for X = sum of independent Bernoulli(p_i)."""
    dist = np.zeros(len(ps) + 1); dist[0] = 1.0
    for p in ps:
        dist[1:] = dist[1:] * (1 - p) + dist[:-1] * p
        dist[0] *= (1 - p)
    return float(dist[k:].sum())


def holm(ps):
    return G.holm(ps)


def load_params():
    f = RES / "params.json"
    prm = dict(DEFAULT_PARAMS)
    if f.exists():
        prm.update(json.load(open(f))["params"])
    return prm
