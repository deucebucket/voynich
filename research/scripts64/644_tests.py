#!/usr/bin/env python3
"""Round 64: tests T1-T7 and controls (PREREG64 sections 2-3).
Inputs: results64/figures_geom.json, data64/figures_pass1.json, results64/starcolour.json, results64/labels.json, results64/kappa.json
Outputs: results64/figures.json (merged records), results64/tests.json, results64/controls.json"""
import json, sys, math, itertools
import numpy as np
from collections import Counter, defaultdict
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from lib64 import *

NPERM = int(__import__("os").environ.get("NPERM", 10000))
RING_ORDER = {"outer": 0, "middle": 1, "inner": 2}
SIGN_PANELS = {"Pisces": ["f70v2"], "Aries": ["f70v1", "f71r"], "Taurus": ["f71v", "f72r1"], "Gemini": ["f72r2"], "Cancer": ["f72r3"],
               "Leo": ["f72v3"], "Virgo": ["f72v2"], "Libra": ["f72v1"], "Scorpio": ["f73r"], "Sagittarius": ["f73v"]}
ATTRS = ["nude", "tub", "headwear", "star_yellow", "star_hand", "hand_left", "upright"]
CORE = ["nude", "tub", "headwear", "star_yellow"]

# ------------------------------------------------------------------ data
def load():
    G = json.load(open(OUT / "figures_geom.json"))
    T = json.load(open(DAT / "figures_pass1.json"))
    S = json.load(open(OUT / "starcolour.json"))
    L = json.load(open(OUT / "labels.json"))["links"]
    recs = []
    for g in G:
        t = T[g["fid"]]; s = S.get(g["fid"]); l = L.get(g["fid"])
        r = dict(g); r["tags"] = t; r["star_fill"] = s["fill"] if s else None
        r["star_fill05"] = s["fill05"] if s else None; r["star_fill30"] = s["fill30"] if s else None
        r["label"] = l
        b = {}
        b["nude"] = {"nude": 1, "clothed": 0}.get(t["clothing"])
        b["tub"] = {"tub": 1, "none": 0}.get(t["container"])
        b["headwear"] = 1 if t["headwear"] in ("cap", "crown", "band") else (0 if t["headwear"] == "none" else None)
        b["star_yellow"] = None if not s else int(s["fill"] == "yellow")
        b["star_hand"] = {"hand": 1, "line": 0}.get(t["starlink"])
        b["hand_left"] = {"viewer-left": 1, "viewer-right": 0}.get(t["hand"])
        b["upright"] = {"upright": 1, "inverted": 0}.get(g["posture"])
        r["bin"] = b
        recs.append(r)
    return recs

class Struct:
    """index structures over the figure list"""
    def __init__(self, recs):
        self.recs = recs; self.N = len(recs)
        idx = {r["fid"]: i for i, r in enumerate(recs)}
        self.rings = []        # arrays of figure indices in clockwise (angle) order
        self.ring_key = []
        by = defaultdict(list)
        for i, r in enumerate(recs): by[(r["panel"], r["ring"])].append(i)
        for k in sorted(by, key=lambda k: (list(PANEL).index(k[0]), RING_ORDER[k[1]])):
            a = sorted(by[k], key=lambda i: recs[i]["angle"]); self.rings.append(np.array(a)); self.ring_key.append(k)
        # sign sequences: panels in SIGN_PANELS order, rings outer->inner, each ring from the ZL-first-linked figure
        self.signs = {}
        for s, ps in SIGN_PANELS.items():
            parts = []
            for p in ps:
                for k, a in zip(self.ring_key, self.rings):
                    if k[0] != p: continue
                    st = [j for j, i in enumerate(a) if recs[i]["label"] and recs[i]["label"].get("zl_first")]
                    st = st[0] if st else 0
                    parts.append(np.roll(a, -st))
            self.signs[s] = parts
        self.panel_of = np.array([list(PANEL).index(r["panel"]) for r in recs])
        self.ring_of = np.array([RING_ORDER[r["ring"]] for r in recs])

