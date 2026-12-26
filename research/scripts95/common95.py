# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 95 (font v3) shared code: canvas, crops with own-ink checks, thinning, registration helpers.

The canvas is the round-30 canvas at 1.2x (x-height 48 px, baseline 5 x-heights below the top).  The round-30
functions in tools/glyphs/eva_font.py and eva_canon.py read the canvas size from eva_font's module globals at call
time, so they are re-pointed here before use.  CPU only, no network.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json
import pathlib
import sys

import numpy as np
import cv2

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "tools"))
from glyphs import eva_font as E  # noqa: E402
from glyphs import eva_canon as C  # noqa: E402

# ---- canvas (1.2 x round 30)
XH, CH, CW, BASE_ROW = 48, 324, 336, 240
E.XH, E.CH, E.CW, E.BASE_ROW = XH, CH, CW, BASE_ROW
V2_XH, V2_CH, V2_CW, V2_BASE = 40, 270, 280, 200

OUT = BASE / "results95" / "font_v3"
WORK = BASE / "results95" / "work"          # large intermediates (git-ignored)
SEED = 20261122
HANDS = ["1", "2", "3", "4", "5"]
UNIT_NAME = {"ch": "lig_ch", "sh": "lig_sh", "cth": "lig_cth", "ckh": "lig_ckh", "cph": "lig_cph", "cfh": "lig_cfh"}
BENCH_GALLOWS = ("cth", "ckh", "cph", "cfh")
TALL = set("kptf") | set(BENCH_GALLOWS)
ASCENDING = {"d", "l", "s", "sh", "'"}       # may rise a little above the x-height band


def dump(p, o):
    p = pathlib.Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(o, indent=1, default=float))


def page_meta():
    """page -> (hand, section, currier) from the ZL-derived word file."""
    out = {}
    for line in open(BASE / "data" / "eva_words.jsonl"):
        r = json.loads(line)
        out[r["page_id"]] = (str(r["hand"]), str(r["section"]), str(r["currier_language"]))
    return out


def para_first_lines():
    s = set()
    for line in open(BASE / "data" / "eva_words.jsonl"):
        r = json.loads(line)
        if r.get("line_in_paragraph") == 1:
            s.add(r["line_id"])
    return s


# ---- crops -------------------------------------------------------------------------------------------
def _place(sub, X0, Y0, cx, base_y, xh):
    s = XH / xh
    return E.to_canvas(sub, CW / 2.0 + (X0 - cx) * s, BASE_ROW + (Y0 - base_y) * s, s)


