# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 160a shared code: pool-level segmentation of the bath pages and the pooled within-page Spearman test.
See PREREG160A_R24B_POOL_LEVEL_REPAIR.md.  Reuses paintlib24 (classifier), lib66 (networks, hops), R66 663_measure.colour
and 664_tests (stat_sp, stat_partial, sim_colour, holm, _corr_rows).  CPU only."""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import sys, json, pathlib, importlib.util
from collections import deque
import numpy as np
import cv2
from scipy.stats import rankdata

BASE = pathlib.Path(__file__).resolve().parent.parent
MAIN = main_root()   # git-ignored page images live in the main checkout
SRC = BASE / "library/manuscripts/voynich/source"
if not SRC.exists():
    SRC = MAIN / "library/manuscripts/voynich/source"
sys.path.insert(0, str(BASE / "scripts24"))
sys.path.insert(0, str(BASE / "scripts66"))
import paintlib24 as P  # noqa: E402
import lib66  # noqa: E402
P.SRC = SRC
lib66.SRC = SRC


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M663 = _load("m663", BASE / "scripts66/663_measure.py")
M664 = _load("m664", BASE / "scripts66/664_tests.py")

R160 = BASE / "results160a"
WORK = R160 / "work"
PAGES = lib66.PAGES
WATER_TYPES = ("pool", "vessel")
MIN_WATER = M663.MIN_WATER          # 150
TESTS = {"T1": ("hue", "hops", -1), "T2": ("darkness", "hops", +1),
         "T3": ("hue", "height", -1), "T4": ("darkness", "height", +1)}   # (outcome, predictor, Owner's sign)
GREEN_REF, BLUE_REF = 165.0, 235.0
CHROMA_A = 5.0          # Addendum A1 (classifier: 9)
HUE_BLUE = P.CFG["hue_blue"][0]   # 205: green / blue boundary for blue_share


# ---------------------------------------------------------------- segmentation
def node_regions(net, shape):
    """{node_id: bool mask} for pool (outline polygon) / vessel (box) nodes; each pixel to the smallest containing node."""
    H, W = shape
    cand = []
    for n in net["nodes"]:
        if n["type"] not in WATER_TYPES:
            continue
        m = np.zeros((H, W), np.uint8)
        if n["type"] == "pool" and n.get("outline") and len(n["outline"]) >= 3:
            pts = np.array([[x * W, y * H] for x, y in n["outline"]], np.float64)
            cv2.fillPoly(m, [np.round(pts).astype(np.int32)], 1)
        else:
            b = lib66.node_box(n)
            cv2.rectangle(m, (int(b[0] * W), int(b[1] * H)), (int(np.ceil(b[2] * W)), int(np.ceil(b[3] * H))), 1, -1)
        cand.append((int(m.sum()), n["id"], m.astype(bool)))
    cand.sort(key=lambda t: t[0])
    types = {n["id"]: n["type"] for n in net["nodes"]}
    poolany = np.zeros((H, W), bool)
    for _, nid, m in cand:
        if types[nid] == "pool":
            poolany |= m
    taken = np.zeros((H, W), bool)
    out = {}
    for _, nid, m in cand:                  # smallest first wins
        if types[nid] == "vessel":          # Addendum A2: vessels never take pixels inside a pool outline
            m = m & ~poolany
        r = m & ~taken
        taken |= r
        out[nid] = r
    return out


def classify_page(page, rgb=None):
    if rgb is None:
        rgb = P.load_rgb(lib66.image_for(page))
    return P.classify(rgb)


def water_map_A(r):
    """Addendum A1: C >= 5, hue in [100,300), not ink, inside page mask, components >= min_blob_px."""
    cfg = P.CFG; dL, C, hue = r["dL"], r["C"], r["hue"]
    ink = (dL < cfg["ink_dL"]) & ((C < cfg["ink_chroma_max"]) | (dL < cfg["ink_dL_hard"]))
    w = (r["mask"] & (C >= CHROMA_A) & ~ink & (hue >= 100) & (hue < 300)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(w, 8)
    keep = np.zeros(n, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] >= cfg["min_blob_px"]
    return keep[lab]


def colour_A(hue, dL, C):
    """R66 colour() definitions on Addendum-A water pixels (blue_share = share with hue >= 205)."""
    n = int(len(hue))
    if n < MIN_WATER:
        return dict(n_water=n, hue=None, blue_share=None, darkness=None, chroma=None)
    return dict(n_water=n, hue=float(hue.mean()), blue_share=float((hue >= HUE_BLUE).mean()),
                darkness=float(-dL.mean()), chroma=float(C.mean()))


def units_from(net, r):
    """Water units for one page from a classification r.  Returns list of dicts with masks and pixel arrays."""
    cls, hue, dL, C, mask = r["cls"], r["hue"], r["dL"], r["C"], r["mask"]
    water = water_map_A(r)
    rows = np.flatnonzero(mask.any(1)); y0, y1 = rows[0], rows[-1]
    h, roots, iso = lib66.hops(net)
    types = {n["id"]: n["type"] for n in net["nodes"]}
    regs = node_regions(net, cls.shape)
    out = []
    for nid, reg in regs.items():
        wm = reg & water
        n = int(wm.sum())
        yy = np.nonzero(wm)[0]
        u = dict(id=nid, type=types[nid], hops=h.get(nid), region_px=int(reg.sum()), n_water=n,
                 height=float((yy.mean() - y0) / (y1 - y0)) if n else None, region=reg, wmask=wm)
        u["px"] = np.stack([hue[wm].astype(np.float32), dL[wm].astype(np.float32), C[wm].astype(np.float32)])
        u.update(colour_A(hue[wm], dL[wm], C[wm]))
        out.append(u)
    return out


def cache_path(page):
    return WORK / f"units_{page}.npz"


def save_units(page, units):
    WORK.mkdir(parents=True, exist_ok=True)
    meta = [{k: v for k, v in u.items() if k not in ("region", "wmask", "px")} for u in units]
    arrs = {f"px_{u['id']}": u["px"] for u in units}
    np.savez_compressed(cache_path(page), meta=json.dumps(meta), **arrs)


def load_units(page):
    z = np.load(cache_path(page), allow_pickle=False)
    meta = json.loads(str(z["meta"]))
    for u in meta:
        u["px"] = z[f"px_{u['id']}"]
    return meta


def load_all(eyeok=None):
    """{page: [units]} from the cache, keeping only eye-OK units if an eye-check dict {page: {id: 'OK'|'FAIL'}} is given."""
    D = {}
    for p in PAGES:
        us = load_units(p)
        if eyeok is not None:
            us = [u for u in us if eyeok.get(p, {}).get(u["id"]) == "OK"]
        D[p] = us
    return D


# ---------------------------------------------------------------- statistics
def build_groups(D, outcome, pred, vals=None, preds=None, min_units=2):
    """per page (x ranks, y ranks).  vals/preds: optional {page: list} overriding outcome / predictor values."""
    G = []
    for p in PAGES:
        us = D[p]
        ys = vals[p] if vals is not None else [u.get(outcome) for u in us]
        xs = preds[p] if preds is not None else [u.get(pred) for u in us]
        pr = [(x, y) for x, y in zip(xs, ys) if x is not None and y is not None]
        if len(pr) < min_units:
            continue
        x = np.array([a for a, _ in pr], float); y = np.array([b for _, b in pr], float)
        if len(set(x)) < 2 or len(set(y)) < 2:
            continue
        G.append((p, rankdata(x), rankdata(y)))
    return G


def pooled_test(G, rng, B):
    """R66 stat_sp (observed) + vectorised within-page permutation null; two-sided p."""
    if not G:
        return dict(stat=None, p=float("nan"), pages=0, units=0)
    obs, _ = M664.stat_sp(G)
    N = sum(len(x) for _, x, _ in G)
    null = np.zeros(B)
    for _, x, y in G:
        idx = np.argsort(rng.random((B, len(y))), axis=1)
        null += len(x) * M664._corr_rows(y[idx], x)
    null /= N
    p = float((1 + np.sum(np.abs(null) >= abs(obs) - 1e-12)) / (1 + B))
    return dict(stat=float(obs), p=p, pages=len(G), units=int(N), null_mean=float(null.mean()), null_sd=float(null.std()),
                z=float((obs - null.mean()) / null.std()) if null.std() > 0 else None)


def family(D, rng, B, vals=None, preds=None):
    """T1-T4 with Holm.  vals: {outcome: {page: list}}; preds: {pred: {page: list}}."""
    res = {}
    for t, (m, pr, s) in TESTS.items():
        G = build_groups(D, m, pr, vals=None if vals is None else vals[m], preds=None if preds is None else preds[pr])
        res[t] = pooled_test(G, rng, B)
    adj = M664.holm({t: r["p"] for t, r in res.items()})
    for t in res:
        res[t]["p_holm"] = adj.get(t, float("nan"))
    return res


def qscale(D, pred):
    """{page: [q in 0..1]} predictor rescaled within page (None -> 0, unit excluded from that test anyway)."""
    out = {}
    for p in PAGES:
        xs = [u.get(pred) for u in D[p]]
        v = [x for x in xs if x is not None]
        lo, hi = (min(v), max(v)) if v else (0, 0)
        out[p] = [0.0 if x is None or hi == lo else (x - lo) / (hi - lo) for x in xs]
    return out


def sim_colour_A(px, dh, dl):
    """R66 664_tests.sim_colour logic (shift, re-threshold with the classifier's ink / hue rules), chroma >= 5 (Addendum A3)."""
    hue, dL, C = px
    h2, L2, C2 = hue - dh, dL - dl, C
    cfg = P.CFG
    ink = (L2 < cfg["ink_dL"]) & ((C2 < cfg["ink_chroma_max"]) | (L2 < cfg["ink_dL_hard"]))
    keep = (C2 >= CHROMA_A) & ~ink & (h2 >= 100) & (h2 < 300)
    if int(keep.sum()) < MIN_WATER:
        return dict(hue=None, darkness=None, chroma=None)
    return dict(hue=float(h2[keep].mean()), darkness=float(-L2[keep].mean()), chroma=float(C2[keep].mean()))


def shifted_colour(px, q, kind, size, direction):
    """Per-pixel plant on a unit's water pixels.  kind 'hue': move hue a fraction size*q toward 165 (direction +1,
    greening) or 235 (-1, bluing); kind 'dark': dL - direction*size*q (darker for +1).  kind None: no plant."""
    if kind == "hue":
        ref = GREEN_REF if direction > 0 else BLUE_REF
        return sim_colour_A(px, size * q * (px[0] - ref), 0.0)
    if kind == "dark":
        return sim_colour_A(px, 0.0, direction * size * q)
    return sim_colour_A(px, 0.0, 0.0)


def chain_pairs(net, unit_ids):
    """(upstream, downstream) pairs of water units joined by a directed path through non-unit nodes only."""
    nxt = {n["id"]: [] for n in net["nodes"]}
    for e in net["edges"]:
        fr = e.get("from")
        if fr is None:
            continue
        to = e["b"] if fr == e["a"] else e["a"]
        nxt[fr].append(to)
    pairs = set()
    for u in unit_ids:
        seen = {u}; q = deque(nxt[u])
        while q:
            v = q.popleft()
            if v in seen:
                continue
            seen.add(v)
            if v in unit_ids:
                pairs.add((u, v))
                continue
            q.extend(nxt[v])
    return sorted(pairs)
