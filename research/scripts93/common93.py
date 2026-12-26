"""Round 93 shared code (prereg scripts93/PREREG93_OPENER_GALLOWS.md, PR #361).

Paragraph table of voynich_running 10b, page images, ZL/RF1b/GC raw lines, quire/bifolium headers.
No meanings are assigned anywhere.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, pathlib, collections, zlib

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
for sub in ("scripts10", "scripts35", "scripts42", "scripts37"):
    sys.path.insert(0, str(BASE / sub))
import lib10 as L  # noqa: E402

RES = pathlib.Path(os.environ["RES93"]) if os.environ.get("RES93") else BASE / "results93"
WORK = BASE / "results93" / "work"
FAST = bool(os.environ.get("FAST93"))
IMG = BASE / "library" / "manuscripts" / "voynich" / "source"
SEED = 93
GALLOWS = ("k", "t", "p", "f", "cth", "ckh", "cph", "cfh")

# pages whose image is a foldout or a combined scan (several candidates; the locator picks)
MULTI = {
    "f67r1": ["0121-f67r.jpg"], "f67r2": ["0121-f67r.jpg"], "f67v2": ["0122-f67v.jpg"],
    "f68r1": ["0123-f68r.jpg"], "f68r2": ["0123-f68r.jpg"], "f68v2": ["0124-f68v.jpg"], "f68v3": ["0124-f68v.jpg"],
    "f70r2": ["0126-69v-and-70r.jpg"],
    "f85r1": ["0155-85r-part-part-of-85-86-foldout.jpg", "0156-85r-part-86v-part-part-of-85-86-foldout.jpg"],
    "f85r2": ["0155-85r-part-part-of-85-86-foldout.jpg", "0156-85r-part-86v-part-part-of-85-86-foldout.jpg"],
    "fRos": ["0158-85v-and-86r-foldout.jpg"],
    "f86v3": ["0156-85r-part-86v-part-part-of-85-86-foldout.jpg", "0157-86v-part-part-of-85-86-foldout.jpg"],
    "f86v4": ["0156-85r-part-86v-part-part-of-85-86-foldout.jpg", "0157-86v-part-part-of-85-86-foldout.jpg"],
    "f86v5": ["0156-85r-part-86v-part-part-of-85-86-foldout.jpg", "0157-86v-part-part-of-85-86-foldout.jpg"],
    "f86v6": ["0156-85r-part-86v-part-part-of-85-86-foldout.jpg", "0157-86v-part-part-of-85-86-foldout.jpg"],
    "f88v": ["0162-88v-and-89r.jpg"], "f89r1": ["0162-88v-and-89r.jpg"], "f89r2": ["0162-88v-and-89r.jpg"],
    "f89v1": ["0163-89v-part.jpg", "0164-89v-part-and-90r.jpg"], "f89v2": ["0163-89v-part.jpg", "0164-89v-part-and-90r.jpg"],
    "f90r1": ["0164-89v-part-and-90r.jpg", "0165-f90r.jpg"], "f90r2": ["0164-89v-part-and-90r.jpg", "0165-f90r.jpg"],
    "f90v1": ["0166-90v-part.jpg"], "f90v2": ["0166-90v-part.jpg"],
    "f94v": ["0170-94v-and-95r.jpg"], "f95r1": ["0170-94v-and-95r.jpg"], "f95r2": ["0170-94v-and-95r.jpg"],
    "f95v1": ["0171-95v-part.jpg", "0172-f95v.jpg"], "f95v2": ["0171-95v-part.jpg", "0172-f95v.jpg"],
    "f100v": ["0178-100v-and-101r.jpg"], "f101r": ["0178-100v-and-101r.jpg"],
    "f101v": ["0179-101v-part.jpg", "0180-101v-part-and-102r.jpg"],
    "f102r1": ["0180-101v-part-and-102r.jpg"], "f102r2": ["0180-101v-part-and-102r.jpg"],
    "f102v1": ["0181-102v-part.jpg", "0182-102v-part-2.jpg"], "f102v2": ["0181-102v-part.jpg", "0182-102v-part-2.jpg"],
}


def images_for(page):
    if page in MULTI:
        return MULTI[page]
    c = sorted(IMG.glob(f"*-{page}.jpg"))
    assert len(c) == 1, (page, c)
    return [c[0].name]


def seed_of(*parts):
    return zlib.crc32("|".join(str(p) for p in parts).encode()) & 0x7FFFFFFF


def dump(path, obj):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, default=float))


def load(name):
    return json.loads((RES / name).read_text())


def holm(ps, alpha=0.05):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    m = len(ps)
    adj, run = [1.0] * m, 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * ps[i]))
        adj[i] = run
    return [a <= alpha for a in adj], adj


SPLIT = {"pch": ["p", "ch"], "tch": ["t", "ch"], "kch": ["k", "ch"], "fch": ["f", "ch"]}


def split_units(u):
    out = []
    for x in u:
        out += SPLIT.get(x, [x])
    return out


def opener_index(units):
    """index of the opener gallows: first unit, or second unit after o/q/y (prereg 'first or second unit')"""
    if units and units[0] in GALLOWS:
        return 0
    if len(units) > 1 and units[1] in GALLOWS:
        return 1
    return None
