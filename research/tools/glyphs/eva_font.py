#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""EVA symbol font for the Voynich manuscript, traced from the manuscript's own glyphs.

Type EVA text (ZL / IVTFF style) and it displays as the manuscript's glyph shapes, like Webdings:
`daiin.chol` -> the image shapes of d a i i n, a word space, the ch bench, o, l.

This is Voynich-specific glue on top of the generic round-22 tool (`tools/glyphs/`); it lives
here because it reuses that tool's aligner and outline code.  CPU only, no network.

Pipeline (each stage caches into results30/work/):

1. Alignment (as scripts28/281): the round-22 image glyph pieces (results22/transcription_auto.json,
   boxes in the round-17 deskewed darkness maps) are aligned to the corpus-10b units of the same lines
   (results22/reference.json) with the round-22 many-to-many aligner (glyphs/align.py).  Every reference
   unit that gets one or two image pieces of its own (1:1 or 2:1 operation) gives a crop: the union box
   of those pieces, re-cut at full resolution from results17/cache/dark/<page>.npz.  1:2 operations
   (one piece carrying two units) are not used.
2. Crops are put on a common canvas: scaled so the line's x-height (round-22 line `xh`) is XH px,
   placed vertically by the line's centre (`cy`), only ink inside the glyph's own box kept.
3. Prototype per unit: crops are aligned to a running template (cross-correlation, limited shift),
   the best-matching ones (top half, at most KEEP) are kept and their pixel-wise MEDIAN is the
   prototype.  Nothing is drawn by hand.
4. Extra sources for shapes the aligned set lacks:
   * gallows shape variants (round 28): crops from results28/gallows_meta.json selected by the round-28
     eye labels (results28/eye_labels_*.txt) and, where there are few, the round-28 automatic left-element
     feature (results28/features.json); plus the f66r margin column symbols (results28 boxes);
   * the f57v ring symbols (round 26, results26/f57v_symbols/crops.npz, upright crops);
   * the f49v margin column (boxes found here by eye on library/manuscripts/voynich/source/0098-f49v.jpg).
5. Outlines: prototype -> upsample, blur, threshold -> contours (OpenCV) -> TrueType quadratic
   outlines (polygon vertices used as off-curve points, i.e. a smooth B-spline through the trace).
   Font metrics: the 'o' prototype defines baseline (its ink bottom) and x-height (its ink height).
6. Font: base EVA letters at their ASCII codepoints; bench / ligature units (ch sh cth ckh cph cfh)
   as OpenType `liga` ligatures (and directly at PUA U+E001..); ZL odd glyphs @nnn; at U+E000+nnn
   and as ligatures of the typed code "@nnn;"; gallows variants and Owner's f57v composite at U+E100+.
   Codes that could not be traced get a marked placeholder (a box with the code number).
7. SVGs: every glyph as its own SVG on one common em box and baseline (results30/glyphs/), and
   component parts (results30/parts/) cut from the traced prototypes by region rules, each with the
   glyphs it occurs in and its anchor point.

