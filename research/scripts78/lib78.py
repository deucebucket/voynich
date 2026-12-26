#!/usr/bin/env python3
"""Round 78 shared code (prereg scripts78/PREREG78_LAYOUT_REGISTER.md): corpus, layout types, blocks,
features, polar unroll of page images."""
import collections, json, math, pathlib, re, sys
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts10"))
import lib10 as L  # noqa: E402

RES = BASE / "results78"; RES.mkdir(exist_ok=True)
DAT = BASE / "data78"; DAT.mkdir(exist_ok=True)
SRC = BASE / "library/manuscripts/voynich/source"
ZL = BASE / "ledger/sources/voynich_nu_transliterations/ZL3b-n.txt"

LAYOUTS = ["PARA", "PISO", "RING", "RAD", "LABEL"]
END_CLASSES = ["y", "n", "l", "r", "s", "m", "o", "other"]
EXCLUDED_RINGS = {"f57v:3", "f57v:5"}


def layout_of(tok):
    loc = tok["loc"] or ""
    code = loc[1:] if loc and not loc[0].isalpha() else loc
    k = code[:1]
    if k == "P":
        return "PARA" if code in ("P0", "P1") else "PISO"
    return {"C": "RING", "R": "RAD", "L": "LABEL"}.get(k)


def zl_headers():
    out = collections.OrderedDict()
    for line in open(ZL, encoding="utf-8", errors="replace"):
        m = re.match(r"^<(f\w+)>\s+<!(.*)>", line)
        if m:
            out[m.group(1)] = dict(re.findall(r"\$(\w)=(\S+?)(?=\s|$)", m.group(2)))
    return out


def bifolium_map(pages):
    """page -> 'Q.B' from the ZL page headers; pages without a header take the nearest headed page
    of the same quire (by list order), fRos -> quire N bifolium of f85r1 (the foldout)."""
    zh = zl_headers()
    out, fixed = {}, {}
    keys = list(zh)
    for p in pages:
        d = zh.get(p)
        if d and "Q" in d and "B" in d:
            out[p] = f"{d['Q']}.{d['B']}"
    for p in pages:
        if p in out:
            continue
        ref = {"fRos": "f85r1"}.get(p)
        if ref is None:
            base = re.match(r"(f\d+[rv])", p)
            cands = [k for k in keys if base and k.startswith(base.group(1))]
            ref = cands[0] if cands else None
        if ref and ref in zh and "Q" in zh[ref]:
            out[p] = f"{zh[ref]['Q']}.{zh[ref]['B']}"
            fixed[p] = ref
        else:
            out[p] = "?" + p
            fixed[p] = None
    return out, fixed


def load_units(tokens=None):
    """Units = ZL locus lines (ln). Returns list of dicts with words (list of unit lists), layout, blocks."""
    if tokens is None:
        tokens = L.load_corpus("voynich_all", version="10b")
    units = collections.OrderedDict()
    for t in tokens:
        lay = layout_of(t)
        if lay is None:
            continue
        u = units.get(t["ln"])
        if u is None:
            u = units[t["ln"]] = dict(ln=t["ln"], pg=t["pg"], lay=lay, loc=t["loc"], hd=t["hd"], cu=t["cu"],
                                      se=t["se"], words=[], w=[], sa=[])
        u["words"].append(list(t["u"]))
        u["w"].append(t["w"])
        u["sa"].append(t.get("sa"))
    units = list(units.values())
    bif, _ = bifolium_map(sorted({u["pg"] for u in units}))
    for u in units:
        u["bif"] = bif[u["pg"]]
        u["scr"] = f"{u['hd']}|{u['cu']}"
    return units


# ------------------------------------------------------------------ features
def f_o(units):
    return bool(units) and units[0] == "o"


def f_otok(units):
    return len(units) >= 2 and units[0] == "o" and units[1] in ("t", "k")


def f_qo(units):
    return bool(units) and units[0] == "qo"


def end_class(units):
    if not units:
        return "other"
    e = units[-1]
    return e if e in END_CLASSES else "other"


def letters_units(word):
    """language controls: letters as units, with 'qo' kept as one unit so F_qo is defined."""
    return ["qo"] + list(word[2:]) if word.startswith("qo") else list(word)


# ------------------------------------------------------------------ images
def load_gray(fname):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    return np.asarray(Image.open(SRC / fname).convert("L"), dtype=np.float32)


