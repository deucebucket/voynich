"""Round 61d shared code: a blinded visual judging set for the one-legged gallows f/p (issues #181, #169).

All crops are taken at the native resolution of the full-scan darkness maps (round 17 cache, about 27 px per
x-height; the source JPGs are the full Yale IIIF images).  Every item becomes a float darkness patch (0 = parchment,
1 = darkest ink) and then goes through ONE renderer (render_cell), so real crops, composites and null letters are
displayed the same way: ink grey on white, ink bounding box scaled so its longer side is DISP px.

Re-used, unchanged: round-28 gallows records, round-30 aligned records and the round-30 gallows component rule
(tools/glyphs/eva_font.crop_gallows, here returned at native scale instead of on the 40-px canvas), round-61
composite geometry (scripts61/610_crops.composite, here drawn with a pen-like stroke at native scale), round-61
null-script letters (610_crops.null_letters), round-56 f66r margin marks, round-26 f57v ring crops.
CPU only.  No meanings are assigned to any glyph."""
import json, sys, importlib.util
from pathlib import Path
import numpy as np, cv2

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "results61d"; OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(BASE / "scripts61")); sys.path.insert(0, str(BASE / "tools"))
import lib61 as L61                      # noqa: E402
EF = L61.EF

SEED_SEL = 61401        # which f/p and k/t records
SEED_COMP = 61402       # composites
SEED_NULL = 61403       # null letters
SEED_CODE = 61404       # item codes and the master order
SEED_JUDGE = 61410      # + j: per-judge presentation order
N_FP, N_KT, N_COMP, N_NULL = 150, 150, 60, 60
PAGE_CAP = 4            # at most this many f/p (and k/t) items per page
FLOOR = 0.22            # display floor on darkness
DISP = 180              # longer side of the ink box on screen, px
CELL_W, CELL_H = 210, 236
COLS, ROWS = 5, 4       # 20 items per sheet


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m


