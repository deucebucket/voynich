"""Round 60 shared helpers: object masks from crops, mark masks (round-45 rasteriser), pair composites,
round-45 combined metric (calibration constants from results45/set_tests.json)."""
import importlib.util, json, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "results60"
sys.path.insert(0, str(BASE / "scripts45"))
_spec = importlib.util.spec_from_file_location("s451", BASE / "scripts45/451_shape_test.py")
S451 = importlib.util.module_from_spec(_spec); sys.modules["s451"] = S451; _spec.loader.exec_module(S451)
Shape, descriptor, DB, Metric, orient, svg_mask = S451.Shape, S451.descriptor, S451.DB, S451.Metric, S451.orient, S451.svg_mask
P45 = json.load(open(BASE / "results45/set_tests.json"))["params"]
METRIC = Metric(P45["m_hu"], P45["m_ch"], np.array(P45["s_k"], np.float32), P45["m_str"])
CANVAS = 200; FULL = 180; HALF = 88
GEOMS = ["overlay", "A_over_B", "B_over_A", "A_left_B", "B_left_A"]

def crop_mask(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    bg = np.median(border, axis=0)
    m = np.sqrt(((a - bg) ** 2).sum(-1)) > 60
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    keep = np.zeros(n, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] >= 0.001 * m.size
    return trim(keep[lab])

def mark_mask(n):
    return trim(svg_mask(str(BASE / "data31/merchant_marks/marks" / ("%s.svg" % n)), 300))

def trim(m):
    ys, xs = np.where(m)
    if len(ys) == 0: return None
    return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

def fit(m, w, h):
    z = min(w / m.shape[1], h / m.shape[0])
    nw, nh = max(1, int(round(m.shape[1] * z))), max(1, int(round(m.shape[0] * z)))
    return cv2.resize(m.astype(np.uint8) * 255, (nw, nh), interpolation=cv2.INTER_AREA) > 50

def paste(cv, m, cx, cy):
    h, w = m.shape; y0 = int(round(cy - h / 2)); x0 = int(round(cx - w / 2))
    cv[y0:y0 + h, x0:x0 + w] |= m

def composite(A, B, g):
    cv = np.zeros((CANVAS, CANVAS), bool); c = CANVAS / 2; q = CANVAS / 4 + 3
    if g == "overlay":
        paste(cv, fit(A, FULL, FULL), c, c); paste(cv, fit(B, FULL, FULL), c, c)
    elif g in ("A_over_B", "B_over_A"):
        T, U = (A, B) if g == "A_over_B" else (B, A)
        paste(cv, fit(T, FULL, HALF), c, c - q + 3); paste(cv, fit(U, FULL, HALF), c, c + q - 3)
    else:
        L, R = (A, B) if g == "A_left_B" else (B, A)
        paste(cv, fit(L, HALF, FULL), c - q + 3, c); paste(cv, fit(R, HALF, FULL), c + q - 3, c)
    return cv

def dist_to_db(db, mask):
    s = Shape(mask)
    if not s.ok: return None
    hu, ch, dd = db.raw(s, descriptor(s))
    return METRIC.combine(hu, ch, dd)[2]

def split_mask(m, axis, rng=None):
    """split a mark mask at the centre of mass along axis 0 (top/bottom) or 1 (left/right) -> two trimmed halves"""
    ys, xs = np.where(m)
    if axis == 0:
        k = int(round(ys.mean())); a, b = m[:k], m[k:]
    else:
        k = int(round(xs.mean())); a, b = m[:, :k], m[:, k:]
    return trim(a), trim(b)

def jitter(m, rng):
    m = np.pad(m, 20).astype(np.uint8) * 255
    h, w = m.shape; ang = rng.uniform(-15, 15); sc = rng.uniform(0.85, 1.15)
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, sc)
    r = cv2.warpAffine(m, M, (w, h)) > 100
    k = rng.integers(-1, 2)
    if k == 1: r = cv2.dilate(r.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    elif k == -1:
        e = cv2.erode(r.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        if e.sum() > 20: r = e
    salt = rng.random(r.shape) < 0.005
    return trim(r | salt)
