#!/usr/bin/env python3
"""Font v5 step 1: the scribes' pen, measured from the manuscript.

Per hand (1-5, and all hands for the unified family), from the clean round-112 instances of the common units
(a o e y d i n l r ch sh k t, <= 60 per hand and unit, fq02 crop cache, native page resolution):
  - view: the workshop CLAHE clip 2.5 view of the flattened page (fq_common.clahe_view), ink dark;
  - centreline: Zhang-Suen skeleton of the instance's own ink (fq_common.own_ink), pixels within 2 px of an end
    or a junction dropped (joins and caps are not pen width);
  - local direction: principal axis of the skeleton in a 7 x 7 window;
  - width: full width at half maximum of the darkness profile across the stroke (0.25 px steps, bilinear), with
    paper = the crop's 30th darkness percentile and peak = the profile maximum within 1.5 px of the centreline.
    FWHM does not depend on an ink threshold, so it is the pen, not the threshold's halo;
  - scale: width / page x-height (median own-ink height of the page's clean o, as fq02), so hands written at
    different sizes are comparable and the result maps straight to font units (x-height = 400 units).
  - contrast: a broad-nib model w(theta) = w_thin + (w_thick - w_thin) * |sin(theta - phi)| fitted by grid search
    over the nib angle phi (5 degree steps) and least squares for w_thin, w_thick; contrast = w_thick / w_thin.
    A null for the contrast: the same fit with the stroke directions shuffled within each instance (30 seeds);
    the contrast counts only if it beats the shuffled fits (z >= 3).
  - the same widths for the v3 and v4 font glyphs of each family (2 x median distance transform on the skeleton of
    a 2x canvas raster (x-height 96 px); x-height = 400 units), so the font weight can be compared with the pen.
  - controls (argument 'control'): synthetic instances written with a known pen (x-height 24 px as the pages,
    photographic blur sigma 0.8 px, paper / ink tones and noise like the crops, then the same CLAHE view, ink mask
    and measurement): a broad nib (width 0.15 x-height, contrast 1.5, angle 30 deg) must be recovered (positive
    control), a round pen (contrast 1.0) must not show contrast above its shuffled null (negative control).
  - photographic blur (argument 'psf'): see photo_psf; used by the line comparison sheets (fq12).
-> results_fontqa/v5/pen.json, results_fontqa/v5/pen_controls.json
"""
import json
import pathlib
import sys

import numpy as np
import cv2

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fq_common as K  # noqa: E402

UNITS = ["a", "o", "e", "y", "d", "i", "n", "l", "r", "ch", "sh", "k", "t"]
PER = 60
HANDS = ["1", "2", "3", "4", "5", None]
NULL_SEEDS = 30


def bilinear(img, x, y):
    H, W = img.shape
    x = np.clip(x, 0, W - 1.001)
    y = np.clip(y, 0, H - 1.001)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - x0, y - y0
    return (img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x0 + 1] * fx * (1 - fy)
            + img[y0 + 1, x0] * (1 - fx) * fy + img[y0 + 1, x0 + 1] * fx * fy)


def measure(r):
    """-> list of (width / xh, theta) along one instance's centreline."""
    ink = r["ink"].astype(bool)
    if ink.sum() < 20:
        return []
    dark = 255.0 - r["clahe"].astype(np.float32)
    paper = float(np.percentile(dark, 30))
    sk = K.thin(ink)
    nb = cv2.filter2D(sk.astype(np.float32), -1, np.ones((3, 3), np.float32), borderType=cv2.BORDER_CONSTANT) - sk
    special = sk & ((nb == 1) | (nb >= 3))
    bad = K.dil(special, 2)
    ys, xs = np.nonzero(sk & ~bad)
    out = []
    steps = np.arange(-4.0, 4.01, 0.25)
    for y, x in zip(ys, xs):
        wy, wx = np.nonzero(sk[max(0, y - 3):y + 4, max(0, x - 3):x + 4])
        if len(wx) < 4:
            continue
        P = np.stack([wx, wy], 1).astype(float)
        P -= P.mean(0)
        w, v = np.linalg.eigh(P.T @ P)
        d = v[:, 1]
        if w[1] < 3 * max(w[0], 1e-6):
            continue                                   # curl / blob: no clean direction
        n = np.array([-d[1], d[0]])
        prof = bilinear(dark, x + steps * n[0], y + steps * n[1])
        c = len(steps) // 2
        peak = prof[c - 6:c + 7].max()
        if peak - paper < 25:
            continue
        half = paper + 0.5 * (peak - paper)
        above = prof >= half
        i = int(np.argmax(prof[c - 6:c + 7])) + c - 6
        lo = i
        while lo > 0 and above[lo - 1]:
            lo -= 1
        hi = i
        while hi < len(prof) - 1 and above[hi + 1]:
            hi += 1
        if lo == 0 or hi == len(prof) - 1:
            continue                                   # profile runs into other ink: not a single stroke
        # sub-step crossings
        def cross(a, b):
            pa, pb = prof[a], prof[b]
            return steps[a] + (half - pa) / (pb - pa + 1e-9) * (steps[b] - steps[a])
        wdt = cross(hi + 1, hi) - cross(lo - 1, lo)
        theta = float(np.arctan2(d[1], d[0])) % np.pi
        out.append((abs(wdt) / r["xh"], theta))
    return out


