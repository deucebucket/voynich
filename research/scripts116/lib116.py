# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 116 shared code: paths, line frames, own-ink strokes per line, ink strips, font v3 templates, gold IO.

Geometry only; nothing here is a reading or a meaning.  See scripts116/PREREG116_INK_SEGMENTATION.md.
Git-ignored inputs are read from DATA_ROOT (env VOYNICH_DATA_ROOT, default: the main checkout).
CPU only (2 threads), no network.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, get_path, scratch_dir  # noqa: E402  (portability: no hard-coded paths)
import gzip
import json
import math
import os
import pathlib
import re
import sys
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "2")
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import numpy as np  # noqa: E402

BASE = pathlib.Path(__file__).resolve().parent.parent
DATA_ROOT = main_root()
R108 = pathlib.Path(os.environ.get("R108_ROOT") or get_path("r108_root") or scratch_dir() / "r108" / "wt")
sys.path[:0] = [str(BASE / "scripts10"), str(BASE / "scripts112"), str(BASE / "scripts115"), str(BASE / "scripts46")]

VAR = DATA_ROOT / "var" / "round116"
DATA = BASE / "data116"
RES = BASE / "results116"
LOGS = BASE / "scripts116" / "logs"
LINES108 = BASE / "data112" / "lines108.json"
INST112 = BASE / "data112" / "glyph_instances.jsonl.gz"
INK115 = BASE / "data115" / "ink_transcription" / "ink115.jsonl.gz"
ST_V2 = DATA_ROOT / "var" / "stroketrace_v2" / "stage" / "results96" / "stroketrace" / "pages"
ST_V1 = DATA_ROOT / "results96" / "stroketrace" / "pages"
IMAGES = DATA_ROOT / "library" / "manuscripts" / "voynich" / "source"
FONT = BASE / "results95" / "font_v3"
READING108 = R108 / "results108" / "book_reading108.json"
IN_R46 = DATA_ROOT / "var" / "round108" / "in" / "r46"
MODEL46 = DATA_ROOT / "var" / "round46" / "models_crnn" / "voy" / "best.pt"
SEED = 116116
DEV_PAGES = ["f54r", "f10r", "f13r", "f20v", "f26r", "f33r", "f39v", "f103r"]
CORE = (-0.75, 0.45)          # own-ink core band, pitches relative to cy (round 112/115)
STRIP = (-1.0, 0.6)           # line strip, pitches relative to cy (text body ~ cy -0.2..+0.15 p)
GRID = 0.1                    # gold grid step, pitches
WIN = 4.0                     # gold window width, pitches
RES_PX = 5.0                  # strip raster: pixels per 0.1 pitch -> 50 px per pitch

BENCHES = ["ch", "sh", "cth", "ckh", "cph", "cfh"]
GALLOWS = ["k", "t", "p", "f"]
FOLD = {"f_flatbar": "f", "f_hook": "f", "p_flatbar": "p", "p_hook": "p", "t_flatbar": "t", "t_hook": "t",
        "p_mixed": "p", "para_f": "f", "para_k": "k", "para_p": "p", "para_t": "t", "lig_ch": "ch", "lig_sh": "sh",
        "lig_cth": "cth", "lig_ckh": "ckh", "lig_cph": "cph", "lig_cfh": "cfh", "plume": "'"}


def fold(t):
    if t is None:
        return None
    t = t.strip()
    if t.startswith("at") and t[2:].isdigit():
        return "@" + t[2:]
    return FOLD.get(t, t)


def log(name, msg):
    LOGS.mkdir(parents=True, exist_ok=True)
    with open(LOGS / f"{name}.log", "a") as fh:
        fh.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")
    print(msg, flush=True)


def dump(p, o, indent=None):
    p = pathlib.Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(o, indent=indent, default=float, ensure_ascii=False,
                              separators=(",", ":") if indent is None else None))
    tmp.replace(p)


def read_jsonl_gz(path):
    with gzip.open(path, "rt") as fh:
        for line in fh:
            yield json.loads(line)


def write_jsonl_gz(path, recs):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with gzip.open(tmp, "wt") as fh:
        for r in recs:
            fh.write(json.dumps(r, default=float, separators=(",", ":"), ensure_ascii=False) + "\n")
    tmp.replace(path)


def page_meta():
    out = {}
    for line in open(BASE / "data" / "eva_words.jsonl"):
        r = json.loads(line)
        out[r["page_id"]] = dict(hand=str(r["hand"]), section=str(r["section"]), currier=str(r["currier_language"]))
    return out


def load_lines():
    """mapped ZL lines (round 108's line map build), keyed by page."""
    import collections
    by = collections.defaultdict(list)
    for r in json.loads(LINES108.read_text())["lines"]:
        if r.get("zl"):
            by[r["page"]].append(r)
    return by


