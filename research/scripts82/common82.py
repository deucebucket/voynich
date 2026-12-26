#!/usr/bin/env python3
"""Round 82 shared code (prereg scripts82/PREREG82_LINE_COUPLING.md, issue #324).

Texts reuse round 80's builders (common80.build_all, 801_lag.make_rp).  New here:
  * gsc3 copy generator with the pointer re-drawn per line and a settable copy rate (make_gsc3rp);
  * topic-drift simulation on the Voynich skeleton (make_drift);
  * planted copies on real Voynich (plant_slot / plant_any / plant_span / plant_dir);
  * measure(lines): M1 slot alignment, M2 copy direction + chains, M3 spans, M4 paragraph boundary,
    M6 drift-detrended lag 1, all against the round-80 position-stratified line permutation within
    page (or bifolium), plus the page-flip null for direction.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, math, random, pathlib, collections, inspect, importlib.util, re
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE / "scripts80"))
import common80 as C  # noqa: E402

RES = BASE / "results82"
RES.mkdir(exist_ok=True)
N_NULL = 200
N_FLIP = 10000
SEED = 8200
RATES = [0.05, 0.10, 0.20, 0.35, 0.70]
SIGMAS = [0.10, 0.20, 0.40]
jdump = C.jdump


def _lag80():
    spec = importlib.util.spec_from_file_location("lag80", BASE / "scripts80" / "801_lag.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ------------------------------------------------------------------ generators / sims

def make_gsc3rp(rate, seed=0):
    """Round-53 gsc3 base, grille pointer re-drawn at each line start (round-80 D1), copy prob = rate."""
    import sim53
    if not hasattr(sim53, "generate_rpk"):
        src = inspect.getsource(sim53.generate).replace("def generate(", "def generate_rpk(")
        anchor = '        src = [w for ln in page_lines[-3:] for w in ln] if base == "gsc3" else None\n'
        assert anchor in src
        src = src.replace(anchor, anchor + "        for _k in list(ptr):\n            ptr[_k] = rng.randrange(R_GRILLE)\n")
        old = "rng.random() < 0.30 or not pool"
        assert old in src
        src = src.replace(old, "rng.random() < _KEEP or not pool")
        exec(compile(src, "sim53_rpk", "exec"), sim53.__dict__)
    sim53.__dict__["_KEEP"] = 1.0 - rate
    fit = sim53.load_fit()
    _, base, rules, pbase = sim53.SETTINGS[sim53.INDEX["LG_gsc3"]]
    toks = sim53.generate_rpk(sim53.gen_seed("LG_gsc3", seed) + 7, base, rules, fit["tables"],
                              sim53.params_for(pbase, fit))
    return C.add_bifolia(C.lines_from_tokens(toks), C.voynich_bifolia())


def make_drift(voy, sigma, seed=8201):
    rng = np.random.default_rng(seed + int(sigma * 1000))
    out = []
    byp = collections.OrderedDict()
    for l in voy:
        byp.setdefault(l["pg"], []).append(l)
    for pg, ls in byp.items():
        toks = [tuple(w) for l in ls for w in l["words"]]
        types = sorted(set(toks))
        u = dict(zip(types, rng.random(len(types))))
        tu = np.array([u[t] for t in toks])
        n = len(ls)
        for i, l in enumerate(ls):
            x = (i + 0.5) / n
            w = np.exp(-(tu - x) ** 2 / (2 * sigma ** 2)) + 1e-12
            k = len(l["words"])
            pick = rng.choice(len(toks), size=k, replace=True, p=w / w.sum())
            out.append(dict(l, words=[list(toks[j]) for j in pick]))
    return out


def _pairs_within(lines):
    out = []
    for i in range(len(lines) - 1):
        a, b = lines[i], lines[i + 1]
        if a["pg"] == b["pg"] and a["par"] == b["par"]:
            out.append(i)
    return out


def plant(voy, kind, seed=8202, p=0.15):
    import sim37
    rng = random.Random(seed + {"slot": 0, "any": 1, "span": 2, "dir": 3}[kind])
    out = [dict(l, words=[list(w) for w in l["words"]]) for l in voy]
    for i in _pairs_within(out):
        a, b = out[i]["words"], out[i + 1]["words"]
        if rng.random() >= p or not a or not b:
            continue
        if kind == "span":
            if len(a) < 3 or len(b) < 3:
                continue
            j = rng.randrange(len(a) - 1)
            t = rng.randrange(len(b) - 1)
            b[t], b[t + 1] = list(a[j]), list(a[j + 1])
            continue
        j = rng.randrange(len(a))
        if kind == "slot":
            t = 0 if len(a) == 1 else int(round(j * (len(b) - 1) / (len(a) - 1)))
            b[t] = list(a[j])
        elif kind == "any":
            b[rng.randrange(len(b))] = list(a[j])
        else:
            w = list(a[j])
            for _ in range(10):
                w2 = sim37.edit(rng, list(a[j]))
                if w2 and w2 != w:
                    w = w2
                    break
            b[rng.randrange(len(b))] = w
    return out


def build_texts():
    T80 = C.build_all()
    lag80 = _lag80()
    vb = C.voynich_bifolia()
    T = collections.OrderedDict()
    voy = T80["voynich"][1]
    T["voynich"] = ("voynich", voy)
    for n in ("inventories", "accounts", "price_lists", "litany", "herbal_entries"):
        T[n] = ("entries", T80[n][1])
    for n in ("bede", "pliny", "herbarium"):
        T[n] = ("prose", T80[n][1])
    T["tang"] = ("verse", T80["tang"][1])
    for r in RATES:
        T[f"gsc3rp_r{int(round(r * 100)):02d}"] = ("copy", make_gsc3rp(r))
    T["timm"] = ("copy", T80["timm"][1])
    T["LG_gscL_rp_s0"] = ("flatgen", C.add_bifolia(C.lines_from_tokens(lag80.make_rp("LG_gscL", 0)), vb))
    for s in SIGMAS:
        T[f"drift_s{int(round(s * 100)):02d}"] = ("drift", make_drift(voy, s))
    T["shuffled"] = ("negative", T80["shuffled"][1])
    for k in ("slot", "any", "span", "dir"):
        T[f"plant_{k}"] = ("planted", plant(voy, k))
    return T


REAL_PARAGRAPHS = {"voynich", "herbal_entries", "herbarium", "tang", "bede", "timm", "shuffled", "LG_gscL_rp_s0"}


def real_paragraphs(name):
    return (name in REAL_PARAGRAPHS or name.startswith(("gsc3rp", "drift", "plant", "voynich")))


# ------------------------------------------------------------------ word relations

_KEYS = {}


def keys(w):
    k = _KEYS.get(w)
    if k is None:
        S = frozenset(w[:i] + ("\x00",) + w[i + 1:] for i in range(len(w)))
        D = frozenset(w[:i] + w[i + 1:] for i in range(len(w)))
        k = _KEYS[w] = (S, D)
    return k


def ed1(a, b):
    if a == b:
        return False
    la, lb = len(a), len(b)
    if la == lb:
        return not keys(a)[0].isdisjoint(keys(b)[0])
    if la == lb + 1:
        return b in keys(a)[1]
    if lb == la + 1:
        return a in keys(b)[1]
    return False


class Line:
    __slots__ = ("w", "L", "rel", "first", "nst", "inter", "big", "tri", "n")

    def __init__(self, words, stop):
        w = [tuple(x) for x in words]
        self.w = w
        self.L = len(w)
        self.rel = [(j / (self.L - 1) if self.L > 1 else 0.0) for j in range(self.L)]
        first = {}
        for j, t in enumerate(w):
            if t not in stop and t not in first:
                first[t] = j
        self.first = first                       # non-stop type -> first index
        self.nst = list(first)                   # non-stop types
        self.inter = frozenset(t for t in w[1:-1] if t not in stop) if self.L >= 3 else frozenset()
        self.big = [(w[j], w[j + 1]) for j in range(self.L - 1)]
        self.tri = frozenset((w[j], w[j + 1], w[j + 2]) for j in range(self.L - 2))
        self.n = self.L


NF = 14
(F_XC, F_XD, F_XE, F_XF, F_EC, F_ED, F_OC, F_OT, F_SX, F_SF, F_S3, F_LEX, F_ED1, F_ONE) = range(NF)


def pair_feats(A, B, lf):
    f = [0.0] * NF
    # exact shared non-stop types
    sh = [t for t in A.first if t in B.first]
    f[F_XC] = len(sh)
    if sh:
        for t in sh:
            ja, jb = A.first[t], B.first[t]
            f[F_XD] += abs(A.rel[ja] - B.rel[jb])
            if (ja == 0 and jb == 0) or (ja == A.L - 1 and jb == B.L - 1):
                f[F_XE] += 1
            f[F_XF] += lf[t]
        if len(sh) >= 2:
            pa = [A.first[t] for t in sh]
            pb = [B.first[t] for t in sh]
            for i in range(len(sh)):
                for j in range(i + 1, len(sh)):
                    f[F_OT] += 1
                    if (pa[i] - pa[j]) * (pb[i] - pb[j]) > 0:
                        f[F_OC] += 1
    # one-edit type pairs (non-stop)
    for ta in A.nst:
        for tb in B.nst:
            if ed1(ta, tb):
                f[F_EC] += 1
                f[F_ED] += abs(A.rel[A.first[ta]] - B.rel[B.first[tb]])
    # spans
    if A.L >= 2 and B.L >= 2:
        sa = set(A.big)
        f[F_SX] = len(sa & set(B.big))
        for (a1, a2) in A.big:
            for (b1, b2) in B.big:
                e1 = a1 == b1
                e2 = a2 == b2
                if e1 and e2:
                    continue
                if (e1 or ed1(a1, b1)) and (e2 or ed1(a2, b2)):
                    f[F_SF] += 1
        f[F_S3] = len(A.tri & B.tri)
    # round-80 LEX / ED1 (interior, stop list)
    if A.inter and B.inter:
        f[F_LEX] = len(A.inter & B.inter)
        e = 0
        for ta in A.inter:
            for tb in B.inter:
                if ed1(ta, tb):
                    e += 1
        f[F_ED1] = e
    f[F_ONE] = 1.0
    return f


# ------------------------------------------------------------------ blocks and pair sets

def prepare(lines, block="pg"):
    stop = C.stoplist(lines)
    freq = collections.Counter(tuple(w) for l in lines for w in l["words"])
    lf = {t: math.log10(c) for t, c in freq.items()}
    feats = [Line(l["words"], stop) for l in lines]
    cls = C.pos_class(lines)
    blocks = collections.OrderedDict()
    for i, l in enumerate(lines):
        blocks.setdefault(l[block], []).append(i)
    prep = []
    for bk, idx in blocks.items():
        n = len(idx)
        if n < 2:
            continue
        M = np.zeros((NF, n, n))
        for a in range(n):
            fa = feats[idx[a]]
            for b in range(a + 1, n):
                v = pair_feats(fa, feats[idx[b]], lf)
                M[:, a, b] = v
                M[:, b, a] = v
        # chain tensor: T[b, a, c] = sum over non-stop types w of line b of m(a, w) m(c, w)
        W = np.zeros((n, n), dtype=object)
        CH = np.zeros((n, n, n))
        for b in range(n):
            tb = feats[idx[b]].nst
            if not tb:
                continue
            Wb = np.zeros((len(tb), n))
            for a in range(n):
                if a == b:
                    continue
                na = feats[idx[a]].nst
                for k, w in enumerate(tb):
                    Wb[k, a] = sum(1 for v in na if ed1(w, v))
            CH[b] = Wb.T @ Wb
        pos = {g: j for j, g in enumerate(idx)}
        L = [lines[g] for g in idx]
        # pair sets (local indices)
        lag1, across, trip, quad, win = [], [], [], [], []
        for j in range(n - 1):
            g = idx[j]
            if idx[j + 1] != g + 1:
                continue  # not consecutive in the text (block may span pages)
            a, b = L[j], L[j + 1]
            if a["pg"] != b["pg"]:
                continue
            if a["par"] == b["par"]:
                lag1.append((j, j + 1))
                if j + 2 < n and idx[j + 2] == g + 2 and L[j + 2]["pg"] == a["pg"] and L[j + 2]["par"] == a["par"]:
                    trip.append((j, j + 1, j + 2))
            else:
                across.append((j, j + 1))
        # page-consecutive lines for DT / DTW
        for j in range(n - 1):
            same = lambda x, y: (0 <= x < n and 0 <= y < n and idx[y] - idx[x] == y - x and L[x]["pg"] == L[y]["pg"])
            if not same(j, j + 1):
                continue
            if same(j - 1, j + 2):
                quad.append((j - 1, j, j + 1, j + 2))
            ms = [m for m in (j - 3, j - 2, j + 2, j + 3) if (same(m, j) if m < j else same(j, m))]
            if ms:
                win.append((j, j + 1, ms))
        prep.append({"key": bk, "idx": idx, "M": M, "CH": CH, "cls": np.array([cls[g] for g in idx]),
                     "lag1": lag1, "across": across, "trip": trip, "quad": quad, "win": win})
    return prep, freq, stop


def perms(c, n_null, rng):
    n = len(c)
    P = np.tile(np.arange(n), (n_null + 1, 1))
    for g in range(4):
        gi = np.where(c == g)[0]
        if len(gi) > 1:
            P[1:, gi] = gi[rng.permuted(np.tile(np.arange(len(gi)), (n_null, 1)), axis=1)]
    return P  # row 0 = identity (observed)


SUMKEYS = (["lag1_" + str(i) for i in range(NF)] + ["across_" + str(i) for i in range(NF)]
           + ["chain", "ntrip", "dt_lex", "dt_ed1", "nquad", "dtw_lex", "dtw_ed1", "nwin"])


def block_sums(b, P):
    """Returns dict key -> array (S+1,) of sums; row 0 observed."""
    M, out = b["M"], {}
    S1 = P.shape[0]
    for nm in ("lag1", "across"):
        pr = b[nm]
        if pr:
            A = np.array([p[0] for p in pr]); B = np.array([p[1] for p in pr])
            v = M[:, P[:, A], P[:, B]].sum(2)  # NF x S1
        else:
            v = np.zeros((NF, S1))
        for i in range(NF):
            out[f"{nm}_{i}"] = v[i]
    if b["trip"]:
        t = np.array(b["trip"])
        out["chain"] = b["CH"][P[:, t[:, 1]], P[:, t[:, 0]], P[:, t[:, 2]]].sum(1)
    else:
        out["chain"] = np.zeros(S1)
    out["ntrip"] = np.full(S1, len(b["trip"]), float)
    for fi, nm in ((F_LEX, "lex"), (F_ED1, "ed1")):
        Mf = M[fi]
        if b["quad"]:
            q = np.array(b["quad"])
            a, n0, n1, n2 = (P[:, q[:, k]] for k in range(4))
            out[f"dt_{nm}"] = (Mf[n0, n1] - 0.5 * (Mf[a, n1] + Mf[n0, n2])).sum(1)
        else:
            out[f"dt_{nm}"] = np.zeros(S1)
        tot = np.zeros(S1)
        for (j, j1, ms) in b["win"]:
            pj, pj1 = P[:, j], P[:, j1]
            base = np.mean([Mf[pj, P[:, m]] for m in ms], axis=0)
            tot += Mf[pj, pj1] - base
        out[f"dtw_{nm}"] = tot
    out["nquad"] = np.full(S1, len(b["quad"]), float)
    out["nwin"] = np.full(S1, len(b["win"]), float)
    return out


def direction_counts(lines, freq, stop):
    """Per page: (later rarer, earlier rarer, later hapax, earlier hapax) over one-edit pairs at lag 1."""
    byp = collections.OrderedDict()
    for i in range(len(lines) - 1):
        a, b = lines[i], lines[i + 1]
        if a["pg"] != b["pg"] or a["par"] != b["par"]:
            continue
        ta = {tuple(w) for w in a["words"]} - stop
        tb = {tuple(w) for w in b["words"]} - stop
        r = byp.setdefault(a["pg"], [0, 0, 0, 0])
        for x in ta:
            for y in tb:
                if ed1(x, y):
                    fx, fy = freq[x], freq[y]
                    if fy < fx:
                        r[0] += 1
                    elif fx < fy:
                        r[1] += 1
                    r[2] += fy == 1
                    r[3] += fx == 1
    return byp


def flip_test(counts, n=N_FLIP, seed=SEED + 1, group=None):
    """counts: dict page -> [L, E, HL, HE]; group: optional dict page -> group key (bifolium flip)."""
    pages = list(counts)
    if group:
        g = collections.OrderedDict()
        for p in pages:
            k = group.get(p, p)
            r = g.setdefault(k, [0, 0, 0, 0])
            for i in range(4):
                r[i] += counts[p][i]
        counts, pages = g, list(g)
    Lc = np.array([counts[p][0] for p in pages], float)
    Ec = np.array([counts[p][1] for p in pages], float)
    H1 = np.array([counts[p][2] for p in pages], float)
    H0 = np.array([counts[p][3] for p in pages], float)
    tot = Lc.sum() + Ec.sum()
    npairs = None
    rng = np.random.default_rng(seed)
    s = rng.integers(0, 2, size=(n, len(pages))).astype(bool)
    dl = np.where(s, Ec, Lc).sum(1) / tot if tot else np.zeros(n)
    obs = Lc.sum() / tot if tot else float("nan")
    sd = dl.std(ddof=1)
    z = (obs - dl.mean()) / sd if sd > 0 else 0.0
    p = (1 + (np.abs(dl - 0.5) >= abs(obs - 0.5) - 1e-12).sum()) / (n + 1)
    hn = H1.sum() + H0.sum()
    return {"DIR": obs, "n_unequal": int(tot), "flip_mean": float(dl.mean()), "flip_sd": float(sd), "z": float(z),
            "p_two": float(p), "later_rarer": int(Lc.sum()), "earlier_rarer": int(Ec.sum()),
            "HAPAX": float((H1.sum() - H0.sum()) / max(1, (H1.sum() + H0.sum()))) if hn else 0.0,
            "later_hapax": int(H1.sum()), "earlier_hapax": int(H0.sum())}


def zstat(obs, null):
    mu, sd = float(np.mean(null)), float(np.std(null, ddof=1))
    return {"obs": float(obs), "null": mu, "sd": sd, "z": (float(obs) - mu) / sd if sd > 0 else 0.0,
            "ratio": float(obs) / mu if mu else None}


def norm_p2(z):
    return math.erfc(abs(z) / math.sqrt(2))


def measure(lines, block="pg", n_null=N_NULL, seed=SEED, extra_pairs=None, flip_group=None, boot=True):
    """All round-82 statistics for one text.  extra_pairs: dict name -> set of (global i, global i+1)."""
    prep, freq, stop = prepare(lines, block)
    rng = np.random.default_rng(seed)
    tot = collections.defaultdict(lambda: np.zeros(n_null + 1))
    perblock = []
    extra = {k: np.zeros((2, n_null + 1)) for k in (extra_pairs or {})}
    extra_n = {k: 0 for k in (extra_pairs or {})}
    for b in prep:
        P = perms(b["cls"], n_null, rng)
        s = block_sums(b, P)
        for k, v in s.items():
            tot[k] += v
        perblock.append({k: (s[k][0], s[k][1:].mean()) for k in
                         (f"lag1_{F_XC}", f"lag1_{F_XD}", f"lag1_{F_ONE}")})
        if extra_pairs:
            g2l = {g: j for j, g in enumerate(b["idx"])}
            for k, S_ in extra_pairs.items():
                pr = [(g2l[i], g2l[j]) for i, j in S_ if i in g2l and j in g2l]
                if pr:
                    A = np.array([p[0] for p in pr]); B_ = np.array([p[1] for p in pr])
                    extra[k][0] += b["M"][F_LEX][P[:, A], P[:, B_]].sum(1)
                    extra[k][1] += b["M"][F_ED1][P[:, A], P[:, B_]].sum(1)
                    extra_n[k] += len(pr)
    T = tot
    res = {"n_lines": len(lines), "n_lag1": int(T[f"lag1_{F_ONE}"][0]), "n_across": int(T[f"across_{F_ONE}"][0]),
           "n_trip": int(T["ntrip"][0]), "n_quad": int(T["nquad"][0]), "n_win": int(T["nwin"][0])}
    np1 = T[f"lag1_{F_ONE}"]

    def ratio(a, b):
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where(b > 0, a / np.where(b > 0, b, 1), np.nan)
    st = {}
    xc = T[f"lag1_{F_XC}"]
    for nm, num, den in (("DPOS_x", T[f"lag1_{F_XD}"], xc), ("EDGE_x", T[f"lag1_{F_XE}"], xc),
                         ("FREQ", T[f"lag1_{F_XF}"], xc), ("DPOS_e", T[f"lag1_{F_ED}"], T[f"lag1_{F_EC}"]),
                         ("ORDER", T[f"lag1_{F_OC}"], T[f"lag1_{F_OT}"])):
        r = ratio(num, den)
        st[nm] = zstat(r[0], r[1:][np.isfinite(r[1:])])
    for nm, f in (("SHARE_x", F_XC), ("SHARE_e", F_EC), ("SPAN_x", F_SX), ("SPAN_f", F_SF), ("SPAN_3", F_S3),
                  ("LEX_L1", F_LEX), ("ED1_L1", F_ED1)):
        r = T[f"lag1_{f}"] / np.maximum(np1, 1)
        st[nm] = zstat(r[0], r[1:])
    st["SPAN_3"]["count"] = int(T[f"lag1_{F_S3}"][0])
    st["CHAIN"] = zstat(T["chain"][0] / max(1, T["ntrip"][0]), T["chain"][1:] / max(1, T["ntrip"][0]))
    for nm in ("lex", "ed1"):
        st[f"DT_{nm.upper()}"] = zstat(T[f"dt_{nm}"][0] / max(1, T["nquad"][0]), T[f"dt_{nm}"][1:] / max(1, T["nquad"][0]))
        st[f"DTW_{nm.upper()}"] = zstat(T[f"dtw_{nm}"][0] / max(1, T["nwin"][0]), T[f"dtw_{nm}"][1:] / max(1, T["nwin"][0]))
    # excess alignment of shared words (count-weighted) + page bootstrap
    oc, nc = xc[0], xc[1:].mean()
    od, nd = T[f"lag1_{F_XD}"][0], T[f"lag1_{F_XD}"][1:].mean()
    st["DPOS_x_excess"] = {"value": float((od - nd) / (oc - nc)) if oc - nc > 0 else None,
                           "excess_shared": float(oc - nc), "null_dpos": float(nd / nc) if nc else None}
    if boot and perblock:
        brng = np.random.default_rng(seed + 2)
        arr = np.array([[pb[f"lag1_{F_XC}"][0], pb[f"lag1_{F_XC}"][1], pb[f"lag1_{F_XD}"][0], pb[f"lag1_{F_XD}"][1]]
                        for pb in perblock])
        vals = []
        for _ in range(1000):
            s_ = arr[brng.integers(0, len(arr), len(arr))].sum(0)
            if s_[0] - s_[1] > 0:
                vals.append((s_[2] - s_[3]) / (s_[0] - s_[1]))
        if vals:
            st["DPOS_x_excess"]["ci95"] = [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]
    # paragraph boundary
    for fi, nm in ((F_LEX, "LEX"), (F_ED1, "ED1")):
        w = T[f"lag1_{fi}"] / np.maximum(np1, 1)
        a = T[f"across_{fi}"] / np.maximum(T[f"across_{F_ONE}"], 1)
        mw, ma = w[1:].mean(), a[1:].mean()
        if mw > 0 and ma > 0 and T[f"across_{F_ONE}"][0] > 0:
            d = (w / mw) - (a / ma)
            st[f"PARDROP_{nm}"] = zstat(d[0], d[1:])
            st[f"PARDROP_{nm}"].update({"within_ratio": float(w[0] / mw), "across_ratio": float(a[0] / ma),
                                        "across_z": zstat(a[0], a[1:])["z"], "within_z": zstat(w[0], w[1:])["z"]})
    res["stats"] = st
    # direction (flip null)
    dc = direction_counts(lines, freq, stop)
    res["DIR"] = flip_test(dc)
    if flip_group:
        res["DIR_bif"] = flip_test(dc, group=flip_group)
    if extra_pairs:
        res["extra"] = {}
        for k in extra_pairs:
            n_ = max(1, extra_n[k])
            res["extra"][k] = {"n_pairs": extra_n[k], "LEX": zstat(extra[k][0][0] / n_, extra[k][0][1:] / n_),
                               "ED1": zstat(extra[k][1][0] / n_, extra[k][1][1:] / n_)}
    return res


# ------------------------------------------------------------------ drawing interruptions (Voynich)

def zl_interrupted():
    """Corpus line ids ('f1v:1') whose ZL3b-n line carries a <-> (in-line drawing interruption)."""
    f = BASE / "ledger" / "sources" / "voynich_nu_transliterations" / "ZL3b-n.txt"
    out = set()
    for row in open(f, encoding="utf-8", errors="replace"):
        m = re.match(r"<(f[^.>]+)\.(\d+),[^>]*>\s*(.*)", row)
        if m and "<->" in m.group(3):
            out.add(f"{m.group(1)}:{m.group(2)}")
    return out


VERTICAL_GAPS_R69 = [("f76v:35", "f76v:36"), ("f84r:36", "f84r:37"), ("f84v:45", "f84v:46")]


def voy_line_meta():
    """(ln, loc) per Voynich paragraph line, in common80.lines_from_tokens order."""
    import lib10 as L
    meta = collections.OrderedDict()
    for t in L.load_corpus("voynich_running", version="10b"):
        if t.get("lt", "paragraph") != "paragraph" or not t.get("u"):
            continue
        meta.setdefault(t["ln"], t.get("loc", ""))
    return list(meta.items())


def drawing_pairs(voy):
    meta = voy_line_meta()
    assert len(meta) == len(voy)
    ln = [m[0] for m in meta]
    locs = [m[1] for m in meta]
    pos = {x: i for i, x in enumerate(ln) if x}
    lag1 = set((i, i + 1) for i in _pairs_within(voy))
    vert = set()
    for a, b in VERTICAL_GAPS_R69:
        if a in pos and b in pos and (pos[a], pos[b]) in lag1:
            vert.add((pos[a], pos[b]))
    for i, l in enumerate(voy):
        if locs[i][:1] == "*" and (i - 1, i) in lag1:
            vert.add((i - 1, i))
    zl = zl_interrupted()
    both = set((i, j) for i, j in lag1 if ln[i] in zl and ln[j] in zl)
    neither = set((i, j) for i, j in lag1 if ln[i] not in zl and ln[j] not in zl)
    one = lag1 - both - neither
    return {"vertical": vert, "inline_both": both, "inline_one": one, "inline_neither": neither}
