#!/usr/bin/env python3
"""Round 38 shared code (prereg scripts38/PREREG38_WEIGHT_SIGN.md): corpora, classes and the
three tests T1 (section enrichment, page permutation), T2 (recipe slot), T3 (label link).

All tests take a plain token list in lib10 format and predicates, so the Voynich run and the
Celsus positive/negative controls go through the identical code.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, json, re, math, random, pathlib, collections
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts10"))
sys.path.insert(0, str(BASE / "scripts23"))
import lib10 as L  # noqa: E402

RES = BASE / "results38"
RES.mkdir(exist_ok=True)
VERSION = "10b"
SEED = 38
N_PERM_T1 = 10000
N_PERM = 1000
ALPHA = 0.01
GALLOWS = ["k", "t", "p", "f", "ckh", "cth", "cph", "cfh"]
OTHER_BENCH = ("cth", "cph", "cfh")
NUM_RE = re.compile(r"^(d|s|o|y|qo|ch|sh)?a?i{1,3}n$")
SKELETON_SEEDS = {"latin_bede": 10101, "latin_caesar": 10102, "italian_dante": 10103,
                  "italian_prose": 10104}
MARK = "℔"          # ℔ marker token in the Celsus control
DEN = "\U00010196"       # Roman denarius sign


# ------------------------------------------------------------------ Voynich
_C = {}


def voynich():
    if "v" not in _C:
        _C["v"] = L.load_corpus("voynich_running", version=VERSION)
    return _C["v"]


def voynich_all():
    if "a" not in _C:
        _C["a"] = L.load_corpus("voynich_all", version=VERSION)
    return _C["a"]


def pharma_labels(by_page=False):
    lab = [t for t in voynich_all() if t.get("lt") == "label" and t["se"] == "pharmaceutical"]
    if by_page:
        d = collections.defaultdict(set)
        for t in lab:
            if len(t["u"]) > 2:
                d[t["pg"]].add(t["w"])
        return d, collections.Counter(t["pg"] for t in lab)
    return {t["w"] for t in lab if len(t["u"]) > 2}


def has_run_ii(u):
    return any(u[i] == "i" and u[i + 1] == "i" for i in range(len(u) - 1))


def v_num(t):
    return len(t["u"]) <= 2 or has_run_ii(t["u"]) or bool(NUM_RE.match(t["w"]))


def unit_count(unit):
    return lambda t: sum(1 for g in t["u"] if g == unit)


def has_unit(unit):
    return lambda t: unit in t["u"]


def v_cls_ckh(t):
    if "ckh" in t["u"]:
        return "A"
    if any(g in t["u"] for g in OTHER_BENCH):
        return "B"
    return None


# ------------------------------------------------------------------ Celsus control
ROMAN = re.compile(r"^m*(cm|cd|d?c{0,4})(xc|xl|l?x{0,4})(ix|iv|v?i{0,4})$")
NUMWORDS = re.compile(r"^(un(us|a|um|ius|i|o|ae|am|is|os|as)|du(o|ae|os|as|obus|abus|orum|arum)|"
                      r"tre?s|tri(a|um|bus)|quattuor|quinque|sex|septem|octo|novem|decem|undecim|"
                      r"duodecim|dimidi\w*)$")
WEIGHT_PREFIX = ("pondo", "libra", "libr", "uncia", "unci", "semunci", "sextan", "drachm",
                 "scripul", "scrupul", "obol")
ANA = {"singulorum", "singularum", "ana"}
INGREDIENTS = set("""resinae cerae olei aceti mellis piperis nitri aluminis aeruginis croci myrrhae
murrae turis galbani opopanacis ammoniaci hammoniaci castorei opii papaveris iridis nardi
cinnamomi casiae costi styracis bituminis sulpuris sulphuris cerussae misy chalcitidis squamae
spumae argenti sandaracae picis terebenthinae sebi adipis medullae gummi lacrimae salis vini aquae
rosae seminis radicis corticis foliorum sucis suci mali galla gallae""".split())
NEG_CANDIDATES = "est non ad cum si ut quod vel aut sed etiam enim".split()


def c_num(t):
    w = t["w"]
    return (bool(w) and w not in (MARK,) and bool(ROMAN.match(w))) or w in ("s", "=", "—") \
        or bool(NUMWORDS.match(w))


def _is_weight(ws, i):
    w = ws[i]
    if w in ("p.", DEN) or w in ANA or w.startswith(WEIGHT_PREFIX):
        return True
    if w.startswith("denari") and i + 1 < len(ws):
        nx = ws[i + 1]
        return nx == DEN or bool(ROMAN.match(nx))
    return False


def celsus_raw():
    if "c" not in _C:
        d = json.load(open(BASE / "data38" / "celsus_tokens.json"))
        n = d["line_len"]
        toks = []
        for ch in d["chapters"]:
            ws = ch["words"]
            for i, w in enumerate(ws):
                toks.append({"w": w, "u": list(w), "pg": ch["pg"], "ln": f"{ch['pg']}:{i // n + 1}",
                             "li": i % n == 0, "lf": i % n == n - 1 or i == len(ws) - 1,
                             "pi": i == 0, "brk": False, "se": ch["se"], "book": ch["book"]})
        _C["c"] = toks
    return _C["c"]


def celsus_marked(line_len=10):
    """Weight-token runs -> one MARK token per run; then re-cut 10-token pseudo-lines per chapter."""
    raw = celsus_raw()
    out = []
    for pidx in L.groups(raw, "pg"):
        ws = [raw[i]["w"] for i in pidx]
        new, i = [], 0
        while i < len(ws):
            if _is_weight(ws, i):
                j = i
                while j < len(ws) and _is_weight(ws, j):
                    j += 1
                new.append(MARK)
                i = j
            else:
                new.append(ws[i])
                i += 1
        t0 = raw[pidx[0]]
        pg = t0["pg"]
        for k, w in enumerate(new):
            out.append({"w": w, "u": [w] if w == MARK else list(w), "pg": pg,
                        "ln": f"{pg}:{k // line_len + 1}", "li": k % line_len == 0,
                        "lf": k % line_len == line_len - 1 or k == len(new) - 1, "pi": k == 0,
                        "brk": False, "se": t0["se"], "book": t0["book"], "cu": None, "hd": None})
    return out


def neg_word(tokens):
    c = collections.Counter(t["w"] for t in tokens)
    m = c[MARK]
    return min(NEG_CANDIDATES, key=lambda w: (abs(c[w] - m), w)), m, {w: c[w] for w in NEG_CANDIDATES}


# ------------------------------------------------------------------ language controls on the skeleton
def control_with_meta(name):
    """latin_bede / italian_prose (10b file = round-10 controls) with each pseudo page mapped
    back to the Voynich page whose skeleton it copies; se/cu/hd copied from that page."""
    toks = L.load_corpus(name, version=VERSION)
    old = L.load_corpus("voynich_running")             # round-10 skeleton the controls were laid on
    skel = L.shuffled_skeleton(L.skeleton_of(old), SKELETON_SEEDS[name])
    meta = {}
    for t in old:
        meta.setdefault(t["pg"], (t["se"], t["cu"], t["hd"]))
    m = {f"ps{p + 1:03d}": meta[page["pg"]] for p, page in enumerate(skel)}
    # sanity: line lengths agree
    for p, page in enumerate(skel):
        pid = f"ps{p + 1:03d}"
        got = [len(ix) for ix in L.groups([t for t in toks if t["pg"] == pid], "ln")] if p < 3 else None
        if got is not None:
            assert got == [n for n, _ in page["lines"]][:len(got)], (name, pid)
    out = []
    for t in toks:
        t = dict(t)
        t["se"], t["cu"], t["hd"] = m[t["pg"]]
        out.append(t)
    return out


def bigram_count(bg):
    a, b = bg

    def f(t):
        u = t["u"]
        return sum(1 for i in range(len(u) - 1) if u[i] == a and u[i + 1] == b)
    return f


def matched_bigram(tokens, target_rate, exclude=()):
    c = collections.Counter()
    for t in tokens:
        u = t["u"]
        for i in range(len(u) - 1):
            c[(u[i], u[i + 1])] += 1
    n = len(tokens)
    best = sorted(c, key=lambda k: (abs(1000 * c[k] / n - target_rate), k))
    best = [b for b in best if b not in exclude]
    return best[0], 1000 * c[best[0]] / n


def matched_unit(tokens, target_rate, exclude=()):
    c = collections.Counter(g for t in tokens for g in t["u"])
    n = len(tokens)
    cand = sorted((g for g in c if g not in exclude), key=lambda g: (abs(1000 * c[g] / n - target_rate), g))
    return cand[0], 1000 * c[cand[0]] / n


# ------------------------------------------------------------------ T1
def t1(tokens, count_fn, pharma_fn, cell_fn, n_perm=N_PERM_T1, seed=SEED, line_filter=None):
    """D = pooled rate (pharma pages) - pooled rate (other pages of the cell), per 1,000 tokens.
    Null: the pharma label moved to random sets of the same number of cell pages."""
    pages = collections.OrderedDict()
    for t in tokens:
        if not cell_fn(t):
            continue
        if line_filter is not None and not line_filter(t):
            continue
        p = pages.setdefault(t["pg"], [0, 0, False])
        p[0] += count_fn(t)
        p[1] += 1
        p[2] = p[2] or pharma_fn(t)
    ids = list(pages)
    c = np.array([pages[i][0] for i in ids], float)
    n = np.array([pages[i][1] for i in ids], float)
    ph = np.array([pages[i][2] for i in ids])
    k = int(ph.sum())
    if k == 0 or k == len(ids):
        return {"error": "no contrast", "pages": len(ids), "pharma_pages": k}

    def D(mask):
        return 1000 * (c[mask].sum() / n[mask].sum() - c[~mask].sum() / n[~mask].sum())
    obs = D(ph)
    rng = np.random.default_rng(seed)
    null = np.empty(n_perm)
    m = np.zeros(len(ids), bool)
    for r in range(n_perm):
        m[:] = False
        m[rng.choice(len(ids), k, replace=False)] = True
        null[r] = D(m)
    rp = 1000 * c[ph].sum() / n[ph].sum()
    ro = 1000 * c[~ph].sum() / n[~ph].sum()
    sd = null.std(ddof=1)
    return {"pages": len(ids), "pharma_pages": k, "tokens_pharma": int(n[ph].sum()),
            "tokens_other": int(n[~ph].sum()), "count_pharma": int(c[ph].sum()),
            "count_other": int(c[~ph].sum()), "rate_pharma": rp, "rate_other": ro,
            "ratio": rp / ro if ro else None, "D": obs, "null_mean": float(null.mean()),
            "null_sd": float(sd), "z": float((obs - null.mean()) / sd) if sd else None,
            "p": float((1 + (null >= obs).sum()) / (n_perm + 1)), "n_perm": n_perm}


# ------------------------------------------------------------------ sequence frame for T2/T3
class Frame:
    """Tokens of the selected pages laid out in order, with line ids and segment ids
    (a segment = a run of a line with no brk inside).  Shuffles permute words within lines."""

    def __init__(self, tokens):
        self.toks = tokens
        n = len(tokens)
        self.n = n
        seg = np.zeros(n, int)
        s = -1
        for i, t in enumerate(tokens):
            if i == 0 or t["ln"] != tokens[i - 1]["ln"] or t.get("brk"):
                s += 1
            seg[i] = s
        self.seg = seg
        self.lines = [np.array(ix) for ix in L.groups(tokens, "ln")]
        self.left = np.zeros(n, bool)
        self.left[1:] = seg[1:] == seg[:-1]
        self.right = np.zeros(n, bool)
        self.right[:-1] = seg[:-1] == seg[1:]

    def attr(self, fn):
        return np.array([bool(fn(t)) for t in self.toks])

    def cls(self, fn):
        return np.array([fn(t) or "" for t in self.toks])

    def perm(self, rng):
        p = np.arange(self.n)
        for ix in self.lines:
            p[ix] = ix[rng.permutation(len(ix))]
        return p


def _neigh(feat, fr):
    """per position: has a valid immediate neighbour with feat (left, right, either)."""
    l = np.zeros(fr.n, bool)
    r = np.zeros(fr.n, bool)
    l[1:] = feat[:-1] & fr.left[1:]
    r[:-1] = feat[1:] & fr.right[:-1]
    return l, r, l | r


def t2(tokens, cls_fn, feats, n_perm=N_PERM, seed=SEED):
    """feats: {name: predicate}.  Returns per feature: share of A tokens with the feature in
    either / left / right direction, vs within-line shuffle (i) and vs B tokens (ii)."""
    fr = Frame(tokens)
    cl = fr.cls(cls_fn)
    rng = np.random.default_rng(seed)
    perms = [fr.perm(rng) for _ in range(n_perm)]
    out = {"n_A": int((cl == "A").sum()), "n_B": int((cl == "B").sum()), "features": {}}
    if out["n_A"] == 0:
        out.update({"error": "no target tokens", "holm": {}, "pass": False})
        return out
    for name, fn in feats.items():
        f = fr.attr(fn)
        l, r, e = _neigh(f, fr)
        A, B = cl == "A", cl == "B"
        res = {"A_either": float(e[A].mean()) if A.any() else None,
               "A_left": float(l[A].mean()) if A.any() else None,
               "A_right": float(r[A].mean()) if A.any() else None,
               "B_either": float(e[B].mean()) if B.any() else None}
        # (i) within-line shuffle: words (and so classes and features) move together
        obs = res["A_either"]
        null = np.empty(n_perm)
        nl, nr = np.empty(n_perm), np.empty(n_perm)
        for k, p in enumerate(perms):
            cp, fp = cl[p], f[p]
            l2, r2, e2 = _neigh(fp, fr)
            Ap = cp == "A"
            null[k] = e2[Ap].mean()
            nl[k], nr[k] = l2[Ap].mean(), r2[Ap].mean()
        sd = null.std(ddof=1)
        res["shuffle"] = {"null_mean": float(null.mean()), "null_sd": float(sd),
                          "z": float((obs - null.mean()) / sd) if sd else None,
                          "ratio": float(obs / null.mean()) if null.mean() else None,
                          "p": float((1 + (null >= obs).sum()) / (n_perm + 1)),
                          "left_null_mean": float(nl.mean()), "right_null_mean": float(nr.mean()),
                          "p_left": float((1 + (nl >= res["A_left"]).sum()) / (n_perm + 1)),
                          "p_right": float((1 + (nr >= res["A_right"]).sum()) / (n_perm + 1))}
        # (ii) A vs B label permutation
        if B.any():
            idx = np.where(A | B)[0]
            vals = e[idx].astype(float)
            lab = A[idx]
            d_obs = vals[lab].mean() - vals[~lab].mean()
            r2 = np.random.default_rng(seed + 1)
            dn = np.empty(n_perm)
            for k in range(n_perm):
                lp = r2.permutation(lab)
                dn[k] = vals[lp].mean() - vals[~lp].mean()
            res["vs_B"] = {"D": float(d_obs), "null_mean": float(dn.mean()),
                           "p": float((1 + (dn >= d_obs).sum()) / (n_perm + 1))}
        out["features"][name] = res
    # gate: per feature p = max(p_i, p_ii); Holm across features at ALPHA
    pf = {k: max(v["shuffle"]["p"], v.get("vs_B", {"p": 1.0})["p"]) for k, v in out["features"].items()}
    out["holm"] = holm(pf)
    out["pass"] = any(out["holm"].values())
    return out


def holm(pdict, alpha=ALPHA):
    items = sorted(pdict.items(), key=lambda kv: kv[1])
    m = len(items)
    res, ok = {}, True
    for i, (k, p) in enumerate(items):
        ok = ok and p <= alpha / (m - i)
        res[k] = bool(ok)
    return res


# ------------------------------------------------------------------ T3
def t3(tokens, target_fn, ing_fn, window=2, n_perm=N_PERM, seed=SEED, page_ing=None):
    """Share of ingredient-like occurrences with a target word within +-window positions in the
    same segment (the occurrence itself excluded), vs within-line shuffle.
    page_ing: optional {pg: set(words)} -> ingredient = word in its own page's set."""
    fr = Frame(tokens)
    tg = fr.attr(target_fn)
    if page_ing is not None:
        ing = np.array([t["w"] in page_ing.get(t["pg"], ()) for t in tokens])
        pgs = np.array([t["pg"] for t in tokens])
    else:
        ing = fr.attr(ing_fn)

    def stat(tg_, ing_):
        near = np.zeros(fr.n, bool)
        for d in range(1, window + 1):
            same = np.zeros(fr.n, bool)
            same[d:] = fr.seg[d:] == fr.seg[:-d]
            near[d:] |= tg_[:-d] & same[d:]
            near[:-d] |= tg_[d:] & same[d:]
        return near[ing_].mean() if ing_.any() else float("nan")
    if not tg.any() or not ing.any():
        return {"n_ing": int(ing.sum()), "n_target": int(tg.sum()), "error": "no targets", "p": 1.0}
    obs = stat(tg, ing)
    rng = np.random.default_rng(seed)
    null = np.empty(n_perm)
    for k in range(n_perm):
        p = fr.perm(rng)
        if page_ing is not None:
            ws = [tokens[j]["w"] for j in p]
            ing_p = np.array([w in page_ing.get(pg, ()) for w, pg in zip(ws, pgs)])
        else:
            ing_p = ing[p]
        null[k] = stat(tg[p], ing_p)
    sd = null.std(ddof=1)
    return {"n_ing": int(ing.sum()), "n_target": int(tg.sum()), "share": float(obs),
            "null_mean": float(null.mean()), "null_sd": float(sd),
            "z": float((obs - null.mean()) / sd) if sd else None,
            "ratio": float(obs / null.mean()) if null.mean() else None,
            "p": float((1 + (null >= obs).sum()) / (n_perm + 1)), "window": window}


def spearman_perm(x, y, n_perm=N_PERM_T1, seed=SEED):
    x, y = np.asarray(x, float), np.asarray(y, float)

    def rk(a):
        return np.argsort(np.argsort(a, kind="stable"), kind="stable").astype(float)

    def rho(a, b):
        a, b = rk(a), rk(b)
        return float(np.corrcoef(a, b)[0, 1])
    obs = rho(x, y)
    rng = np.random.default_rng(seed)
    null = np.array([rho(rng.permutation(x), y) for _ in range(n_perm)])
    return {"rho": obs, "p_one_sided": float((1 + (null >= obs).sum()) / (n_perm + 1)), "n": len(x)}


def dump(name, obj):
    (RES / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False, default=float))