Outputs: results30/voynich_eva.ttf, .woff2, glyphs/, parts/, specimen.png, f1r_line1_rendered.png,
glyph_table.json.  Usage:  python3 tools/glyphs/eva_font.py [stage ...]   (default: all)
"""
import collections
import json
import os
import pathlib
import re
import sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "4")
import numpy as np
import cv2

BASE = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE / "tools"))
from glyphs import align  # noqa: E402

R17, R22, R26, R28 = (BASE / f"results{n}" for n in (17, 22, 26, 28))
OUT = BASE / "results30"
WORK = OUT / "work"
SRC = BASE / "library" / "manuscripts" / "voynich" / "source"
ZL = BASE / "ledger" / "sources" / "voynich_nu_transliterations" / "ZL3b-n.txt"

# canonical canvas: x-height XH px, baseline (line centre + XH/2) at row BASE_ROW
XH, CH, CW, BASE_ROW = 40, 270, 280, 200      # 5 x-heights above the baseline: tall openers fit
KEEP, MAX_CROPS = 150, 800
SEED = 20261121
IMG_XH = 26.0          # x-height in px of page-image crops (page images are at the darkness-map scale)

# font units
UPM, F_XH, ASC, DESC = 1000, 400, 1050, -450
LSB = 30

LIGS = ["ch", "sh", "cth", "ckh", "cph", "cfh"]
LIG_PUA = {u: 0xE301 + i for i, u in enumerate(LIGS)}
AT_BASE = 0xE400        # @nnn; -> U+E400 + nnn  (U+E482 .. U+E4FF)
# U+E000..U+E077 are left free: the round-22 cluster font uses them, and the dashboard font merges both.
SPLIT = {"qo": ["q", "o"], "pch": ["p", "ch"], "tch": ["t", "ch"], "fch": ["f", "ch"], "dch": ["d", "ch"], "sch": ["s", "ch"]}

# gallows variants (round 28) and other PUA extras: name -> (codepoint, description)
VARIANTS = {
    "p_flatbar": (0xE500, "p (one leg) with a straight flat bar on the left instead of the left loop"),
    "p_hook": (0xE501, "p (one leg) with an open hook descending to the left instead of the left loop"),
    "f_flatbar": (0xE502, "f (one leg) with a straight flat bar on the left"),
    "f_hook": (0xE503, "f (one leg) with an open hook on the left"),
    "t_flatbar": (0xE504, "t (two legs) with a flat bar instead of the upper-left loop"),
    "t_hook": (0xE505, "t (two legs) with an open hook instead of the upper-left loop"),
    "p_mixed": (0xE506, "median of ALL aligned p crops (loop, hook, bar and plain left elements mixed); the base 'p' uses the eye-verified two-loop crops instead"),
    "f57v_l_over_d": (0xE507, "Owner's decomposition of the f57v composite: the ring's loop-with-tail 'l' stacked on 'd' (the '8'), stems crossing; built from parts, not traced as one glyph"),
}

# f49v left-margin column: (ZL locus, reading, approximate page box x0, y0, x1, y1) in 0098-f49v.jpg,
# placed by eye from full-resolution views (searched again for ink inside the box).
F49V = [("f49v.11", "@140", (865, 925, 925, 1005)), ("f49v.21", "@192", (830, 1385, 885, 1455)),
        ("f49v.27", "@140", (800, 1695, 850, 1770)), ("f49v.29", "@164", (800, 1790, 860, 1870)),
        ("f49v.35", "@192", (775, 2025, 830, 2100))]


def dump(path, obj):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, default=float))


# ------------------------------------------------------------------ 1. alignment
def stage_align():
    tr = json.loads((R22 / "transcription_auto.json").read_text())
    refj = json.loads((R22 / "reference.json").read_text())
    auto = align.auto_lines(tr)
    ref = {tuple(k.split("|", 1)): v for k, v in refj["lines"].items()}
    boxes, geo = {}, {}
    for pg in tr["pages"]:
        for ln in pg["lines"]:
            k = (str(pg["page"]), str(ln["line"]))
            boxes[k] = [g["box"] for w in ln["words"] for g in w["glyphs"]]
            geo[k] = (float(ln["cy"]), float(ln["xh"]))
    keys = sorted(k for k in auto if k in ref and auto[k] and ref[k])
    m = align.M2M().train([(auto[k], ref[k]) for k in keys])
    recs = []
    for k in keys:
        a, b = align.flatten(auto[k]), align.flatten(ref[k])
        ai, gi = {}, 0
        for i, s in enumerate(a):
            if s != align.SP:
                ai[i] = gi
                gi += 1
        i = j = 0
        for ca, ub in m.align(a, b):
            if len(ub) == 1 and ub[0] != align.SP and ca and all(c != align.SP for c in ca):
                bb = np.array([boxes[k][ai[i + q]] for q in range(len(ca))])
                recs.append(dict(page=k[0], line=k[1], unit=ub[0], op=f"{len(ca)}:1",
                                 box=[int(bb[:, 0].min()), int(bb[:, 1].min()), int(bb[:, 2].max()), int(bb[:, 3].max())],
                                 cy=geo[k][0], xh=geo[k][1]))
            i += len(ca)
            j += len(ub)
    dump(WORK / "aligned.json", dict(note="reference units with 1:1 or 2:1 image pieces (round-22 aligner)", n=len(recs),
                                     by_unit=dict(collections.Counter(r["unit"] for r in recs)), records=recs))
    print("aligned", len(recs), collections.Counter(r["unit"] for r in recs).most_common())


# ------------------------------------------------------------------ 2. crops on the common canvas
_dark = {}


def dark(page):
    if page not in _dark:
        if len(_dark) > 6:
            _dark.clear()
        _dark[page] = np.load(R17 / "cache" / "dark" / f"{page}.npz")["d"]
    return _dark[page]


def to_canvas(sub, ox, oy, s):
    """sub: float darkness patch whose top-left is at canvas-space offset (ox, oy) before scaling by s."""
    M = np.array([[s, 0, ox], [0, s, oy]], np.float32)
    return cv2.warpAffine(sub.astype(np.float32), M, (CW, CH), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_CONSTANT, borderValue=0)


def norm_ink(sub):
    v = sub[sub > 0]
    top = max(np.percentile(v, 98) if v.size else 1.0, 30.0)
    return np.clip(sub / top, 0, 1)


def crop_aligned(r):
    d = dark(r["page"])
    x0, y0, x1, y1 = r["box"]
    xh = r["xh"]
    mg = max(1, int(round(0.08 * xh)))
    X0, Y0, X1, Y1 = max(0, x0 - mg), max(0, y0 - mg), min(d.shape[1], x1 + mg), min(d.shape[0], y1 + mg)
    sub = norm_ink(d[Y0:Y1, X0:X1].astype(np.float32))
    s = XH / xh
    base_y = r["cy"] + xh / 2.0
    cx = (x0 + x1) / 2.0
    ox = CW / 2.0 + (X0 - cx) * s
    oy = BASE_ROW + (Y0 - base_y) * s
    return to_canvas(sub, ox, oy, s)


GALLOWS = ("k", "t", "p", "f")


def crop_gallows(r):
    """A gallows (k t p f) taken whole from the page: the aligned box often holds only the stem, or the
    gallows plus its right-hand neighbour.  In a window around the box, the ink component with the
    largest vertical extent that meets the box is the gallows; components lying mostly inside its
    bounding box above the x-height band (pen-lifted loops) are added.  Everything else is dropped."""
    d = dark(r["page"])
    x0, y0, x1, y1 = r["box"]
    xh = r["xh"]
    base_y = r["cy"] + xh / 2.0
    X0, X1 = max(0, int(x0 - 1.2 * xh)), min(d.shape[1], int(x1 + 1.2 * xh))
    Y0, Y1 = max(0, int(base_y - 4.8 * xh)), min(d.shape[0], int(base_y + 0.5 * xh))
    sub = d[Y0:Y1, X0:X1].astype(np.float32)
    if sub.size == 0:
        return None
    v = sub[sub > 0]
    thr = max(0.30 * (np.percentile(v, 99) if v.size else 255), 25)
    ink = cv2.morphologyEx((sub > thr).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink, 8)
    bx0, by0, bx1, by1 = x0 - X0, y0 - Y0, x1 - X0, y1 - Y0
    best, bh = None, 0
    for i in range(1, n):
        cx0, cy0, w, h = st[i, 0], st[i, 1], st[i, 2], st[i, 3]
        if cx0 > bx1 or cx0 + w < bx0 or cy0 > by1 or cy0 + h < by0:
            continue
        if h > bh:
            best, bh = i, h
    if best is None or bh < 1.3 * xh:
        return None
    gx0, gy0, gw, gh = st[best, :4]
    keep = lab == best
    top_band = base_y - Y0 - 1.1 * xh
    for i in range(1, n):
        if i == best or st[i, cv2.CC_STAT_AREA] < 0.02 * xh * xh:
            continue
        cx0, cy0, w, h = st[i, :4]
        ix = max(0, min(cx0 + w, gx0 + gw) - max(cx0, gx0))
        if ix >= 0.6 * w and cy0 + h / 2 < top_band and cy0 >= gy0 - 0.2 * xh:
            keep |= lab == i
    keep = cv2.dilate(keep.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    sub = norm_ink(np.where(keep, sub, 0))
    s = XH / xh
    ys, xs = np.nonzero(keep)
    cx = X0 + (xs.min() + xs.max()) / 2.0
    return to_canvas(sub, CW / 2.0 + (X0 - cx) * s, BASE_ROW + (Y0 - base_y) * s, s)


def image_darkness(path, box, pad=40, rel=0.45, floor=45):
    """darkness patch (float 0..1) of a page-image box, with only the ink components that belong to the
    symbol in the box: components larger than 12% of the largest whose centre lies in the box."""
    from glyphs import imageprep
    x0, y0, x1, y1 = box
    g = imageprep.load_gray(path, crop=(x0 - pad, y0 - pad, x1 + pad, y1 + pad))
    d = imageprep.darkness(g, close_k=31).astype(np.float32)
    thr = max(rel * np.percentile(d, 99.7), floor)
    ink = cv2.morphologyEx((d > thr).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(ink, 8)
    keep = np.zeros(d.shape, bool)
    cand = [i for i in range(1, n) if pad <= cen[i][0] <= pad + (x1 - x0) and pad <= cen[i][1] <= pad + (y1 - y0)]
    if cand:
        big = max(st[i, cv2.CC_STAT_AREA] for i in cand)
        for i in cand:
            if st[i, cv2.CC_STAT_AREA] >= max(0.12 * big, 25):
                keep |= lab == i
    keep = cv2.dilate(keep.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    return norm_ink(np.where(keep & (d > 0.5 * thr), d, 0))


def place_free(sub, xh_px, bottom_at=0.0):
    """a crop with no line geometry: scale by xh_px, ink centred horizontally, ink bottom at
    `bottom_at` x-heights below the baseline."""
    ys, xs = np.nonzero(sub > 0.2)
    if not len(ys):
        return np.zeros((CH, CW), np.float32)
    s = XH / xh_px
    cx = (xs.min() + xs.max()) / 2.0
    ox = CW / 2.0 - cx * s
    oy = BASE_ROW + bottom_at * XH - ys.max() * s
    return to_canvas(sub, ox, oy, s)


# ------------------------------------------------------------------ 3. prototype
def shift(img, dx, dy):
    M = np.array([[1, 0, dx], [0, 1, dy]], np.float32)
    return cv2.warpAffine(img, M, (CW, CH), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=0)


def prototype(stack, keep=KEEP, iters=4, max_dx=0.8 * XH, max_dy=0.45 * XH, return_stack=False, force_medoid=False):
    """stack: N x CH x CW.  Returns (prototype, info)."""
    n = len(stack)
    if n == 0:
        return None, dict(n_crops=0, n_used=0, corr=None)
    if n == 1:
        return (stack[0].copy(), dict(n_crops=1, n_used=1, corr=None, method="single crop")) + ((stack,) if return_stack else ())
    cur = []
    for im in stack:                          # centre each crop on its own ink horizontally
        m = im.sum()
        cx = (im.sum(0) * np.arange(CW)).sum() / m if m > 0 else CW / 2
        cur.append(shift(im, CW / 2 - cx, 0))
    cur = np.array(cur, np.float32)
    T = np.median(cur, 0)
    used = np.arange(n)
    px, py = int(max_dx), int(max_dy)
    scores = np.zeros(n)
    for _ in range(iters):
        if T.max() <= 0:
            T = cur.mean(0)
        Tc = T[py:CH - py, px:CW - px]
        sh = []
        for i, im in enumerate(cur):
            r = cv2.matchTemplate(im, Tc, cv2.TM_CCORR_NORMED)
            _, mx, _, loc = cv2.minMaxLoc(r)
            scores[i] = mx
            sh.append((px - loc[0], py - loc[1]))
        sh = np.array(sh, np.float32)
        sh[:, 1] -= np.median(sh[:, 1])        # keep the average vertical placement (line geometry)
        sh[:, 0] -= np.median(sh[:, 0])
        cur = np.array([shift(im, dx, dy) for im, (dx, dy) in zip(cur, sh)], np.float32)
        k = max(1, min(keep, n // 2 if n >= 6 else n))
        used = np.argsort(-scores)[:k]
        T = np.median(cur[used], 0)
    info = dict(n_crops=int(n), n_used=int(len(used)), corr=float(np.mean(scores[used])), method="median")
    if n <= 8 or force_medoid:                 # too few for a median: the medoid (best-matching single crop)
        sims = [np.mean([cv2.matchTemplate(cur[i], cur[j][py:CH - py, px:CW - px], cv2.TM_CCORR_NORMED).max()
                         for j in range(n) if j != i]) for i in range(n)]
        T = cur[int(np.argmax(sims))].copy()
        info.update(n_used=1, method="medoid", corr=float(max(sims)))
    if return_stack:
        return T, info, cur
    return T, info


# ------------------------------------------------------------------ 3b. single picked crops (quality pass)
PICKS = OUT / "glyph_picks.json"
SINGLE_TARGETS = ["f", "g", "cph", "cfh", "cth", "ckh", "p_flatbar", "p_hook", "f_flatbar", "f_hook", "t_flatbar", "t_hook",
                  "@140", "@164", "@169", "@170", "@171", "@172", "@192"]


def clean_patch(c, xh_canvas=XH, thr=None):
    """A single crop on the canvas -> clean ink: threshold, drop specks, fill small holes, keep the
    components that belong to the glyph.  Returns a float canvas (1 = ink)."""
    v = c[c > 0.05]
    if not v.size:
        return c
    thr = thr if thr is not None else max(0.30, 0.45 * float(np.percentile(v, 90)))
    m = (c >= thr).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros(m.shape, bool)
    if n > 1:
        big = st[1:, cv2.CC_STAT_AREA].max()
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] >= max(0.06 * big, 0.02 * xh_canvas * xh_canvas) and \
                    st[i, cv2.CC_STAT_TOP] < BASE_ROW + 0.2 * xh_canvas:
                keep |= lab == i
    # fill holes smaller than (0.15 x-height)^2: pen gaps, not loops
    inv = (~keep).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(inv, 4)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < (0.15 * xh_canvas) ** 2 and x > 0 and y > 0 and x + w < m.shape[1] and y + h < m.shape[0]:
            keep |= lab == i
    # smooth the vellum-texture raggedness of the edge without moving it
    sm = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 1.2) >= 0.5
    return sm.astype(np.float32)


def crop_from_record(r):
    """A pick record -> canvas crop (float).  kinds: aligned main-text record (gallows-aware), round-28
    gallows record, page-image box, f57v ring crop."""
    k = r["kind"]
    if k == "aligned":
        return crop_gallows(r) if r.get("gallows") else crop_aligned(r)
    if k == "image":
        return place_free(image_darkness(SRC / r["img"], r["box"], pad=r.get("pad", 30), rel=r.get("ink_rel", 0.45),
                                         floor=r.get("ink_floor", 45)), r.get("xh", IMG_XH),
                          bottom_at=r.get("bottom_at", 0.0))
    if k == "ring":
        z = np.load(R26 / "f57v_symbols" / "crops.npz")
        g = z[r["key"] + "|g"]
        msk = z[r["key"] + "|m"] > 0
        th, _ = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        dd = np.clip((th - g.astype(np.float32)) / max(th, 1), 0, 1) * msk
        return place_free(norm_ink(np.where(dd > 0, 0.3 + dd, 0) * 255), r.get("xh", 30.0), bottom_at=r.get("bottom_at", 0.0))
    raise ValueError(k)


def stage_candidates(only=None):
    """Candidate single crops for SINGLE_TARGETS, written as numbered contact sheets
    (work/candidates/<name>.png) for choosing by eye; the choice goes into results30/glyph_picks.json."""
    zp = np.load(WORK / "protos.npz")
    recs = json.loads((WORK / "aligned.json").read_text())["records"]
    meta = json.loads((R28 / "gallows_meta.json").read_text())["records"]
    lines22 = {}
    for pg in json.loads((R22 / "transcription_auto.json").read_text())["pages"]:
        for ln in pg["lines"]:
            lines22[ln["line"]] = (float(ln["cy"]), float(ln["xh"]))
    eye = {}
    for f in ("eye_labels_tuning.txt", "eye_labels_heldout.txt"):
        for line in (R28 / f).read_text().splitlines():
            q = line.split()
            if len(q) >= 3 and q[0].isdigit():
                eye[int(q[0])] = (q[1], q[2])
    feat = {r["id"]: r for r in json.loads((R28 / "features.json").read_text())["records"]}
    pos = json.loads((R26 / "f57v_symbols" / "positions.json").read_text())["positions"]
    zr = np.load(R26 / "f57v_symbols" / "crops.npz")
    cdir = WORK / "candidates"
    cdir.mkdir(parents=True, exist_ok=True)
    allc = {}
    for name in SINGLE_TARGETS:
        cands = []
        if only and name not in only:
            continue
        if name in ("f", "g", "cph", "cfh", "cth", "ckh"):
            rs = [dict(r, kind="aligned", gallows=name in ("f",)) for r in recs if r["unit"] == name]
            cands = rs
        elif "_" in name:
            letter, kind = name.split("_")
            want = {"flatbar": "bar", "hook": "hook"}[kind]
            ids = [i for i, (le, lo) in eye.items() if meta[i]["unit"] == letter and le == want]
            ids += [i for i, f in feat.items() if meta[i]["unit"] == letter and f.get("left") == want and i not in eye][:60]
            for i in ids:
                m = meta[i]
                cy, xh = lines22[m["line"]]
                cands.append(dict(kind="aligned", gallows=True, page=m["page"], line=m["line"], box=m["box"], cy=cy, xh=xh,
                                  unit=m["unit"], r28_id=i, eye=i in eye))
        elif name in ("@169", "@170", "@171", "@172"):
            for p_ in pos:
                if p_["code"] == name:
                    cands.append(dict(kind="ring", key=p_["id"]))
            for k in zr.files:
                if k.endswith("|g") and "|r" not in k and k.split("|")[1] == name:
                    cands.append(dict(kind="ring", key=k[:-2]))
        else:
            for locus, code, box in F49V:
                if code == name:
                    cands.append(dict(kind="image", img="0098-f49v.jpg", box=list(box), locus=locus))
        imgs = []
        ok = []
        for r in sorted(cands, key=lambda r: r.get("page", "")):
            c = crop_from_record(r)
            if c is None or c.max() <= 0:
                continue
            imgs.append(c)
            ok.append(r)
        if name in zp.files and len(ok) > 12:          # rank by match with the current prototype, keep 12
            T = zp[name]
            sc = [float(cv2.matchTemplate(np.pad(im, 30), T, cv2.TM_CCORR_NORMED).max()) for im in imgs]
            order = np.argsort(sc)[::-1][:12]
            imgs, ok = [imgs[i] for i in order], [ok[i] for i in order]
        allc[name] = ok
        tiles = []
        for i, im in enumerate(imgs):
            cl = clean_patch(im)
            a = (255 - np.clip(im, 0, 1) * 255).astype(np.uint8)
            b = (255 - cl * 255).astype(np.uint8)
            t = cv2.cvtColor(np.hstack([a, b]), cv2.COLOR_GRAY2BGR)
            cv2.line(t, (0, BASE_ROW), (t.shape[1], BASE_ROW), (0, 0, 255), 1)
            cv2.putText(t, f"{i}", (6, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 140, 0), 2)
            tiles.append(t)
        if tiles:
            cols = 3
            while len(tiles) % cols:
                tiles.append(np.full_like(tiles[0], 255))
            sheet = np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)])
            cv2.imwrite(str(cdir / f"{name.replace('@', 'at')}.png"), sheet)
        print(name, len(ok))
    old = json.loads((WORK / "candidates.json").read_text()) if (only and (WORK / "candidates.json").exists()) else {}
    old.update(allc)
    dump(WORK / "candidates.json", old)



def apply_picks(protos, info):
    """Quality pass: glyphs whose median was blurred or fragmented are replaced by ONE full-resolution crop
    chosen by eye (results30/glyph_picks.json), cleaned (threshold, despeckle, small holes filled).  Also
    adds page-image crops for ZL odd glyphs that had no crop before."""
    if not PICKS.exists():
        return
    for name, pk in json.loads(PICKS.read_text())["picks"].items():
        c = crop_from_record(pk["record"])
        if c is None:
            print("pick failed", name)
            continue
        protos[name] = clean_patch(c, thr=pk["record"].get("clean_thr"))
        info[name] = dict(n_crops=pk.get("n_candidates", 1), n_used=1, corr=None, method="single crop picked by eye, cleaned",
                          source=pk.get("source") or json.dumps(pk["record"])[:200], note=pk.get("note"))


def stage_protos():
    recs = json.loads((WORK / "aligned.json").read_text())["records"]
    rng = np.random.default_rng(SEED)
    by = collections.defaultdict(list)
    for r in recs:
        by[r["unit"]].append(r)
    protos, info, stacks = {}, {}, {}

    def add(name, crops, src, medoid=False):
        crops = [c for c in crops if c is not None and c.max() > 0]
        p, inf = prototype(np.array(crops, np.float32) if crops else [], force_medoid=medoid)
        if p is not None:
            protos[name] = p
            stacks[name] = np.array(crops[:12], np.float32)
        inf["source"] = src
        info[name] = inf
        print(name, inf)

    sel = []
    for u, rs in by.items():
        if len(rs) > MAX_CROPS:
            rs = [rs[i] for i in sorted(rng.choice(len(rs), MAX_CROPS, replace=False))]
        sel += rs
    crops = collections.defaultdict(list)
    for r in sorted(sel, key=lambda r: r["page"]):        # one darkness map load per page
        c = crop_gallows(r) if r["unit"] in GALLOWS else crop_aligned(r)
        if c is not None and r["unit"] == "q" and (r["box"][2] - r["box"][0]) > 1.6 * r["xh"]:
            c = None                                    # q is mostly joined to its o; keep the narrow ones
        if c is not None:
            crops[r["unit"]].append(np.round(c * 255).astype(np.uint8))
    for u in sorted(crops, key=lambda u: -len(crops[u])):
        add(u, [c.astype(np.float32) / 255 for c in crops[u]], f"aligned main-text crops, results22 + corpus 10b ({len(by[u])} available)")
    # the sh plume: its position over the bench varies, so the median of whole sh crops blurs it.
    # Align the part of each sh crop above the x-height band on its own and place the median plume at
    # the median position.
    top = BASE_ROW - XH - 3
    sh = np.array([c.astype(np.float32) / 255 for c in crops["sh"]], np.float32)
    _, _, cur = prototype(sh, return_stack=True)
    ups = cur.copy()
    ups[:, top:, :] = 0
    ok = ups.reshape(len(ups), -1).sum(1) > 0.05 * XH * XH
    pos = []
    for im in ups[ok]:
        ys, xs = np.nonzero(im > 0.3)
        pos.append(((xs.mean() if len(xs) else CW / 2), (ys.mean() if len(ys) else top)))
    plume, pinf = prototype(ups[ok], max_dx=0.6 * XH, max_dy=0.5 * XH)
    ys, xs = np.nonzero(plume > 0.3 * plume.max())
    mx, my = np.median(np.array(pos), 0)
    plume = shift(plume, mx - xs.mean(), my - ys.mean())
    protos["plume"] = plume
    info["plume"] = dict(pinf, source="sh crops: the ink above the x-height band, aligned on its own")
    base = protos["sh"].copy()
    base[:top] = 0
    protos["sh"] = np.maximum(base, plume)
    info["sh"]["method"] = "median bench + separately aligned median plume"
    crops = None

    # f57v ring (round 26): upright crops
    z = np.load(R26 / "f57v_symbols" / "crops.npz")
    pos = json.loads((R26 / "f57v_symbols" / "positions.json").read_text())["positions"]
    def ring_dark(key):
        g = z[key + "|g"]
        msk = z[key + "|m"] > 0
        th, _ = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        ink = ((g < th) & msk).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(ink, 8)
        keep = np.zeros(ink.shape, bool)
        if n > 1:
            big = st[1:, cv2.CC_STAT_AREA].max()
            for i in range(1, n):
                if st[i, cv2.CC_STAT_AREA] >= max(0.10 * big, 12):
                    keep |= lab == i
        dd = np.clip((th - g.astype(np.float32)) / max(th, 1), 0, 1)
        return norm_ink(np.where(cv2.dilate(keep.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0, 0.3 + dd, 0) * 255)

    ring = collections.defaultdict(dict)
    for p in pos:
        if p["id"] + "|g" in z.files:
            ring[p["code"]][p["id"]] = ring_dark(p["id"])
    RING_XH = 30.0          # ring 'o' is ~31 px tall in these crops
    for code in ("v", "x", "z", "u"):
        if code in ring and (code not in protos or info[code]["n_crops"] < 8):
            add(code, [place_free(c, RING_XH) for c in ring[code].values()],
                "f57v ring crops (round 26), upright; ink bottom on the baseline")
    # the rare ring symbols are drawn differently in each repeat: one clean repeat, picked by eye from
    # results26/f57v_symbols/sheet_phone.png, is traced (no median over different drawings)
    RING_PICK = {"@169": "f57v.3|r1|9", "@170": "f57v.3|r1|13", "@171": "f57v.3|r2|14", "@172": "f57v.3|r1|17"}
    for code, key in RING_PICK.items():
        add(code, [place_free(ring[code][key], RING_XH)], f"f57v ring, repeat {key.split('|')[1][1]} ({key}), one crop picked by eye")
    ringinfo = {c: [place_free(v, RING_XH) for v in d.values()] for c, d in ring.items()}
    add("ring_l", ringinfo.get("l", []), "f57v ring 'l' (loop with tail), round 26 crops")
    add("ring_m", ringinfo.get("m", []), "f57v ring 'm', round 26 crops")

    # f49v margin column
    f49 = collections.defaultdict(list)
    for locus, code, box in F49V:
        f49[code].append(place_free(image_darkness(SRC / "0098-f49v.jpg", box), IMG_XH))
    for code, cs in f49.items():
        add(code, cs, "f49v left-margin column, page image (boxes by eye); ink bottom on the baseline")

    # gallows variants (round 28)
    meta = json.loads((R28 / "gallows_meta.json").read_text())["records"]
    eye = {}
    for f in ("eye_labels_tuning.txt", "eye_labels_heldout.txt"):
        for line in (R28 / f).read_text().splitlines():
            p = line.split()
            if len(p) >= 3 and p[0].isdigit():
                eye[int(p[0])] = (p[1], p[2])
    feat = {r["id"]: r for r in json.loads((R28 / "features.json").read_text())["records"]}
    # f66r column symbols with eye labels (round 28)
    col = json.loads((R28 / "f66r_column_shapes.json").read_text())["symbols"]
    f66 = collections.defaultdict(list)
    for s_ in col:
        e = s_.get("eye")
        if e and s_["zl"] in ("p", "f", "t", "k"):
            x0, y0, x1, y1 = s_["box"]
            yc = (y0 + y1) // 2                       # round-28 boxes are loose (110 px): keep the middle
            f66[(s_["zl"], e["left"])].append((x0, yc - 38, x1, yc + 38))

    def g28(r):
        return crop_gallows(dict(page=r["page"], box=r["box"]) | _geo28(r))

    lines22 = {}
    for pg in json.loads((R22 / "transcription_auto.json").read_text())["pages"]:
        for ln in pg["lines"]:
            lines22[ln["line"]] = (float(ln["cy"]), float(ln["xh"]))

    def _geo28(r):
        cy, xh = lines22[r["line"]]
        return dict(cy=cy, xh=xh)
    vsrc = {}
    for name in ("p_flatbar", "p_hook", "f_flatbar", "f_hook", "t_flatbar", "t_hook", "p_twoloop"):
        letter, kind = name.split("_")
        want = {"flatbar": "bar", "hook": "hook", "twoloop": "loop"}[kind]
        by_eye = [i for i, (le, lo) in eye.items() if meta[i]["unit"] == letter and le == want
                  and (kind != "twoloop" or lo == "2")]
        by_feat = [] if kind == "twoloop" else [i for i, f in feat.items() if meta[i]["unit"] == letter and f.get("left") == want
                                                and i not in eye]
        # the variants differ in one small stroke, which a median of differently drawn crops blurs away:
        # the variant glyph is the medoid (most typical single crop) of the eye-labelled crops; the
        # automatic-feature crops are used only when no eye-labelled crop exists.  The two-loop p (base 'p')
        # is the median of its 27 eye-labelled crops.
        ids = by_eye if (len(by_eye) >= 2 or kind == "twoloop") else by_feat
        crops = [g28(meta[i]) for i in sorted(ids, key=lambda i: meta[i]["page"])]
        for box in f66.get((letter, want), []):
            crops.append(place_free(image_darkness(SRC / "0119-f66r.jpg", box, pad=10), IMG_XH, bottom_at=0.0))
        vsrc[name] = dict(eye=len(by_eye), feature=len(ids) - len(by_eye), f66r=len(f66.get((letter, want), [])))
        add(name, crops, f"round-28 gallows crops: {len(by_eye)} eye-labelled + {len(ids) - len(by_eye)} by the round-28 feature"
                         f" + {len(f66.get((letter, want), []))} f66r margin", medoid=(kind != "twoloop"))
    apply_picks(protos, info)
    np.savez_compressed(WORK / "protos.npz", **{k: v.astype(np.float32) for k, v in protos.items()})
    np.savez_compressed(WORK / "examples.npz", **{k: v for k, v in stacks.items()})
    dump(WORK / "proto_info.json", info)


# ------------------------------------------------------------------ 5. outlines
UP = 4
BASE_LETTERS = "abcdefghijklmnopqrstuvwxyz"
# glyphs judged poor by eye on the traced result (see results30/README.md)
POOR = {"@169": "faint thin strokes in every ring repeat; the trace stays in pieces",
        "@170": "thin broken strokes in every ring repeat; the trace stays in pieces",
        "@134": "partial: the bench around it is cut off at the crop edge",
        "t_hook": "picked from crops labelled by the round-28 automatic feature, which was not validated for t; looks like k",
        "c": "derived: left half of the ch prototype", "h": "derived: right half of the ch prototype"}
# aligned single crops that hold neighbouring glyphs (checked by eye): not used, placeholder instead
REJECT = {"@135", "@243", "@138", "@241", "@242", "@150", "@159", "@167", "@168", "b", "j"}


def binar(proto, level=0.5):
    p = proto / max(float(np.percentile(proto[proto > 0], 99.5)) if (proto > 0).any() else 1.0, 1e-6)
    big = cv2.resize(np.clip(p, 0, 1), None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
    big = cv2.GaussianBlur(big, (0, 0), UP * 0.85)
    m = (big >= level).astype(np.uint8)
    se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (UP + 1, UP + 1))
    m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, se), cv2.MORPH_OPEN, se)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros(m.shape, bool)
    if n > 1:
        big_a = st[1:, cv2.CC_STAT_AREA].max()
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] >= max(0.05 * big_a, (0.10 * XH * UP) ** 2):
                keep |= lab == i
    return keep


class Frame:
    """canvas (upsampled px) -> font units.  Calibrated on the 'o' prototype: its ink bottom is the
    baseline, its ink height the x-height."""

    def __init__(self, o_mask):
        rows = np.nonzero(o_mask.any(1))[0]
        self.base = float(rows.max())
        self.k = F_XH / float(rows.max() - rows.min())
        self.cx = CW * UP / 2.0

    def pt(self, x, y):
        return ((x - self.cx) * self.k, (self.base - y) * self.k)

    def to_px(self, ux, uy):
        return (ux / self.k + self.cx, self.base - uy / self.k)


def _signed_area(q):
    x, y = q[:, 0], q[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def mask_contours(mask, fr, eps=1.3):
    """[(points in font units (n,2), is_hole)]: outer contours clockwise, holes anticlockwise (y up)."""
    cs, hier = cv2.findContours(mask.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = []
    if hier is None:
        return out
    for c, h in zip(cs, hier[0]):
        if cv2.contourArea(c) < (0.06 * XH * UP) ** 2:
            continue
        a = cv2.approxPolyDP(c, eps, True)[:, 0, :].astype(float)
        if len(a) < 4:
            continue
        q = np.array([fr.pt(x, y) for x, y in a])
        hole = h[3] >= 0
        if (_signed_area(q) > 0) != hole:
            q = q[::-1]
        out.append((q, hole))
    return out


def seven_seg(text, x0, y0, h):
    """Rectangles (as contours) spelling digits / '@' / '?' in a seven-segment style: used only for
    the placeholder glyphs of untraced codes and the fallback digits (not manuscript shapes)."""
    w, t = 0.55 * h, 0.12 * h
    segs = {"a": (0, h - t, w, h), "b": (w - t, h / 2, w, h), "c": (w - t, 0, w, h / 2), "d": (0, 0, w, t),
            "e": (0, 0, t, h / 2), "f": (0, h / 2, t, h), "g": (0, h / 2 - t / 2, w, h / 2 + t / 2)}
    digits = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc",
              "7": "abc", "8": "abcdefg", "9": "abcdfg", "@": "abcdeg", "?": "abge", ";": "cd", "-": "g"}
    rects, x = [], x0
    for ch in text:
        for sg in digits.get(ch, "g"):
            a, b, c, d = segs[sg]
            rects.append(np.array([(x + a, y0 + b), (x + a, y0 + d), (x + c, y0 + d), (x + c, y0 + b)], float))
        x += w + 0.25 * h
    return rects, x - 0.25 * h


def placeholder_contours(code):
    """a box outline with the code number inside: marks a glyph that could not be traced."""
    label = code.lstrip("@") if code.startswith("@") else code
    rects, xe = seven_seg(label, 60, 120, 170) if label.isdigit() else ([], 60)
    out = [(r, False) for r in rects]
    W = max(xe + 60, 360)
    t = 22
    outer = np.array([(0, 0), (0, 420), (W, 420), (W, 0)], float)
    inner = np.array([(t, t), (W - t, t), (W - t, 420 - t), (t, 420 - t)], float)
    out += [(outer, False), (inner, True)]
    if not label.isdigit():                    # a letter code: a diagonal inside the box
        out.append((np.array([(t, t + 10), (t, t + 50), (W - t - 40, 420 - t), (W - t, 420 - t), (W - t, 420 - t - 40)], float), False))
    return out


def tt_glyph(contours, lsb=LSB, shift_x=None):
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    pen = TTGlyphPen(None)
    if not contours:
        return pen.glyph(), 0, 0
    xs = np.concatenate([q[:, 0] for q, _ in contours])
    dx = (lsb - xs.min()) if shift_x is None else shift_x
    for q, _ in contours:
        pts = [(int(round(x + dx)), int(round(y))) for x, y in q]
        pts = [pt for i, pt in enumerate(pts) if pt != pts[i - 1]]
        if len(pts) < 3:
            continue
        if len(pts) >= 5 and not getattr(q, "_straight", False):
            pen.qCurveTo(*pts, None)           # all off-curve: a smooth quadratic B-spline through the trace
            pen.closePath()
        else:
            pen.moveTo(pts[0])
            for pt in pts[1:]:
                pen.lineTo(pt)
            pen.closePath()
    return pen.glyph(), xs.min() + dx, xs.max() + dx


class Straight(np.ndarray):
    _straight = True


def straight(q):
    return np.asarray(q, float).view(Straight)


def svg_path(contours, fr_h, ox):
    """SVG path (y down) from font-unit contours; ox = x of the canvas centre in the SVG frame."""
    out = []
    for q, _ in contours:
        pts = [(ox + x, fr_h - y) for x, y in q]
        if getattr(q, "_straight", False) or len(pts) < 5:
            out.append("M" + " L".join("%.1f %.1f" % p for p in pts) + " Z")
            continue
        mids = [((pts[i][0] + pts[(i + 1) % len(pts)][0]) / 2, (pts[i][1] + pts[(i + 1) % len(pts)][1]) / 2) for i in range(len(pts))]
        d = "M%.1f %.1f" % mids[-1]
        for i in range(len(pts)):
            d += " Q%.1f %.1f %.1f %.1f" % (pts[i] + mids[i])
        out.append(d + " Z")
    return " ".join(out)


def zl_codes():
    t = ZL.read_text(encoding="latin-1")
    occ = collections.defaultdict(list)
    for line in t.splitlines():
        m = re.match(r"<(f\w+)\.(\d+),([^>]*)>\s*(.*)", line)
        if m:
            for a in re.finditer(r"@(\d+);", m.group(4)):
                occ[int(a.group(1))].append(f"{m.group(1)}.{m.group(2)}")
    return occ


PICKED = set(json.loads(PICKS.read_text())["picks"]) if PICKS.exists() else set()
# Same-shape groups of ZL odd glyphs from the round-35 audit (results35/README.md, PR #209). A member with
# no crop of its own is drawn with the traced shape of the first traced member (status "alias").
ALIAS_GROUPS = {"G1a": ["@132", "@216"], "G1b": ["@196", "@133"], "G4": ["@243", "@192", "@206", "@244"],
                "G5": ["@138", "@187"], "G6": ["@252", "@253"], "G7": ["@166", "@201"], "G8": ["@174", "@175", "@210"]}
ALIAS_NOTE = {"G4": "@244 is close to, not identical with, the group (round 35)"}
GROUP_OF = {c: g for g, cs in ALIAS_GROUPS.items() for c in cs}


def glyph_plan(protos, info, extra_alias=None):
    """The glyph list: dicts with name, chars, seq (typed EVA ligature input), kind, source mask key, status."""
    plan = []

    def status(key):
        if key in POOR:
            return "poor"
        inf = info.get(key, {})
        if inf.get("method") == "median" and inf.get("n_used", 0) >= 20 and (inf.get("corr") or 0) >= 0.75:
            return "good"
        if str(inf.get("method", "")).startswith("v2 master"):
            return "good"
        return "fair"

    for ch in BASE_LETTERS:
        key = "p_twoloop" if ch == "p" else ch
        if ch in REJECT and ch not in PICKED:
            plan.append(dict(name=ch, chars=[ord(ch)], kind="base", key=None, status="untraced"))
        elif ch in ("c", "h"):
            plan.append(dict(name=ch, chars=[ord(ch)], kind="base", key=ch, status="derived"))
        elif key in protos:
            plan.append(dict(name=ch, chars=[ord(ch)], kind="base", key=key, status=status(key)))
        else:
            plan.append(dict(name=ch, chars=[ord(ch)], kind="base", key=None, status="untraced"))
    plan.append(dict(name="plume", chars=[ord("'")], kind="mark", key="plume", status="fair"))
    for u in LIGS:
        plan.append(dict(name="lig_" + u, chars=[LIG_PUA[u]], seq=list(u), kind="ligature", key=u, status=status(u)))
    occ = zl_codes()
    for n in sorted(occ):
        code = f"@{n}"
        key = code if (code in protos and (code not in REJECT or code in PICKED)) else None
        st = status(code) if key else "untraced"
        grp = GROUP_OF.get(code)
        alias_of = None
        if key is None and grp and code != "@244":
            for other in ALIAS_GROUPS[grp]:
                if other in protos and (other not in REJECT or other in PICKED):
                    key, st, alias_of = other, "alias", other
                    break
        alias_source = None
        if extra_alias and code in extra_alias:          # canonical set: a dedupe merge draws the target's shape
            tgt, why = extra_alias[code]
            key, st, alias_of = tgt, "alias", tgt
            alias_source = f"merged into {tgt}: {why}"
        plan.append(dict(name=f"at{n}", chars=[AT_BASE + n], seq=["@"] + list(str(n)) + [";"], kind="odd", key=key,
                         status=st, code=code, loci=occ[n], alias_group=grp, alias_of=alias_of, alias_source=alias_source))
    for name, (cp, desc) in VARIANTS.items():
        key = "p" if name == "p_mixed" else name
        st = "composite" if name == "f57v_l_over_d" else status(key)
        plan.append(dict(name=name, chars=[cp], kind="variant", key=key, status=st, desc=desc))
    return plan


def build_masks(protos):
    masks = {k: binar(v) for k, v in protos.items()}
    # c and h: halves of the ch bench, split at the middle of its ink box
    m = masks["ch"]
    cols = np.nonzero(m.any(0))[0]
    mid = int((cols.min() + cols.max()) / 2)
    masks["c"] = m.copy(); masks["c"][:, mid:] = False
    masks["h"] = m.copy(); masks["h"][:, :mid] = False
    # q: the narrow (q without o) crops can still carry a trace of o at the right; keep the main component
    # f57v composite (Owner's decomposition): the ring loop-with-tail stacked on d, stems crossing
    d, l = masks["d"], masks["ring_l"]
    dr, dc = np.nonzero(d.any(1))[0], np.nonzero(d.any(0))[0]
    lr, lc = np.nonzero(l.any(1))[0], np.nonzero(l.any(0))[0]
    dy = int(dr.min() + 0.35 * (dr.max() - dr.min()) - lr.max())
    dx = int((dc.min() + dc.max()) / 2 - (lc.min() + lc.max()) / 2)
    M = np.array([[1, 0, dx], [0, 1, dy]], np.float32)
    lsh = cv2.warpAffine(l.astype(np.uint8), M, (l.shape[1], l.shape[0]), flags=cv2.INTER_NEAREST) > 0
    masks["f57v_l_over_d"] = d | lsh
    masks["_f57v_l_part"] = lsh
    # gallows variants (single crops placed by their own line, or free-placed margin crops): legs end on
    # the baseline, as for k t p f
    base = masks["o"].any(1).nonzero()[0].max()
    for nm in list(VARIANTS) + ["p_twoloop"]:
        if nm in masks and nm != "f57v_l_over_d" and masks[nm].any():
            bot = masks[nm].any(1).nonzero()[0].max()
            masks[nm] = np.roll(masks[nm], int(base - bot), axis=0)
    return masks


def stage_build(protos=None, info=None, out=None, stem="voynich_eva", family="Voynich EVA", version="1.000",
                extra_alias=None, frame_from=None):
    """Build font + SVGs + parts.  Defaults: the v1 prototypes into results30/.  eva_canon.py calls it with
    the v2 masters (out=results30/v2, extra_alias = the dedupe merges)."""
    from fontTools.fontBuilder import FontBuilder
    from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
    out = out or OUT
    if protos is None:
        zp = np.load(WORK / "protos.npz")
        protos = {k: zp[k] for k in zp.files}
        info = json.loads((WORK / "proto_info.json").read_text())
    masks = build_masks(protos)
    fr = Frame(frame_from if frame_from is not None else masks["o"])
    plan = glyph_plan(protos, info, extra_alias=extra_alias)

    contours = {}
    for g in plan:
        if g["key"] is None:
            contours[g["name"]] = placeholder_contours(g.get("code", g["name"]))
            g["placeholder"] = True
        else:
            contours[g["name"]] = mask_contours(masks[g["key"]], fr)
    # metrics
    ys = [q[:, 1] for g in plan if not g.get("placeholder") for q, _ in contours[g["name"]]]
    top, bot = max(float(y.max()) for y in ys), min(float(y.min()) for y in ys)
    asc, desc = int(np.ceil(top / 50) * 50 + 50), int(np.floor(bot / 50) * 50 - 50)   # SVG frame: fits every glyph
    # font line metrics: the ordinary gallows and bench gallows fit; tall paragraph-opener variants overflow
    reg = [q[:, 1] for g in plan if g["kind"] in ("base", "ligature") and not g.get("placeholder") for q, _ in contours[g["name"]]]
    f_asc = int(np.ceil(np.percentile([float(y.max()) for y in reg], 95) / 50) * 50 + 50)
    f_desc = int(np.floor(min(float(y.min()) for y in reg) / 50) * 50 - 50)

    glyphs, hmtx, cmap, order = {}, {}, {}, [".notdef", "space", "nbspace", "narrow", "zero"]
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    pen = TTGlyphPen(None)
    for r in placeholder_contours("?"):
        pass
    gl, _, _ = tt_glyph([(straight(q), h) for q, h in placeholder_contours("x")])
    glyphs[".notdef"], hmtx[".notdef"] = gl, (420, LSB)
    for nm, adv in (("space", 300), ("nbspace", 300), ("narrow", 150), ("zero", 0)):
        glyphs[nm], hmtx[nm] = TTGlyphPen(None).glyph(), (adv, 0)
    cmap.update({0x20: "space", 0xA0: "nbspace", ord("."): "space", ord(","): "narrow", ord("-"): "space",
                 ord("="): "space", ord("!"): "zero", ord("%"): "zero", ord("{"): "zero", ord("}"): "zero"})
    # fallback glyphs for the characters of "@nnn;" (seen only when a code has no glyph of its own)
    for ch in "0123456789@;":
        nm = {"@": "at", ";": "semicolon"}.get(ch, "d" + ch)
        rects, xe = seven_seg(ch, LSB, 0, 300)
        gl, _, xmax = tt_glyph([(straight(r), False) for r in rects], shift_x=0)
        glyphs[nm], hmtx[nm] = gl, (int(xe + LSB), LSB)
        cmap[ord(ch)] = nm
        order.append(nm)
    table = []
    plume_dx = None
    for g in plan:
        cs = contours[g["name"]]
        if g["placeholder"] if "placeholder" in g else False:
            cs = [(straight(q), h) for q, h in cs]
        if g["name"] == "plume":
            # zero-width mark drawn over the preceding letter (ZL writes c' for a c with the plume)
            c_adv = hmtx.get("c", (300, 0))[0]
            xs = np.concatenate([q[:, 0] for q, _ in cs])
            gl, x0, x1 = tt_glyph(cs, shift_x=-c_adv / 2.0 - (xs.min() + xs.max()) / 2.0)
            adv = 0
        else:
            gl, x0, x1 = tt_glyph(cs)
            adv = int(round(x1 + LSB)) if cs else 300
        glyphs[g["name"]], hmtx[g["name"]] = gl, (adv, int(round(x0)) if cs else 0)
        order.append(g["name"])
        for cp in g["chars"]:
            cmap[cp] = g["name"]
        table.append(g)
    # ligature features: longest first.  Typed EVA: c t h -> cth ...; c ' h -> sh; @ 1 4 0 ; -> @140
    nm = {ord(c): n for c, n in [("@", "at"), (";", "semicolon")]}
    gname = lambda ch: cmap[ord(ch)] if ord(ch) in cmap else None  # noqa: E731
    rules = []
    for g in sorted(table, key=lambda g: -len(g.get("seq", []))):
        if g.get("seq"):
            rules.append("    sub %s by %s;" % (" ".join(gname(c) for c in g["seq"]), g["name"]))
    rules.insert(0, "    sub c plume h by lig_sh;")
    fea = "languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n" + "".join(
        f"feature {tag} {{\n" + "\n".join(rules) + f"\n}} {tag};\n" for tag in ("rlig", "liga"))
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(hmtx)
    fb.setupHorizontalHeader(ascent=f_asc, descent=f_desc, lineGap=0)
    ps = family.replace(" ", "")
    fb.setupNameTable(dict(familyName=family, styleName="Regular", uniqueFontIdentifier=f"{ps}-Regular-{version}",
                           fullName=f"{family} Regular", psName=f"{ps}-Regular", version=f"Version {version}",
                           copyright="Outlines traced from Beinecke MS 408 page images (public domain); no third-party font outlines used.",
                           licenseDescription="Public domain (CC0 1.0). The shapes are traced from the manuscript."))
    fb.setupOS2(sTypoAscender=f_asc, sTypoDescender=f_desc, sTypoLineGap=0, usWinAscent=asc, usWinDescent=-desc,
                sxHeight=F_XH, sCapHeight=int(top), achVendID="VOYN", fsType=0, fsSelection=0x40 | 0x80)
    fb.setupPost()
    addOpenTypeFeaturesFromString(fb.font, fea)
    out.mkdir(parents=True, exist_ok=True)
    fb.save(str(out / f"{stem}.ttf"))
    fb.font.flavor = "woff2"
    fb.font.save(str(out / f"{stem}.woff2"))
    if out == OUT:
        (WORK / "features.fea").write_text(fea)
    # workshop font: the EVA font plus the round-22 cluster glyphs at U+E000..U+E077 (the dashboard has
    # one font per manuscript; its automatic-transcription layer uses those code points)
    build_workshop_font(out / f"{stem}.ttf", out / f"{stem}_workshop.ttf")

    # SVGs
    export_svgs(plan, contours, info, fr, asc, desc, masks, out)
    rows = []
    for g in plan:
        inf = {} if g["status"] in ("derived", "composite") else info.get(g["key"] or "", {})
        if g["status"] == "alias":
            inf = dict(source=g.get("alias_source") or f"alias: drawn with the traced shape of {g['alias_of']} (same-shape group {g['alias_group']}, round 35, PR #209)")
        if g["status"] == "derived":
            inf = dict(info.get("ch", {}), source=POOR[g["name"]])
        if g["status"] == "composite":
            inf = dict(source="built from parts: the f57v ring 'l' (round-26 crops, medoid) placed over the 'd' prototype")
        rows.append(dict(name=g["name"], kind=g["kind"], codepoints=["U+%04X" % c for c in g["chars"]],
                         typed="".join(g.get("seq", [])) or (chr(g["chars"][0]) if g["chars"][0] < 0xE000 else ""),
                         status=g["status"], code=g.get("code"), loci=g.get("loci"), desc=g.get("desc"),
                         alias_group=g.get("alias_group"), alias_of=g.get("alias_of"),
                         poor_reason=POOR.get(g["key"] or g["name"]) or POOR.get(g["name"]),
                         source=inf.get("source"), n_crops=inf.get("n_crops"), n_used=inf.get("n_used"),
                         method=inf.get("method"), match=inf.get("corr"),
                         **{k: inf[k] for k in ("exemplar", "master_quality", "merge_reason") if k in inf}))
    dump(out / "glyph_table.json", dict(font=f"{stem}.ttf", units_per_em=UPM, x_height=F_XH, ascent=f_asc, descent=f_desc,
                                        svg_frame=dict(viewBox=[0, 0, SVG_W, asc - desc], baseline_y=asc),
                                        glyphs=rows))
    print("font:", len(plan), "glyphs;", collections.Counter(g["kind"] for g in plan), collections.Counter(g["status"] for g in plan))


def build_workshop_font(src, dst):
    from fontTools.ttLib import TTFont
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    f = TTFont(str(src))
    r22 = TTFont(str(R22 / "voynich_glyphs.ttf"))
    gs22 = r22.getGlyphSet()
    cm22 = r22.getBestCmap()
    order = list(f.getGlyphOrder())
    glyf, hmtx = f["glyf"], f["hmtx"]
    new = []
    for cp, nm in sorted(cm22.items()):
        if cp < 0xE000:
            continue
        name = "r22_" + nm
        pen = TTGlyphPen(gs22)
        gs22[nm].draw(pen)
        glyf[name] = pen.glyph()
        hmtx[name] = r22["hmtx"][nm]
        new.append(name)
        for t in f["cmap"].tables:
            t.cmap[cp] = name
    f.setGlyphOrder(order + new)
    glyf.glyphOrder = order + new
    f["maxp"].numGlyphs = len(order + new)
    fam = f["name"].getDebugName(1) or "Voynich EVA"
    f["name"].setName(fam + " Workshop", 1, 3, 1, 0x409)
    f["name"].setName(fam.replace(" ", "") + "Workshop-Regular", 6, 3, 1, 0x409)
    f.save(str(dst))


SVG_W = 1600


def svg_doc(path_d, asc, desc, title):
    H = asc - desc
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SVG_W} {H}" width="{SVG_W // 10}" height="{H // 10}">'
            f'<title>{title}</title><path d="{path_d}" fill="#000" fill-rule="nonzero"/></svg>')


def export_svgs(plan, contours, info, fr, asc, desc, masks, out=None):
    out = out or OUT
    rel = out.relative_to(BASE).as_posix()
    gdir = out / "glyphs"
    gdir.mkdir(parents=True, exist_ok=True)
    H = asc - desc
    items = []
    for g in plan:
        cs = contours[g["name"]]
        if g.get("placeholder"):
            xs = np.concatenate([q[:, 0] for q, _ in cs])
            cs = [(straight(q - [(xs.min() + xs.max()) / 2, 0]), h) for q, h in cs]
        d = svg_path(cs, asc, SVG_W / 2)
        fname = f"{g['name']}.svg"
        (gdir / fname).write_text(svg_doc(d, asc, desc, g["name"]))
        allp = np.concatenate([q for q, _ in cs])
        bbox = [round(SVG_W / 2 + allp[:, 0].min(), 1), round(asc - allp[:, 1].max(), 1),
                round(SVG_W / 2 + allp[:, 0].max(), 1), round(asc - allp[:, 1].min(), 1)]
        inf = {} if g["status"] in ("derived", "composite") else info.get(g["key"] or "", {})
        if g["status"] == "alias":
            inf = dict(source=g.get("alias_source") or f"alias: drawn with the traced shape of {g['alias_of']} (same-shape group {g['alias_group']}, round 35)")
        if g["status"] == "derived":
            inf = dict(source=POOR[g["name"]])
        if g["status"] == "composite":
            inf = dict(source="built from parts: the f57v ring 'l' placed over the 'd' prototype")
        items.append(dict(id=g["name"], name=(g.get("code") or g["name"]), file=fname,
                          eva=("".join(g.get("seq", [])) or (chr(g["chars"][0]) if g["chars"][0] < 0xE000 else None)),
                          codepoint="U+%04X" % g["chars"][0], kind=g["kind"], status=g["status"], bbox=bbox,
                          anchors=[dict(name="baseline_centre", x=SVG_W / 2, y=asc)],
                          tags=[g["kind"], g["status"]] + ([f"group:{g['alias_group']}"] if g.get("alias_group") else []),
                          source=f"{rel}/glyphs/{fname}",
                          **{k: inf[k] for k in ("exemplar", "master_quality", "merge_reason") if k in inf},
                          provenance=inf.get("source") or ("placeholder (untraced)" if g.get("placeholder") else None),
                          source_crops=dict(n_crops=inf.get("n_crops"), n_used=inf.get("n_used"), method=inf.get("method")),
                          loci=g.get("loci"), alias_group=g.get("alias_group"),
                          alias_group_members=ALIAS_GROUPS.get(g.get("alias_group"), None), alias_of=g.get("alias_of")))
    meta = dict(note="One SVG per font glyph. Common frame: viewBox 0 0 %d %d, baseline at y=%d, x-height %d units above it, "
                     "canvas centre (the alignment centre of the crops) at x=%d. Layer SVGs on top of each other without moving them "
                     "and they line up." % (SVG_W, H, asc, F_XH, SVG_W // 2),
                viewBox=[0, 0, SVG_W, H], baseline_y=asc, x_height=F_XH, items=items)
    dump(gdir / "index.json", meta)
    dump(gdir / "manifest.json", meta)
    export_parts(masks, fr, asc, desc, out)


# ------------------------------------------------------------------ 7. parts
def _box(m):
    r, c = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]
    return r.min(), r.max(), c.min(), c.max()


def _stem_cols(m, frac=0.4):
    """columns of tall vertical strokes in the lower part of a gallows mask"""
    r0, r1, c0, c1 = _box(m)
    low = m[int(r1 - frac * (r1 - r0)):r1 + 1]
    cov = low.mean(0)
    cols = np.nonzero(cov > 0.6)[0]
    groups = np.split(cols, np.nonzero(np.diff(cols) > 2)[0] + 1) if len(cols) else []
    return [(int(g.min()), int(g.max())) for g in groups if len(g)]


def part_rules(masks):
    """name -> (source glyph, mask, occurs_in, description).  Region rules on the traced prototypes."""
    P = {}

    def rows(m, a, b):
        r0, r1, _, _ = _box(m)
        out = m.copy()
        h = r1 - r0
        out[:int(r0 + a * h)] = False
        out[int(r0 + b * h) + 1:] = False
        return out

    def cols_lt(m, x):
        out = m.copy(); out[:, int(x):] = False; return out

    def cols_ge(m, x):
        out = m.copy(); out[:, :int(x)] = False; return out

    k = masks["k"]
    r0, r1, _, _ = _box(k)
    split_k = r0 + 0.48 * (r1 - r0)
    P["gallows_stem_pair"] = ("k", rows(k, 0.48, 1.0), ["k", "t", "lig_ckh", "lig_cth", "t_flatbar", "t_hook"],
                              "the two legs of a two-leg gallows (k, t), below the loops")
    P["k_top_loop"] = ("k", rows(k, 0.0, 0.48), ["k", "lig_ckh"], "k: the loop/crossbar on top of the two legs")
    t = masks["t"]
    P["t_top_two_loops"] = ("t", rows(t, 0.0, 0.48), ["t", "lig_cth"], "t: the two loops on top of the two legs")
    f = masks["f"]
    P["gallows_single_stem"] = ("f", rows(f, 0.55, 1.0), ["f", "p", "lig_cfh", "lig_cph", "p_flatbar", "p_hook", "f_flatbar", "f_hook"],
                                "the single leg of a one-leg gallows (f, p), below the loops")
    P["f_top_loop"] = ("f", rows(f, 0.0, 0.55), ["f", "lig_cfh"], "f: the loop on top of the single leg")
    p = masks["p_twoloop"]
    P["p_top_two_loops"] = ("p", rows(p, 0.0, 0.55), ["p", "lig_cph"], "p: the left and right loops on top of the single leg")
    for nm, src, desc in (("left_hook", "p_hook", "the open hook on the left of a one-leg gallows (p/f hooked)"),
                          ("left_flat_bar", "p_flatbar", "the straight flat bar on the left of a one-leg gallows (p/f flat-bar)")):
        m = masks[src]
        st = _stem_cols(m)
        x = st[0][0] - 1 if st else _box(m)[2] + 0.4 * (_box(m)[3] - _box(m)[2])
        P[nm] = (src, rows(cols_lt(m, x), 0.0, 0.7), [src, src.replace("p_", "f_")], desc)
    ch = masks["ch"]
    P["ch_bench"] = ("lig_ch", ch.copy(), ["lig_ch", "lig_sh", "lig_cth", "lig_ckh", "lig_cph", "lig_cfh"],
                     "the ch bench: two c-shapes joined by the bar (whole ch glyph)")
    cth = masks["cth"]
    st = _stem_cols(masks["cth"], 0.25)
    P["bench_under_gallows"] = ("lig_cth", rows(cth, 0.62, 1.0), ["lig_cth", "lig_ckh", "lig_cph", "lig_cfh"],
                                "the bench part of a bench gallows (the ch the gallows stands in), cut at the x-height top")
    P["c_shape"] = ("e", masks["e"].copy(), ["e", "lig_ch", "lig_sh", "a"], "the c-shape (EVA e; also the halves of the ch bench)")
    P["minim"] = ("i", masks["i"].copy(), ["i", "n", "m", "r"], "the minim stroke (EVA i)")
    P["o_loop"] = ("o", masks["o"].copy(), ["o", "a", "d", "y", "q"], "the o loop")
    d = masks["d"]
    P["d_top_loop"] = ("d", rows(d, 0.0, 0.5), ["d", "f57v_l_over_d"], "d ('8'): the upper loop")
    P["d_bottom_loop"] = ("d", rows(d, 0.5, 1.0), ["d", "f57v_l_over_d"], "d ('8'): the lower loop")
    P["d_cut_bottom"] = ("d", rows(d, 0.0, 0.68), ["d"], "d with the bottom cut off (Owner, f57v: [project hypothesis, see Research Questions in the ledger])")
    q = masks["q"]
    P["four_head"] = ("q", rows(q, 0.0, 0.72), ["q"], "the '4' head of q (above the baseline)")
    y = masks["y"]
    yr0, yr1, _, _ = _box(y)
    P["y_tail"] = ("y", rows(y, 0.5, 1.0), ["y", "m", "g"], "the tail of y (below the bowl)")
    P["y_bowl"] = ("y", rows(y, 0.0, 0.5), ["y"], "the bowl of y (above the tail)")
    P["plume"] = ("plume", masks["plume"].copy(), ["lig_sh", "plume"], "the sh plume (the stroke above the bench)")
    P["loop_with_tail"] = ("f57v_l_over_d", masks["_f57v_l_part"].copy(), ["f57v_l_over_d"],
                           "the f57v ring 'l': a loop with a crossing tail (Owner's decomposition: this + d = the f57v composite)")
    P["f57v_d_part"] = ("f57v_l_over_d", masks["d"].copy(), ["f57v_l_over_d", "d"], "the d ('8') under the loop-with-tail in Owner's f57v composite")
    P["f57v_composite"] = ("f57v_l_over_d", masks["f57v_l_over_d"].copy(), ["f57v_l_over_d"],
                           "Owner's f57v composite as one piece: loop_with_tail + f57v_d_part (same as glyph U+E507)")
    return P


def _attach(part, src):
    """where a part attaches: centre of the part's pixels that touch the rest of the source glyph (the cut)."""
    rest = src & ~part
    ring = cv2.dilate(rest.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    touch = part & ring
    if touch.sum() == 0:
        ys, xs = np.nonzero(part)
        return float(xs.mean()), float(ys.max()), "baseline_centre"
    ys, xs = np.nonzero(touch)
    return float(xs.mean()), float(ys.mean()), "attach"


def export_parts(masks, fr, asc, desc, out=None):
    out = out or OUT
    rel = out.relative_to(BASE).as_posix()
    pdir = out / "parts"
    pdir.mkdir(parents=True, exist_ok=True)
    src_mask = {"lig_ch": masks["ch"], "lig_cth": masks["cth"], "p": masks["p_twoloop"], "f57v_l_over_d": masks["f57v_l_over_d"]}
    items = []
    for name, (src, m, occ, desc_) in part_rules(masks).items():
        if m.sum() == 0:
            continue
        cs = mask_contours(m, fr)
        (pdir / f"{name}.svg").write_text(svg_doc(svg_path(cs, asc, SVG_W / 2), asc, desc, name))
        sm = src_mask.get(src, masks.get(src, m))
        ax, ay, kind = _attach(m, sm)
        ux, uy = fr.pt(ax, ay)
        allp = np.concatenate([q for q, _ in cs])
        items.append(dict(id=name, name=name.replace("_", " "), file=f"{name}.svg", from_glyph=src, occurs_in=occ,
                          description=desc_,
                          anchors=[dict(name=kind, x=round(SVG_W / 2 + ux, 1), y=round(asc - uy, 1)),
                                   dict(name="baseline_centre", x=SVG_W / 2, y=asc)],
                          bbox=[round(SVG_W / 2 + allp[:, 0].min(), 1), round(asc - allp[:, 1].max(), 1),
                                round(SVG_W / 2 + allp[:, 0].max(), 1), round(asc - allp[:, 1].min(), 1)],
                          tags=["part"] + occ[:6], source=f"{rel}/parts/{name}.svg",
                          provenance=f"cut from the traced '{src}' prototype by a region rule (tools/glyphs/eva_font.py part_rules)"))
    meta = dict(note="Component parts cut from the traced glyph prototypes by fixed region rules. Same frame as results30/glyphs/ "
                     "(viewBox 0 0 %d %d, baseline y=%d): a part sits where it sits in its source glyph, so dropping parts of one glyph "
                     "on top of each other rebuilds it. anchors[0] = where the part attached to the rest of its source glyph "
                     "(the cut), in viewBox units." % (SVG_W, asc - desc, asc),
                viewBox=[0, 0, SVG_W, asc - desc], baseline_y=asc, items=items)
    dump(pdir / "index.json", meta)
    dump(pdir / "manifest.json", meta)


# ------------------------------------------------------------------ 8. specimen and comparison images
STATUS_COL = {"alias": (90, 90, 200), "good": (40, 140, 60), "fair": (190, 140, 20), "poor": (200, 60, 40), "derived": (90, 90, 200),
              "composite": (90, 90, 200), "untraced": (150, 150, 150)}


def _fonts():
    from PIL import ImageFont
    big = lambda n: ImageFont.truetype(str(OUT / "voynich_eva.ttf"), n, layout_engine=ImageFont.Layout.RAQM)  # noqa: E731
    lab = lambda n: ImageFont.truetype("DejaVuSans.ttf", n) if _has_dejavu() else ImageFont.load_default(n)  # noqa: E731
    return big, lab


def _has_dejavu():
    from PIL import ImageFont
    try:
        ImageFont.truetype("DejaVuSans.ttf", 10)
        return True
    except OSError:
        return False


def stage_render():
    from PIL import Image, ImageDraw
    big, lab = _fonts()
    tab = json.loads((OUT / "glyph_table.json").read_text())["glyphs"]
    traced = [g for g in tab if g["status"] != "untraced"]
    untr = [g for g in tab if g["status"] == "untraced"]
    W, cols = 1080, 4
    cw, chh = W // cols, 300
    rows = -(-len(traced) // cols)
    ucols, uch = 6, 150
    urows = -(-len(untr) // ucols)
    H = 150 + rows * chh + 110 + urows * uch + 40
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    d.text((20, 16), "Voynich EVA font (round 30): every glyph", font=lab(34), fill="black")
    d.text((20, 62), "big = the traced glyph; then EVA to type, code point, status (green good, amber fair, red poor,",
           font=lab(19), fill=(60, 60, 60))
    d.text((20, 88), "blue derived/composite/alias, grey untraced placeholder). Traced from the manuscript: median of aligned crops or one crop picked by eye.",
           font=lab(19), fill=(60, 60, 60))
    gf = big(108)
    for i, g in enumerate(traced):
        x, y = (i % cols) * cw, 150 + (i // cols) * chh
        d.rectangle([x + 4, y + 4, x + cw - 4, y + chh - 4], outline=(215, 215, 215), width=2)
        d.line([x + 10, y + 170, x + cw - 10, y + 170], fill=(230, 200, 200), width=1)       # baseline guide
        ch = chr(int(g["codepoints"][0][2:], 16))
        size = 108
        while size > 30:                              # shrink tall or wide glyphs until they fit the cell
            f_ = big(size)
            l_, t_, r_, b_ = d.textbbox((0, 0), ch, font=f_, anchor="ls")
            if -t_ <= 158 and b_ <= 52 and r_ - l_ <= cw - 24:
                break
            size -= 6
        d.text((x + (cw - (r_ - l_)) / 2 - l_, y + 170), ch, font=f_, fill="black", anchor="ls")
        if size < 108:
            d.text((x + 12, y + 14), f"{size / 108:.0%}", font=lab(16), fill=(120, 120, 120))
        typed = g["typed"] or "(PUA only)"
        d.text((x + 12, y + 232), (g["code"] or g["name"]) + "   " + g["codepoints"][0], font=lab(22), fill="black")
        d.text((x + 12, y + 262), "type: " + typed, font=lab(20), fill=(40, 40, 40))
        d.ellipse([x + cw - 30, y + 14, x + cw - 14, y + 30], fill=STATUS_COL[g["status"]])
    y0 = 150 + rows * chh + 20
    d.text((20, y0), f"Untraced ({len(untr)}): a box with the code number. Type the ZL code (e.g. @130;) to get it.",
           font=lab(22), fill="black")
    d.text((20, y0 + 34), "No clean crop could be found for these; see README for the pages where they occur.",
           font=lab(19), fill=(80, 80, 80))
    uf = big(150)
    for i, g in enumerate(untr):
        x, y = (i % ucols) * (W // ucols), y0 + 80 + (i // ucols) * uch
        ch = chr(int(g["codepoints"][0][2:], 16))
        d.text((x + 20, y + 90), ch, font=uf, fill=(90, 90, 90), anchor="ls")
        d.text((x + 20, y + 105), (g["code"] or g["name"]), font=lab(20), fill="black")
    im.save(OUT / "specimen.png", optimize=True)

    # comparison: page image vs the same EVA typed in the font
    from glyphs import imageprep  # noqa: F401
    panels = []
    f1 = Image.open(SRC / "0003-f1r.jpg").convert("RGB").crop((480, 340, 2520, 725))
    f1 = f1.resize((W, int(f1.height * W / f1.width)))
    words = collections.defaultdict(list)
    for line in open(BASE / "data" / "eva_words.jsonl", encoding="utf-8"):
        r = json.loads(line)
        if r["line_id"] in ("f1r:1", "f1r:2", "f1r:3"):
            words[r["line_id"]].append(r["word"])
    texts = [".".join(words[k]) for k in ("f1r:1", "f1r:2", "f1r:3")]
    panels.append(("f1r lines 1-3, page image (Beinecke MS 408, 0003-f1r.jpg)", f1))
    panels.append(("the same lines typed in EVA (data/eva_words.jsonl), rendered with voynich_eva.ttf", _typeset(texts, W, big)))
    panels.append(("EVA as typed", _plain(texts, W, lab)))
    strip = _f57v_strip()
    if strip is not None:
        st = Image.fromarray(strip).convert("RGB")
        st = st.resize((W, int(st.height * W / st.width)))
        panels.append(("f57v ring 3, first repeat of the 17-symbol sequence (polar-unwrapped page image, round 26)", st))
        ring = ["o l d r v x k m f @169; v t r @170; @171; y c @172;"]
        panels.append(("the ring sequence typed in EVA (ZL reading), rendered with the font", _typeset(ring, W, big, size=80)))
        panels.append(("EVA as typed", _plain(ring, W, lab)))
    Ht = sum(p.height + 50 for _, p in panels) + 20
    out = Image.new("RGB", (W, Ht), "white")
    dd = ImageDraw.Draw(out)
    y = 10
    for title, p in panels:
        dd.text((12, y + 8), title, font=lab(21), fill=(30, 30, 30))
        out.paste(p, (0, y + 42))
        y += p.height + 50
    out.save(OUT / "f1r_line1_rendered.png", optimize=True)
    print("render: specimen", im.size, "comparison", out.size)


def _typeset(lines, W, big, size=66):
    from PIL import Image, ImageDraw
    f = big(size)
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    out = []
    for t in lines:                       # wrap at word separators so each line fits the width
        cur = ""
        for w in re.split(r"(?<=[.\s])", t):
            if cur and tmp.textlength(cur + w, font=f) > W - 30:
                out.append(cur)
                cur = w
            else:
                cur += w
        out.append(cur)
    asc, desc = f.getmetrics()
    lh = asc + desc
    im = Image.new("RGB", (W, lh * len(out) + 20), "white")
    d = ImageDraw.Draw(im)
    for i, t in enumerate(out):
        d.text((14, 10 + i * lh + asc), t, font=f, fill="black", anchor="ls")
    return im


def _plain(lines, W, lab):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (W, 34 * len(lines) + 70), "white")
    d = ImageDraw.Draw(im)
    y = 6
    for t in lines:
        d.text((14, y), t, font=lab(20), fill=(70, 70, 70))
        y += 34 + (34 if len(t) > 90 else 0)
    return im


def _f57v_strip():
    import importlib.util
    spec = importlib.util.spec_from_file_location("f57", BASE / "scripts26" / "f57v_symbols_extract.py")
    m = importlib.util.module_from_spec(spec)
    sys_argv = sys.argv
    sys.argv = [sys.argv[0]]
    try:
        spec.loader.exec_module(m)
    finally:
        sys.argv = sys_argv
    p = m.polar()
    rgb = cv2.cvtColor(p, cv2.COLOR_BGR2RGB)[430:640][::-1]
    pos = json.loads((R26 / "f57v_symbols" / "positions.json").read_text())["positions"]
    r1 = [q["strip_bbox"] for q in pos if "|r1|" in q["id"]]
    x0, x1 = min(b[0] for b in r1) - 20, max(b[2] for b in r1) + 20
    y0, y1 = max(0, min(b[1] for b in r1) - 20), max(b[3] for b in r1) + 20
    return np.ascontiguousarray(rgb[y0:y1, x0:x1])


if __name__ == "__main__":
    stages = sys.argv[1:] or ["align", "protos", "build", "render"]
    for s in stages:
        globals()["stage_" + s]()