def nib_fit(W, T):
    best = None
    for phi in np.deg2rad(np.arange(0, 180, 5)):
        s = np.abs(np.sin(T - phi))
        A = np.stack([1 - s, s], 1)
        coef, *_ = np.linalg.lstsq(A, W, rcond=None)
        res = float(np.mean((A @ coef - W) ** 2))
        if best is None or res < best[0]:
            best = (res, float(phi), float(coef[0]), float(coef[1]))
    res, phi, thin_, thick = best
    lo, hi = min(thin_, thick), max(thin_, thick)
    return dict(phi_deg=round(np.rad2deg(phi), 1), w_thin=round(lo, 4), w_thick=round(hi, 4),
                contrast=round(hi / lo, 3) if lo > 0 else None, mse=res)


def font_width(ttf, names=("o", "a", "e", "y", "d", "i", "n", "l", "r", "lig_ch")):
    polys, _ = K.font_glyphs(ttf)
    vals = []
    for n in names:
        if not polys.get(n):
            continue
        G = K.raster(polys[n], scale=K.PX * 2, shape=(K.CH * 2, K.CW * 2), base_row=K.BASE_ROW * 2)
        dt = cv2.distanceTransform(G.astype(np.uint8), cv2.DIST_L2, 5)
        v = dt[K.thin(G)]
        if v.size:
            vals.append(2 * float(np.median(v)) / (K.XH * 2))
    return round(float(np.median(vals)), 4) if vals else None


def synth_instances(w, contrast, phi_deg, n, seed, xh=24):
    """synthetic crops written with a known elliptical nib (see the docstring)."""
    from stroketrace import penstroke as PS
    g = np.random.default_rng(seed)
    out = []
    thick = w * xh * 2 * contrast / (1 + contrast)
    thin_ = thick / contrast
    nib = dict(w_thin=thin_ * 4, w_thick=thick * 4, phi=np.deg2rad(phi_deg))
    for i in range(n):
        H = W = 4 * xh
        strokes = []
        for _ in range(g.integers(2, 4)):
            t = np.linspace(0, 1, 60)
            p0, p1, p2 = g.uniform(0.25 * W, 0.75 * W, (3, 2))
            pts = ((1 - t) ** 2)[:, None] * p0 + (2 * (1 - t) * t)[:, None] * p1 + (t ** 2)[:, None] * p2
            strokes.append(dict(pts=pts * 4))
        big = PS.render(strokes, nib, (H * 4, W * 4))
        ink = cv2.resize(big.astype(np.float32) / 255, (W, H), interpolation=cv2.INTER_AREA)
        ink = cv2.GaussianBlur(ink, (0, 0), 0.8)
        raw = 200 - 120 * ink + g.normal(0, 6, ink.shape)
        raw = np.clip(raw, 0, 255).astype(np.uint8)
        flat = K.flat_view(raw)
        cl = K.clahe_view(flat)
        m = K.ink_mask(flat, cl)
        out.append(dict(ink=m, clahe=cl, xh=float(xh)))
    return out


def controls():
    res = {}
    for name, (w, c, phi) in {"positive_broad_nib": (0.15, 1.5, 30.0), "negative_round_pen": (0.15, 1.0, 30.0)}.items():
        inst = [np.array(m) for m in (measure(r) for r in synth_instances(w, c, phi, 120, K.SEED)) if len(m) >= 3]
        A = np.concatenate(inst)
        fit = nib_fit(A[:, 0], A[:, 1])
        null = np.array([nib_fit(A[:, 0], np.concatenate([np.random.default_rng(K.SEED + s).permutation(a[:, 1]) for a in inst]))["contrast"]
                         for s in range(NULL_SEEDS)])
        z = (fit["contrast"] - null.mean()) / (null.std() + 1e-9)
        res[name] = dict(true=dict(width=w, contrast=c, phi_deg=phi), median=round(float(np.median(A[:, 0])), 4), nib=fit,
                         null=dict(mean=round(float(null.mean()), 3), sd=round(float(null.std()), 4), z=round(float(z), 2)),
                         mean_width=round(float(0.5 * (fit["w_thin"] + fit["w_thick"])), 4))
        print(name, res[name], flush=True)
    K.dump(K.OUT / "v5" / "pen_controls.json", res)


