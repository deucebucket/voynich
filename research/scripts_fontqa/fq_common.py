"""Font QA (round fontqa) shared code: font rasters, manuscript instance crops (CLAHE 2.5 view), registration,
consensus skeletons and the glyph score.

Shape only. Nothing here assigns a reading to any glyph.

Canvas: x-height XH px (font x-height 400 units), baseline at row BASE_ROW, CW x CH px.  A font glyph is drawn
from its TrueType outline (nonzero fill) at XH / 400 px per unit.  A manuscript instance is cut from the page
photograph around its round-112 box, seen through the workshop's "CLAHE clip 2.5" view (flattened grey, CLAHE
clip 2.5 on 16 x 16 tiles, the same recipe as tools/stroketrace/filters.py), inked by hysteresis on that view,
reduced to its own ink (components with at least half their pixels in the grown box), and scaled by the page's
x-height (median own-ink height of the page's clean 'o' instances).

CPU only, no network.  Paths are repo-relative (voyconfig for the page images).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import functools
import gzip
import json
import pathlib
import sys

import numpy as np
import cv2

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE / "tools"))
import voyconfig  # noqa: E402
from stroketrace import enhance  # noqa: E402

OUT = BASE / "results_fontqa"
WORK = voyconfig.main_root() / "var" / "fontqa_work"        # big intermediates (not in git)
SEED = 20261129
XH, CW, CH, BASE_ROW = 48, 320, 300, 200
UPM_XH = 400.0
PX = XH / UPM_XH                                             # canvas px per font unit
TOL = 3                                                      # stroke tolerance for 'present' (px at XH 48)
COV_TOL = 3                                                  # a consensus stroke is covered if glyph ink within this
SUPPORT = 0.70                                               # consensus: stroke present in >= 70% of instances
SPUR_SUPPORT = 0.40                                          # glyph ink with < 40% instance support is spurious
MIN_SEG = 6                                                  # px: shortest missing / spurious segment reported
PASS_COV, PASS_SPUR = 0.98, 0.05
PEN_RANGE = (0.7, 1.4)                                       # glyph stroke width / instances' stroke width
SHAPE_IOU = 0.5                                              # glyph vs the instances' consensus shape (1 px grown)
EXTENT = (0.8, 1.25)                                         # glyph ink width / height vs the consensus shape
HOLE_KEEP = 0.4                                              # a consensus loop must stay >= 40% open in the glyph

UNIT_NAME = {"ch": "lig_ch", "sh": "lig_sh", "cth": "lig_cth", "ckh": "lig_ckh", "cph": "lig_cph", "cfh": "lig_cfh"}
NAME_UNIT = {v: k for k, v in UNIT_NAME.items()}


def dump(p, o):
    p = pathlib.Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(o, indent=1, default=float))


def rel(p):
    try:
        return str(pathlib.Path(p).resolve().relative_to(BASE))
    except ValueError:
        return str(p)


def glyph_unit(name):
    """font glyph name -> (EVA unit for its instance pool, variant tag or None)."""
    if name in NAME_UNIT:
        return NAME_UNIT[name], None
    if name.startswith("at") and name[2:5].isdigit():
        return "@" + name[2:], None
    if name.startswith("para_"):
        return name[5:], "para"
    if name == "starter.p":
        return "p", "para"
    for v in ("_flatbar", "_hook", "_mixed"):
        if name.endswith(v):
            return name[: -len(v)], v[1:]
    if name == "plume":
        return "'", None
    if len(name) == 1 and name.isalpha():
        return name, None
    return None, None


# ---------------------------------------------------------------- fonts
def font_glyphs(ttf):
    """-> dict(name -> contours [[(x, y) ...] closed polygons, font units]), metrics dict."""
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    f = TTFont(str(ttf))
    gs = f.getGlyphSet()
    out = {}
    for name in f.getGlyphOrder():
        pen = DecomposingRecordingPen(gs)
        gs[name].draw(pen)
        polys, cur = [], []
        for op, args in pen.value:
            if op == "moveTo":
                cur = [args[0]]
            elif op == "lineTo":
                cur.append(args[0])
            elif op == "qCurveTo":
                pts = list(args)
                start = cur[-1] if cur else pts[-1]
                if pts[-1] is None:      # implied on-curve closed contour
                    pts = pts[:-1]
                    start = ((pts[-1][0] + pts[0][0]) / 2, (pts[-1][1] + pts[0][1]) / 2)
                    cur = [start]
                    pts = pts + [start]
                cur += _quad_flatten(start, pts)
            elif op == "curveTo":
                p0 = cur[-1]
                c1, c2, p3 = args
                for t in np.linspace(0, 1, 9)[1:]:
                    u = 1 - t
                    cur.append(tuple(u ** 3 * np.array(p0) + 3 * u * u * t * np.array(c1) + 3 * u * t * t * np.array(c2) + t ** 3 * np.array(p3)))
            elif op in ("closePath", "endPath"):
                if len(cur) >= 3:
                    polys.append(cur)
                cur = []
        out[name] = polys
    head = f["head"]
    meta = dict(upm=head.unitsPerEm, created=head.created, modified=head.modified,
                version=_name(f, 5), family=_name(f, 1), full=_name(f, 4), license=_name(f, 13),
                cmap={k: v for k, v in f.getBestCmap().items()}, n_glyphs=len(f.getGlyphOrder()),
                advance={n: f["hmtx"][n][0] for n in f.getGlyphOrder()})
    return out, meta


def _name(f, nid):
    r = f["name"].getName(nid, 3, 1, 0x409) or f["name"].getName(nid, 1, 0, 0)
    return str(r) if r else None


def _quad_flatten(start, pts):
    """TrueType qCurveTo (implied on-curve points between consecutive off-curve points) -> points."""
    out = []
    offs, end = pts[:-1], pts[-1]
    p0 = start
    for i, c in enumerate(offs):
        p1 = end if i == len(offs) - 1 else ((c[0] + offs[i + 1][0]) / 2, (c[1] + offs[i + 1][1]) / 2)
        for t in np.linspace(0, 1, 7)[1:]:
            u = 1 - t
            out.append((u * u * p0[0] + 2 * u * t * c[0] + t * t * p1[0], u * u * p0[1] + 2 * u * t * c[1] + t * t * p1[1]))
        p0 = p1
    if not offs:
        out.append(end)
    return out


def raster(polys, scale=PX, shape=(CH, CW), x_off=None, base_row=BASE_ROW, ss=4):
    """font-unit polygons -> bool canvas (nonzero fill), glyph centred on its ink box unless x_off is given."""
    if not polys:
        return np.zeros(shape, bool)
    allp = np.concatenate([np.asarray(p, float) for p in polys])
    if x_off is None:
        x_off = shape[1] / 2.0 - scale * (allp[:, 0].min() + allp[:, 0].max()) / 2.0
    img = np.zeros((shape[0] * ss, shape[1] * ss), np.uint8)
    cs = []
    for p in polys:
        q = np.asarray(p, float)
        xy = np.stack([(x_off + scale * q[:, 0]) * ss, (base_row - scale * q[:, 1]) * ss], 1)
        cs.append(np.round(xy).astype(np.int32))
    # nonzero winding via signed accumulation: draw each contour with its orientation sign
    acc = np.zeros(img.shape, np.int16)
    for c in cs:
        m = np.zeros(img.shape, np.uint8)
        cv2.fillPoly(m, [c], 1)
        area = cv2.contourArea(c.astype(np.float32), oriented=True)
        acc += (1 if area >= 0 else -1) * m.astype(np.int16)
    img = (acc != 0).astype(np.float32)
    small = cv2.resize(img, (shape[1], shape[0]), interpolation=cv2.INTER_AREA)
    return small >= 0.5


# ---------------------------------------------------------------- page images
@functools.lru_cache(maxsize=1)
def image_index():
    d = voyconfig.images_dir()
    idx = {}
    for p in sorted(pathlib.Path(d).glob("*.jpg")):
        stem = p.stem.split("-", 1)[-1]
        idx[stem] = p
    return idx


def flat_view(gray):
    """flattened grey (vellum divided out), uint8, ink dark: the input of the workshop CLAHE views."""
    fg = np.clip(gray.astype(np.float32) / enhance.background(gray.astype(np.float32), 6.0), 0, 1.25)
    return np.clip(fg * 0.8 * 255, 0, 255).astype(np.uint8)


def clahe_view(flat):
    """the workshop 'CLAHE clip 2.5' view (tools/stroketrace/filters.py) of a flattened page: ink dark, uint8."""
    return cv2.createCLAHE(clipLimit=2.5, tileGridSize=(16, 16)).apply(flat)


def ink_mask(flat, cl, win_box=None):
    """ink of a crop.  Darkness = mean of the flattened grey and its CLAHE 2.5 view (CLAHE lifts faint hairlines,
    the flattened grey keeps paper texture down), lightly blurred.  Seeds at the crop's Otsu level, growth down
    to 60% of the way from paper to Otsu, so a faint hairline attached to a firm stroke is kept and isolated
    texture is not."""
    v = 255.0 - 0.5 * (flat.astype(np.float32) + cl.astype(np.float32))
    v = cv2.GaussianBlur(v, (0, 0), 0.8)
    ref = v if win_box is None else v[win_box[1]:win_box[3], win_box[0]:win_box[2]]
    if ref.size < 16:
        ref = v
    t_hi, _ = cv2.threshold(np.clip(v, 0, 255).astype(np.uint8), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    paper = float(np.percentile(v, 40))
    t_hi = max(float(t_hi), paper + 30)
    t_lo = paper + 0.6 * (t_hi - paper)
    strong = v >= t_hi
    weak = (v >= t_lo).astype(np.uint8)
    n, lab = cv2.connectedComponents(weak, connectivity=8)
    keep = np.zeros(n, bool)
    keep[np.unique(lab[strong])] = True
    keep[0] = False
    m = keep[lab]
    return cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)) > 0


def own_ink(ink, box, grow):
    """the glyph's own ink in a crop.  Components with >= half their pixels inside the grown box are kept whole;
    a component that is mostly outside but holds >= 30% of the in-box ink (the glyph written joined to a
    neighbour) is kept only inside the grown box; smaller intruding pieces (tails from other lines, a
    neighbour's stroke tip) are dropped.  -> (own mask, foreign share, joined flag)."""
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink.astype(np.uint8), connectivity=8)
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    inb = np.zeros(ink.shape, bool)
    inb[max(0, y0 - grow):max(0, y1 + grow), max(0, x0 - grow):max(0, x1 + grow)] = True
    tot = int((ink & inb).sum())
    own = np.zeros(ink.shape, bool)
    foreign = 0
    joined = False
    for i in range(1, n):
        a = st[i, cv2.CC_STAT_AREA]
        if a < 6:
            continue
        comp = lab == i
        k = int((comp & inb).sum())
        if not k:
            continue
        if k >= 0.5 * a:
            own |= comp
        elif k >= 0.3 * max(tot, 1):
            own |= comp & inb
            joined = True
        else:
            foreign += k
    return own, foreign / max(tot, 1), joined