def vec(recs, a):
    return np.array([-1 if r["bin"][a] is None else r["bin"][a] for r in recs])

# ------------------------------------------------------------------ statistics (vectorised over draws: X is B x N)
def perm_within(groups, X, rng, B, valid_only=True):
    """B draws of X (1-D, values with -1 = missing) permuted within each group (missing stay in place)."""
    out = np.tile(X, (B, 1))
    for g in groups:
        v = g[X[g] >= 0] if valid_only else g
        if len(v) < 2: continue
        P = np.argsort(rng.random((B, len(v))), axis=1)
        out[:, v] = X[v][P]
    return out

def ring_seqs(st, X):
    """per ring: compressed (non-missing) value arrays, B x m"""
    res = []
    for a in st.rings:
        v = a[X[0, a] >= 0] if X.ndim == 2 else a[X[a] >= 0]
        res.append(v)
    return res

def t1_runs(st, X):
    X = np.atleast_2d(X); tot = np.zeros(X.shape[0])
    for a in st.rings:
        v = a[X[0, a] >= 0]
        if len(v) < 2: continue
        s = X[:, v]
        if s.min() == s.max(): continue
        tot += (s != np.roll(s, -1, axis=1)).sum(1)
    return tot

def t1_rings_used(st, X0):
    return [k for k, a in zip(st.ring_key, st.rings) if len(set(X0[a][X0[a] >= 0])) == 2]

def t2_lag(st, X, k):
    X = np.atleast_2d(X); num = np.zeros(X.shape[0]); den = 0
    for a in st.rings:
        v = a[X[0, a] >= 0]
        if len(v) < 2 * k + 1: continue
        s = X[:, v]
        num += (s == np.roll(s, -k, axis=1)).mean(1) * len(v); den += len(v)
    return num / den if den else np.full(X.shape[0], np.nan), den

def sign_index(st, offsets=None, rng=None, B=1):
    """B x n index arrays per sign; ring rotation if rng given"""
    out = {}
    for s, parts in st.signs.items():
        cols = []
        for a in parts:
            m = len(a)
            off = rng.integers(0, m, B) if rng is not None else np.zeros(B, int)
            cols.append(a[(np.arange(m)[None, :] + off[:, None]) % m])
        out[s] = np.concatenate(cols, axis=1)
    return out

def chi2_blocks(V, M, nb=3):
    """V, M: B x n values (0/1) and validity; three consecutive blocks of floor(n/3), remainder in the last."""
    B, n = V.shape; w = n // nb
    edges = [0, w, 2 * w, n]
    o1 = np.stack([(V[:, edges[i]:edges[i + 1]] * M[:, edges[i]:edges[i + 1]]).sum(1) for i in range(nb)], 1).astype(float)
    nn = np.stack([M[:, edges[i]:edges[i + 1]].sum(1) for i in range(nb)], 1).astype(float)
    return chi2_from(o1, nn)

def chi2_from(o1, nn):
    T = nn.sum(1, keepdims=True); p = o1.sum(1, keepdims=True) / np.maximum(T, 1)
    e1 = nn * p; e0 = nn * (1 - p); o0 = nn - o1
    with np.errstate(divide="ignore", invalid="ignore"):
        c = np.where(e1 > 0, (o1 - e1) ** 2 / e1, 0) + np.where(e0 > 0, (o0 - e0) ** 2 / e0, 0)
    return c.sum(1)

def t3(st, Xb, idx, minlen=24, startfree=False):
    """Xb: B x N values (-1 missing); idx: dict sign -> B x n index arrays (or 1 x n broadcast)"""
    tot = np.zeros(Xb.shape[0]); used = []
    for s, I in idx.items():
        n = I.shape[1]
        if n < minlen: continue
        if I.shape[0] == 1: I = np.repeat(I, Xb.shape[0], 0)
        V = np.take_along_axis(Xb, I, axis=1); M = (V >= 0).astype(int); V = np.where(V >= 0, V, 0)
        if M.sum(1).min() < 6 or (V * M).sum(1).max() == 0 and False: pass
        if not startfree:
            tot += chi2_blocks(V, M)
        else:
            best = np.zeros(Xb.shape[0])
            for o in range(n):
                best = np.maximum(best, chi2_blocks(np.roll(V, -o, 1), np.roll(M, -o, 1)))
            tot += best
        used.append(s)
    return tot, used

