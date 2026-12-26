"""Shared helpers for round 103 (gallows reach / scope).  Reuses the round-17 tracer and page
mapping unchanged (scripts17/gallows17) and corpus 10b units."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "2"
import json, pathlib, sys, collections
BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts17"))
sys.path.insert(0, str(BASE / "scripts10"))
from gallows17 import config as C, words as W, measure as M, stroke as S, pagegeom as G, transcript as T  # noqa
import lib10 as L  # noqa
RES = BASE / "results103"
RES.mkdir(exist_ok=True)
TEST = ("p", "f", "cph", "cfh")
REF = ("t", "k", "cth", "ckh")
GALL = TEST + REF
SPLIT = ("@132", "@216", "@133", "@196")
ASC = set(GALL) | {"d", "l"} | set(SPLIT)
ENDINGS = ("aiin", "ain", "dy", "ol", "or", "ar", "y")
EDGE_TOL = 0.10
SEED = 103
# nominal widths for 10b units the round-17 table lacks
for _u, _w in (("cph", 2.6), ("cfh", 2.6), ("@132", 2.6), ("@216", 2.6), ("@133", 2.6), ("@196", 2.6), ("'", 0.3)):
    W.NOMINAL_W[_u] = _w


def split_units(u):
    out = []
    for x in u:
        if x == "qo":
            out += ["q", "o"]
        elif x in ("pch", "tch", "fch", "dch", "sch"):
            out += [x[0], "ch"]
        else:
            out.append(x)
    return out


def running_lines_10b():
    out = collections.OrderedDict()
    for t in L.load_corpus("voynich_running", version="10b"):
        d = out.setdefault(t["ln"], dict(words=[], units=[], pg=t["pg"], hd=t["hd"], cu=t["cu"], se=t["se"],
                                         par=t["par"], first=bool(t["pi"]), brk=False))
        if d["words"] and t["brk"]:
            d["brk"] = True
        d["words"].append(t["w"])
        d["units"].append(split_units(t["u"]))
    return out


def jdump(obj, name):
    (RES / name).write_text(json.dumps(obj, indent=1, default=float))


def jload(name):
    return json.loads((RES / name).read_text())


def trace(ink, cy, p, w0, w1, top=False):
    """Round-17 tracer with one change: the 'writing above' check ignores the bar's own ink.
    Round 17 decided 'busy' from any ink in the line-above band, so a tall bar on a free first line
    clipped itself.  Here the unclipped trace is taken first; if the band over the window holds
    other ink in >= ABOVE_BUSY of the columns, the clipped trace is used (clipped=True)."""
    full = S.top_stroke(ink, cy, p, w0, w1, top_line=top, chain=True, allow_floating=False, clip=False)
    if top:
        return full
    b0, b1 = int(max(0, cy - 1.2 * p)), int(max(0, cy - 0.8 * p))
    c0, c1 = int(max(0, w0 - 0.5 * p)), int(min(ink.shape[1], w1 + 4.0 * p))
    if b1 <= b0 or c1 <= c0:
        return full
    other = ink[b0:b1, c0:c1].copy()
    if full is not None:
        other &= ~full["mask"][b0:b1, c0:c1]
    if other.any(0).mean() >= C.ABOVE_BUSY:
        st = S.top_stroke(ink, cy, p, w0, w1, top_line=False, chain=True, allow_floating=False, clip=True)
        if st is not None:
            st["clipped"] = True
        return st
    if full is not None:
        full["clipped"] = False
    return full