# ------------------------------------------------------------------ frames
def to_frame(P, theta, ty):
    c, s = math.cos(theta), math.sin(theta)
    P = np.asarray(P, float)
    return np.stack([P[:, 0] * c + P[:, 1] * s, -P[:, 0] * s + P[:, 1] * c + ty], 1)


def to_page(P, theta, ty):
    c, s = math.cos(theta), math.sin(theta)
    P = np.asarray(P, float)
    x, y = P[:, 0], P[:, 1] - ty
    return np.stack([x * c - y * s, x * s + y * c], 1)


def image_path(page):
    for f in IMAGES.glob(f"*-{page}.jpg"):
        return f
    return None


def load_rgb(page):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    with Image.open(image_path(page)) as im:
        return np.asarray(im.convert("RGB"))


def frame_crop(img, theta, ty, x0, y0, x1, y1, scale):
    """deskewed crop of the frame rectangle [x0,x1]x[y0,y1] at `scale` output px per frame px."""
    import cv2
    w, h = int(round((x1 - x0) * scale)), int(round((y1 - y0) * scale))
    c, s = math.cos(theta), math.sin(theta)
    # output (u, v) -> frame (x0 + u/scale, y0 + v/scale) -> page (x c - (y - ty) s, x s + (y - ty) c)
    a = 1 / scale
    M = np.array([[c * a, -s * a, c * x0 - s * (y0 - ty)],
                  [s * a, c * a, s * x0 + c * (y0 - ty)]], np.float64)
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP,
                          borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))


# ------------------------------------------------------------------ strokes
def stroke_file(page):
    f2 = ST_V2 / f"{page}.json"
    if f2.exists():
        try:
            json.loads(f2.read_text())
            return f2, "v2"
        except Exception:
            pass
    f1 = ST_V1 / f"{page}.json"
    if f1.exists():
        return f1, "v1"
    return None, None


def page_strokes(page, theta, ty):
    """strokes of a page in the line frame, resampled to ~2 px steps: list of dict(id, Q (n,2), w (n,), comp,
    free_ends, length, cls)."""
    f, trace = stroke_file(page)
    if f is None:
        return [], None, []
    D = json.loads(f.read_text())
    out = []
    for s in D["strokes"]:
        P = np.asarray(s["pts"], float)
        if len(P) < 1:
            continue
        Q = to_frame(P, theta, ty)
        w = np.asarray(s.get("w") or [4.0] * len(Q), float)
        if len(Q) >= 2:
            d = np.hypot(*np.diff(Q, axis=0).T)
            cum = np.concatenate([[0], np.cumsum(d)])
            nn = max(2, int(np.ceil(cum[-1] / 2.0)) + 1)
            tt = np.linspace(0, cum[-1], nn)
            Q = np.stack([np.interp(tt, cum, Q[:, 0]), np.interp(tt, cum, Q[:, 1])], 1)
            w = np.interp(tt, cum, w)
        out.append(dict(id=s["id"], Q=Q, w=w, comp=s.get("comp"), free_ends=s.get("free_ends") or [False, False],
                        length=float(s.get("length") or 0), cls=s.get("cls")))
    J = to_frame(np.asarray(D.get("junctions") or np.zeros((0, 2)), float).reshape(-1, 2), theta, ty) \
        if D.get("junctions") else np.zeros((0, 2))
    return out, trace, J


def assign_lines(strokes, lines):
    """own-ink ownership: each stroke -> index of the line whose core band holds the largest share of its points
    (None if no line band holds >= 30 % of it or it is longer than 3 pitches = drawing)."""
    if not lines:
        return [None] * len(strokes)
    cys = np.array([l["cy"] for l in lines])
    ps = np.array([l["p"] for l in lines])
    x0s = np.array([l.get("tx0", l.get("x0", -1e9)) - 1.0 * l["p"] for l in lines])
    x1s = np.array([l.get("tx1", l.get("x1", 1e9)) + 1.0 * l["p"] for l in lines])
    own = []
    for s in strokes:
        Q = s["Q"]
        rel = (Q[:, 1][None, :] - cys[:, None]) / ps[:, None]
        inx = (Q[:, 0][None, :] >= x0s[:, None]) & (Q[:, 0][None, :] <= x1s[:, None])
        share = ((rel >= CORE[0]) & (rel <= CORE[1]) & inx).mean(1)
        k = int(share.argmax())
        if share[k] < 0.3 or s["length"] > 3 * ps[k]:
            own.append(None)
        else:
            own.append(k)
    return own