def unroll(im, cx, cy, r0, r1, dr=1.0, dth=0.25):
    """polar unroll: rows = radius r0..r1 step dr, cols = angle 0..360 clockwise from 12 o'clock."""
    th = np.deg2rad(np.arange(0, 360, dth))
    rr = np.arange(r0, r1, dr)
    X = cx + np.sin(th)[None, :] * rr[:, None]
    Y = cy - np.cos(th)[None, :] * rr[:, None]
    ok = (X >= 0) & (X < im.shape[1] - 1) & (Y >= 0) & (Y < im.shape[0] - 1)
    Xi = np.clip(X, 0, im.shape[1] - 1).astype(int)
    Yi = np.clip(Y, 0, im.shape[0] - 1).astype(int)
    P = im[Yi, Xi]
    P[~ok] = np.nan
    return P, rr


def refine_centre(im, cx, cy, r0, r1, span=200, steps=(20, 5, 2)):
    """Centre that makes concentric rules/text bands sharpest: maximise the sd of the angular-mean
    darkness profile over radius (coarse grid, then finer)."""
    def score(x, y):
        P, _ = unroll(im, x, y, r0, r1, dr=2.0, dth=1.0)
        prof = np.nanmean(P, axis=1)
        prof = prof[np.isfinite(prof)]
        return float(np.std(np.diff(prof))) if len(prof) > 10 else -1
    best = (score(cx, cy), cx, cy)
    sp = span
    for st in steps:
        bx, by = best[1], best[2]
        for dx in np.arange(-sp, sp + 1, st):
            for dy in np.arange(-sp, sp + 1, st):
                s = score(bx + dx, by + dy)
                if s > best[0]:
                    best = (s, bx + dx, by + dy)
        sp = st * 2
    return best[1], best[2], best[0]


# ------------------------------------------------------------------ paired layout contrast (test A)
FEATS = ["F_o", "F_otok", "F_qo", "F_end"]
DIRECTION = {"F_o": 1, "F_otok": 1, "F_qo": -1, "F_end": 1}


def unit_stats(units, pos="TOK"):
    """per unit: n (tokens scored), counts of F_o, F_otok, F_qo, end-class count vector."""
    n = np.zeros(len(units)); fo = np.zeros(len(units)); fk = np.zeros(len(units)); fq = np.zeros(len(units))
    ec = np.zeros((len(units), len(END_CLASSES)))
    for i, u in enumerate(units):
        ws = u["words"] if pos == "TOK" else u["words"][:1]
        n[i] = len(ws)
        for w in ws:
            fo[i] += f_o(w); fk[i] += f_otok(w); fq[i] += f_qo(w)
            ec[i, END_CLASSES.index(end_class(w))] += 1
    return dict(n=n, F_o=fo, F_otok=fk, F_qo=fq, ec=ec)


def _tvd(a, b):
    sa, sb = a.sum(), b.sum()
    if sa == 0 or sb == 0:
        return 0.0
    return 0.5 * float(np.abs(a / sa - b / sb).sum())


