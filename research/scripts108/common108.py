# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 108 (OCR v2) shared code: paths, line map, darkness frames, the two crop rules,
hands/quires, splits, vocabulary.  Reuses round 46's encoding and CER (scripts46/common46.py).

Git-ignored inputs (darkness maps, scans, transliterations, round-46 models) are read from
DATA_ROOT (env VOYNICH_DATA_ROOT, default: the main checkout); git-ignored outputs go to
DATA_ROOT/var/round108.  Results (committed) go to <this checkout>/results108.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import json
import os
import pathlib
import re
import sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "4")
os.environ["CUDA_VISIBLE_DEVICES"] = ""          # CPU only, always

BASE = pathlib.Path(__file__).resolve().parent.parent
DATA_ROOT = main_root()
sys.path[:0] = [str(BASE / "scripts46"), str(BASE / "scripts17"), str(BASE / "scripts16")]

import numpy as np  # noqa: E402
import common46 as C46  # noqa: E402

C46.SRC = DATA_ROOT / "ledger" / "sources" / "voynich_nu_transliterations"
C46.ZL, C46.RF = C46.SRC / "ZL3b-n.txt", C46.SRC / "RF1b-e.txt"
C46.VAR = DATA_ROOT / "var" / "round46"

RESULTS = BASE / "results108"
VAR = DATA_ROOT / "var" / "round108"
DARK17 = DATA_ROOT / "results17" / "cache" / "dark"
IMAGES = DATA_ROOT / "library" / "manuscripts" / "voynich" / "source"
MAP_FILE = BASE / "data108" / "line_zl_map.v1.json"     # copy of data96v2/line_zl/line_zl_map.v1.json @ 390ac553
R46 = BASE / "results46"
SEED = 20261122
H = 64

TEST_PAGES = ["f10v", "f112v", "f11r", "f13r", "f21v", "f30r", "f35r", "f37r", "f40r", "f44v", "f46r", "f47v",
              "f50r", "f51v", "f57r", "f79r", "f7v", "f93v"]
VAL_PAGES = ["f19r", "f22v", "f31r", "f34r", "f3v", "f47r", "f54r", "f6r", "f96r"]
FIT_Q = set("DEGNOST")

dump = C46.dump
encode, readable, unit_name, lev, cer, levenshtein_ops, fold_rf = (C46.encode, C46.readable, C46.unit_name, C46.lev,
                                                                    C46.cer, C46.levenshtein_ops, C46.fold_rf)


def load_map():
    return json.loads(MAP_FILE.read_text())


def page_headers():
    """{page: {'H': hand, 'Q': quire, ...}} from the ZL3b page headers."""
    out = {}
    for line in open(C46.ZL, encoding="latin-1"):
        m = re.match(r"<(f\w+|fRos)>\s+<!(.*)>", line)
        if m:
            out[m.group(1)] = dict(re.findall(r"\$(\w)=(\w+)", m.group(2)))
    return out


def image_path(page):
    for f in IMAGES.glob(f"*-{page}.jpg"):
        return f
    return None


_dark = {}


def darkness(page, frame):
    """(d, ty, theta) of the page in the map's frame; round-17 cache or regenerated (cache=False)."""
    if page in _dark:
        return _dark[page]
    f17 = DARK17 / f"{page}.npz"
    if f17.exists() and "results17" in frame.get("dark", "results17 cache"):
        z = np.load(f17)
        r = (z["d"], float(z["ty"]), float(z["theta"]))
    else:
        cf = VAR / "dark" / f"{page}.npz"
        if cf.exists():
            z = np.load(cf)
            r = (z["d"], float(z["ty"]), float(z["theta"]))
        else:
            from gallows17 import pagegeom as PG
            d, ty, th = PG.build_darkness(page, str(image_path(page)), frame["theta"], cache=False)
            cf.parent.mkdir(parents=True, exist_ok=True)
            np.savez_compressed(cf, d=d, ty=ty, theta=th)
            r = (d, float(ty), float(th))
    if abs(r[1] - frame["ty"]) > 1.0:
        raise ValueError(f"{page}: ty {r[1]} != map ty {frame['ty']}")
    _dark.clear()
    _dark[page] = r
    return r


# ------------------------------------------------------------------ crops
def to_input(gray_u8):
    """uint8 (h, w) dark-ink-on-white -> float32 (H, W'), ink = 1 (round 46's _to_input)."""
    from PIL import Image
    im = Image.fromarray(gray_u8)
    w = max(8, int(round(im.width * H / im.height)))
    a = np.asarray(im.resize((w, H), Image.LANCZOS), np.float32) / 255.0
    return 1.0 - a


