# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 115 shared code: paths, the glyph alphabet, type keys, page images, normalised crops.

Geometry and counts only; nothing here is a reading or a meaning.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, get_path, scratch_dir  # noqa: E402  (portability: no hard-coded paths)
import gzip
import json
import os
import pathlib
import sys
import time

os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import numpy as np  # noqa: E402

BASE = pathlib.Path(__file__).resolve().parent.parent
DATA_ROOT = main_root()
R108 = pathlib.Path(os.environ.get("R108_ROOT") or get_path("r108_root") or scratch_dir() / "r108" / "wt")
sys.path[:0] = [str(BASE / "scripts10"), str(BASE / "scripts112"), str(BASE / "scripts46")]

VAR = DATA_ROOT / "var" / "round115"
DATA = BASE / "data115"
RES = BASE / "results115"
LOGS = BASE / "scripts115" / "logs"
INST112 = BASE / "data112" / "glyph_instances.jsonl.gz"
METRICS112 = DATA_ROOT / "var" / "round112" / "metrics"
IMAGES = DATA_ROOT / "library" / "manuscripts" / "voynich" / "source"
SRC = DATA_ROOT / "ledger" / "sources" / "voynich_nu_transliterations"
FONT = BASE / "results95" / "font_v3"
READING108 = R108 / "results108" / "book_reading108.json"
SEED = 115115
CROP = 32

BENCHES = ["cth", "ckh", "cph", "cfh", "ch", "sh"]
COMPOUND = {"qo": ["q", "o"], "tch": ["t", "ch"], "pch": ["p", "ch"], "dch": ["d", "ch"], "fch": ["f", "ch"],
            "sch": ["s", "ch"]}


def key_of(t):
    """atlas type key: '@165' -> 'at165', "'" -> 'plume', compound 'qo' -> 'cmp_qo' (caller decides compound)."""
    if t.startswith("@"):
        return "at" + t[1:].rstrip(";")
    if t == "'":
        return "plume"
    return t


def font_text(t):
    if t.startswith("@"):
        return t + ";"
    return t


def atomic(units):
    """corpus-10b units of a word -> glyph-alphabet units (compound tokenizer units split)."""
    out = []
    for u in units:
        out.extend(COMPOUND.get(u, [u]))
    return out


def log(name, msg):
    LOGS.mkdir(parents=True, exist_ok=True)
    with open(LOGS / f"{name}.log", "a") as fh:
        fh.write(time.strftime("%H:%M:%S ") + msg + "\n")
    print(msg, flush=True)


def dump(p, o, indent=None):
    p = pathlib.Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(o, indent=indent, default=float, separators=(",", ":") if indent is None else None,
                              ensure_ascii=False))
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


def image_path(page):
    for f in IMAGES.glob(f"*-{page}.jpg"):
        return f
    return None


def load_gray(page):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    with Image.open(image_path(page)) as im:
        return np.asarray(im.convert("L"), dtype=np.uint8)


def norm_crop(gray, box, hull=None, size=CROP, pad=2):
    """Normalised ink image of a glyph window: ink darkness (0..1, background 0) inside box (page px),
    optionally masked to the own-ink hull (dilated), fitted into size x size keeping aspect, centred."""
    import cv2
    H, W = gray.shape
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(W, x1), min(H, y1)
    if x1 - x0 < 2 or y1 - y0 < 2:
        return None
    g = gray[y0:y1, x0:x1].astype(np.float32)
    bg = np.percentile(g, 90)
    ink = np.clip((bg - g) / max(bg * 0.6, 1.0), 0, 1)
    ink[ink < 0.15] = 0
    if hull is not None and len(hull) >= 3:
        m = np.zeros(ink.shape, np.uint8)
        pts = np.array([[px - x0, py - y0] for px, py in hull], np.int32)
        cv2.fillPoly(m, [pts], 1)
        m = cv2.dilate(m, np.ones((7, 7), np.uint8))
        ink = ink * m
    h, w = ink.shape
    s = (size - 2 * pad) / max(h, w)
    nh, nw = max(1, int(round(h * s))), max(1, int(round(w * s)))
    r = cv2.resize(ink, (nw, nh), interpolation=cv2.INTER_AREA)
    out = np.zeros((size, size), np.float32)
    oy, ox = (size - nh) // 2, (size - nw) // 2
    out[oy:oy + nh, ox:ox + nw] = r
    return out