def t2_sign_lag10(st, Xb, idx, k=10):
    num = np.zeros(Xb.shape[0]); den = 0
    for s, I in idx.items():
        if I.shape[1] < 2 * k + 1: continue
        if I.shape[0] == 1: I = np.repeat(I, Xb.shape[0], 0)
        V = np.take_along_axis(Xb, I, axis=1)
        a, b = V[:, :-k], V[:, k:]
        ok = (a >= 0) & (b >= 0)
        num += ((a == b) & ok).sum(1); den += ok[0].sum()
    return num / max(den, 1)

def t4(st, Xb):
    tot = np.zeros(Xb.shape[0])
    for pi in range(len(PANEL)):
        sel = np.where(st.panel_of == pi)[0]
        rings = sorted(set(st.ring_of[sel]))
        if len(rings) < 2: continue
        V = Xb[:, sel]; M = (V >= 0).astype(int); V = np.where(V >= 0, V, 0)
        o1 = np.stack([(V * M)[:, st.ring_of[sel] == r].sum(1) for r in rings], 1).astype(float)
        nn = np.stack([M[:, st.ring_of[sel] == r].sum(1) for r in rings], 1).astype(float)
        tot += chi2_from(o1, nn)
    return tot

def summ(obs, null, side):
    null = np.asarray(null, float); mu, sd = float(null.mean()), float(null.std())
    if side == "upper": p = (1 + (null >= obs - 1e-12).sum()) / (1 + len(null))
    elif side == "lower": p = (1 + (null <= obs + 1e-12).sum()) / (1 + len(null))
    else: p = (1 + (np.abs(null - mu) >= abs(obs - mu) - 1e-12).sum()) / (1 + len(null))
    return dict(obs=round(float(obs), 4), null_mean=round(mu, 4), null_sd=round(sd, 4), z=round((obs - mu) / sd, 2) if sd > 0 else None,
                ratio=round(obs / mu, 3) if mu else None, p=round(float(p), 5), side=side, n_null=len(null))

# ------------------------------------------------------------------ one battery on a value vector
def battery(st, X, rng, B, want=("T1", "T2l3", "T2l10r", "T2l10s", "T3a", "T3b", "T3free", "T4")):
    res = {}
    ring_groups = st.rings
    sign_groups = [np.concatenate(parts) for parts in st.signs.values()]
    panel_groups = [np.where(st.panel_of == i)[0] for i in range(len(PANEL))]
    Pr = perm_within(ring_groups, X, rng, B)
    X1 = X[None, :]
    if "T1" in want:
        res["T1"] = summ(t1_runs(st, X1)[0], t1_runs(st, Pr), "lower")
    if "T2l3" in want:
        o, den = t2_lag(st, X1, 3); n, _ = t2_lag(st, Pr, 3)
        res["T2l3"] = summ(o[0], n, "upper") if den else None
    if "T2l10r" in want:
        o, den = t2_lag(st, X1, 10)
        res["T2l10r"] = summ(o[0], t2_lag(st, Pr, 10)[0], "upper") if den else None
    idx0 = sign_index(st)
    if "T2l10s" in want or "T3a" in want or "T3free" in want:
        Ps = perm_within(sign_groups, X, rng, B)
    if "T2l10s" in want:
        res["T2l10s"] = summ(t2_sign_lag10(st, X1, idx0)[0], t2_sign_lag10(st, Ps, idx0), "upper")
    if "T3a" in want:
        o, used = t3(st, X1, idx0)
        res["T3a"] = summ(o[0], t3(st, Ps, idx0)[0], "upper"); res["T3_signs"] = used
    if "T3b" in want:
        o, _ = t3(st, X1, idx0)
        idxr = sign_index(st, rng=rng, B=B)
        res["T3b"] = summ(o[0], t3(st, np.repeat(X1, B, 0), idxr)[0], "upper")
    if "T3free" in want:
        Bf = min(B, 2000)
        o, _ = t3(st, X1, idx0, startfree=True)
        res["T3free"] = summ(o[0], t3(st, Ps[:Bf], idx0, startfree=True)[0], "upper")
    if "T4" in want:
        Pp = perm_within(panel_groups, X, rng, B)
        res["T4"] = summ(t4(st, X1)[0], t4(st, Pp), "upper")
    return res