# ------------------------------------------------------------------ native crops
def gallows_native(r):
    """round-30 crop_gallows component rule, returned at native page scale: float darkness patch (0..1), or None."""
    d = EF.dark(r["page"])
    x0, y0, x1, y1 = r["box"]
    xh = r["xh"]
    base_y = r["cy"] + xh / 2.0
    X0, X1 = max(0, int(x0 - 1.2 * xh)), min(d.shape[1], int(x1 + 1.2 * xh))
    Y0, Y1 = max(0, int(base_y - 4.8 * xh)), min(d.shape[0], int(base_y + 0.5 * xh))
    sub = d[Y0:Y1, X0:X1].astype(np.float32)
    if sub.size == 0: return None
    v = sub[sub > 0]
    thr = max(0.30 * (np.percentile(v, 99) if v.size else 255), 25)
    ink = cv2.morphologyEx((sub > thr).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink, 8)
    bx0, by0, bx1, by1 = x0 - X0, y0 - Y0, x1 - X0, y1 - Y0
    best, bh = None, 0
    for i in range(1, n):
        cx0, cy0, w, h = st[i, 0], st[i, 1], st[i, 2], st[i, 3]
        if cx0 > bx1 or cx0 + w < bx0 or cy0 > by1 or cy0 + h < by0: continue
        if h > bh: best, bh = i, h
    if best is None or bh < 1.3 * xh: return None
    gx0, gy0, gw, gh = st[best, :4]
    keep = lab == best
    top_band = base_y - Y0 - 1.1 * xh
    for i in range(1, n):
        if i == best or st[i, cv2.CC_STAT_AREA] < 0.02 * xh * xh: continue
        cx0, cy0, w, h = st[i, :4]
        ix = max(0, min(cx0 + w, gx0 + gw) - max(cx0, gx0))
        if ix >= 0.6 * w and cy0 + h / 2 < top_band and cy0 >= gy0 - 0.2 * xh: keep |= lab == i
    keep = cv2.dilate(keep.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    return EF.norm_ink(np.where(keep, sub, 0))


def aligned_native(r):
    """a 1:1 aligned glyph (d or o) at native scale: the largest ink component meeting the box, alone.
    Returns (darkness patch, bool mask) or None.  Same size rules as round 61 (0.5-1.6 xh)."""
    d = EF.dark(r["page"])
    x0, y0, x1, y1 = r["box"]; xh = r["xh"]
    mg = int(round(0.5 * xh))
    X0, Y0, X1, Y1 = max(0, x0 - mg), max(0, y0 - mg), min(d.shape[1], x1 + mg), min(d.shape[0], y1 + mg)
    sub = d[Y0:Y1, X0:X1].astype(np.float32)
    v = sub[sub > 0]
    if not v.size: return None
    thr = max(0.30 * np.percentile(v, 99), 25)
    ink = cv2.morphologyEx((sub > thr).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((2, 2), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink, 8)
    bx0, by0, bx1, by1 = x0 - X0, y0 - Y0, x1 - X0, y1 - Y0
    cand = [i for i in range(1, n) if not (st[i, 0] > bx1 or st[i, 0] + st[i, 2] < bx0 or st[i, 1] > by1 or st[i, 1] + st[i, 3] < by0)]
    if not cand: return None
    best = max(cand, key=lambda i: st[i, cv2.CC_STAT_AREA])
    others = [i for i in cand if i != best and st[i, cv2.CC_STAT_AREA] >= 0.15 * st[best, cv2.CC_STAT_AREA]]
    if others: return None                                         # one clean component (round-61 rule)
    w, h = st[best, 2], st[best, 3]
    if not (0.5 * xh <= h <= 1.6 * xh and 0.4 * xh <= w <= 1.6 * xh): return None
    keep = cv2.dilate((lab == best).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    patch = EF.norm_ink(np.where(keep, sub, 0))
    ys, xs = np.nonzero(keep)
    sl = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
    return patch[sl], (lab == best)[sl]


def f66r_native(oid):
    """round-56 f66r margin mark from the full-resolution source JPG (darkness, tallest component plus
    pen-lifted pieces inside its box, as in round 61)."""
    from glyphs import imageprep
    ents = {e["id"]: e for e in json.load(open(BASE / "data56/objects/index.json"))["entries"]}
    e = ents[oid]
    x0, y0, x1, y1 = e["bbox_px"]; pad = 12
    g = imageprep.load_gray(BASE / e["image"], crop=(x0 - pad, y0 - pad, x1 + pad, y1 + pad))
    d = imageprep.darkness(g, close_k=31).astype(np.float32)
    thr = max(0.30 * np.percentile(d, 99.5), 25)
    ink = cv2.morphologyEx((d > thr).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((2, 2), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink, 8)
    best = 1 + int(np.argmax(st[1:, cv2.CC_STAT_HEIGHT]))
    keep = lab == best
    bx, by, bw, bh = st[best, :4]
    for i in range(1, n):
        if i == best or st[i, cv2.CC_STAT_AREA] < 0.01 * bh * bh: continue
        x, y, w, h = st[i, :4]
        if x >= bx - 2 and x + w <= bx + bw + 2 and y >= by - 2 and y + h <= by + bh + 2: keep |= lab == i
    keep = cv2.dilate(keep.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    return EF.norm_ink(np.where(keep, d, 0))


def ring_native(key):
    """round-26 f57v ring crop (already rotated upright; native page scale), as darkness."""
    z = np.load(BASE / "results26/f57v_symbols/crops.npz")
    g = z[key + "|g"]; msk = z[key + "|m"] > 0
    th, _ = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    dd = np.clip((th - g.astype(np.float32)) / max(th, 1), 0, 1) * msk
    return EF.norm_ink(np.where(dd > 0, 0.3 + dd, 0) * 255)


# ------------------------------------------------------------------ pen-like strokes
def _texture(shape, rng, lo=0.6, hi=1.0, sigma=2.0):
    f = cv2.GaussianBlur(rng.random(shape).astype(np.float32), (0, 0), sigma)
    f = (f - f.min()) / max(1e-6, f.max() - f.min())
    return lo + (hi - lo) * f


def pen_polyline(shape, pts, width, rng, ink, taper=0.35):
    """a stroke along pts (list of (x, y), native px) drawn as overlapping discs whose diameter swells from
    (1 - taper) * width at the ends to width in the middle (pen pressure), ink level `ink`, a smooth
    random density field and a 0.6 px blur.  Returns a float layer (0..1)."""
    P = np.asarray(pts, np.float64)
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    Ltot = max(seg[-1], 1e-6)
    n = max(8, int(Ltot * 3))
    s = np.linspace(0, Ltot, n)
    xs, ys = np.interp(s, seg, P[:, 0]), np.interp(s, seg, P[:, 1])
    S = 4
    lay = np.zeros((shape[0] * S, shape[1] * S), np.uint8)
    for k in range(n):
        u = s[k] / Ltot
        wk = width * (1 - taper * (1 - np.sin(np.pi * u)))
        cv2.circle(lay, (int(round(xs[k] * S)), int(round(ys[k] * S))), max(1, int(round(wk * S / 2))), 255, -1, cv2.LINE_AA)
    lay = cv2.resize(lay, (shape[1], shape[0]), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    lay = cv2.GaussianBlur(lay, (0, 0), 0.6)
    return np.clip(lay * ink * _texture(shape, rng), 0, 1)


def stroke_width(mask):
    return max(1.5, 1.7 * L61.half_width(mask))


def composite_native(core_patch, core_mask, xh, rng, kind):
    """round-61 composite geometry (610_crops.composite) at native scale: staff (slightly bowed), the real
    core glyph placed in its upper part with its centre U(0.10, 0.60) core widths right of the staff, and a
    left bar or hook at the core's lower edge.  Staff and bar/hook are pen strokes with the core's own stroke
    width and ink level.  Returns a float darkness patch."""
    w = stroke_width(core_mask)
    ink = float(np.percentile(core_patch[core_mask], 80)) if core_mask.any() else 0.9
    sc = rng.uniform(0.9, 1.3)
    cp = cv2.resize(core_patch, None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC).clip(0, 1)
    ch, cw = cp.shape
    Hs = rng.uniform(2.2, 2.8) * xh
    W, Hc = int(Hs + 4 * xh), int(Hs + 2 * xh)
    img = np.zeros((Hc, W), np.float32)
    sx, sb = W / 2.0, Hc - xh * 0.5
    ang = np.deg2rad(rng.uniform(-4, 4)); bow = rng.uniform(-0.04, 0.04) * Hs
    def stem_x(y):                                   # x of the staff at row y (bowed line)
        t = (sb - y) / Hs
        return sx + np.tan(ang) * (sb - y) + bow * 4 * t * (1 - t)
    st_pts = [(stem_x(y), y) for y in np.linspace(sb, sb - Hs, 30)]
    img = np.maximum(img, pen_polyline(img.shape, st_pts, w, rng, ink, taper=0.25))
    cyc = (sb - Hs) + rng.uniform(0.25, 0.55) * ch + 0.15 * xh
    cxc = stem_x(cyc) + rng.uniform(0.10, 0.60) * cw
    y0, x0 = max(0, int(round(cyc - ch / 2))), max(0, int(round(cxc - cw / 2)))
    hh, ww = min(ch, Hc - y0), min(cw, W - x0)
    img[y0:y0 + hh, x0:x0 + ww] = np.maximum(img[y0:y0 + hh, x0:x0 + ww], cp[:hh, :ww])
    yb = min(sb - xh, y0 + ch * rng.uniform(0.55, 0.9))
    xsb = stem_x(yb)
    if kind == "bar":
        L_ = rng.uniform(0.6, 1.1) * xh; a = np.deg2rad(rng.uniform(-15, 15))
        pts = [(xsb + w / 2, yb), (xsb - L_ * np.cos(a), yb + L_ * np.sin(a))]
    else:
        R = rng.uniform(0.3, 0.5) * xh; span = rng.uniform(90, 180)
        cxh, cyh = xsb - R, yb
        pts = [(xsb + w / 2, yb)] + [(cxh + R * np.cos(np.deg2rad(t)), cyh + R * np.sin(np.deg2rad(t))) for t in np.linspace(0, span, 24)]
    img = np.maximum(img, pen_polyline(img.shape, pts, w, rng, ink))
    return img


def null_native(mask, rng, xh=27.5):
    """a font-rendered null letter as an inked sign: scaled so its height is U(1.6, 2.6) xh (gallows-like),
    blurred edge, stroke darkness 0.85 x a smooth density field."""
    m = L61.tight(mask, 2).astype(np.float32)
    s = rng.uniform(1.6, 2.6) * xh / m.shape[0]
    a = cv2.resize(m, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    a = cv2.GaussianBlur(a, (0, 0), 0.6)
    return np.clip(a * 0.85 * _texture(a.shape, rng), 0, 1)


def holes(mask):
    """number of enclosed background regions."""
    inv = (~L61.tight(mask, 2)).astype(np.uint8)
    n, _ = cv2.connectedComponents(inv, connectivity=4)
    return n - 2


# ------------------------------------------------------------------ rendering
def render_cell(patch):
    """float darkness patch -> uint8 grey image DISP x DISP (ink box longer side = DISP - 12 px, centred),
    ink grey (255 - 225 * darkness) on white."""
    patch = np.clip((patch - FLOOR) / (1 - FLOOR), 0, 1)         # same display floor for every item (drops faint parchment texture)
    ys, xs = np.nonzero(patch > 0.05)
    if not len(ys): return np.full((DISP, DISP), 255, np.uint8)
    p = patch[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    f = (DISP - 12) / max(p.shape)
    p = cv2.resize(p, (max(1, int(round(p.shape[1] * f))), max(1, int(round(p.shape[0] * f)))), interpolation=cv2.INTER_CUBIC).clip(0, 1)
    out = np.zeros((DISP, DISP), np.float32)
    oy, ox = (DISP - p.shape[0]) // 2, (DISP - p.shape[1]) // 2
    out[oy:oy + p.shape[0], ox:ox + p.shape[1]] = p
    return np.round(255 - 225 * out).astype(np.uint8)


def sheet(cells, codes, title):
    """cells: list of DISP x DISP uint8; codes: list of str.  -> uint8 sheet image (COLS x ROWS grid)."""
    H = ROWS * CELL_H + 34; Wd = COLS * CELL_W
    img = np.full((H, Wd), 255, np.uint8)
    cv2.putText(img, title, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, 0, 2, cv2.LINE_AA)
    for k, (c, code) in enumerate(zip(cells, codes)):
        r, q = divmod(k, COLS)
        x, y = q * CELL_W + (CELL_W - DISP) // 2, 34 + r * CELL_H
        img[y:y + DISP, x:x + DISP] = c
        cv2.rectangle(img, (x - 1, y - 1), (x + DISP, y + DISP), 170, 1)
        cv2.putText(img, code, (x + DISP // 2 - 30, y + DISP + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.85, 0, 2, cv2.LINE_AA)
    return img
