"""Round 66 shared code: network loading, hop distances, geometry.  See PREREG66_BATH_FLOW.md."""
import json, pathlib
from collections import deque

BASE = pathlib.Path(__file__).resolve().parent.parent
D66 = BASE / "data66"
R66 = BASE / "results66"
VAR = BASE / "var/round66"
SRC = BASE / "library/manuscripts/voynich/source"
PAGES = ["f75r", "f75v", "f76v", "f77r", "f77v", "f78r", "f78v", "f79r", "f79v", "f80r", "f80v",
         "f81r", "f81v", "f82r", "f82v", "f83r", "f83v", "f84r", "f84v"]
BOXED = ("pool", "vessel", "source")


def image_for(page):
    c = sorted(SRC.glob(f"*-{page}.jpg"))
    assert len(c) == 1, (page, c)
    return c[0]


def load_net(page, prefix="network"):
    p = D66 / f"{prefix}_{page}.json"
    return json.load(open(p)) if p.exists() else None


def validate(net):
    ids = {n["id"] for n in net["nodes"]}
    errs = []
    for e in net["edges"]:
        if e["a"] not in ids or e["b"] not in ids:
            errs.append(f"edge {e} endpoint missing")
        if e.get("from") not in (None, e["a"], e["b"]):
            errs.append(f"edge {e['a']}-{e['b']} bad from")
        if e.get("rule") not in ("cue", "source", "gravity", "none"):
            errs.append(f"edge {e['a']}-{e['b']} bad rule {e.get('rule')}")
    for f in net["figures"]:
        if f["node"] != "none" and f["node"] not in ids:
            errs.append(f"figure {f['id']} node {f['node']} missing")
    return errs


def hops(net):
    """-> {node_id: hop or None}, roots set, isolated set.  PREREG66 section 1."""
    ids = [n["id"] for n in net["nodes"]]
    out = {i: [] for i in ids}       # traversable neighbour lists
    indeg = {i: 0 for i in ids}
    deg = {i: 0 for i in ids}
    for e in net["edges"]:
        a, b, fr = e["a"], e["b"], e.get("from")
        deg[a] += 1; deg[b] += 1
        if fr is None:
            out[a].append(b); out[b].append(a)
        else:
            to = b if fr == a else a
            out[fr].append(to); indeg[to] += 1
    roots = [i for i in ids if deg[i] > 0 and indeg[i] == 0]
    h = {i: None for i in ids}
    q = deque()
    for r in roots:
        h[r] = 0; q.append(r)
    while q:
        u = q.popleft()
        for v in out[u]:
            if h[v] is None:
                h[v] = h[u] + 1; q.append(v)
    types = {n["id"]: n["type"] for n in net["nodes"]}
    isolated = {i for i in ids if deg[i] == 0 and types[i] in ("pool", "vessel")}
    for i in isolated:
        h[i] = 0
    return h, set(roots), isolated


def node_box(n):
    if "box" in n and n["box"]:
        return n["box"]
    x, y = n["point"]
    return [x - 0.01, y - 0.01, x + 0.01, y + 0.01]


def centre(n):
    b = node_box(n)
    return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    I = ix * iy
    U = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - I
    return I / U if U > 0 else 0.0


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1:
            inside = not inside
    return inside


def containing_water(net, x, y):
    """pool/vessel containing (x,y): outline if present else box; smallest box wins."""
    best = None
    for n in net["nodes"]:
        if n["type"] not in ("pool", "vessel"):
            continue
        b = node_box(n)
        ok = point_in_poly(x, y, n["outline"]) if n.get("outline") and len(n["outline"]) >= 3 else (b[0] <= x <= b[2] and b[1] <= y <= b[3])
        if ok:
            area = (b[2] - b[0]) * (b[3] - b[1])
            if best is None or area < best[0]:
                best = (area, n["id"])
    return best[1] if best else None
