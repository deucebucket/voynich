"""Round 24 data build: pigment classification of a Voynich page image and paint removal.
Data only: no text statistics.  CPU only.  Importing this module caps native threads at 1."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import pathlib
import numpy as np
import cv2
from PIL import Image
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)

BASE = pathlib.Path(__file__).resolve().parent.parent
SRC = BASE / "library" / "manuscripts" / "voynich" / "source"
SCALE = 0.5                      # classification resolution (relative to the Yale full-size JPEG)

# class codes in the label map
VELLUM, INK, GREEN, BLUE, RED, YELLOW, OTHER, OUTSIDE = 0, 1, 2, 3, 4, 5, 6, 7
CLASS_NAMES = {VELLUM: "vellum", INK: "ink", GREEN: "green", BLUE: "blue", RED: "red_brown",
               YELLOW: "yellow_ochre", OTHER: "other_pigment", OUTSIDE: "outside_page_mask"}
PAINT = (GREEN, BLUE, RED, YELLOW, OTHER)

# Thresholds (Lab units, CIE L*a*b* with L 0-100).  Calibrated in 242_calibrate.py (see data24/README.md).
CFG = dict(
    chroma_min=9.0,        # |delta (a,b)| from the local vellum above this = pigment
    ink_dL=-28.0,          # lightness drop below local vellum beyond this = ink candidate
    ink_chroma_max=16.0,   # ink candidates with delta-chroma above this and dL > ink_dL_hard are dark paint, not ink
    ink_dL_hard=-48.0,
    hue_red=(-25.0, 62.0),      # degrees of atan2(db, da); red/brown/orange
    hue_yellow=(62.0, 100.0),   # yellow / ochre
    hue_green=(100.0, 205.0),   # a<0 side; verdigris/teal green peaks near 180 deg
    hue_blue=(205.0, 300.0),    # true blue paint peaks at 225-255 deg
    min_blob_px=12,        # drop paint specks smaller than this at working resolution
    min_blob_yellow_px=60, # yellow/ochre is the main class of ink-edge halos, so it needs a bigger blob
    border_erode_px=60,    # page mask erosion at working resolution (excludes edge staining, binding shadows)
    vellum_sigma_px=12,    # field smoothness at 1/8 resolution
)


def load_rgb(path):
    return np.asarray(Image.open(path).convert("RGB"))


def load_gray_full(path):
    return np.asarray(Image.open(path).convert("L"), dtype=np.float32)


def page_mask(gray_small, erode_px):
    sm = cv2.GaussianBlur(gray_small, (0, 0), 3)
    m = (sm > 70).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n > 1:
        k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        m = (lab == k).astype(np.uint8)
    # fill holes
    inv = (1 - m).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(inv, 4)
    out = m.copy()
    for k in range(1, n):
        x, y, w, h, a = st[k]
        if x > 0 and y > 0 and x + w < m.shape[1] and y + h < m.shape[0]:
            out[lab == k] = 1
    if erode_px > 0:
        out = cv2.erode(out, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * erode_px + 1, 2 * erode_px + 1)))
    return out.astype(bool)


def _field(vals, w, sigmas=(12, 40)):
    """Normalised-convolution fill of `vals` (HxWxC or HxW) over weight mask w at 1/8 res, multi-scale."""
    out = None
    if vals.ndim == 2:
        vals = vals[..., None]
    wsum_total = None
    glob = (vals * w[..., None]).sum((0, 1)) / max(w.sum(), 1.0)
    res = np.tile(glob, vals.shape[:2] + (1,)).astype(np.float32)
    have = np.zeros(vals.shape[:2], bool)
    for s in sorted(sigmas, reverse=True):          # coarse first, then overwrite with finer where supported
        num = np.stack([cv2.GaussianBlur((vals[..., c] * w).astype(np.float32), (0, 0), s) for c in range(vals.shape[2])], -1)
        den = cv2.GaussianBlur(w.astype(np.float32), (0, 0), s)
        ok = den > 0.25 * (1.0 if s < 20 else 0.5) * (1.0 / (1.0 + 0.0)) * 0.5
        f = num / np.maximum(den, 1e-6)[..., None]
        res[ok] = f[ok]
    return res


def classify(rgb, cfg=CFG):
    """-> dict(lab_small, cls (uint8 label map at working res), mask (bool), field, delta ...)"""
    small = cv2.resize(rgb, None, fx=SCALE, fy=SCALE, interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(small, cv2.COLOR_RGB2GRAY).astype(np.float32)
    mask = page_mask(gray, cfg["border_erode_px"])
    lab = cv2.cvtColor(small.astype(np.float32) / 255.0, cv2.COLOR_RGB2Lab)           # L 0-100, a/b ~ -100..100
    H, W = gray.shape
    s8 = 8
    lab8 = cv2.resize(lab, (W // s8, H // s8), interpolation=cv2.INTER_AREA)
    mk8 = cv2.resize(mask.astype(np.float32), (W // s8, H // s8), interpolation=cv2.INTER_AREA) > 0.9
    # iterate: start from "vellum" = mask pixels not unusually dark / chromatic vs the page median
    med = np.array([np.median(lab8[..., c][mk8]) for c in range(3)]) if mk8.sum() > 10 else np.array([70., 5., 20.])
    w = mk8 & (np.abs(lab8[..., 0] - med[0]) < 12) & (np.hypot(lab8[..., 1] - med[1], lab8[..., 2] - med[2]) < 8)
    for it in range(3):
        fld = _field(lab8, w.astype(np.float32), sigmas=(cfg["vellum_sigma_px"] * 3, cfg["vellum_sigma_px"]))
        dl = lab8[..., 0] - fld[..., 0]
        dc = np.hypot(lab8[..., 1] - fld[..., 1], lab8[..., 2] - fld[..., 2])
        w = mk8 & (dl > -9) & (dl < 9) & (dc < cfg["chroma_min"] * 0.7)
    field = cv2.resize(fld, (W, H), interpolation=cv2.INTER_LINEAR)
    d = lab - field
    dL, da, db = d[..., 0], d[..., 1], d[..., 2]
    C = np.hypot(da, db)
    hue = np.degrees(np.arctan2(db, da))                        # -180..180
    hue360 = np.mod(hue, 360.0)
    ink = (dL < cfg["ink_dL"]) & ((C < cfg["ink_chroma_max"]) | (dL < cfg["ink_dL_hard"]))
    pig = (C >= cfg["chroma_min"]) & ~ink
    cls = np.zeros((H, W), np.uint8)
    def inr(lo_hi, h):
        lo, hi = lo_hi
        return ((h >= lo) & (h < hi)) if lo >= 0 else ((h >= lo % 360) | (h < hi))
    hh = hue360
    r = pig & (((hh >= 360 + cfg["hue_red"][0]) | (hh < cfg["hue_red"][1])))
    y = pig & (hh >= cfg["hue_yellow"][0]) & (hh < cfg["hue_yellow"][1])
    g = pig & (hh >= cfg["hue_green"][0]) & (hh < cfg["hue_green"][1])
    b = pig & (hh >= cfg["hue_blue"][0]) & (hh < cfg["hue_blue"][1])
    o = pig & ~(r | y | g | b)
    for code, m in ((RED, r), (YELLOW, y), (GREEN, g), (BLUE, b), (OTHER, o)):
        cls[m] = code
    # remove specks of paint (isolated tiny blobs are scan noise)
    pm = np.isin(cls, PAINT).astype(np.uint8)
    n, labm, st, _ = cv2.connectedComponentsWithStats(pm, 8)
    small_blob = np.isin(labm, 1 + np.flatnonzero(st[1:, cv2.CC_STAT_AREA] < cfg["min_blob_px"]))
    cls[small_blob & (pm > 0)] = VELLUM
    ym = (cls == YELLOW).astype(np.uint8)
    n, labm, st, _ = cv2.connectedComponentsWithStats(ym, 8)
    cls[np.isin(labm, 1 + np.flatnonzero(st[1:, cv2.CC_STAT_AREA] < cfg["min_blob_yellow_px"])) & (ym > 0)] = VELLUM
    cls[ink] = INK
    cls[~mask] = OUTSIDE
    return dict(cls=cls, mask=mask, dL=dL, C=C, hue=hh, field=field, lab=lab, small=small, gray=gray)


PALETTE = {VELLUM: (235, 235, 225), INK: (0, 0, 0), GREEN: (0, 170, 0), BLUE: (0, 70, 255), RED: (230, 30, 30),
           YELLOW: (255, 215, 0), OTHER: (200, 0, 200), OUTSIDE: (90, 90, 90)}


def colour_map(cls):
    out = np.zeros(cls.shape + (3,), np.uint8)
    for k, v in PALETTE.items():
        out[cls == k] = v
    return out


def shares(cls):
    m = cls != OUTSIDE
    n = max(int(m.sum()), 1)
    return {CLASS_NAMES[k]: round(float((cls == k).sum()) / n, 5) for k in (VELLUM, INK, GREEN, BLUE, RED, YELLOW, OTHER)}, n


# ---------------------------------------------------------------- ink-only layer
INK_ONLY = dict(
    close_px=11,           # full-res closing kernel for the black top-hat that recovers ink strokes inside paint
    tophat_min=14.0,       # gray units; smaller top-hat values inside paint are paint texture, not ink
    region_close_px=7,     # half-res: close holes in the paint mask so ink inside a painted area is treated as inside it
    region_dilate_px=4,    # half-res: also treat the pigment fringe around paint as paint
    feather_sigma=3.0,     # full-res: blend between original and paint-removed gray
)


def paint_region(cls, cfg=INK_ONLY):
    pm = np.isin(cls, PAINT).astype(np.uint8)
    if not pm.any():
        return pm.astype(bool)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (cfg["region_close_px"], cfg["region_close_px"]))
    pm = cv2.morphologyEx(pm, cv2.MORPH_CLOSE, k)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * cfg["region_dilate_px"] + 1, 2 * cfg["region_dilate_px"] + 1))
    return cv2.dilate(pm, k).astype(bool)


def ink_only_gray(G, R_half, cls, gray_small, cfg=INK_ONLY):
    """G: full-res float32 gray (PIL L).  R_half: bool paint region at half res.  Returns (uint8 out, stats)."""
    H, W = G.shape
    if not R_half.any():
        return np.clip(np.round(G), 0, 255).astype(np.uint8), dict(paint_region_frac=0.0, tophat_ink_px=0)
    R = cv2.resize(R_half.astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST).astype(np.float32)
    s8 = 8
    h8, w8 = gray_small.shape[0] // s8, gray_small.shape[1] // s8
    g8 = cv2.resize(gray_small, (w8, h8), interpolation=cv2.INTER_AREA)
    ok = (cls != OUTSIDE) & ~R_half & (cls != INK)
    ok8 = cv2.resize(ok.astype(np.float32), (w8, h8), interpolation=cv2.INTER_AREA) > 0.9
    fld = _field(g8, ok8.astype(np.float32), sigmas=(36, 12))[..., 0]
    fld = cv2.resize(fld, (W, H), interpolation=cv2.INTER_LINEAR)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (cfg["close_px"], cfg["close_px"]))
    th = cv2.morphologyEx(G, cv2.MORPH_CLOSE, k) - G
    th[th < cfg["tophat_min"]] = 0
    removed = fld - th
    a = cv2.GaussianBlur(R, (0, 0), cfg["feather_sigma"])
    out = (1 - a) * G + a * removed
    return np.clip(np.round(out), 0, 255).astype(np.uint8), dict(paint_region_frac=float(R_half.mean()), tophat_ink_px=int((th[R > 0] > 0).sum()))


def darkness_of(gray, close_k=27):
    """Same definition as scripts17/gallows17/pagegeom.darkness_of (round 17/22 darkness map)."""
    g = cv2.GaussianBlur(gray.astype(np.float32), (0, 0), 0.7)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close_k, close_k))
    bg = np.maximum(cv2.GaussianBlur(cv2.morphologyEx(g, cv2.MORPH_CLOSE, k), (0, 0), 4), 1.0)
    d = np.clip((bg - g) / bg, 0, 1)
    d[bg < 60] = 0
    return np.round(d * 255).astype(np.uint8)


def deskew(img, theta, ty=None, interp=cv2.INTER_LINEAR):
    """Same affine as pagegeom.build_darkness (x' = xc + ys ; y' = -xs + yc + ty)."""
    H, W = img.shape[:2]
    c, s = np.cos(theta), np.sin(theta)
    if ty is None:
        ty = max(0.0, W * s) + 2
    M = np.array([[c, s, 0.0], [-s, c, ty]], np.float32)
    return cv2.warpAffine(img, M, (W + int(abs(H * s)) + 4, H + int(abs(W * s)) + 6), flags=interp,
                          borderMode=cv2.BORDER_CONSTANT, borderValue=0)