def render(dsub):
    return 255 - np.clip(dsub.astype(np.float32) * 1.5, 0, 255).astype(np.uint8)


def crop_r46(d, cy, p, x0, x1):
    """Round 46's rule: rows cy-1.3p..cy+0.6p, columns x0-0.8p..x1+0.8p, then band 0.3p..1.8p of that
    (= cy-1.0p..cy+0.5p).  Returns (input array, info)."""
    r0, r1 = max(0, int(cy - 1.3 * p)), min(d.shape[0], int(cy + 0.6 * p))
    c0, c1 = max(0, int(x0 - 0.8 * p)), min(d.shape[1], int(x1 + 0.8 * p))
    img = render(d[r0:r1, c0:c1])
    b0, b1 = int(round(0.3 * p)), min(img.shape[0], int(round(1.8 * p)))
    return to_input(img[b0:b1]), dict(c0=c0, c1=c1, r0=r0 + b0, r1=r0 + b1, shift=None)


def ink_threshold(d):
    """Otsu threshold of the page darkness (pixels > 0)."""
    v = d[d > 0]
    if v.size == 0:
        return 40
    h = np.bincount(v.ravel(), minlength=256).astype(float)
    w = np.cumsum(h); mu = np.cumsum(h * np.arange(256))
    tot, mt = w[-1], mu[-1]
    w1 = tot - w
    with np.errstate(divide="ignore", invalid="ignore"):
        sb = (mt * w / tot - mu) ** 2 / (w * w1 / tot)
    sb[~np.isfinite(sb)] = 0
    return max(20, int(np.argmax(sb)))


def inked_cols(d, cy, p, c0, c1, thr):
    """bool per column in [c0, c1): >= 3 pixels above thr in the text band cy-0.6p..cy+0.3p."""
    r0, r1 = max(0, int(cy - 0.6 * p)), min(d.shape[0], int(cy + 0.3 * p))
    c0, c1 = max(0, c0), min(d.shape[1], c1)
    if c1 <= c0:
        return np.zeros(0, bool)
    return ((d[r0:r1, c0:c1] > thr).sum(0) >= 3)


def clipped(d, cy, p, c0, c1, thr):
    """(left, right) clipping flags of a crop spanning columns [c0, c1): ink in its outermost 0.1p and in
    the 1p strip just outside."""
    e, s = max(1, int(round(0.1 * p))), int(round(1.0 * p))
    L = inked_cols(d, cy, p, c0, c0 + e, thr).any() and inked_cols(d, cy, p, c0 - s, c0, thr).any() and c0 > 0
    R = inked_cols(d, cy, p, c1 - e, c1, thr).any() and inked_cols(d, cy, p, c1, c1 + s, thr).any() and c1 < d.shape[1]
    return bool(L), bool(R)