# ------------------------------------------------------------------ sign-level tests
def sign_props(recs, a):
    out = {}
    for s in SIGNS:
        v = [r["bin"][a] for r in recs if r["sign"] == s and r["bin"][a] is not None]
        out[s] = (sum(v) / len(v)) if v else float("nan")
    return out

def t5(props):
    P = np.array([props[s] for s in SIGNS])
    res = {}
    for name, D in (("masculine", MASC), ("solar_half", SOLAR)):
        g = np.array([D[s] for s in SIGNS])
        obs = P[g].mean() - P[~g].mean()
        null = []
        for c in itertools.combinations(range(10), int(g.sum())):
            m = np.zeros(10, bool); m[list(c)] = True
            null.append(P[m].mean() - P[~m].mean())
        null = np.array(null)
        res[name] = dict(obs=round(float(obs), 4), p=round(float((np.abs(null) >= abs(obs) - 1e-12).mean()), 5), n_perm=len(null), side="two")
    el = [ELEMENT[s] for s in SIGNS]
    sizes = Counter(el); names = ["fire", "earth", "air", "water"]
    def bvar(groups):
        gm = P.mean()
        return sum(len(ix) * (P[list(ix)].mean() - gm) ** 2 for ix in groups)
    obs = bvar([[i for i, e in enumerate(el) if e == n] for n in names])
    null = []
    rest0 = set(range(10))
    for f in itertools.combinations(sorted(rest0), sizes["fire"]):
        r1 = rest0 - set(f)
        for e in itertools.combinations(sorted(r1), sizes["earth"]):
            r2 = r1 - set(e)
            for a in itertools.combinations(sorted(r2), sizes["air"]):
                w = r2 - set(a)
                null.append(bvar([f, e, a, tuple(w)]))
    null = np.array(null)
    res["element"] = dict(obs=round(float(obs), 5), p=round(float((null >= obs - 1e-12).mean()), 5), n_perm=len(null), side="upper",
                          by_element={n: round(float(np.mean([P[i] for i, e in enumerate(el) if e == n])), 3) for n in names})
    return res

def t6(props):
    P = np.array([props[s] for s in SIGNS])
    def rank(x): return np.argsort(np.argsort(x, kind="stable"), kind="stable").astype(float)
    # average ranks for ties
    from scipy.stats import rankdata
    rp = rankdata(P)
    o = np.arange(10, dtype=float)
    def rho(a, b):
        a = a - a.mean(); b = b - b.mean(); return float((a * b).sum() / math.sqrt((a * a).sum() * (b * b).sum()))
    obs = rho(o, rp)
    oc = o - o.mean(); cnt = 0; tot = 0; chunk = []
    rc = rp - rp.mean(); den = math.sqrt((rc ** 2).sum() * (oc ** 2).sum())
    def flush(ch):
        R = rc[np.array(ch, dtype=np.int8)]
        return int((np.abs((R * oc).sum(1) / den) >= abs(obs) - 1e-9).sum()), len(ch)
    for perm in itertools.permutations(range(10)):
        chunk.append(perm)
        if len(chunk) == 400000:
            a, b = flush(chunk); cnt += a; tot += b; chunk = []
    if chunk:
        a, b = flush(chunk); cnt += a; tot += b
    return dict(rho=round(obs, 4), p_two=round(cnt / tot, 5), n_perm=tot)

