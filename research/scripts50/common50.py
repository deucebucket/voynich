#!/usr/bin/env python3
"""Round 50 shared code (prereg scripts50/PREREG50_VERSE_REFRAIN.md): corpora, prose
layouts, Sukhotin syllable proxy, the five verse/chant/refrain measures and their nulls.

All corpora are lib10 token lists.  A corpus is turned into an array view (`View`) once;
nulls permute the per-token arrays (word shuffles) or the per-line arrays (line-order
shuffles), so the line/page skeleton never changes under a null.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, json, math, random, pathlib, collections
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts10"))
sys.path.insert(0, str(BASE / "scripts23"))
import lib10 as L  # noqa: E402
from sf23.nulls import timm_tokens  # noqa: E402

RES = BASE / "results50"
RES.mkdir(exist_ok=True)
VERSION = "10b"
SEED = 50
N_NULL = 200
SEED0 = 50000
WORKERS = 4
GAPS = (1, 2, 3)
REFRAIN_MAXGAP = 8

POSITIVE = ["dante_nat", "hymns_nat", "psalms_nat", "litany_nat", "sim_resp", "sim_melisma"]
LAYOUT = ["dante_pseudo", "dante_width", "hymns_pseudo", "hymns_width",
          "psalms_pseudo", "psalms_width", "litany_pseudo", "litany_width"]
NEGATIVE = ["bede_pseudo", "bede_width", "bede_nat", "italian_prose", "enc_bede", "timm", "voy_shuf"]
ALL = ["voynich"] + POSITIVE + LAYOUT + NEGATIVE


# ------------------------------------------------------------------ corpora
_C = {}


def voynich():
    if "voy" not in _C:
        _C["voy"] = L.load_corpus("voynich_running", version=VERSION)
    return _C["voy"]


def genres():
    if "gen" not in _C:
        _C["gen"] = json.load(open(BASE / "data20" / "genres20.json"))
    return _C["gen"]


def width_skeleton(seed=SEED):
    """Voynich lines as widths in units (word units + one per space), pages shuffled."""
    voy = voynich()
    pages = []
    for pidx in L.groups(voy, "pg"):
        ptoks = [voy[i] for i in pidx]
        lines = []
        for lidx in L.groups(ptoks, "ln"):
            ws = [ptoks[i] for i in lidx]
            lines.append((sum(len(t["u"]) for t in ws) + len(ws) - 1, bool(ws[0]["pi"])))
        pages.append(lines)
    random.Random(seed).shuffle(pages)
    mean_u = np.mean([len(t["u"]) for t in voy])
    return pages, float(mean_u)


def width_wrap(records, prefix="wd", seed=SEED):
    """Re-wrap a word stream to the Voynich line widths (scaled by mean word length)."""
    pages, voy_mu = width_skeleton(seed)
    mu = np.mean([len(r["u"]) for r in records])
    scale = mu / voy_mu
    out, k, n = [], 0, len(records)
    while k < n:
        for p, lines in enumerate(pages):
            for l, (w, par) in enumerate(lines):
                if k >= n:
                    break
                target = w * scale
                start, width = k, -1
                while k < n:
                    add = len(records[k]["u"]) + 1
                    if k > start and width + add > target:
                        break
                    width += add
                    k += 1
                for j in range(start, k):
                    t = dict(records[j])
                    t.update({"pg": f"{prefix}{p + 1:03d}", "ln": f"{prefix}{p + 1:03d}:{l + 1}",
                              "li": j == start, "lf": j == k - 1, "pi": par and j == start, "brk": False})
                    out.append(t)
            if k >= n:
                break
        prefix = prefix + "x"   # second pass through the skeleton if the text is longer
    return out


def _strip(records):
    return [{"w": r["w"], "u": list(r["u"])} for r in records]


def sim_resp(seed=SEED):
    """Responsorial: Bede on the Voynich skeleton, every second line of a page replaced by
    one of 4 fixed responses of 2-4 Bede words."""
    rng = random.Random(seed)
    bede = L.load_corpus("latin_bede", version=VERSION)
    vocab = sorted({t["w"] for t in bede if len(t["w"]) >= 3})
    responses = [[rng.choice(vocab) for _ in range(rng.choice([2, 3, 4]))] for _ in range(4)]
    out = []
    for pidx in L.groups(bede, "pg"):
        ptoks = [bede[i] for i in pidx]
        for k, lidx in enumerate(L.groups(ptoks, "ln")):
            ws = [ptoks[i] for i in lidx]
            if k % 2 == 1:
                r = rng.choice(responses)
                base = ws[0]
                ws = []
                for j, w in enumerate(r):
                    t = dict(base)
                    t.update({"w": w, "u": list(w), "li": j == 0, "lf": j == len(r) - 1})
                    ws.append(t)
            out.extend(dict(t) for t in ws)
    return out, responses


def sim_melisma(seed=SEED, share=0.3):
    rng = random.Random(seed)
    bede = L.load_corpus("latin_bede", version=VERSION)
    out, planted = [], 0
    for t in bede:
        t = dict(t)
        if t["lf"] and rng.random() < share:
            u = list(t["u"])
            vi = [i for i, g in enumerate(u) if g in "aeiou"]
            if vi:
                i = vi[-1]
                u = u[:i + 1] + [u[i], u[i]] + u[i + 1:]
                t["u"], t["w"] = u, "".join(u)
                planted += 1
        out.append(t)
    return out, planted


def build_all():
    """name -> token list (every corpus of the prereg)."""
    G = genres()
    voy = voynich()
    C = {"voynich": voy}
    C["dante_nat"] = L.load_corpus("italian_dante", seg="natural", version=VERSION)
    C["dante_pseudo"] = L.load_corpus("italian_dante", version=VERSION)
    C["dante_width"] = width_wrap(_strip(C["dante_nat"]), "dw")
    for key, g in (("hymns", "hymns_core"), ("psalms", "psalms"), ("litany", "litany_all")):
        C[key + "_nat"] = G[g]["tokens_natural"]
        C[key + "_pseudo"] = G[g]["tokens_pseudo"]
        C[key + "_width"] = width_wrap(_strip(G[g]["tokens_natural"]), key[:2] + "w")
    C["sim_resp"], _ = sim_resp()
    C["sim_melisma"], _ = sim_melisma()
    C["bede_pseudo"] = L.load_corpus("latin_bede", version=VERSION)
    bede_nat = L.load_corpus("latin_bede", seg="natural", version=VERSION)
    C["bede_nat"] = bede_nat
    C["bede_width"] = width_wrap(_strip(bede_nat), "bw")
    C["italian_prose"] = L.load_corpus("italian_prose", version=VERSION)
    C["enc_bede"], _ = L.substitution_encrypt(C["bede_pseudo"], seed=1)
    C["timm"] = timm_tokens(voy, SEED)
    C["voy_shuf"] = L.shuffle_tokens(voy, "within_page", 20261117)
    return C


# ------------------------------------------------------------------ syllables
def sukhotin(tokens):
    """Sukhotin's vowel algorithm on the units inside words.  Returns the vowel list in
    the order found."""
    alpha = sorted({g for t in tokens for g in t["u"]})
    ix = {g: i for i, g in enumerate(alpha)}
    M = np.zeros((len(alpha), len(alpha)))
    for t in tokens:
        u = t["u"]
        for a, b in zip(u, u[1:]):
            if a != b:
                M[ix[a], ix[b]] += 1
                M[ix[b], ix[a]] += 1
    sums = M.sum(1)
    vowels, cons = [], set(range(len(alpha)))
    while True:
        cand = [i for i in cons if sums[i] > 0]
        if not cand:
            break
        v = max(cand, key=lambda i: sums[i])
        vowels.append(v)
        cons.discard(v)
        for i in cons:
            sums[i] -= 2 * M[i, v]
    return [alpha[i] for i in vowels]


def syllables(u, vset):
    n, prev = 0, False
    for g in u:
        isv = g in vset
        if isv and not prev:
            n += 1
        prev = isv
    return max(n, 1)


def max_run(u):
    best, cur = 1 if u else 0, 1
    for a, b in zip(u, u[1:]):
        cur = cur + 1 if a == b else 1
        best = max(best, cur)
    return best


# ------------------------------------------------------------------ array view
class View:
    def __init__(self, tokens, name=""):
        self.name = name
        self.n = len(tokens)
        self.vowels = sukhotin(tokens)
        vset = set(self.vowels)
        widx, endx = {}, {}
        self.wid = np.array([widx.setdefault(t["w"], len(widx)) for t in tokens], dtype=np.int64)
        self.V = len(widx)
        self.end2 = np.array([endx.setdefault(tuple(t["u"][-2:]), len(endx)) if len(t["u"]) >= 2 else -1
                              for t in tokens], dtype=np.int64)
        self.end1 = np.array([endx.setdefault(("1",) + tuple(t["u"][-1:]), len(endx)) if t["u"] else -1
                              for t in tokens], dtype=np.int64)
        self.syl = np.array([syllables(t["u"], vset) for t in tokens], dtype=np.int64)
        self.ulen = np.array([len(t["u"]) for t in tokens], dtype=np.int64)
        runs = np.array([max_run(t["u"]) for t in tokens], dtype=np.int64)
        self.run3 = runs >= 3
        self.run2 = runs >= 2
        self.brk = np.array([bool(t.get("brk")) for t in tokens])
        lines = L.groups(tokens, "ln")
        self.ls = np.array([l[0] for l in lines], dtype=np.int64)
        self.le = np.array([l[-1] + 1 for l in lines], dtype=np.int64)
        pg = {}
        self.lpage = np.array([pg.setdefault(tokens[l[0]]["pg"], len(pg)) for l in lines], dtype=np.int64)
        self.tpage = np.repeat(self.lpage, self.le - self.ls)
        self.tline = np.repeat(np.arange(len(lines)), self.le - self.ls)
        self.nlines = len(lines)
        self.lpar = np.array([str(tokens[l[0]].get("par")) for l in lines])
        # groups for shuffles
        self.page_groups = [np.flatnonzero(self.tpage == p) for p in range(len(pg))]
        self.line_groups = [np.arange(s, e) for s, e in zip(self.ls, self.le)]
        self.page_line_groups = [np.flatnonzero(self.lpage == p) for p in range(len(pg))]

    # permutations ----------------------------------------------------
    def word_perm(self, rng, level="page"):
        perm = np.arange(self.n)
        for g in (self.page_groups if level == "page" else self.line_groups):
            perm[g] = g[rng.permutation(len(g))]
        return perm

    def line_perm(self, rng):
        perm = np.arange(self.nlines)
        for g in self.page_line_groups:
            perm[g] = g[rng.permutation(len(g))]
        return perm


TOKEN_ARRAYS = ("wid", "end2", "end1", "syl", "ulen", "run3", "run2")


def tok_arrays(v, perm=None):
    return {k: (getattr(v, k) if perm is None else getattr(v, k)[perm]) for k in TOKEN_ARRAYS}


# ------------------------------------------------------------------ measures
def _line_order(v, lperm):
    """Line-level arrays (last word, first word, page) in permuted line order."""
    lo = np.arange(v.nlines) if lperm is None else lperm
    return lo


def m1_rhyme(v, lperm=None, which="end2"):
    lo = _line_order(v, lperm)
    last = v.le[lo] - 1
    e = getattr(v, which)[last]
    w = v.wid[last]
    pg = v.lpage  # page per slot (page membership never changes)
    out = {}
    for g in GAPS:
        same = pg[g:] == pg[:-g]
        ok = same & (e[g:] >= 0) & (e[:-g] >= 0)
        hit = ok & (e[g:] == e[:-g]) & (w[g:] != w[:-g])
        out[f"g{g}"] = float(hit.sum() / max(ok.sum(), 1))
    return out


def m1_contrast(v, lperm=None):
    """Amendment A1: the same rhyme rate for line-final words and for the second-to-last
    words of the same lines (lines of >= 2 words for both), per gap."""
    lo = _line_order(v, lperm)
    ok2 = (v.le - v.ls)[lo] >= 2
    pg = v.lpage
    out = {}
    for tag, off in (("f", 1), ("p", 2)):
        idx = np.maximum(v.le[lo] - off, v.ls[lo])
        e, w = v.end2[idx], v.wid[idx]
        for g in GAPS:
            ok = (pg[g:] == pg[:-g]) & ok2[g:] & ok2[:-g] & (e[g:] >= 0) & (e[:-g] >= 0)
            hit = ok & (e[g:] == e[:-g]) & (w[g:] != w[:-g])
            out[f"{tag}{g}"] = float(hit.sum() / max(ok.sum(), 1))
    return out


def m1_aabba(v, lperm=None):
    lo = _line_order(v, lperm)
    last = v.le[lo] - 1
    e = v.end2[last]
    pg = v.lpage
    n, cnt, tot = len(e), 0, 0
    for i in range(n - 4):
        if pg[i] != pg[i + 4] or (e[i:i + 5] < 0).any():
            continue
        tot += 1
        a, b = e[i], e[i + 2]
        if e[i + 1] == a and e[i + 4] == a and e[i + 3] == b and a != b:
            cnt += 1
    return cnt / max(tot, 1)


def line_sums(v, arr):
    return np.add.reduceat(arr, v.ls)


def m2_cv(v, A):
    nw = v.le - v.ls
    keep = nw >= 2
    s = line_sums(v, A["syl"])[keep]
    g = line_sums(v, A["ulen"])[keep]
    return float(s.std() / s.mean()), float(g.std() / g.mean())


def m2_autocorr(v, lperm=None):
    lo = _line_order(v, lperm)
    s = line_sums(v, v.syl)[lo].astype(float)
    pg = v.lpage
    out = {}
    for lag in (1, 2):
        same = pg[lag:] == pg[:-lag]
        a, b = s[lag:][same], s[:-lag][same]
        out[f"ac{lag}"] = float(np.corrcoef(a, b)[0, 1]) if len(a) > 3 else 0.0
    return out


def m3a_anchored(v, A):
    wid = A["wid"]
    nw = v.le - v.ls
    ok = nw >= 3
    V = v.V + 1
    f2 = np.where(ok, wid[v.ls] * V + wid[np.minimum(v.ls + 1, v.n - 1)], -1)
    l2 = np.where(ok, wid[np.maximum(v.le - 2, 0)] * V + wid[v.le - 1], -2)
    pg = v.lpage
    total, gaps = 0, collections.Counter()
    v._m3a_elig = int(sum(((pg[g:] == pg[:-g]) & ok[g:] & ok[:-g]).sum() for g in range(1, REFRAIN_MAXGAP + 1)))
    for g in range(1, REFRAIN_MAXGAP + 1):
        same = (pg[g:] == pg[:-g]) & ok[g:] & ok[:-g]
        hit = same & ((f2[g:] == f2[:-g]) | (l2[g:] == l2[:-g]))
        c = int(hit.sum())
        total += c
        gaps[g] = c
    return total, gaps


def m3b_stream(v, A):
    wid = A["wid"]
    n = v.n
    if n < 3:
        return 0.0
    valid = (v.tpage[2:] == v.tpage[:-2]) & ~v.brk[1:-1] & ~v.brk[2:]
    tri = np.stack([v.tpage[:-2], wid[:-2], wid[1:-1], wid[2:]], axis=1)[valid]
    idx = np.flatnonzero(valid)
    _, inv, cnt = np.unique(tri, axis=0, return_inverse=True, return_counts=True)
    rep = idx[cnt[inv.ravel()] >= 2]
    cov = np.zeros(n, dtype=bool)
    for k in range(3):
        cov[rep + k] = True
    return float(cov.mean())


def m4_place(v, A, flag="run3", where="final"):
    f = A[flag]
    pos = np.zeros(v.n, dtype=bool)
    pos[(v.le - 1) if where == "final" else v.ls] = True
    nf = f.sum()
    if nf == 0:
        return float("nan")
    return float((f & pos).sum() / nf / pos.mean())


def m4_rate(v, A):
    return float(A["run3"].mean())


def m4_double_final(v, A):
    wid = A["wid"]
    same_line = v.tline[1:] == v.tline[:-1]
    dbl = same_line & (wid[1:] == wid[:-1])
    nd = dbl.sum()
    if nd == 0:
        return float("nan")
    lf = np.zeros(v.n, dtype=bool)
    lf[v.le - 1] = True
    return float((dbl & lf[1:]).sum() / nd)


def _line_sets(v):
    if not hasattr(v, "_sets"):
        v._sets = [frozenset(v.wid[s:e].tolist()) for s, e in zip(v.ls, v.le)]
    return v._sets


def m5_alternation(v, lperm=None):
    sets = _line_sets(v)
    lo = _line_order(v, lperm)
    S = [sets[i] for i in lo]
    pg = v.lpage
    j1, j2, n = 0.0, 0.0, 0
    for i in range(len(S) - 2):
        if pg[i] != pg[i + 2]:
            continue
        a, b, c = S[i], S[i + 1], S[i + 2]
        j1 += len(a & b) / len(a | b)
        j2 += len(a & c) / len(a | c)
        n += 1
    if n == 0:
        return {"A": 0.0, "J1": 0.0, "J2": 0.0}
    return {"A": (j2 - j1) / n, "J1": j1 / n, "J2": j2 / n}


def m5_first_unit(v, firsts, lperm=None):
    lo = _line_order(v, lperm)
    f = firsts[lo]
    pg = v.lpage
    s1 = (pg[1:] == pg[:-1])
    s2 = (pg[2:] == pg[:-2])
    return float((f[2:] == f[:-2])[s2].mean() - (f[1:] == f[:-1])[s1].mean())


# ------------------------------------------------------------------ stats helpers
def summ(real, vals, upper=True):
    vals = np.asarray([x for x in vals if x == x], dtype=float)
    if real != real or len(vals) < 2:
        return {"real": None if real != real else float(real), "null_mean": None, "null_sd": None,
                "z": None, "ratio": None, "p": 1.0, "p_emp": 1.0, "n_seeds": int(len(vals))}
    m, sd = float(vals.mean()), float(vals.std(ddof=1))
    z = (real - m) / sd if sd > 1e-12 else (0.0 if abs(real - m) < 1e-12 else math.copysign(99.0, real - m))
    zz = z if upper else -z
    p = 0.5 * math.erfc(zz / math.sqrt(2))
    ge = (vals >= real).sum() if upper else (vals <= real).sum()
    return {"real": float(real), "null_mean": m, "null_sd": sd, "z": float(z),
            "ratio": float(real / m) if abs(m) > 1e-12 else None, "p": float(p),
            "p_emp": float((ge + 1) / (len(vals) + 1)), "n_seeds": int(len(vals))}


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i]))
        adj[i] = run
    return adj


def poisson_sf(k, lam):
    """P(X >= k) for X ~ Poisson(lam)."""
    if k <= 0:
        return 1.0
    if lam <= 0:
        return 0.0
    term, cdf = math.exp(-lam), 0.0
    for i in range(int(k)):
        cdf += term
        term *= lam / (i + 1)
    return max(0.0, 1.0 - cdf)