def cut_instance(gray, flat, cl, box, pad):
    """-> dict(raw, clahe, ink (own), box_in_crop, foreign, joined) for one page box."""
    H, W = gray.shape
    x0, y0, x1, y1 = box
    X0, Y0 = max(0, int(x0 - pad)), max(0, int(y0 - pad))
    X1, Y1 = min(W, int(x1 + pad)), min(H, int(y1 + pad))
    raw = gray[Y0:Y1, X0:X1].copy()
    c = cl[Y0:Y1, X0:X1].copy()
    b = (x0 - X0, y0 - Y0, x1 - X0, y1 - Y0)
    ink = ink_mask(flat[Y0:Y1, X0:X1], c, [max(0, int(b[0])), max(0, int(b[1])), int(b[2]), int(b[3])])
    own, foreign, joined = own_ink(ink, b, grow=max(2, int(0.08 * (y1 - y0))))
    return dict(raw=raw, clahe=c, ink=own, box=b, origin=(X0, Y0), foreign=round(foreign, 3), joined=joined)


def to_canvas(mask_or_img, xh, interp=cv2.INTER_AREA):
    """crop -> canvas scale (XH px per x-height), ink box centred; returns float array (not placed)."""
    s = XH / float(xh)
    h, w = mask_or_img.shape
    return cv2.resize(mask_or_img.astype(np.float32), (max(1, int(round(w * s))), max(1, int(round(h * s)))), interpolation=interp)