# ------------------------------------------------------------------ labels
def label_tests(recs, a, rng, B):
    rows = [(i, r) for i, r in enumerate(recs) if r["label"] and r["label"]["ok"] and r["bin"][a] is not None]
    if len(rows) < 20: return None
    panel = np.array([list(PANEL).index(r["panel"]) for _, r in rows])
    x = np.array([r["bin"][a] for _, r in rows])
    o = np.array([int(r["label"]["label"].startswith("o")) for _, r in rows])
    pref = [tuple(r["label"]["first_word_glyphs"][:2]) for _, r in rows]
    pid = {p: k for k, p in enumerate(sorted(set(pref)))}; pr = np.array([pid[p] for p in pref])
    groups = [np.where(panel == k)[0] for k in range(len(PANEL))]
    def mh(xv, ov):  # xv fixed, ov B x n
        ov = np.atleast_2d(ov); num = np.zeros(ov.shape[0]); den = np.zeros(ov.shape[0])
        for g in groups:
            if len(g) < 2: continue
            n = len(g); xa = xv[g][None, :]; oa = ov[:, g]
            A = ((xa == 1) & (oa == 1)).sum(1); Bc = ((xa == 1) & (oa == 0)).sum(1)
            C = ((xa == 0) & (oa == 1)).sum(1); D = ((xa == 0) & (oa == 0)).sum(1)
            num += A * D / n; den += Bc * C / n
        return np.log((num + 0.5) / (den + 0.5))
    def shared(xv, pv):
        pv = np.atleast_2d(pv); s_same = np.zeros(pv.shape[0]); n_same = 0; s_diff = np.zeros(pv.shape[0]); n_diff = 0
        for g in groups:
            if len(g) < 2: continue
            iu, ju = np.triu_indices(len(g), 1)
            same = xv[g][iu] == xv[g][ju]
            eq = pv[:, g][:, iu] == pv[:, g][:, ju]
            s_same += eq[:, same].sum(1); n_same += same.sum(); s_diff += eq[:, ~same].sum(1); n_diff += (~same).sum()
        return s_same / max(n_same, 1) - s_diff / max(n_diff, 1)
    def permlab(v):
        out = np.tile(v, (B, 1))
        for g in groups:
            if len(g) < 2: continue
            P = np.argsort(rng.random((B, len(g))), 1); out[:, g] = v[g][P]
        return out
    res = {}
    res["n"] = len(rows); res["o_rate_attr1"] = round(float(o[x == 1].mean()), 3) if (x == 1).any() else None
    res["o_rate_attr0"] = round(float(o[x == 0].mean()), 3) if (x == 0).any() else None
    res["T7a"] = summ(mh(x, o)[0], mh(x, permlab(o)), "two")
    res["T7b"] = summ(shared(x, pr)[0], shared(x, permlab(pr)), "two")
    # 30-seed summary of the own-shuffle (30 seeds x 1000 draws)
    seeds = []
    for sd in range(30):
        r2 = np.random.default_rng(6400 + sd)
        P = np.tile(o, (1000, 1))
        for g in groups:
            if len(g) < 2: continue
            P[:, g] = o[g][np.argsort(r2.random((1000, len(g))), 1)]
        seeds.append(float(mh(x, P).mean()))
    res["T7a_30seed_null_means"] = dict(mean=round(float(np.mean(seeds)), 4), sd=round(float(np.std(seeds)), 4))
    return res

def t7c(recs, rng, B=10000):
    by = defaultdict(list)
    for r in recs:
        if r["label"] and r["label"]["ok"]:
            w = r["label"]["label"].replace(".", "").replace(",", "")
            by[w].append(r)
    rec = {w: L for w, L in by.items() if len({r["panel"] for r in L}) >= 2}
    if not rec: return None
    ringkeys = sorted({(r["panel"], r["ring"]) for L in rec.values() for r in L})
    rk = {k: i for i, k in enumerate(ringkeys)}
    items = [(w, rk[(r["panel"], r["ring"])], r["pos"] / r["ring_n"]) for w, L in rec.items() for r in L]
    def spread(off):  # off: B x n_rings in fraction of a turn
        tot = 0
        for w in rec:
            ii = [(k, ph) for ww, k, ph in items if ww == w]
            ang = np.stack([2 * np.pi * (ph + off[:, k]) for k, ph in ii], 1)
            R = np.abs(np.exp(1j * ang).mean(1)); tot = tot + (1 - R)
        return tot / len(rec)
    obs = spread(np.zeros((1, len(ringkeys))))[0]
    null = spread(rng.random((B, len(ringkeys))))
    return dict(n_types=len(rec), types={w: [(r["panel"], r["ring"], r["pos"], r["ring_n"]) for r in L] for w, L in rec.items()},
                **summ(obs, null, "lower"))