def crop_own(r, tall=False):
    """An aligned glyph spot taken with its OWN ink only.  In a window round the round-22 box, ink components
    with at least half their pixels inside the (slightly grown) box are the glyph's; components that only
    reach into the box (a tail from the line above, a neighbour's stroke) are removed.  Returns
    (canvas, flags) or (None, flags).  Flags: clipped (own ink touches the window edge), interline (own ink
    runs far above / below the line band), joined (own ink extends well past the box sideways: written
    joined to a neighbour), foreign (share of in-box ink that belonged to removed components)."""
    d = E.dark(r["page"])
    x0, y0, x1, y1 = r["box"]
    xh = float(r["xh"])
    base_y = r["cy"] + xh / 2.0
    up = 4.8 if tall else 2.8
    X0, X1 = max(0, int(x0 - 0.7 * xh)), min(d.shape[1], int(x1 + 0.7 * xh))
    Y0, Y1 = max(0, int(base_y - up * xh)), min(d.shape[0], int(base_y + 1.8 * xh))
    sub = d[Y0:Y1, X0:X1].astype(np.float32)
    flags = dict(clipped=False, interline=False, joined=False, foreign=0.0, boxcut=False)
    if sub.size == 0:
        return None, flags
    v = sub[sub > 0]
    thr = max(0.30 * (np.percentile(v, 99) if v.size else 255), 25)
    ink = cv2.morphologyEx((sub > thr).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink, 8)
    g = max(1, int(round(0.1 * xh)))
    bx0, by0, bx1, by1 = x0 - X0 - g, y0 - Y0 - g, x1 - X0 + g, y1 - Y0 + g
    inbox = np.zeros_like(ink, bool)
    inbox[max(0, by0):max(0, by1), max(0, bx0):max(0, bx1)] = True
    own = np.zeros_like(inbox)
    tot_in, foreign_in = 0, 0
    for i in range(1, n):
        a = st[i, cv2.CC_STAT_AREA]
        if a < 0.01 * xh * xh:
            continue
        comp = lab == i
        k = int((comp & inbox).sum())
        if k == 0:
            continue
        tot_in += k
        if k >= 0.5 * a:
            own |= comp
        else:
            foreign_in += k
    if not own.any():
        c = E.crop_aligned(r)
        flags["boxcut"] = True
        return c, flags
    ys, xs = np.nonzero(own)
    # written joined to a neighbour (one ink component): cut the shared component 0.25 x-height outside the box
    if xs.min() < bx0 - 0.35 * xh or xs.max() > bx1 + 0.35 * xh:
        flags["joined"] = True
        cut0, cut1 = int(max(0, bx0 - 0.25 * xh)), int(bx1 + 0.25 * xh)
        own[:, :cut0] = False
        own[:, cut1:] = False
        ys, xs = np.nonzero(own)
        if not len(ys):
            return None, flags
    H, W = own.shape
    flags["clipped"] = bool(ys.min() <= 1 or ys.max() >= H - 2 or xs.min() <= 1 or xs.max() >= W - 2)
    top_lim = (base_y - Y0) - (up - 0.3 if tall else (2.4 if r["unit"] in ASCENDING else 2.0)) * xh
    # ink beyond the line band: a stroke from / into another line (a few stray pixels from a mis-estimated line centre
    # are tolerated: more than 4% of the glyph's own ink is needed)
    out_band = int(((ys < top_lim) | (ys > (base_y - Y0) + 1.45 * xh)).sum())
    flags["interline"] = bool(out_band > 0.04 * len(ys))
    flags["foreign"] = round(foreign_in / max(tot_in, 1), 3)
    keep = cv2.dilate(own.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    sub = E.norm_ink(np.where(keep, sub, 0))
    cx = X0 + (xs.min() + xs.max()) / 2.0
    return _place(sub, X0, Y0, cx, base_y, xh), flags


def crop_gallows_wide(r, right=5.0):
    """eva_font.crop_gallows with a wider window to the right (paragraph gallows: the roof runs over the next
    glyphs) -- same component rule (tallest component meeting the box + loops above the band)."""
    d = E.dark(r["page"])
    x0, y0, x1, y1 = r["box"]
    xh = float(r["xh"])
    base_y = r["cy"] + xh / 2.0
    X0, X1 = max(0, int(x0 - 1.5 * xh)), min(d.shape[1], int(x1 + right * xh))
    Y0, Y1 = max(0, int(base_y - 5.5 * xh)), min(d.shape[0], int(base_y + 0.5 * xh))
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
    keep = cv2.dilate((lab == best).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    ys, xs = np.nonzero(keep)
    if xs.max() >= keep.shape[1] - 2 or ys.min() <= 1:
        return None                                     # clipped even in the wide window
    sub = E.norm_ink(np.where(keep, sub, 0))
    s = XH / xh
    if (xs.max() - xs.min()) * s > CW - 8:
        return None
    cx = X0 + (xs.min() + xs.max()) / 2.0
    return _place(sub, X0, Y0, cx, base_y, xh)


def crop_any(r):
    """-> (canvas, flags)"""
    u = r["unit"]
    if u in "kptf":
        c = E.crop_gallows(r)
        fl = dict(clipped=False, interline=False, joined=False, foreign=0.0, boxcut=False)
        if c is None:
            return None, fl
        ink = c > 0.3
        fl["clipped"] = bool(ink[:2].any() or ink[:, :2].any() or ink[:, -2:].any())
        return c, fl
    return crop_own(r, tall=u in BENCH_GALLOWS)


# ---- binary shape tools ------------------------------------------------------------------------------
def thin(mask):
    """Zhang-Suen thinning (numpy, vectorised).  mask: bool array -> bool skeleton."""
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
    return cv2.dilate(m.astype(np.uint8), disk(r)) > 0


def pen_width(mask):
    """median stroke width (px): twice the distance-transform value on the skeleton."""
    if not mask.any():
        return 0.0
    dt = cv2.distanceTransform(mask.astype(np.uint8), cv2.DIST_L2, 5)
    sk = thin(mask)
    v = dt[sk]
    return float(2 * np.median(v)) if v.size else 0.0


def v2_to_canvas(m):
    """a round-30 v2 canvas (x-height 40) -> this canvas (x-height 48), same baseline / centre."""
    s = XH / V2_XH
    M = np.array([[s, 0, CW / 2 - s * V2_CW / 2], [0, s, BASE_ROW - s * V2_BASE]], np.float32)
    return cv2.warpAffine(m.astype(np.float32), M, (CW, CH), flags=cv2.INTER_LINEAR)


def iou(a, b):
    return float((a & b).sum() / max((a | b).sum(), 1))


def best_shift(a, b, sh=10):
    """shift (dx, dy) that best aligns float canvas b onto a (normalised correlation)."""
    pa = np.pad(a.astype(np.float32), sh)
    r = cv2.matchTemplate(pa, b.astype(np.float32), cv2.TM_CCORR_NORMED)
    _, mx, _, loc = cv2.minMaxLoc(r)
    return loc[0] - sh, loc[1] - sh, float(mx)


def shift_img(img, dx, dy):
    M = np.array([[1, 0, dx], [0, 1, dy]], np.float32)
    return cv2.warpAffine(img.astype(np.float32), M, (img.shape[1], img.shape[0]))


def pack(c):
    """float canvas -> compact (uint8 tight crop, (y0, x0))"""
    m = c > 0.02
    if not m.any():
        return np.zeros((1, 1), np.uint8), (0, 0)
    ys, xs = np.nonzero(m)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return (np.clip(c[y0:y1, x0:x1], 0, 1) * 255).astype(np.uint8), (int(y0), int(x0))


def unpack(p):
    a, (y0, x0) = p
    c = np.zeros((CH, CW), np.float32)
    c[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = a.astype(np.float32) / 255
    return c


# ---- ink ownership (which text line the ink in a box belongs to), from the round-96 stroke traces --------------------
# Owner (verbatim, f43v line 10): [project hypothesis, see Research Questions in the ledger]  A glyph of line n can be written low
# (or high) into the band of line n+1 (n-1); the round-22 box then sits on line n+1 and the aligner gives it a line-n+1
# unit.  The stroke traces (results96/stroketrace/pages/<page>.json, v2 stage files preferred) attribute every text
# stroke to a line ('line'), and strokes crossing two lines to the line they continue from ('origin', v2.6).
_MAIN = pathlib.Path(os.environ.get("VOYNICH_ROOT") or BASE)      # var/ and results96/stroketrace are not in git
STROKE_ROOTS = [r / "var" / "stroketrace_v2" / "stage" / "results96" / "stroketrace" / "pages" for r in (_MAIN, BASE)] + \
               [r / "results96" / "stroketrace" / "pages" for r in (_MAIN, BASE)]
_strokes = {}


def _page_strokes(page):
    """list of {strokes, source} for every stroke trace of the page (v2 stage and v1)."""
    if page in _strokes:
        return _strokes[page]
    outs, seen = [], set()
    for root in STROKE_ROOTS:
        f = root / f"{page}.json"
        if f.exists():
            d = json.loads(f.read_text())
            th, ty = float(d["geometry"]["theta"]), float(d["geometry"]["ty"])
            c, s = np.cos(th), np.sin(th)
            S = []
            for st in d["strokes"]:
                lab = st.get("origin")
                if lab in (None, "None", "uncertain"):
                    lab = st.get("line")
                if lab in (None, "None"):
                    continue
                p = st.get("dense", st.get("pts"))
                p = np.asarray(json.loads(p) if isinstance(p, str) else p, float)
                if len(p) < 2:
                    continue
                seg = np.hypot(*np.diff(p, axis=0).T)                 # densify at ~2 px so ink length is counted
                pts = [p[0]]
                for a, b, L in zip(p[:-1], p[1:], seg):
                    k = max(1, int(L / 2))
                    pts += [a + (b - a) * t for t in np.linspace(0, 1, k + 1)[1:]]
                q = np.array(pts)
                q = np.stack([q[:, 0] * c + q[:, 1] * s, -q[:, 0] * s + q[:, 1] * c + ty], 1)   # round-17 deskewed frame
                S.append((q, str(lab)))
            src = "v2" if "stroketrace_v2" in str(f) else "v1"
            if src in seen:
                continue
            seen.add(src)
            outs.append(dict(strokes=S, source=src))
    _strokes[page] = outs or None
    if len(_strokes) > 8:
        _strokes.pop(next(iter(_strokes)))
    return _strokes[page]


def _owner_one(ps, box, lab):
    x0, y0, x1, y1 = box
    v = {}
    for q, l in ps["strokes"]:
        k = int(((q[:, 0] >= x0) & (q[:, 0] <= x1) & (q[:, 1] >= y0) & (q[:, 1] <= y1)).sum())
        if k:
            v[l] = v.get(l, 0) + k
    tot = sum(v.values())
    if tot < 6:
        return dict(owner=None, share=None, total=tot, label=lab, trace=ps["source"], why="too little traced ink in the box")
    own = max(v, key=v.get)
    return dict(owner=own, share=round(v[own] / tot, 3), total=tot, label=lab, votes=v, trace=ps["source"])


def ink_owner(page, box, label_line):
    """-> dict(owner, share, total, label, trace): the line that owns most of the traced ink inside box (round-17 frame).
    Every available trace (v2 continuation attribution, v1 line assignment) is asked; if ANY says >= 60% of the ink is
    another line's, that verdict is returned (conservative: a doubtful crop is not used for a master).  The regression
    case f43v line 10 p (line-9 ink written low; Owner, by eye) is caught by v1 and missed by v2."""
    pss = _page_strokes(page)
    lab = str(label_line).split(":")[-1].split(".")[-1]
    if not pss:
        return dict(owner=None, share=None, total=0, label=lab, why="no stroke trace")
    res = [_owner_one(ps, box, lab) for ps in pss]
    foreign = [r for r in res if r["owner"] is not None and r["owner"] != lab and r["share"] >= 0.6]
    if foreign:
        return max(foreign, key=lambda r: r["share"])
    known = [r for r in res if r["owner"] is not None]
    return known[0] if known else res[0]


# ---- round 112 instance hygiene (data112/r22_crosswalk.json): when present it replaces the 60% ownership rule ----------
_cw = None


def r112_crosswalk():
    """{(page, line, tuple(box)): {clean, iou, primary}} or None while round 112 has not landed."""
    global _cw
    if _cw is None:
        _cw = {}
        for root in (_MAIN, BASE):
            f = root / "data112" / "r22_crosswalk.json"
            if f.exists():
                d = json.loads(f.read_text())
                items = d.get("records", d.get("items", d)) if isinstance(d, dict) else d
                for r in items if isinstance(items, list) else []:
                    key = (r.get("page"), r.get("line"), tuple(int(v) for v in r.get("box", [])))
                    _cw[key] = dict(clean=bool(r.get("clean")), iou=float(r.get("iou") or 0), primary=r.get("primary"))
                break
    return _cw or None


R112_MESS = {"INTRUSION", "MERGED", "FRAGMENT", "SPLIT", "DRAWING", "AMBIGUOUS"}


def r112_clean(page, line, box):
    """Round 112 as a MESS FILTER only (its CLEAN flag failed the preregistered precision target: 46 % truly clean vs 0.85;
    scripts112/REPORT112_GLYPH_HYGIENE.md).  False when the crop's best round-112 instance (IoU >= 0.3) is labelled
    INTRUSION / MERGED / FRAGMENT / SPLIT / DRAWING / AMBIGUOUS; None otherwise (no verdict: the ownership check decides).
    Blind spot (round 112): ink of another line written into this line's own x-height band is not caught."""
    cw = r112_crosswalk()
    if cw is None:
        return None
    r = cw.get((page, line, tuple(int(v) for v in box)))
    if r and r["iou"] >= 0.3 and str(r["primary"]).upper() in R112_MESS:
        return False
    return None