def place(sub, cx, cy):
    """paste a float image so that its (cx, cy) lands at the canvas centre / baseline row."""
    out = np.zeros((CH, CW), np.float32)
    h, w = sub.shape
    ox, oy = int(round(CW / 2 - cx)), int(round(BASE_ROW - cy))
    xa, ya = max(0, ox), max(0, oy)
    xb, yb = min(CW, ox + w), min(CH, oy + h)
    if xb > xa and yb > ya:
        out[ya:yb, xa:xb] = sub[ya - oy:yb - oy, xa - ox:xb - ox]
    return out


# ---------------------------------------------------------------- binary tools
def thin(mask):
    """Zhang-Suen thinning (vectorised numpy)."""
    img = np.pad(mask.astype(np.uint8), 1)
    changed = True
    while changed:
        changed = False
        for step in (0, 1):
            P = img
            p2, p3, p4 = P[:-2, 1:-1], P[:-2, 2:], P[1:-1, 2:]
            p5, p6, p7 = P[2:, 2:], P[2:, 1:-1], P[2:, :-2]
            p8, p9 = P[1:-1, :-2], P[:-2, :-2]
            c = P[1:-1, 1:-1]
            nb = [p2, p3, p4, p5, p6, p7, p8, p9]
            B = sum(x.astype(np.int32) for x in nb)
            seq = nb + [p2]
            A = sum(((seq[i] == 0) & (seq[i + 1] == 1)).astype(np.int32) for i in range(8))
            if step == 0:
                m = (p2 * p4 * p6 == 0) & (p4 * p6 * p8 == 0)
            else:
                m = (p2 * p4 * p8 == 0) & (p2 * p6 * p8 == 0)
            rem = (c == 1) & (B >= 2) & (B <= 6) & (A == 1) & m
            if rem.any():
                img = img.copy()
                img[1:-1, 1:-1][rem] = 0
                changed = True
    return img[1:-1, 1:-1].astype(bool)