def photo_psf():
    """the photographs' blur: on clean o a e y d instances (<= 60 each, raw page crops, no tone curve), the 10-90% rise
    of each side of a stroke's darkness profile; sigma = median rise / 2.56 (Gaussian edge).  Also the raw-view widths
    at half and at a quarter of the peak (the Manuscript ink filter darkens a stroke's soft edge, so a stroke looks
    about as wide as its quarter-height width there)."""
    rng = np.random.default_rng(K.SEED)
    rises, fw, w25 = [], [], []
    steps = np.arange(-5, 5.01, 0.25)
    for u in ["o", "a", "e", "y", "d"]:
        its = [r for r in K.load_instances(u) if r["clean"]]
        rng.shuffle(its)
        for r in its[:60]:
            ink = r["ink"].astype(bool)
            if ink.sum() < 20:
                continue
            dark = 255.0 - r["raw"].astype(np.float32)
            paper = float(np.percentile(dark, 30))
            sk = K.thin(ink)
            ys, xs = np.nonzero(sk)
            for y, x in list(zip(ys, xs))[::3]:
                wy, wx = np.nonzero(sk[max(0, y - 3):y + 4, max(0, x - 3):x + 4])
                if len(wx) < 4:
                    continue
                Q = np.stack([wx, wy], 1).astype(float)
                Q -= Q.mean(0)
                w, v = np.linalg.eigh(Q.T @ Q)
                d = v[:, 1]
                if w[1] < 3 * max(w[0], 1e-6):
                    continue
                n = np.array([-d[1], d[0]])
                prof = bilinear(dark, x + steps * n[0], y + steps * n[1])
                c = len(steps) // 2
                pk = prof[c - 6:c + 7].max()
                if pk - paper < 25:
                    continue

                def width(frac):
                    t = paper + frac * (pk - paper)
                    a = prof >= t
                    i = int(np.argmax(prof[c - 6:c + 7])) + c - 6
                    lo = i
                    while lo > 0 and a[lo - 1]:
                        lo -= 1
                    hi = i
                    while hi < len(prof) - 1 and a[hi + 1]:
                        hi += 1
                    return None if (lo == 0 or hi == len(prof) - 1) else (hi - lo) * 0.25
                ws = [width(f) for f in (0.5, 0.25, 0.9, 0.1)]
                if None in ws:
                    continue
                fw.append(ws[0] / r["xh"])
                w25.append(ws[1] / r["xh"])
                rises.append((ws[3] - ws[2]) / 2)
    res = dict(n_profiles=len(fw), edge_rise_10_90_px=round(float(np.median(rises)), 3),
               sigma_px=round(float(np.median(rises)) / 2.56, 3), fwhm_raw_xh=round(float(np.median(fw)), 4),
               width_quarter_raw_xh=round(float(np.median(w25)), 4))
    f = K.OUT / "v5" / "pen_controls.json"
    d = json.loads(f.read_text()) if f.exists() else {}
    d["photo_psf"] = res
    K.dump(f, d)
    print(res)


def main():
    if sys.argv[1:] == ["control"]:
        return controls()
    if sys.argv[1:] == ["psf"]:
        return photo_psf()
    rng = np.random.default_rng(K.SEED)
    res = {}
    for hand in HANDS:
        W, T, inst = [], [], []
        per_unit = {}
        for u in UNITS:
            its = [r for r in K.load_instances(u) if r["clean"] and (hand is None or str(r["hand"]) == hand)]
            rng.shuffle(its)
            uw = []
            for r in its[:PER]:
                m = measure(r)
                if len(m) < 3:
                    continue
                a = np.array(m)
                inst.append(a)
                uw += list(a[:, 0])
            if uw:
                per_unit[u] = dict(n_px=len(uw), median=round(float(np.median(uw)), 4))
        if not inst:
            continue
        A = np.concatenate(inst)
        W, T = A[:, 0], A[:, 1]
        fit = nib_fit(W, T)
        null = []
        for s in range(NULL_SEEDS):
            g = np.random.default_rng(K.SEED + s)
            Ts = np.concatenate([g.permutation(a[:, 1]) for a in inst])
            null.append(nib_fit(W, Ts)["contrast"])
        null = np.array(null, float)
        z = (fit["contrast"] - null.mean()) / (null.std() + 1e-9)
        key = hand or "all"
        res[key] = dict(n_instances=len(inst), n_px=int(len(W)), median=round(float(np.median(W)), 4),
                        iqr=[round(float(np.percentile(W, 25)), 4), round(float(np.percentile(W, 75)), 4)],
                        nib=fit, contrast_null=dict(mean=round(float(null.mean()), 3), sd=round(float(null.std()), 4),
                                                    z=round(float(z), 2), ratio=round(float(fit["contrast"] / null.mean()), 3)),
                        modulated=bool(z >= 3 and fit["contrast"] >= 1.15), per_unit=per_unit)
        print(key, res[key]["median"], fit, res[key]["contrast_null"], flush=True)
    fonts = {}
    for fam in ["VoynichWorkshop"] + [f"VoynichWorkshop-Hand{i}" for i in range(1, 6)]:
        fonts[fam] = dict(v3=font_width(K.BASE / "results95/font_v3/fonts" / fam / f"{fam}.ttf"),
                          v4=font_width(K.OUT / "fonts_v4" / fam / f"{fam}.ttf"))
        print(fam, fonts[fam], flush=True)
    K.dump(K.OUT / "v5" / "pen.json", dict(
        note="stroke width as a fraction of the x-height (font: x-height = 400 units); FWHM of the darkness profile across "
             "the stroke in the CLAHE 2.5 view, clean round-112 instances", hands=res, fonts=fonts))


if __name__ == "__main__":
    main()