# ------------------------------------------------------------------ controls
def plant_decan(st, X, p, d, rng):
    Y = X.copy()
    lo, hi = max(0.02, p - d / 2), min(0.98, p + d / 2)
    for s, parts in st.signs.items():
        seq = np.concatenate(parts); n = len(seq)
        start = rng.integers(0, n); blk = set(((start + np.arange(min(10, n))) % n).tolist())
        for j, i in enumerate(seq):
            if X[i] < 0: continue
            Y[i] = int(rng.random() < (hi if j in blk else lo))
    return Y

def plant_ring(st, X, p, d, rng):
    Y = X.copy(); lo, hi = max(0.02, p - d / 2), min(0.98, p + d / 2)
    for i in range(len(X)):
        if X[i] < 0: continue
        Y[i] = int(rng.random() < (hi if st.ring_of[i] == 0 else lo))
    return Y

def plant_lag3(st, X, p, d, rng):
    Y = X.copy(); lo, hi = max(0.02, p - d / 2), min(0.98, p + d / 2)
    for a in st.rings:
        for j, i in enumerate(a):
            if X[i] < 0: continue
            Y[i] = int(rng.random() < (hi if j % 3 == 0 else lo))
    return Y

def controls(st, recs, attrs, rng, reps=200, B=2000):
    from multiprocessing import Pool
    with Pool(min(7, len(attrs))) as pool:
        res = pool.starmap(control_one, [(a, k) for k, a in enumerate(attrs)])
    return dict(zip(attrs, res))

def control_one(a, k, reps=200, B=2000):
    recs = load(); st = Struct(recs); rng = np.random.default_rng(6402 + k)
    if True:
        X = vec(recs, a); p = float(X[X >= 0].mean())
        oa = {"rate": round(p, 3)}
        for d in (0.2, 0.4, 0.6):
            hits = Counter()
            for _ in range(reps):
                Y = plant_decan(st, X, p, d, rng)
                r = battery(st, Y, rng, B, want=("T1", "T2l10s", "T3a", "T3b", "T3free"))
                for k in ("T1", "T2l10s", "T3a", "T3b", "T3free"):
                    hits[k] += r[k]["p"] < 0.05
            oa[f"decan_d{d}"] = {k: hits[k] / reps for k in ("T1", "T2l10s", "T3a", "T3b", "T3free")}
        h = Counter()
        for _ in range(reps):
            Y = plant_lag3(st, X, p, 0.6, rng); r = battery(st, Y, rng, B, want=("T2l3",)); h["T2l3"] += r["T2l3"]["p"] < 0.05
            Y = plant_ring(st, X, p, 0.4, rng); r = battery(st, Y, rng, B, want=("T4",)); h["T4"] += r["T4"]["p"] < 0.05
        oa["lag3_d0.6_T2l3"] = h["T2l3"] / reps; oa["ring_d0.4_T4"] = h["T4"] / reps
        # negative: shuffled within ring (T4: within panel), 100 replicates
        fp = Counter(); nrep = 100
        for _ in range(nrep):
            Y = perm_within(st.rings, X, rng, 1)[0]
            r = battery(st, Y, rng, B, want=("T1", "T2l3", "T2l10s", "T3a", "T3b"))
            for k in ("T1", "T2l3", "T2l10s", "T3a", "T3b"): fp[k] += r[k]["p"] < 0.05
            Y = perm_within([np.where(st.panel_of == i)[0] for i in range(len(PANEL))], X, rng, 1)[0]
            r = battery(st, Y, rng, B, want=("T4",)); fp["T4"] += r["T4"]["p"] < 0.05
        oa["negative_fpr"] = {k: v / nrep for k, v in fp.items()}
        print("control", a, oa, flush=True)
        return oa

