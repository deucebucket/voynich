# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 113 shared code: page list, marked pixels, paint, stroke rasterisation, text-like clusters, accounting.

Rules and thresholds are the ones fixed in scripts113/PREREG113_PAGE_ACCOUNTING.md. Working frame 0.5x
(data24's scale) unless a function says full size. CPU only; importing this module caps native threads
(R113_THREADS, default 1).
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
_T = os.environ.get("R113_THREADS", "1")
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = _T
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import json
import re
import sys
import pathlib
import numpy as np
import cv2
from PIL import Image

cv2.setNumThreads(int(_T))
Image.MAX_IMAGE_PIXELS = 300_000_000

BASE = pathlib.Path(__file__).resolve().parent.parent
MAIN = main_root()     # git-ignored inputs live in the main checkout
SRC = MAIN / "library" / "manuscripts" / "voynich" / "source"
V2_PAGES = MAIN / "var/stroketrace_v2/stage/results96/stroketrace/pages"
V1_PAGES = MAIN / "results96/stroketrace/pages"
VAR = MAIN / "var/r113"                       # big outputs (masks, layers): git-ignored, backed up to gdrive
DATA = BASE / "data113"
RES = BASE / "results113"
sys.path.insert(0, str(BASE / "scripts24"))
sys.path.insert(0, str(BASE))
import paintlib24 as P24  # noqa: E402

SCALE = 0.5
MARK_DL = -28.0          # lightness drop beyond this = dark
MARK_C = 9.0             # chroma from vellum at or above this = chromatic
TOPHAT_L = 10.0         # D2
FAINT_DL = -10.0        # D2
MIN_MARK = 12            # px at 0.5x
CONF_T = 0.6             # accounted = best class confidence >= this

# accounting class codes
C_NONE, C_TEXT, C_LABEL, C_DRAW, C_GREEN, C_BLUE, C_RED, C_YELLOW, C_OTHERP, C_MARGIN, C_STAIN, C_UNACC = range(12)
CLASS = {C_TEXT: "text", C_LABEL: "label_text", C_DRAW: "drawing_ink", C_GREEN: "paint:green", C_BLUE: "paint:blue",
         C_RED: "paint:red_brown", C_YELLOW: "paint:yellow_ochre", C_OTHERP: "paint:other", C_MARGIN: "margin_addition",
         C_STAIN: "stain_damage", C_UNACC: "unaccounted"}
PAINT_CODES = (C_GREEN, C_BLUE, C_RED, C_YELLOW, C_OTHERP)
P24_TO_C = {P24.GREEN: C_GREEN, P24.BLUE: C_BLUE, P24.RED: C_RED, P24.YELLOW: C_YELLOW, P24.OTHER: C_OTHERP}
COLOUR = {C_NONE: (246, 243, 236), C_TEXT: (20, 20, 20), C_LABEL: (110, 60, 160), C_DRAW: (150, 90, 30),
          C_GREEN: (40, 160, 60), C_BLUE: (40, 90, 220), C_RED: (210, 40, 40), C_YELLOW: (235, 190, 20),
          C_OTHERP: (220, 60, 200), C_MARGIN: (0, 170, 190), C_STAIN: (140, 140, 140), C_UNACC: (255, 0, 255)}
PAINT_NAMES = {C_GREEN: "green", C_BLUE: "blue", C_RED: "red_brown", C_YELLOW: "yellow_ochre", C_OTHERP: "other"}


def pages():
    """[(page_id, path)] for every workshop image, in binding order."""
    out = []
    for p in sorted(SRC.glob("*.jpg")):
        out.append((re.sub(r"^\d+-", "", p.stem), p))
    return out


def section_of(page):
    """Coarse section from the leading folio number of the image name (stratification and priors only)."""
    m = re.match(r"f?(\d+)", page)
    if not m:
        return "binding"
    n = int(m.group(1))
    if n == 57:
        return "cosmo"
    if n <= 66:
        return "herbal"
    if n <= 73:
        return "astro_zodiac"
    if n <= 84:
        return "bath"
    if n <= 86:
        return "rosettes"
    if n in (88, 89, 99, 100, 101, 102):
        return "pharma"
    if n <= 102:
        return "herbal"
    return "stars"


def load_rgb(path):
    return np.asarray(Image.open(path).convert("RGB"))


def page_mask_full_frame(gray_small):
    """Page mask at 0.5x, not eroded (prereg)."""
    return P24.page_mask(gray_small, 0)


def classify(rgb):
    """data24 classifier with an uneroded page mask, plus the marked-pixel map. All maps at 0.5x."""
    cfg = dict(P24.CFG, border_erode_px=0)
    r = P24.classify(rgb, cfg)
    mask = r["mask"]
    # deviation D2 (dated in the report): faint ink is also dark when it is a local dark mark
    # (black top-hat of L with a 9 px disc at 0.5x > TOPHAT_L) and below the vellum field by > FAINT_DL
    Lsm = r["lab"][..., 0].astype(np.float32)
    th = cv2.morphologyEx(Lsm, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    r["tophat"] = th
    dark = ((r["dL"] < MARK_DL) | ((th > TOPHAT_L) & (r["dL"] < FAINT_DL))) & mask
    chrom = (r["C"] >= MARK_C) & mask
    marked = (dark | chrom).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(marked, 8)
    small = np.isin(lab, 1 + np.flatnonzero(st[1:, cv2.CC_STAT_AREA] < MIN_MARK))
    marked = marked.astype(bool) & ~small
    r.update(dark=dark & marked, chrom=chrom & marked, marked=marked)
    return r


def v2_paint_posterior_small(rgb, shape):
    """v2 colour model run on the 0.5x image with its pixel parameters halved (same model, 4x fewer pixels)."""
    from tools.stroketrace.v2 import paint
    small = cv2.resize(rgb, (shape[1], shape[0]), interpolation=cv2.INTER_AREA)
    prm = dict(stroke_px=3.0, open_px=6, rim_px=2, gate_px=3, min_zone=100, local_win=15)
    return paint.paint_posterior(small, prm)


def load_strokes(page):
    """(doc, source) from the v2 stage, else v1, else (None, None)."""
    for d, tag in ((V2_PAGES, "v2"), (V1_PAGES, "v1")):
        p = d / f"{page}.json"
        if p.exists():
            try:
                return json.loads(p.read_text()), tag
            except Exception:
                continue
    return None, None


def raster_strokes(doc, shape, which="text", tol=2):
    """Rasterise strokes at 0.5x. Returns (mask uint8, line_id int32 map (-1 none), conf float32 map)."""
    H, W = shape
    m = np.zeros((H, W), np.uint8)
    lid = np.full((H, W), -1, np.int32)
    conf = np.zeros((H, W), np.float32)
    if not doc:
        return m, lid, conf, {}
    names = {}
    sel = []
    for s in doc["strokes"]:
        is_text = s.get("cls") == "text" and s.get("line") is not None
        if (which == "text") != is_text or len(s["pts"]) < 2:
            continue
        sel.append(s)
    sel.sort(key=lambda s: float(s.get("conf") or 0.8))       # higher confidence drawn last, wins
    for s in sel:
        pts = (np.asarray(s["pts"], np.float32) * SCALE).round().astype(np.int32).reshape(-1, 1, 2)
        w = np.asarray(s.get("w") or [s.get("mean_w", 4.0)], np.float32) * SCALE
        th = max(1, int(round(float(np.median(w)) + 2 * tol)))
        k = names.setdefault(str(s.get("line")), len(names))
        c = float(s.get("conf") or 0.8)
        cv2.polylines(m, [pts], False, 1, th)
        cv2.polylines(lid, [pts], False, int(k), th)
        cv2.polylines(conf, [pts], False, c, th)
    return m, lid, conf, {v: k for k, v in names.items()}


def page_pitch(doc):
    """Median line pitch at 0.5x, or None."""
    if not doc:
        return None
    ls = (doc.get("geometry") or {}).get("lines") or []
    ps = [l["pitch"] for l in ls if l.get("pitch")]
    return float(np.median(ps)) * SCALE if ps else None


def text_stroke_width(doc):
    if not doc:
        return None
    ws = [s["mean_w"] for s in doc["strokes"] if s.get("cls") == "text" and s.get("mean_w")]
    return float(np.median(ws)) * SCALE if len(ws) >= 20 else None


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


def components(mask):
    n, lab, st, cen = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    return n, lab, st, cen


def skeleton_lengths(lab, n):
    """Skeleton pixel count per component (thinning of the whole map once)."""
    sk = cv2.ximgproc.thinning(((lab > 0) * 255).astype(np.uint8)) if hasattr(cv2, "ximgproc") else _thin((lab > 0))
    return np.bincount(lab[sk > 0].ravel(), minlength=n).astype(np.float32)


def _thin(m):
    from tools.stroketrace import skeleton as S
    return S.thin(m).astype(np.uint8) * 255


def comp_widths(lab, n, mask):
    dt = cv2.distanceTransform(mask.astype(np.uint8), cv2.DIST_L2, 3)
    s = np.bincount(lab.ravel(), weights=(2 * dt).ravel(), minlength=n)
    c = np.bincount(lab.ravel(), minlength=n)
    # mean of 2*dt over pixels ~ 0.66 x stroke width for a bar; use max-ish via ridge pixels instead
    return s / np.maximum(c, 1) * 1.5


def text_like_clusters(ink, pitch, tw):
    """Prereg label-text rule. ink: bool map (dark, not text). Returns (score map float32, cluster list)."""
    H, W = ink.shape
    n, lab, st, cen = components(ink)
    score = np.zeros((H, W), np.float32)
    if n <= 1:
        return score, []
    wid = comp_widths(lab, n, ink)
    hgt = np.maximum(st[:, cv2.CC_STAT_HEIGHT], st[:, cv2.CC_STAT_WIDTH] * 0)   # box height
    tl = []
    for k in range(1, n):
        x, y, w, h, a = st[k]
        ratio = wid[k] / max(tw, 0.5)
        ok = (0.6 <= ratio <= 1.6) and (min(w, h) <= 1.6 * pitch) and (max(w, h) <= 3.0 * pitch)
        tl.append(ok)
    tl = np.array([False] + tl)
    idx = np.flatnonzero(tl)
    # union-find on box gaps <= 0.8 pitch
    parent = {int(i): int(i) for i in idx}

    def f(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    g = 0.8 * pitch
    boxes = st[idx, :4].astype(np.float32)
    order = np.argsort(boxes[:, 0])
    bx = boxes[order]
    ids = idx[order]
    for i in range(len(ids)):
        x0, y0, w0, h0 = bx[i]
        j = i + 1
        while j < len(ids) and bx[j, 0] <= x0 + w0 + g:
            x1, y1, w1, h1 = bx[j]
            dy = max(0.0, max(y0, y1) - min(y0 + h0, y1 + h1))
            dx = max(0.0, bx[j, 0] - (x0 + w0))
            if dx <= g and dy <= g:
                parent[f(int(ids[i]))] = f(int(ids[j]))
            j += 1
    groups = {}
    for i in idx:
        groups.setdefault(f(int(i)), []).append(int(i))
    clusters = []
    lut = np.zeros(n, np.float32)
    for root, mem in groups.items():
        if not (2 <= len(mem) <= 60):
            continue
        pts = np.concatenate([[cen[m]] for m in mem])
        allpts = []
        for m in mem:
            x, y, w, h, _ = st[m]
            allpts += [(x, y), (x + w, y), (x, y + h), (x + w, y + h)]
        P = np.asarray(allpts, np.float32)
        mu = P.mean(0)
        if len(P) >= 3:
            ev, V = np.linalg.eigh(np.cov((P - mu).T))
            proj = (P - mu) @ V
            ext = proj.max(0) - proj.min(0)
            length, thick = float(ext[1]), float(ext[0])
        else:
            length, thick = 0.0, 0.0
        if length > 14 * pitch or thick > 2.2 * pitch:
            continue
        wr = np.median([wid[m] for m in mem]) / max(tw, 0.5)
        hh = np.median([min(st[m, 2], st[m, 3]) for m in mem]) / pitch
        z = 2.0 - 2.5 * abs(np.log(max(wr, 1e-3))) - 1.5 * max(0.0, hh - 1.0) + 0.8 * (len(mem) >= 3)
        clusters.append(dict(members=mem, z=float(z), box=[int(P[:, 0].min()), int(P[:, 1].min()), int(P[:, 0].max()), int(P[:, 1].max())],
                             n=len(mem), length=length, thick=thick))
        for m in mem:
            lut[m] = z
    zmap = lut[lab]
    has = np.isin(lab, [m for c in clusters for m in c["members"]])
    return np.where(has, zmap, np.nan).astype(np.float32), clusters


def boundary_gradient(lab, n, gmag):
    """Mean gradient magnitude on each component's boundary pixels."""
    er = cv2.erode((lab > 0).astype(np.uint8), np.ones((3, 3), np.uint8))
    bd = (lab > 0) & (er == 0)
    s = np.bincount(lab[bd], weights=gmag[bd], minlength=n)
    c = np.bincount(lab[bd], minlength=n)
    return s / np.maximum(c, 1)


def save_png(arr, path):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr).save(path, optimize=True)


def atomic_json(obj, path):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1))
    tmp.replace(path)