def text_mask(d, cy, p, c0, c1, thr):
    """Text-sized ink in the row: connected components (threshold thr) of rows cy-1.6p..cy+1.1p that meet the
    core band cy-0.45p..cy+0.25p, are at most 1.8p tall and 5p wide, and not specks.  Drawings, paint
    edges and long strokes fail the size test.  Returns (bool mask over columns c0..c1, row offset)."""
    import cv2
    c0, c1 = max(0, int(c0)), min(d.shape[1], int(c1))
    r0, r1 = max(0, int(cy - 1.6 * p)), min(d.shape[0], int(cy + 1.1 * p))
    if c1 - c0 < 2 or r1 - r0 < 2:
        return np.zeros(max(0, c1 - c0), bool), None
    b = np.ascontiguousarray((d[r0:r1, c0:c1] > thr).astype(np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(b, connectivity=8)
    k0, k1 = cy - 0.45 * p - r0, cy + 0.25 * p - r0
    keep = np.zeros(n, bool)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < 0.02 * p * p or h > 1.8 * p or w > 5 * p:
            continue
        if y + h < k0 or y > k1:
            continue
        keep[i] = True
    return keep[lab].any(0), keep[lab]


def text_extent(d, cy, p, x0, x1, thr):
    """(tx0, tx1) of the row's text inside the map row span [x0, x1] (map rows can span the full page
    width, drawings included).  Clusters of text columns with gaps < 3p; clusters with < 0.8p of text
    columns are dropped; extent = first to last kept cluster.  None if no text."""
    c0, c1 = max(0, int(x0 - 0.5 * p)), min(d.shape[1], int(x1 + 0.5 * p))
    cols, _ = text_mask(d, cy, p, c0, c1, thr)
    idx = np.flatnonzero(cols)
    if idx.size == 0:
        return None
    cl, start, prev = [], idx[0], idx[0]
    for i in idx[1:]:
        if i - prev > 3 * p:
            cl.append((start, prev)); start = i
        prev = i
    cl.append((start, prev))
    good = [(a, b) for a, b in cl if cols[a:b + 1].sum() >= 0.8 * p]
    if not good:
        good = [max(cl, key=lambda ab: cols[ab[0]:ab[1] + 1].sum())]
    return c0 + good[0][0], c0 + good[-1][1] + 1


def crop_v2(d, cy, p, x0, x1, thr):
    """Ink-derived crop (prereg component LINE).  x0, x1: the row's text extent (text_extent)."""
    W = d.shape[1]
    c0, c1 = int(x0 - 1.0 * p), int(x1 + 1.0 * p)
    gap, ext = 0.8 * p, 3.0 * p
    # extend left / right while band ink continues with gaps < 0.8p, up to 3p
    lo = max(0, int(c0 - ext - gap))
    cols = text_mask(d, cy, p, lo, max(lo + 1, c0), thr)[0]
    nc0 = c0
    run = 0
    for i in range(len(cols) - 1, -1, -1):
        if cols[i]:
            nc0, run = lo + i, 0
        else:
            run += 1
            if run > gap:
                break
    c0 = max(0, max(nc0, int(x0 - 1.0 * p - ext)) - int(0.3 * p))
    hi = min(W, int(c1 + ext + gap))
    cols = text_mask(d, cy, p, c1, max(c1 + 1, hi), thr)[0]
    nc1, run = c1, 0
    for i in range(len(cols)):
        if cols[i]:
            nc1, run = c1 + i + 1, 0
        else:
            run += 1
            if run > gap:
                break
    c1 = min(W, min(nc1, int(x1 + 1.0 * p + ext)) + int(0.3 * p))
    c0 = max(0, c0)
    # centre line: segments ~6p wide, row of the smoothed ink peak within cy +- 0.5p
    seg = max(int(6 * p), 50)
    xs, ys = [], []
    ra, rb = max(0, int(cy - 0.5 * p)), min(d.shape[0], int(cy + 0.5 * p))
    k = max(3, int(0.15 * p)) | 1
    ker = np.ones(k) / k
    for a in range(c0, c1, seg):
        b = min(c1, a + seg)
        prof = (d[ra:rb, a:b] > thr).sum(1).astype(float)
        if prof.sum() < 0.3 * p:
            continue
        sm = np.convolve(prof, ker, mode="same")
        xs.append((a + b) / 2)
        ys.append(ra + float(np.argmax(sm)))
    slope, icpt = 0.0, cy
    if len(xs) >= 2:
        sl = [(ys[j] - ys[i]) / (xs[j] - xs[i]) for i in range(len(xs)) for j in range(i + 1, len(xs))]
        slope = float(np.clip(np.median(sl), -0.05, 0.05))
        icpt = float(np.median([y - slope * x for x, y in zip(xs, ys)]))
        # keep the band centred on the map row when the fit wanders
        mid = (c0 + c1) / 2
        off = icpt + slope * mid - cy
        if abs(off) > 0.35 * p:
            icpt -= off - np.sign(off) * 0.35 * p
    # straighten: per column, band rows centre-1.0p .. centre+0.55p
    top, bot = int(round(1.0 * p)), int(round(0.55 * p))
    hgt = top + bot
    out = np.zeros((hgt, c1 - c0), np.uint8)
    pad = np.zeros((hgt + 2, ), np.uint8)
    for j, x in enumerate(range(c0, c1)):
        c = int(round(icpt + slope * x))
        r0, r1 = c - top, c + bot
        a0, a1 = max(0, r0), min(d.shape[0], r1)
        if a1 > a0:
            out[a0 - r0:a0 - r0 + (a1 - a0), j] = d[a0:a1, x]
    del pad
    padw = int(round(0.3 * p))
    out = np.pad(out, ((0, 0), (padw, padw)))
    return to_input(render(out)), dict(c0=c0, c1=c1, slope=slope, icpt=icpt, top=top, bot=bot, padw=padw)


# ------------------------------------------------------------------ vocabulary
def odd(c):
    return ord(c) >= 0xE000


RARE = ""          # shared token '@*' for odd-glyph codes with < 5 training-pool occurrences


def vocab_v2(train_labels, min_count=5):
    from collections import Counter
    cnt = Counter(c for l in train_labels for c in l)
    keep = sorted(c for c in cnt if not odd(c) or cnt[c] >= min_count)
    return keep + [RARE] if RARE not in keep else keep


def map_label(label, alphabet):
    s = set(alphabet)
    return "".join(c if c in s else (RARE if odd(c) and RARE in s else "") for c in label)


def unit_disp(c):
    return "@*" if c == RARE else C46.unit_name(c)