def holm(ps):
    items = sorted(ps.items(), key=lambda kv: kv[1]); m = len(items); out = {}; run = 0
    for k, (name, p) in enumerate(items):
        run = max(run, min(1.0, (m - k) * p)); out[name] = round(run, 5)
    return out

def main():
    recs = load(); st = Struct(recs)
    rng = np.random.default_rng(64)
    kap = json.load(open(OUT / "kappa.json"))
    kmap = dict(nude="clothing", tub="container", headwear="headwear", star_hand="starlink", hand_left="hand")
    desc = {}
    eligible = []
    for a in ATTRS:
        X = vec(recs, a); n1, n0 = int((X == 1).sum()), int((X == 0).sum())
        desc[a] = dict(n1=n1, n0=n0, missing=int((X < 0).sum()), kappa=(kap[kmap[a]]["kappa_bin"] if a in kmap else "automatic"),
                       by_sign={s: [int(((X == 1) & np.array([r["sign"] == s for r in recs])).sum()), int(((X >= 0) & np.array([r["sign"] == s for r in recs])).sum())] for s in SIGNS},
                       by_ring={rg: [int(((X == 1) & (st.ring_of == RING_ORDER[rg])).sum()), int(((X >= 0) & (st.ring_of == RING_ORDER[rg])).sum())] for rg in RING_ORDER})
        if n1 >= 10 and n0 >= 10: eligible.append(a)
    tests = {"eligible": eligible, "descriptive": desc, "position": {}, "sign": {}, "trend": {}, "labels": {}}
    fam = {}
    for a in eligible:
        X = vec(recs, a)
        r = battery(st, X, rng, NPERM)
        r["T1_rings_used"] = len(t1_rings_used(st, X))
        tests["position"][a] = r
        fam[f"{a}:T1"] = r["T1"]["p"]; fam[f"{a}:T2l3"] = r["T2l3"]["p"]
        fam[f"{a}:T2l10"] = (r["T2l10r"] or r["T2l10s"])["p"]
        fam[f"{a}:T3b"] = r["T3b"]["p"]; fam[f"{a}:T4"] = r["T4"]["p"]
        print(a, {k: (v["obs"], v["null_mean"], v["p"]) for k, v in r.items() if isinstance(v, dict)}, flush=True)
    for a in [x for x in CORE if x in eligible]:
        pr = sign_props(recs, a)
        t = t5(pr); tests["sign"][a] = dict(props={s: round(v, 3) for s, v in pr.items()}, **t)
        for k in ("masculine", "solar_half", "element"): fam[f"{a}:T5_{k}"] = t[k]["p"]
        lt = label_tests(recs, a, rng, NPERM); tests["labels"][a] = lt
        if lt:
            fam[f"{a}:T7a"] = lt["T7a"]["p"]; fam[f"{a}:T7b"] = lt["T7b"]["p"]
    for a in eligible:
        tests["trend"][a] = t6(sign_props(recs, a))
    tests["labels"]["T7c_recurring"] = t7c(recs, rng)
    tests["family"] = fam; tests["holm"] = holm(fam)
    # star colour sensitivity
    tests["star_fill_counts"] = {k: dict(Counter(r[k] for r in recs if r[k])) for k in ("star_fill", "star_fill05", "star_fill30")}
    json.dump(tests, open(OUT / "tests.json", "w"), indent=1)
    json.dump(recs, open(OUT / "figures.json", "w"), indent=1)
    print("holm", tests["holm"], flush=True)
    if "--no-controls" not in sys.argv:
        ctl = controls(st, recs, eligible, np.random.default_rng(6402))
        json.dump(ctl, open(OUT / "controls.json", "w"), indent=1)

if __name__ == "__main__":
    main()
