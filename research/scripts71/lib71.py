#!/usr/bin/env python3
"""Round 71 shared code (prereg scripts71/PREREG71_ZODIAC_STEP.md).

A "panel set" is {"labels": [12 lists of tokens], "rings": [12 lists of lines, each a list of
tokens]} in book order.  Tokens are dicts with at least w (word) and u (units).
Measures turn a panel set into 12 x 12 distance matrices; `test_matrix` computes the
change statistic (PERMANOVA pseudo-F) for every split and the T1-T4 p values.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, json, math, random, pathlib, itertools, collections
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts10"))
sys.path.insert(0, str(BASE / "scripts23"))
import lib10 as L  # noqa: E402

RES = BASE / "results71"
RES.mkdir(exist_ok=True)
VERSION = "10b"
SEED = 71
N_SCAN = 10000

PANELS = ["f70v2", "f70v1", "f71r", "f71v", "f72r1", "f72r2", "f72r3", "f72v3", "f72v2", "f72v1", "f73r", "f73v"]
SIGNS = ["Pisces", "Aries", "Aries", "Taurus", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius"]
NP = 12
CUT_MAIN, CUT_SEC = 5, 4
QUIRE_CUTS = [2, 10]
LEAF_CUTS = [2, 3, 4, 7, 10, 11]
# leaf sides as blocks of panel indices (0-based), in book order
BLOCKS = [[0, 1], [2], [3], [4, 5, 6], [7, 8, 9], [10], [11]]

MEASURES = ["M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8"]
MNAME = {"M1": "o-initial", "M2": "ot/ok-initial", "M3": "-y", "M4": "-dy", "M5": "word length",
         "M6": "glyph profile", "M7": "word-type distribution", "M8": "word-type set", "M9": "ring opener ot/ok"}
TESTS = [(s, m) for s in ("labels", "rings") for m in MEASURES] + [("rings", "M9")]


# ------------------------------------------------------------------ data
def load_voynich():
    toks = L.load_corpus("voynich_all", version=VERSION)
    return toks


def panel_set_from_tokens(toks):
    lab = {p: [] for p in PANELS}
    rng = {p: collections.OrderedDict() for p in PANELS}
    for t in toks:
        if t["pg"] not in lab:
            continue
        if t["lt"] == "label":
            lab[t["pg"]].append(t)
        elif t["lt"] == "circle":
            rng[t["pg"]].setdefault(t["ln"], []).append(t)
    return {"labels": [lab[p] for p in PANELS], "rings": [list(rng[p].values()) for p in PANELS]}


def skeleton(ps):
    return {"labels": [len(x) for x in ps["labels"]], "rings": [[len(l) for l in x] for x in ps["rings"]]}


def deal(words_lab, words_ring, sk):
    """Lay two word streams (lists of tokens) on a skeleton, consecutively."""
    out = {"labels": [], "rings": []}
    i = 0
    for n in sk["labels"]:
        out["labels"].append(words_lab[i:i + n]); i += n
    j = 0
    for lens in sk["rings"]:
        pl = []
        for n in lens:
            pl.append(words_ring[j:j + n]); j += n
        out["rings"].append(pl)
    return out


def flat_rings(ps):
    return [[t for line in pl for t in line] for pl in ps["rings"]]


def stream_panels(ps, stream):
    return ps["labels"] if stream == "labels" else flat_rings(ps)


# ------------------------------------------------------------------ measures
def _rate(panels, f):
    return np.array([np.mean([f(t) for t in p]) if p else np.nan for p in panels], float)


def scalar_values(ps, stream, m):
    P = stream_panels(ps, stream)
    if m == "M1":
        return _rate(P, lambda t: bool(t["u"]) and t["u"][0] == "o")
    if m == "M2":
        return _rate(P, lambda t: t["w"].startswith(("ot", "ok")))
    if m == "M3":
        return _rate(P, lambda t: t["w"].endswith("y"))
    if m == "M4":
        return _rate(P, lambda t: t["w"].endswith("dy"))
    if m == "M5":
        return _rate(P, lambda t: len(t["u"]))
    if m == "M9":
        vals = []
        for pl in ps["rings"]:
            ops = [line[0]["w"].startswith(("ot", "ok")) for line in pl if len(line) >= 5]
            vals.append(np.mean(ops) if ops else np.nan)
        return np.array(vals, float)
    raise ValueError(m)


def _js(a, b):
    keys = set(a) | set(b)
    na, nb = sum(a.values()), sum(b.values())
    p = np.array([a.get(k, 0) / na for k in keys]); q = np.array([b.get(k, 0) / nb for k in keys])
    mm = 0.5 * (p + q)
    with np.errstate(divide="ignore", invalid="ignore"):
        kl = lambda x: np.nansum(np.where(x > 0, x * np.log2(x / mm), 0.0))
        d = 0.5 * kl(p) + 0.5 * kl(q)
    return math.sqrt(max(d, 0.0))


def glyph_profile(panel):
    c = collections.Counter()
    for t in panel:
        u = list(t["u"])
        for g in u:
            c["1" + g] += 1
        s = ["#"] + u + ["#"]
        for a, b in zip(s, s[1:]):
            c["2" + a + " " + b] += 1
    return c


def dist_matrix(ps, stream, m):
    if m in ("M1", "M2", "M3", "M4", "M5", "M9"):
        v = scalar_values(ps, stream, m)
        if np.isnan(v).any():  # a panel with no ring of >= 5 words: give it the mean
            v = np.where(np.isnan(v), np.nanmean(v), v)
        return np.abs(v[:, None] - v[None, :]), v
    P = stream_panels(ps, stream)
    D = np.zeros((NP, NP))
    if m == "M6":
        prof = [glyph_profile(p) for p in P]
        for i in range(NP):
            for j in range(i + 1, NP):
                D[i, j] = D[j, i] = _js(prof[i], prof[j])
    elif m == "M7":
        prof = [collections.Counter(t["w"] for t in p) for p in P]
        for i in range(NP):
            for j in range(i + 1, NP):
                D[i, j] = D[j, i] = _js(prof[i], prof[j])
    elif m == "M8":
        S = [set(t["w"] for t in p) for p in P]
        for i in range(NP):
            for j in range(i + 1, NP):
                u = S[i] | S[j]
                D[i, j] = D[j, i] = 1 - len(S[i] & S[j]) / len(u) if u else 0.0
    else:
        raise ValueError(m)
    return D, None


def all_matrices(ps):
    return {(s, m): dist_matrix(ps, s, m)[0] for s, m in TESTS}


# ------------------------------------------------------------------ split machinery
def _masks(n):
    M = ((np.arange(2 ** n)[:, None] >> np.arange(n)[None, :]) & 1).astype(float)
    return M


MASK12 = _masks(NP)
SIZE12 = MASK12.sum(1).astype(int)


def mask_of(idx):
    return int(sum(1 << i for i in idx))


def F_all(D, M=MASK12):
    """pseudo-F for every subset (as left set A).  Entries with |A| in {0, n} are nan."""
    n = D.shape[0]
    D2 = D ** 2
    sst = D2.sum() / 2 / n
    wa = 0.5 * np.einsum("si,ij,sj->s", M, D2, M)
    Mb = 1 - M
    wb = 0.5 * np.einsum("si,ij,sj->s", Mb, D2, Mb)
    na = M.sum(1); nb = n - na
    with np.errstate(divide="ignore", invalid="ignore"):
        ssw = np.where(na > 0, wa / np.maximum(na, 1), 0) + np.where(nb > 0, wb / np.maximum(nb, 1), 0)
        F = (sst - ssw) / (ssw / (n - 2))
    F = np.where((na == 0) | (nb == 0), np.nan, F)
    F = np.where(np.isfinite(F) | np.isnan(F), F, 1e12)
    F = np.where((ssw <= 1e-15) & (na > 0) & (nb > 0), 1e12, F)
    return F


PREFIX = [mask_of(range(k)) for k in range(1, NP)]  # cut k -> mask of panels 0..k-1
T2_SETS = {k: np.array([mask_of(c) for c in itertools.combinations(range(NP), k)]) for k in (CUT_SEC, CUT_MAIN)}


def _block_sets(k):
    out = []
    for order in itertools.permutations(range(len(BLOCKS))):
        seq = [p for b in order for p in BLOCKS[b]]
        out.append(mask_of(seq[:k]))
    return np.array(out)


T3_SETS = {k: _block_sets(k) for k in (CUT_SEC, CUT_MAIN)}
_rng = np.random.default_rng(SEED)
_perms = np.array([_rng.permutation(NP) for _ in range(N_SCAN)])
SCAN_SETS = np.array([[mask_of(p[:k]) for k in range(1, NP)] for p in _perms])  # N_SCAN x 11


def test_matrix(D, observed_order=None):
    """observed_order: optional permutation of panels (negative control 1); default book order."""
    F = F_all(D)
    if observed_order is None:
        pref = PREFIX
    else:
        pref = [mask_of(observed_order[:k]) for k in range(1, NP)]
    Fc = np.array([F[m] for m in pref])
    out = {"F_cuts": [float(x) for x in Fc]}
    for k, tag in ((CUT_MAIN, "5"), (CUT_SEC, "4")):
        f = Fc[k - 1]
        out["rank" + tag] = int((Fc >= f - 1e-12).sum())
        out["p_rank" + tag] = out["rank" + tag] / 11
        out["p_T2_" + tag] = float((F[T2_SETS[k]] >= f - 1e-12).mean())
        out["p_T3_" + tag] = float((F[T3_SETS[k]] >= f - 1e-12).mean())
    S = Fc.max()
    null = F[SCAN_SETS].max(1)
    out["scan_S"] = float(S)
    out["argmax"] = int(Fc.argmax() + 1)
    out["p_T4"] = float(((null >= S - 1e-12).sum() + 1) / (len(null) + 1))
    return out


def run_all(ps, observed_order=None):
    return {f"{s}:{m}": test_matrix(D, observed_order) for (s, m), D in all_matrices(ps).items()}


def holm(pdict):
    items = sorted(pdict.items(), key=lambda kv: kv[1])
    n = len(items); out = {}; run = 0.0
    for i, (k, p) in enumerate(items):
        run = max(run, min(1.0, (n - i) * p))
        out[k] = run
    return out


# ------------------------------------------------------------------ sign level (secondary)
SIGN_UNITS = [[0], [1, 2], [3, 4], [5], [6], [7], [8], [9], [10], [11]]
MASK10 = _masks(10)
SIGN_SETS3 = np.array([mask_of(c) for c in itertools.combinations(range(10), 3)])


def sign_pool(ps):
    return {"labels": [[t for i in u for t in ps["labels"][i]] for u in SIGN_UNITS],
            "rings": [[line for i in u for line in ps["rings"][i]] for u in SIGN_UNITS]}


def sign_test(ps):
    sp = sign_pool(ps)
    global NP
    out = {}
    NP_old = NP
    NP = 10
    try:
        for s, m in TESTS:
            D, _ = dist_matrix(sp, s, m)
            F = F_all(D, MASK10)
            f = F[mask_of(range(3))]
            out[f"{s}:{m}"] = {"F": float(f), "p_exact": float((F[SIGN_SETS3] >= f - 1e-12).mean())}
    finally:
        NP = NP_old
    return out


def dump(obj, name):
    with open(RES / name, "w") as f:
        json.dump(obj, f, indent=1)