def paired_test(units, lay, block, X, feat, pos="TOK", n_perm=5000, n_tvd=200, seed=78000, stats=None,
                min_x=None, min_p=None, ref="PARA"):
    """Within-block paired contrast X vs ref. lay: array of layout labels per unit (may be permuted by
    callers); block: array of block ids per unit. Returns dict with D, p_sign, p_perm, p, blocks."""
    st = stats if stats is not None else unit_stats(units, pos)
    lay = np.asarray(lay); block = np.asarray(block)
    dx, dp = (3, 10) if pos == "TOK" else (2, 5)
    min_x = dx if min_x is None else min_x
    min_p = dp if min_p is None else min_p
    rng = np.random.default_rng(seed)
    blocks = []
    for b in np.unique(block):
        idx = np.where((block == b) & ((lay == X) | (lay == ref)))[0]
        isx = lay[idx] == X
        if pos == "TOK":
            nx, npr = st["n"][idx][isx].sum(), st["n"][idx][~isx].sum()
        else:
            nx, npr = isx.sum(), (~isx).sum()
        if nx < min_x or npr < min_p:
            continue
        blocks.append((b, idx, isx))
    if not blocks:
        return dict(D=None, n_blocks=0)

    def d_of(idx, mask, tvd_mean=None):
        n = st["n"][idx]
        if feat == "F_end":
            e = st["ec"][idx]
            t = _tvd(e[mask].sum(0), e[~mask].sum(0))
            return t - (tvd_mean or 0.0)
        f = st[feat][idx]
        return f[mask].sum() / n[mask].sum() - f[~mask].sum() / n[~mask].sum()

    rows, perm_keys = [], []
    for b, idx, isx in blocks:
        n = st["n"][idx]
        nx, npr = n[isx].sum(), n[~isx].sum()
        w = nx * npr / (nx + npr)
        tm = 0.0
        if feat == "F_end":
            tv = []
            for _ in range(n_tvd):
                m = rng.permutation(isx)
                tv.append(_tvd(st["ec"][idx][m].sum(0), st["ec"][idx][~m].sum(0)))
            tm = float(np.mean(tv))
        rows.append(dict(block=str(b), nx=float(nx), npara=float(npr), ux=int(isx.sum()), up=int((~isx).sum()),
                         w=float(w), d=float(d_of(idx, isx, tm)), tvd_mean=tm))
    d = np.array([r["d"] for r in rows]); w = np.array([r["w"] for r in rows])
    D = float((w * d).sum() / w.sum())
    sgn = DIRECTION[feat]
    # null 1: sign flip over blocks
    k = len(d)
    if k <= 16:
        S = ((np.arange(2 ** k)[:, None] >> np.arange(k)[None, :]) & 1) * 2 - 1
    else:
        S = rng.choice([-1, 1], size=(20000, k))
    Dn = (S * (w * d)[None, :]).sum(1) / w.sum()
    p_sign = float(np.mean(sgn * Dn >= sgn * D - 1e-12))
    # null 2: whole-locus label permutation within block (block weights recomputed per permutation)
    num = np.zeros(n_perm); den = np.zeros(n_perm)
    for (b, idx, isx), r in zip(blocks, rows):
        m = len(idx); nxu = isx.sum()
        keys = rng.random((n_perm, m))
        order = np.argsort(keys, axis=1)
        M = np.zeros((n_perm, m), bool)
        np.put_along_axis(M, order[:, :nxu], True, axis=1)
        n = st["n"][idx]
        nx = M @ n; npr = n.sum() - nx
        ok = (nx > 0) & (npr > 0)
        if feat == "F_end":
            e = st["ec"][idx]
            ex = M.astype(float) @ e; ep = e.sum(0)[None, :] - ex
            px = ex / np.maximum(ex.sum(1, keepdims=True), 1e-12); pp = ep / np.maximum(ep.sum(1, keepdims=True), 1e-12)
            dd = 0.5 * np.abs(px - pp).sum(1) - r["tvd_mean"]
        else:
            f = st[feat][idx]
            fx = M @ f; fp = f.sum() - fx
            dd = np.where(ok, fx / np.maximum(nx, 1e-12) - fp / np.maximum(npr, 1e-12), 0.0)
        ww = np.where(ok, nx * npr / np.maximum(nx + npr, 1e-12), 0.0)
        num += ww * dd; den += ww
    Dp = num / np.maximum(den, 1e-12)
    p_perm = float((1 + np.sum(sgn * Dp >= sgn * D - 1e-12)) / (n_perm + 1))
    return dict(X=X, feat=feat, pos=pos, D=D, mean_d=float(d.mean()), n_blocks=k,
                n_pos=int(np.sum(sgn * d > 0)), p_sign=p_sign, p_perm=p_perm, p=max(p_sign, p_perm),
                null_perm_mean=float(Dp.mean()), null_perm_sd=float(Dp.std()), blocks=rows)


def holm(ps):
    ps = np.asarray(ps, float); m = len(ps); order = np.argsort(ps)
    adj = np.empty(m); run = 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (m - r) * ps[i])); adj[i] = run
    return adj.tolist()


# ------------------------------------------------------------------ ring tracking and ink profile (test B)
DTH = 0.25


def darkness_strip(im, cx, cy, r0, r1):
    P, rr = unroll(im, cx, cy, max(r0, 5), r1, dr=1.0, dth=DTH)
    return np.nan_to_num(255.0 - P, nan=0.0), rr


