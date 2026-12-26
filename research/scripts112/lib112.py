# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 112 (glyph-instance hygiene) shared code: paths, frames, page metadata, unit names.

Git-ignored inputs are read from DATA_ROOT (env VOYNICH_DATA_ROOT, default: the main checkout):
round 108's line inputs (var/round108/in/r46), round 46's CRNN, stroketrace page files, darkness maps,
scans.  Large intermediates go to DATA_ROOT/var/round112.  See scripts112/PREREG112_GLYPH_HYGIENE.md.
CPU only, no network.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import gzip
import json
import os
import pathlib
import sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "2")
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import numpy as np  # noqa: E402

BASE = pathlib.Path(__file__).resolve().parent.parent
DATA_ROOT = main_root()
sys.path[:0] = [str(BASE / "scripts46")]

VAR = DATA_ROOT / "var" / "round112"
RES = BASE / "results112"
DATA = BASE / "data112"
LOGS = BASE / "scripts112" / "logs"
LINES108 = BASE / "data112" / "lines108.json"      # copy of round 108's results108/lines108.json @ 8da036dd
IN_R46 = DATA_ROOT / "var" / "round108" / "in" / "r46"
MODEL46 = DATA_ROOT / "var" / "round46" / "models_crnn" / "voy" / "best.pt"
ST_V2 = DATA_ROOT / "var" / "stroketrace_v2" / "stage" / "results96" / "stroketrace" / "pages"
ST_V1 = DATA_ROOT / "results96" / "stroketrace" / "pages"
IMAGES = DATA_ROOT / "library" / "manuscripts" / "voynich" / "source"
LINEMAP = BASE / "data96v2" / "line_zl" / "line_zl_map.v1.json"
SEED = 112112
DEV_PAGES = ["f54r", "f10r", "f13r", "f20v", "f26r", "f33r", "f39v", "f103r"]   # f103r: first look (deviation D6)

MULTI = {"T": "cth", "K": "ckh", "P": "cph", "F": "cfh", "C": "ch", "S": "sh"}
TALL = {"k", "t", "p", "f", "cth", "ckh", "cph", "cfh"}
CLASSES = ["AMBIGUOUS", "INTRUSION", "DRAWING", "SPLIT", "DAMAGED", "FRAGMENT", "MERGED"]   # priority order
ALL_CLASSES = CLASSES + ["CLEAN"]
SHAPE_CLS = {"k": "gallows", "t": "gallows", "p": "gallows", "f": "gallows", "cth": "bench", "ckh": "bench",
             "cph": "bench", "cfh": "bench", "ch": "bench", "sh": "bench", "o": "loop", "a": "loop", "d": "loop",
             "g": "loop", "i": "stem", "l": "stem", "r": "stem", "n": "stem", "m": "stem", "e": "round",
             "c": "round", "s": "round", "y": "round", "q": "loop"}


def eva(ch):
    """round-46 unit char -> EVA display ('C' -> 'ch', U+E0A5 -> '@165')."""
    if ch in MULTI:
        return MULTI[ch]
    o = ord(ch)
    if 0xE000 <= o < 0xE400:
        return "@%d" % (o - 0xE000)
    if 0xE400 <= o < 0xE800:
        return "@%dh" % (o - 0xE400)
    return ch


def dump(p, o, indent=1):
    p = pathlib.Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(o, indent=indent, default=float))
    tmp.replace(p)


def load_lines():
    return json.loads(LINES108.read_text())["lines"]


def page_meta():
    """page -> dict(hand, section, currier) from the ZL-derived word file."""
    out = {}
    for line in open(BASE / "data" / "eva_words.jsonl"):
        r = json.loads(line)
        out[r["page_id"]] = dict(hand=str(r["hand"]), section=str(r["section"]), currier=str(r["currier_language"]))
    return out


def to_frame(P, theta, ty):
    """page pixels (N, 2) -> map frame."""
    c, s = np.cos(theta), np.sin(theta)
    x, y = P[:, 0], P[:, 1]
    return np.stack([x * c + y * s, -x * s + y * c + ty], 1)


def to_page(P, theta, ty):
    """map frame (N, 2) -> page pixels."""
    c, s = np.cos(theta), np.sin(theta)
    x, y = P[:, 0], P[:, 1] - ty
    return np.stack([x * c - y * s, x * s + y * c], 1)


def stroke_file(page):
    f2 = ST_V2 / f"{page}.json"
    if f2.exists():
        return f2, "v2"
    f1 = ST_V1 / f"{page}.json"
    if f1.exists():
        return f1, "v1"
    return None, None


def image_path(page):
    for f in IMAGES.glob(f"*-{page}.jpg"):
        return f
    return None


def write_jsonl_gz(path, recs):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with gzip.open(tmp, "wt") as fh:
        for r in recs:
            fh.write(json.dumps(r, default=float, separators=(",", ":")) + "\n")
    tmp.replace(path)


def read_jsonl_gz(path):
    with gzip.open(path, "rt") as fh:
        for line in fh:
            yield json.loads(line)


def log(name, msg):
    LOGS.mkdir(parents=True, exist_ok=True)
    import time
    with open(LOGS / f"{name}.log", "a") as fh:
        fh.write(time.strftime("%H:%M:%S ") + msg + "\n")
    print(msg, flush=True)
