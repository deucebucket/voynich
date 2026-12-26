"""Round 69 shared code: groups, text, geometry.  See PREREG69_BATH_GROUPS.md."""
import json, math, pathlib, sys
from collections import defaultdict

BASE = pathlib.Path(__file__).resolve().parent.parent
D69 = BASE / "data69"
R69 = BASE / "results69"
VAR = BASE / "var/round69"
sys.path.insert(0, str(BASE / "scripts66"))
sys.path.insert(0, str(BASE / "scripts10"))
import lib66  # noqa: E402

PAGES = lib66.PAGES
WATER = ("pool", "vessel")


def figures():
    return json.load(open(BASE / "results66/figures.json"))


def gid(f):
    """Group id per PREREG69 section 1, or None (figure in no enclosure)."""
    return f"{f['page']}:{f['node']}" if f["node_type"] in WATER else None


def page_tokens():
    """{page: [token dicts]} from corpus 10b voynich_all, in text order."""
    d = json.load(open(BASE / "data10/corpora10b.json"))
    out = defaultdict(list)
    for t in d["corpora"]["voynich_all"]["tokens"]:
        if t["pg"] in PAGES:
            out[t["pg"]].append(t)
    return out


def text_units(page_toks):
    """-> paragraphs {par: {lines: {ln: [words]}, order}}, labels {ln: {loc, words}} for one page."""
    pars, labs, order = {}, {}, []
    for t in page_toks:
        if t["lt"] == "label":
            labs.setdefault(t["ln"], {"loc": t["loc"], "words": [], "units": []})
            labs[t["ln"]]["words"].append(t["w"]); labs[t["ln"]]["units"].append(t["u"])
        elif t["lt"] == "paragraph":
            if t["par"] not in pars:
                pars[t["par"]] = {"lines": {}, "order": len(pars)}
            pars[t["par"]]["lines"].setdefault(t["ln"], []).append(t)
    return pars, labs


def box_gap(a, b):
    """smallest gap between two [x0,y0,x1,y1] boxes (0 if they overlap)."""
    dx = max(0.0, max(a[0], b[0]) - min(a[2], b[2]))
    dy = max(0.0, max(a[1], b[1]) - min(a[3], b[3]))
    return math.hypot(dx, dy)


def bcentre(b):
    return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)


def union(boxes):
    return [min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)]


def ari(a, b):
    """adjusted Rand index of two labelings (lists, same order)."""
    from math import comb
    n = len(a)
    cont = defaultdict(int); ra = defaultdict(int); rb = defaultdict(int)
    for x, y in zip(a, b):
        cont[(x, y)] += 1; ra[x] += 1; rb[y] += 1
    sij = sum(comb(v, 2) for v in cont.values())
    sa = sum(comb(v, 2) for v in ra.values()); sb = sum(comb(v, 2) for v in rb.values())
    tot = comb(n, 2)
    if tot == 0:
        return float("nan")
    exp = sa * sb / tot
    mx = (sa + sb) / 2
    if mx == exp:
        return 1.0 if sij == exp else 0.0
    return (sij - exp) / (mx - exp)