def track_ring(im, cx, cy, theta0, rad0, half=45, search=10, block=20, nharm=3):
    """Track a ring band around the full circle starting from an eye anchor (theta0 deg, rad0 px).
    Returns rc (radius of band centre per 0.25-degree column) and diagnostics."""
    lo = max(rad0 - 450, 5); hi = rad0 + 450
    D, rr = darkness_strip(im, cx, cy, lo, hi)
    ncol = D.shape[1]; nb = ncol // block
    prof = np.stack([D[:, b * block:(b + 1) * block].mean(1) for b in range(nb)], axis=1)  # (r, nb)
    prof = prof - np.median(prof, axis=0, keepdims=True)
    b0 = int(theta0 / DTH) // block
    centres = np.full(nb, np.nan)
    c = rad0 - lo
    centres[b0] = c
    tmpl = prof[int(c) - half:int(c) + half + 1, b0].copy()
    for step in range(1, nb):
        b = (b0 + step) % nb
        best, bs = -np.inf, 0
        for s in range(-search, search + 1):
            cc = int(c) + s
            if cc - half < 0 or cc + half + 1 > prof.shape[0]:
                continue
            seg = prof[cc - half:cc + half + 1, b]
            v = float(np.dot(seg - seg.mean(), tmpl - tmpl.mean()) /
                      (np.linalg.norm(seg - seg.mean()) * np.linalg.norm(tmpl - tmpl.mean()) + 1e-9))
            if v > best:
                best, bs = v, s
        c = c + bs
        centres[b] = c
        tmpl = 0.7 * tmpl + 0.3 * prof[int(c) - half:int(c) + half + 1, b]
    # closure: the step after the last block should return to b0's centre; spread the error linearly
    order = [(b0 + s) % nb for s in range(nb)]
    err = centres[order[-1]] - centres[b0]
    seq = np.array([centres[b] for b in order]) - err * np.arange(nb) / nb
    for b, v in zip(order, seq):
        centres[b] = v
    # Fourier smooth
    th = (np.arange(nb) + 0.5) * block * DTH
    A = [np.ones(nb)]
    for h in range(1, nharm + 1):
        A += [np.sin(np.deg2rad(h * th)), np.cos(np.deg2rad(h * th))]
    A = np.stack(A, 1)
    coef, *_ = np.linalg.lstsq(A, centres, rcond=None)
    thc = (np.arange(ncol) + 0.5) * DTH
    Ac = [np.ones(ncol)]
    for h in range(1, nharm + 1):
        Ac += [np.sin(np.deg2rad(h * thc)), np.cos(np.deg2rad(h * thc))]
    rc = np.stack(Ac, 1) @ coef + lo
    resid = float(np.sqrt(np.mean((A @ coef - centres) ** 2)))
    return rc, dict(closure_err=float(err), fourier_resid=resid)


def flat_band(im, cx, cy, rc, half=45):
    """Flattened band: rows = offsets -half..half around rc(theta)."""
    off = np.arange(-half, half + 1)
    th = np.deg2rad((np.arange(len(rc)) + 0.5) * DTH)
    R = rc[None, :] + off[:, None]
    X = cx + np.sin(th)[None, :] * R; Y = cy - np.cos(th)[None, :] * R
    ok = (X >= 0) & (X < im.shape[1] - 1) & (Y >= 0) & (Y < im.shape[0] - 1)
    P = im[np.clip(Y, 0, im.shape[0] - 1).astype(int), np.clip(X, 0, im.shape[1] - 1).astype(int)]
    P = P.astype(float); P[~ok] = np.nan
    return P, off


def band_rows(P, off, text_half=22, rule_frac=0.45):
    """Rows of the flattened band between the rule lines that enclose offset 0 (rules = offsets where
    more than rule_frac of the columns are dark); without rules, |offset| <= text_half."""
    med = np.nanmedian(P); p2 = np.nanpercentile(P, 2)
    dark = P < (med - 0.45 * (med - p2))
    frac = np.nanmean(dark, axis=1)
    rules = [o for o, f in zip(off, frac) if f > rule_frac]
    below = [o for o in rules if o < -3]; above = [o for o in rules if o > 3]
    lo = (max(below) + 4) if below else -text_half
    hi = (min(above) - 4) if above else text_half
    lo = max(lo, -text_half - 10); hi = min(hi, text_half + 10)
    rows = (off >= lo) & (off <= hi)
    return rows, dict(lo=int(lo), hi=int(hi), rules=[int(r) for r in rules])


def ink_profile(P, rows, empty=0.02):
    B = P[rows]
    med = np.nanmedian(B); p2 = np.nanpercentile(B, 2)
    dark = (B < (med - 0.45 * (med - p2))) & np.isfinite(B)
    ink = dark.mean(0)
    k = np.array([1, 1, 1]) / 3.0
    ink_s = np.convolve(np.r_[ink[-1:], ink, ink[:1]], k, mode="valid")
    return ink_s, ink_s < empty