def ink_strip(strokes, line, x0, x1):
    """rasterise own strokes of a line into a strip: rows cover STRIP band, RES_PX px per 0.1 p.
    Returns (img float32 0..1, label img int32 stroke index+1, px_per_frame_px, y0 frame)."""
    import cv2
    p, cy = line["p"], line["cy"]
    k = RES_PX * 10 / p
    y0 = cy + STRIP[0] * p
    H = int(round((STRIP[1] - STRIP[0]) * p * k))
    Wd = max(2, int(round((x1 - x0) * k)))
    img = np.zeros((H, Wd), np.float32)
    lab = np.zeros((H, Wd), np.int32)
    for i, s in enumerate(strokes):
        Q = (s["Q"] - [x0, y0]) * k
        w = np.maximum(1.0, s["w"] * k * 0.8)
        for j in range(len(Q)):
            a = Q[j]
            b = Q[j + 1] if j + 1 < len(Q) else Q[j]
            t = int(round(max(1, (w[j] + w[min(j + 1, len(w) - 1)]) / 2)))
            cv2.line(img, (int(round(a[0])), int(round(a[1]))), (int(round(b[0])), int(round(b[1]))), 1.0, t)
            cv2.line(lab, (int(round(a[0])), int(round(a[1]))), (int(round(b[0])), int(round(b[1]))), i + 1, t)
    return img, lab, k, y0


# ------------------------------------------------------------------ font v3 templates
_NUM = re.compile(r"-?\d+(?:\.\d+)?")


def svg_polys(path_d):
    """M/C/Z absolute path -> list of polygons (font units)."""
    polys, cur, pos = [], [], None
    toks = re.findall(r"[MCZ]|-?\d+(?:\.\d+)?", path_d)
    i, cmd = 0, None
    while i < len(toks):
        t = toks[i]
        if t in "MCZ":
            cmd = t
            i += 1
            if cmd == "Z":
                if cur:
                    polys.append(np.array(cur))
                cur = []
            continue
        if cmd == "M":
            pos = (float(toks[i]), float(toks[i + 1]))
            if cur:
                polys.append(np.array(cur))
            cur = [pos]
            i += 2
            cmd = "L"
        elif cmd == "L":
            pos = (float(toks[i]), float(toks[i + 1]))
            cur.append(pos)
            i += 2
        elif cmd == "C":
            p1 = (float(toks[i]), float(toks[i + 1]))
            p2 = (float(toks[i + 2]), float(toks[i + 3]))
            p3 = (float(toks[i + 4]), float(toks[i + 5]))
            for tt in np.linspace(0.125, 1, 8):
                u = 1 - tt
                cur.append((u ** 3 * pos[0] + 3 * u * u * tt * p1[0] + 3 * u * tt * tt * p2[0] + tt ** 3 * p3[0],
                            u ** 3 * pos[1] + 3 * u * u * tt * p1[1] + 3 * u * tt * tt * p2[1] + tt ** 3 * p3[1]))
            pos = p3
            i += 6
        else:
            i += 1
    if cur:
        polys.append(np.array(cur))
    return polys


def svg_raster(svg_file, px_per_unit):
    """rasterise a font v3 glyph SVG; returns (img float32, x0_units, y0_units) cropped to ink, or None."""
    import cv2
    txt = pathlib.Path(svg_file).read_text()
    ds = re.findall(r'\sd="([^"]+)"', txt)
    polys = [q for d in ds for q in svg_polys(d)]
    if not polys:
        return None
    allp = np.concatenate(polys)
    ux0, uy0 = allp.min(0)
    ux1, uy1 = allp.max(0)
    W = int(math.ceil((ux1 - ux0) * px_per_unit)) + 3
    H = int(math.ceil((uy1 - uy0) * px_per_unit)) + 3
    img = np.zeros((H, W), np.uint8)
    pts = [np.round((q - [ux0, uy0]) * px_per_unit + 1).astype(np.int32) for q in polys]
    cv2.fillPoly(img, pts, 255)
    return img.astype(np.float32) / 255.0, ux0, uy0


TEMPLATE_KEYS = ["a", "c", "d", "e", "f", "f_flatbar", "f_hook", "g", "i", "k", "l", "lig_ch", "lig_ckh", "lig_cph",
                 "lig_cth", "lig_cfh", "lig_sh", "m", "n", "o", "p", "p_flatbar", "p_hook", "para_f", "para_k",
                 "para_p", "para_t", "q", "r", "s", "t", "t_flatbar", "t_hook", "y", "plume", "x", "v", "j", "b", "h",
                 "u", "z", "w"]


def font_dir(hand):
    d = FONT / "glyphs" / (f"VoynichWorkshop-Hand{hand}" if str(hand) in "12345" and str(hand) else "VoynichWorkshop")
    return d if d.exists() else FONT / "glyphs" / "VoynichWorkshop"


def template_svgs(hand, keys=None):
    d = font_dir(hand)
    base = FONT / "glyphs" / "VoynichWorkshop"
    out = {}
    for k in keys or TEMPLATE_KEYS:
        f = d / f"{k}.svg"
        if not f.exists():
            f = base / f"{k}.svg"
        if f.exists():
            out[k] = f
    # rare @-codes present in the font (kept as their own types, never merged)
    for f in sorted(d.glob("at*.svg")):
        out.setdefault(f.stem, f)
    return out