def disk(r):
    r = max(1, int(round(r)))
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def dil(m, r):
    if r <= 0:
        return m.astype(bool)
    return cv2.dilate(m.astype(np.uint8), disk(r)) > 0


def pen_width(mask):
    if not mask.any():
        return 0.0
    dt = cv2.distanceTransform(mask.astype(np.uint8), cv2.DIST_L2, 5)
    v = dt[thin(mask)]
    return float(2 * np.median(v)) if v.size else 0.0


def holes(mask, min_area):
    """enclosed background regions (loops) of a binary shape -> list of bool masks."""
    inv = (~mask.astype(bool)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(inv, connectivity=4)
    out = []
    H, W = mask.shape
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if x == 0 or y == 0 or x + w >= W or y + h >= H:
            continue
        if a >= min_area:
            out.append(lab == i)
    return out


def endpoints(sk):
    k = np.ones((3, 3), np.float32)
    nb = cv2.filter2D(sk.astype(np.float32), -1, k, borderType=cv2.BORDER_CONSTANT) - sk
    return sk & (nb == 1)


# ---------------------------------------------------------------- registration
def _soft(m, s=2.0):
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), s)


def register(ref, mov, scales=(0.9, 0.95, 1.0, 1.05, 1.1), max_shift=40):
    """best scale + shift of mov (canvas float/bool) onto ref by normalised correlation of blurred masks.
    -> (aligned float image, score, (scale, dx, dy))."""
    R = _soft(ref)
    best = (-1, None, None)
    ys, xs = np.nonzero(mov > 0.5)
    if not len(xs):
        return mov.astype(np.float32), 0.0, (1.0, 0, 0)
    cx, cy = (xs.min() + xs.max()) / 2.0, (ys.min() + ys.max()) / 2.0
    for s in scales:
        M = np.array([[s, 0, cx - s * cx], [0, s, cy - s * cy]], np.float32)
        m = cv2.warpAffine(mov.astype(np.float32), M, (CW, CH), flags=cv2.INTER_LINEAR)
        P = _soft(m)
        pad = max_shift
        Rp = cv2.copyMakeBorder(R, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
        res = cv2.matchTemplate(Rp, P, cv2.TM_CCORR_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(res)
        if mx > best[0]:
            dx, dy = loc[0] - pad, loc[1] - pad
            best = (mx, s, (dx, dy))
    sc, s, (dx, dy) = best
    M = np.array([[s, 0, cx - s * cx + dx], [0, s, cy - s * cy + dy]], np.float32)
    out = cv2.warpAffine(mov.astype(np.float32), M, (CW, CH), flags=cv2.INTER_LINEAR)
    return out, float(sc), (float(s), int(dx), int(dy))


def warp(img, params, ref_center):
    s, dx, dy = params
    cx, cy = ref_center
    M = np.array([[s, 0, cx - s * cx + dx], [0, s, cy - s * cy + dy]], np.float32)
    return cv2.warpAffine(img.astype(np.float32), M, (CW, CH), flags=cv2.INTER_LINEAR)


def center_of(m):
    ys, xs = np.nonzero(m > 0.5)
    if not len(xs):
        return (CW / 2, BASE_ROW)
    return ((xs.min() + xs.max()) / 2.0, (ys.min() + ys.max()) / 2.0)


def iou(a, b):
    a, b = a > 0.5, b > 0.5
    u = (a | b).sum()
    return float((a & b).sum() / u) if u else 0.0


# ---------------------------------------------------------------- consensus + score
def consensus(aligned, tol=TOL):
    """aligned: list of bool canvases. -> support map S (share of instances with ink within tol px), mean ink."""
    A = np.stack([a > 0.5 for a in aligned])
    S = np.mean([dil(a, tol) for a in A], axis=0)
    return S, A.mean(0)


def consensus_skeleton(S, support=SUPPORT):
    reg = S >= support
    reg = cv2.morphologyEx(reg.astype(np.uint8), cv2.MORPH_OPEN, disk(1)) > 0
    return thin(reg), reg


def segments(mask_px, min_len=MIN_SEG):
    """connected pieces of a skeleton subset with >= min_len px -> list of dict(len, bbox)."""
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask_px.astype(np.uint8), connectivity=8)
    out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a >= min_len:
            out.append(dict(len=int(a), bbox=[int(x), int(y), int(x + w), int(y + h)]))
    return out


def score_glyph(G, aligned, mean_ink=None, S=None, pen_inst=None):
    """G: bool glyph canvas; aligned: instance canvases registered to the consensus frame.
    -> metrics dict + diagnostic masks.
    Strokes:  coverage of the consensus skeleton (S >= 0.70) by glyph ink, spurious glyph skeleton, missing /
              spurious segments.
    Gaps:     unclosed loops = a loop of the instances (hole of their mean ink >= 0.5) that the glyph keeps less
              than 40% open (a loop drawn shut, half drawn or filled in); broken joins = glyph pieces the
              consensus joins.
    Weight:   glyph stroke width / instances' stroke width outside 0.7-1.4 (a blobby or hairline trace)."""
    if S is None:
        S, mean_ink = consensus(aligned)
    csk, creg = consensus_skeleton(S)
    gsk = thin(G)
    Gd = dil(G, COV_TOL)
    covered = csk & Gd
    miss = csk & ~Gd
    cov = float(covered.sum() / max(1, csk.sum()))
    sup = dil(S >= SPUR_SUPPORT, COV_TOL)
    spur = gsk & ~sup
    spur_share = float(spur.sum() / max(1, gsk.sum()))
    miss_segs = segments(miss)
    spur_segs = segments(spur)
    min_a = 0.012 * XH * XH
    ch = holes(mean_ink >= 0.5, min_a)
    unclosed = [h for h in ch if (h & ~G).sum() < HOLE_KEEP * h.sum()]
    gh = holes(G, 0.5 * min_a)
    ng, glab = cv2.connectedComponents(G.astype(np.uint8), connectivity=8)
    nc, clab = cv2.connectedComponents(creg.astype(np.uint8), connectivity=8)
    breaks = 0
    for j in range(1, nc):
        comp = clab == j
        if comp.sum() < 20:
            continue
        ids = set(np.unique(glab[comp & G])) - {0}
        big = [i for i in ids if (glab == i).sum() >= 0.03 * XH * XH]
        breaks += max(0, len(big) - 1)
    gaps = breaks + len(unclosed)
    # shape: overlap with the instances' consensus shape and ink extent (a glyph drawn too small, too large or
    # bloated passes the stroke checks but not these)
    cons = mean_ink >= 0.5
    shape_iou = iou(dil(G, 1), dil(cons, 1))
    def ext(m):
        ys, xs = np.nonzero(m)
        return (xs.max() - xs.min() + 1, ys.max() - ys.min() + 1) if len(xs) else (1, 1)
    gw, gh_ = ext(G)
    cw_, chh = ext(cons)
    extent = (gw / cw_, gh_ / chh)
    shape_ok = shape_iou >= SHAPE_IOU and all(EXTENT[0] <= e <= EXTENT[1] for e in extent)
    pen_g = pen_width(G)
    ratio = (pen_g / pen_inst) if pen_inst else None
    weight_ok = ratio is None or (PEN_RANGE[0] <= ratio <= PEN_RANGE[1])
    m = dict(coverage=round(cov, 4), spurious=round(spur_share, 4), missing_segments=miss_segs,
             spurious_segments=spur_segs, unclosed_loops=len(unclosed), broken_joins=breaks, gaps=gaps,
             consensus_px=int(csk.sum()), glyph_skel_px=int(gsk.sum()), consensus_loops=len(ch), glyph_loops=len(gh),
             pen_glyph=round(pen_g, 2), pen_instances=round(pen_inst, 2) if pen_inst else None,
             weight_ratio=round(ratio, 3) if ratio else None, weight_ok=bool(weight_ok),
             shape_iou=round(shape_iou, 3), extent=[round(float(e), 3) for e in extent], shape_ok=bool(shape_ok))
    m["grade"] = "PASS" if (cov >= PASS_COV and gaps == 0 and spur_share <= PASS_SPUR and not miss_segs and weight_ok and shape_ok) else "FIX"
    return m, dict(S=S, csk=csk, miss=miss, spur=spur, gsk=gsk, mean=mean_ink, unclosed=unclosed)


# ---------------------------------------------------------------- instance store
def load_instances(unit, hand=None):
    """cached crops of an EVA unit (fq02). hand None = all hands. -> list of dict."""
    f = WORK / "crops" / f"{unit_slug(unit)}.npz"
    if not f.exists():
        return []
    # our own cache written by fq02_crops.py under var/ (never downloaded data), so pickled object arrays are safe here
    d = np.load(f, allow_pickle=True)
    items = list(d["items"])
    if hand is not None:
        items = [r for r in items if str(r["hand"]) == str(hand)]
    return items


def unit_slug(u):
    return u.replace("@", "at").replace("'", "plume").replace("?", "unk")


def instance_canvas(r):
    """crop record -> (ink canvas float, raw canvas, clahe canvas) at canvas scale, ink box centre at canvas centre."""
    xh = r["xh"]
    ink = to_canvas(r["ink"].astype(np.float32), xh, cv2.INTER_LINEAR)
    raw = to_canvas(r["raw"].astype(np.float32), xh)
    cl = to_canvas(r["clahe"].astype(np.float32), xh)
    ys, xs = np.nonzero(ink > 0.5)
    if len(xs):
        cx, cy = (xs.min() + xs.max()) / 2.0, (ys.min() + ys.max()) / 2.0
    else:
        cx, cy = ink.shape[1] / 2, ink.shape[0] / 2
    def pl(a, fill):
        out = np.full((CH, CW), fill, np.float32)
        h, w = a.shape
        ox, oy = int(round(CW / 2 - cx)), int(round(BASE_ROW - 0.5 * XH - cy))
        xa, ya, xb, yb = max(0, ox), max(0, oy), min(CW, ox + w), min(CH, oy + h)
        if xb > xa and yb > ya:
            out[ya:yb, xa:xb] = a[ya - oy:yb - oy, xa - ox:xb - ox]
        return out
    return pl(ink, 0) > 0.5, pl(raw, 255), pl(cl, 255)


def iter_glyph_instances():
    with gzip.open(BASE / "data112" / "glyph_instances.jsonl.gz", "rt") as fh:
        for line in fh:
            yield json.loads(line)
