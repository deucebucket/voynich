#!/usr/bin/env python3
"""Round 84 shared code (prereg scripts84/PREREG84_AB_EDGES_CORES.md): is the Currier A/B
difference carried by word edges or by word cores?

A "pair" is a token list in reading order; each token carries u (unit tuple), side ("A" = X,
"B" = Y), blk (bifolium block), fit (bool), pg, li, lf, se, hd.  `decorate(tokens, dec)` adds
I (initial edge string), C (core tuple), F (final edge string), IF (I, F).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import sys, math, random, pathlib, hashlib, collections
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts75"))
sys.path.insert(0, str(BASE / "scripts74"))
sys.path.insert(0, str(BASE / "scripts10"))
import common75 as C75  # noqa: E402
import common74 as C74  # noqa: E402
import lib10 as L  # noqa: E402

RES = BASE / "results84"
NONE = "-"
I74 = ("ch", "dch", "q", "qo", "sh")
F74 = ("g", "m", "n", "r", "y")
NULL_SEEDS = list(range(8400, 8500))
SWAP_SEEDS = list(range(8410, 8420))
COMPONENTS = ("I", "F", "IF", "C", "W")
Z_DIFF = 3.0

LATIN_END = ["ibus", "orum", "arum", "ntur", "unt", "ant", "ent", "int", "tur", "mus", "tis", "que", "ium",
             "ius", "ior", "ae", "am", "as", "em", "es", "im", "is", "os", "um", "us", "ur", "nt", "it", "at",
             "et", "ii", "ij", "a", "e", "i", "o", "u"]
ITALIAN_END = ["mente", "zione", "zioni", "ando", "endo", "are", "ere", "ire", "ato", "ata", "ati", "ate", "ito",
               "ita", "ono", "ava", "eva", "iva", "ano", "no", "mo", "te", "va", "a", "e", "i", "o"]


# ------------------------------------------------------------------ decompositions
def dec74(w, I=frozenset(I74), F=frozenset(F74)):
    """Round 74 strip rule (common74.strip) with the pooled round-74 sets fixed."""
    w = tuple(w)
    i = f = NONE
    if len(w) >= 2 and w[0] in I:
        i, w = w[0], w[1:]
    if len(w) >= 2 and w[-1] in F:
        f, w = w[-1], w[:-1]
    return i, w, f


def inventory_x(words, maxl=3, thr=0.70, nmin=100):
    """D74x: edge strings of 1..maxl units, >= nmin occurrences in words longer than the string,
    >= thr of them word-initial (word-final)."""
    ni, nf, na = collections.Counter(), collections.Counter(), collections.Counter()
    for w in words:
        w = tuple(w)
        for l in range(1, maxl + 1):
            if len(w) < l + 1:
                continue
            for k in range(len(w) - l + 1):
                na[w[k:k + l]] += 1
            ni[w[:l]] += 1
            nf[w[-l:]] += 1
    I = {s for s in na if na[s] >= nmin and ni[s] / na[s] >= thr}
    F = {s for s in na if na[s] >= nmin and nf[s] / na[s] >= thr}
    return I, F


def make_decx(I, F, maxl=3):
    def dec(w):
        w = tuple(w)
        i = f = NONE
        for l in range(maxl, 0, -1):
            if len(w) >= l + 1 and w[:l] in I:
                i, w = ".".join(w[:l]), w[l:]
                break
        for l in range(maxl, 0, -1):
            if len(w) >= l + 1 and w[-l:] in F:
                f, w = ".".join(w[-l:]), w[:-l]
                break
        return i, w, f
    return dec


def make_decL(endings, min_core=2):
    ends = sorted(endings, key=len, reverse=True)

    def dec(w):
        s = "".join(w)
        for e in ends:
            if s.endswith(e) and len(s) - len(e) >= min_core:
                return NONE, tuple(s[:-len(e)]), ".".join(e)
        return NONE, tuple(s), NONE
    return dec


def decorate(tokens, dec):
    out = []
    for t in tokens:
        t = dict(t)
        i, c, f = dec(t["u"])
        t["I"], t["C"], t["F"], t["IF"] = i, tuple(c), f, (i, f)
        t["W"] = tuple(t["u"])
        out.append(t)
    return out


def assemble(i, c, f):
    """Word units from edges and core (edge strings may hold several units joined by '.')."""
    pre = () if i == NONE else tuple(i.split("."))
    suf = () if f == NONE else tuple(f.split("."))
    return pre + tuple(c) + suf


# ------------------------------------------------------------------ divergences
def js_vec(p, q):
    """JS (bits) between two count vectors (rows broadcast)."""
    p = p / p.sum(-1, keepdims=True)
    q = q / q.sum(-1, keepdims=True)
    m = 0.5 * (p + q)
    with np.errstate(divide="ignore", invalid="ignore"):
        a = np.where(p > 0, p * np.log2(p / m), 0.0)
        b = np.where(q > 0, q * np.log2(q / m), 0.0)
    return 0.5 * (a.sum(-1) + b.sum(-1))


def js_counter(cx, cy):
    keys = sorted(set(cx) | set(cy), key=repr)
    return float(js_vec(np.array([cx.get(k, 0) for k in keys], float), np.array([cy.get(k, 0) for k in keys], float)))


def rankdata(x):
    x = np.asarray(x, float)
    order = np.argsort(x, kind="mergesort")
    r = np.empty(len(x))
    xs = x[order]
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and xs[j + 1] == xs[i]:
            j += 1
        r[order[i:j + 1]] = 0.5 * (i + j) + 1
        i = j + 1
    return r


def spearman(x, y):
    if len(x) < 3:
        return float("nan")
    rx, ry = rankdata(x), rankdata(y)
    if rx.std() == 0 or ry.std() == 0:
        return float("nan")
    return float(np.corrcoef(rx, ry)[0, 1])


class BlockCounts:
    """Block x type count matrices for each component, for fast label permutation."""

    def __init__(self, tokens, unit="blk"):
        self.blocks = sorted({t[unit] for t in tokens})
        bi = {b: k for k, b in enumerate(self.blocks)}
        lab = {}
        for t in tokens:
            lab[t[unit]] = t["side"]
        self.labels = np.array([lab[b] == "A" for b in self.blocks])
        self.M, self.types = {}, {}
        for comp in COMPONENTS:
            types = sorted({t[comp] for t in tokens}, key=repr)
            ti = {v: k for k, v in enumerate(types)}
            M = np.zeros((len(self.blocks), len(types)))
            for t in tokens:
                M[bi[t[unit]], ti[t[comp]]] += 1
            self.M[comp], self.types[comp] = M, types
        # (core, IF) pairs for E_edge|core
        pairs = sorted({(t["C"], t["IF"]) for t in tokens}, key=repr)
        pi = {p: k for k, p in enumerate(pairs)}
        cores = sorted({p[0] for p in pairs}, key=repr)
        ci = {c: k for k, c in enumerate(cores)}
        M = np.zeros((len(self.blocks), len(pairs)))
        for t in tokens:
            M[bi[t[unit]], pi[(t["C"], t["IF"])]] += 1
        self.MP = M
        self.pair_core = np.array([ci[p[0]] for p in pairs])
        self.ncore = len(cores)

    def stats(self, labels):
        """All statistics for one labelling (True = X/A)."""
        x = labels.astype(float)
        y = 1.0 - x
        out = {}
        for comp in COMPONENTS:
            cx, cy = x @ self.M[comp], y @ self.M[comp]
            out["js_" + comp] = float(js_vec(cx, cy))
            px, py = cx / cx.sum(), cy / cy.sum()
            out["ovl_" + comp] = float(np.minimum(px, py).sum())
            sx, sy = cx >= 5, cy >= 5
            out["jac_" + comp] = float((sx & sy).sum() / max((sx | sy).sum(), 1))
            if comp in ("I", "F", "IF"):
                sel = (cx + cy) > 0
            else:
                tx = np.argsort(-cx, kind="mergesort")[:50]
                ty = np.argsort(-cy, kind="mergesort")[:50]
                sel = np.zeros(len(cx), bool)
                sel[tx] = True
                sel[ty] = True
            out["rho_" + comp] = spearman(cx[sel], cy[sel])
        # E_edge|core
        cx, cy = x @ self.MP, y @ self.MP
        tx = np.bincount(self.pair_core, cx, self.ncore)
        ty = np.bincount(self.pair_core, cy, self.ncore)
        ok = (tx >= 5) & (ty >= 5)
        okp = ok[self.pair_core]
        with np.errstate(divide="ignore", invalid="ignore"):
            p = np.where(okp, cx / tx[self.pair_core], 0.0)
            q = np.where(okp, cy / ty[self.pair_core], 0.0)
            m = 0.5 * (p + q)
            a = np.where(p > 0, p * np.log2(p / m), 0.0)
            b = np.where(q > 0, q * np.log2(q / m), 0.0)
        jc = np.bincount(self.pair_core, 0.5 * (a + b), self.ncore)
        w = (tx + ty) * ok
        out["js_EC"] = float((jc * w).sum() / w.sum()) if w.sum() else float("nan")
        out["n_shared_cores"] = int(ok.sum())
        return out


def null_summary(obs, vals):
    vals = np.asarray([v for v in vals if not (isinstance(v, float) and math.isnan(v))], float)
    if len(vals) < 2:
        return {"obs": obs, "null_mean": float("nan"), "null_sd": float("nan"), "z": float("nan")}
    mu, sd = float(vals.mean()), float(vals.std(ddof=1))
    return {"obs": float(obs), "null_mean": mu, "null_sd": sd,
            "z": float((obs - mu) / sd) if sd > 0 else float("nan"),
            "ratio": float(obs / mu) if mu else float("nan"),
            "excess": float(obs - mu), "n_seeds": int(len(vals)),
            "above_all": bool(obs > vals.max()), "n_ge": int((vals >= obs).sum()),
            "null_min": float(vals.min()), "null_max": float(vals.max())}


def joint_combos(tokens, minc=5):
    cx = collections.Counter(t["IF"] for t in tokens if t["side"] == "A")
    cy = collections.Counter(t["IF"] for t in tokens if t["side"] == "B")
    sx = {k for k, v in cx.items() if v >= minc}
    sy = {k for k, v in cy.items() if v >= minc}
    return {"X_only": len(sx - sy), "Y_only": len(sy - sx), "both": len(sx & sy),
            "X_only_list": sorted("|".join(k) for k in sx - sy), "Y_only_list": sorted("|".join(k) for k in sy - sx)}


def norm_p(z):
    return 0.5 * math.erfc(z / math.sqrt(2)) if not math.isnan(z) else 1.0


def holm(pvals, alpha=0.05):
    keys = sorted(pvals, key=lambda k: pvals[k])
    m = len(keys)
    out, ok = {}, True
    for r, k in enumerate(keys):
        thr = alpha / (m - r)
        ok = ok and pvals[k] <= thr
        out[k] = {"p": pvals[k], "thr": thr, "pass": bool(ok)}
    return out


def component_analysis(tokens, unit="blk", seeds=NULL_SEEDS, holm_keys=None):
    bc = BlockCounts(tokens, unit)
    obs = bc.stats(bc.labels)
    nulls = collections.defaultdict(list)
    for s in seeds:
        lab = list(bc.labels)
        random.Random(s).shuffle(lab)
        st = bc.stats(np.array(lab))
        for k, v in st.items():
            nulls[k].append(v)
    res = {k: null_summary(obs[k], nulls[k]) for k in obs if k != "n_shared_cores"}
    res["n_shared_cores"] = obs["n_shared_cores"]
    res["n_blocks"] = len(bc.blocks)
    res["n_X_blocks"] = int(bc.labels.sum())
    res["n_tokens"] = {"X": sum(t["side"] == "A" for t in tokens), "Y": sum(t["side"] == "B" for t in tokens)}
    E = {k: res["js_" + k]["excess"] for k in ("IF", "C", "W", "I", "F")}
    res["R"] = E["IF"] / E["C"] if E["C"] > 0 else float("inf")
    res["S_core"] = E["C"] / E["W"] if E["W"] > 0 else float("nan")
    res["S_edges"] = E["IF"] / E["W"] if E["W"] > 0 else float("nan")
    res["joint"] = joint_combos(tokens)
    return res


def differs(r, key, holm_res=None):
    s = r["js_" + key]
    ok = (not math.isnan(s["z"])) and s["z"] >= Z_DIFF and s["above_all"]
    if holm_res is not None:
        ok = ok and holm_res[key]["pass"]
    return bool(ok)


def classify_component(r, holm_res=None):
    dIF, dC = differs(r, "IF", holm_res), differs(r, "C", holm_res)
    R = r["R"]
    if dIF and (not dC or R >= 3):
        return "EDGE"
    if dC and (not dIF or R <= 1 / 3):
        return "CORE"
    if dIF and dC:
        return "BOTH"
    return "NONE"


def own_holm(r, keys=("I", "F", "IF", "C", "EC")):
    return holm({k: norm_p(r["js_" + k]["z"]) for k in keys})


# ------------------------------------------------------------------ swap
def _cum(counter):
    items = sorted(counter.items(), key=lambda kv: repr(kv[0]))
    vals = [k for k, _ in items]
    cw = list(np.cumsum([v for _, v in items]))
    return vals, cw


class Conditionals:
    def __init__(self, toks):
        self.if_core = collections.defaultdict(collections.Counter)
        self.if_last = collections.defaultdict(collections.Counter)
        self.if_all = collections.Counter()
        self.c_if = collections.defaultdict(collections.Counter)
        self.c_f = collections.defaultdict(collections.Counter)
        self.c_all = collections.Counter()
        for t in toks:
            self.if_core[t["C"]][t["IF"]] += 1
            self.if_last[t["C"][-1]][t["IF"]] += 1
            self.if_all[t["IF"]] += 1
            self.c_if[t["IF"]][t["C"]] += 1
            self.c_f[t["F"]][t["C"]] += 1
            self.c_all[t["C"]] += 1
        self._cache = {}

    def _draw(self, key, counter, rng):
        if key not in self._cache:
            self._cache[key] = _cum(counter)
        vals, cw = self._cache[key]
        return rng.choices(vals, cum_weights=cw, k=1)[0]

    def draw_if(self, core, rng):
        c = self.if_core.get(core)
        if c is not None and sum(c.values()) >= 3:
            return self._draw(("ic", core), c, rng), 0
        c = self.if_last.get(core[-1])
        if c is not None and sum(c.values()) >= 3:
            return self._draw(("il", core[-1]), c, rng), 1
        return self._draw(("ia",), self.if_all, rng), 2

    def draw_core(self, IF, F, rng):
        c = self.c_if.get(IF)
        if c is not None and sum(c.values()) >= 3:
            return self._draw(("ci", IF), c, rng), 0
        c = self.c_f.get(F)
        if c is not None and sum(c.values()) >= 3:
            return self._draw(("cf", F), c, rng), 1
        return self._draw(("ca",), self.c_all, rng), 2


def hybrid(src, cond, kind, seed):
    rng = random.Random(seed)
    out, tiers = [], collections.Counter()
    for t in src:
        if kind == "E":
            (i, f), tier = cond.draw_if(t["C"], rng)
            c = t["C"]
        else:
            c, tier = cond.draw_core(t["IF"], t["F"], rng)
            i, f = t["I"], t["F"]
        tiers[tier] += 1
        out.append({"u": assemble(i, c, f), "li": t["li"], "lf": t["lf"]})
    return out, dict(tiers)


def _lb(n):
    return min(n, 6)


def metric_profile(toks):
    words = [tuple(t["u"]) for t in toks]
    return {"h2": L.bigram_conditional_entropy([g for w in words for g in w]),
            "f1": C74.f1_summary([list(w) for w in words])["f1"],
            "voc": collections.Counter(words),
            "ls": collections.Counter((w[0], _lb(len(w))) for w, t in zip(words, toks) if t["li"]),
            "le": collections.Counter((w[-1], _lb(len(w))) for w, t in zip(words, toks) if t["lf"])}


SCALAR = ("h2", "f1")
DIST = ("voc", "ls", "le")


def gap(pa, pb, m):
    if m in SCALAR:
        return pa[m] - pb[m]
    return js_counter(pa[m], pb[m])


def closure(ps, ph, pt, m, pf=None, prereg=False):
    """Deviation D2 (report): scalar closure 1 - |m(H) - m(T)| / |m(S) - m(T)| (overshoot is not
    rewarded); distance closure measured against the attainable floor d(T-FIT, T-HO).
    prereg=True gives the preregistered formulas."""
    if m in SCALAR and ps[m] == pt[m]:
        return float("nan")
    if m in SCALAR:
        if prereg:
            return (ps[m] - ph[m]) / (ps[m] - pt[m])
        return 1.0 - abs(ph[m] - pt[m]) / abs(ps[m] - pt[m])
    dst = js_counter(ps[m], pt[m])
    if dst == 0:
        return float("nan")
    if prereg:
        return 1.0 - js_counter(ph[m], pt[m]) / dst
    floor = js_counter(pf[m], pt[m])
    return (dst - js_counter(ph[m], pt[m])) / (dst - floor)


def block_halves(toks, seed=8401):
    bs = sorted({t["blk"] for t in toks})
    random.Random(seed).shuffle(bs)
    h = set(bs[:len(bs) // 2])
    return [t for t in toks if t["blk"] in h], [t for t in toks if t["blk"] not in h]


def swap_direction(tokens, src_side, seeds=SWAP_SEEDS, insample=False):
    """Preregistered: S = source HO, conditionals from T-FIT, compared with T-HO; noise reference
    T-FIT vs T-HO.  Deviation D3 (insample=True): S = all source tokens, conditionals from all
    T tokens, compared with all T; noise reference = the two bifolium-block halves of T; distance
    closures without floor (D2 scalar form)."""
    tgt_side = "B" if src_side == "A" else "A"
    if insample:
        src = [t for t in tokens if t["side"] == src_side]
        tho = [t for t in tokens if t["side"] == tgt_side]
        tfit = tho
        h1, h2 = block_halves(tho)
    else:
        src = [t for t in tokens if t["side"] == src_side and not t["fit"]]
        tfit = [t for t in tokens if t["side"] == tgt_side and t["fit"]]
        tho = [t for t in tokens if t["side"] == tgt_side and not t["fit"]]
        h1, h2 = tfit, tho
    cond = Conditionals(tfit)
    ps, pf, pt = metric_profile(src), metric_profile(tfit), metric_profile(tho)
    ph1, ph2 = (pf, pt) if not insample else (metric_profile(h1), metric_profile(h2))
    distort = {}
    if insample:
        # procedure distortion: T with its own edges (cores) redrawn from its own conditionals
        condT = Conditionals(tho)
        for kind in ("E", "C"):
            pd = metric_profile(hybrid(tho, condT, kind, 8499 + (kind == "C"))[0])
            distort[kind] = {m: abs(gap(pd, pt, m)) for m in SCALAR + DIST}
    use, gaps = [], {}
    for m in SCALAR + DIST:
        g_st = abs(gap(ps, pt, m))
        g_tt = abs(gap(ph1, ph2, m))
        if insample:
            g_tt = max(g_tt, distort["E"][m], distort["C"][m])
        ok = g_st > 0 and g_st >= 2 * g_tt
        gaps[m] = {"S_T": g_st, "Tfit_Tho": g_tt, "used": bool(ok)}
        if ok:
            use.append(m)
    per = {"E": collections.defaultdict(list), "C": collections.defaultdict(list)}
    tiers = {"E": collections.Counter(), "C": collections.Counter()}
    deltas, deltas_pre = [], []
    for s in seeds:
        cl, clp = {}, {}
        for kind in ("E", "C"):
            h, tr = hybrid(src, cond, kind, s * 2 + (kind == "C"))
            tiers[kind].update(tr)
            ph = metric_profile(h)
            cl[kind] = {m: closure(ps, ph, pt, m, None if insample else pf, prereg=False) if not insample
                        else closure_insample(ps, ph, pt, m) for m in SCALAR + DIST}
            clp[kind] = {m: closure(ps, ph, pt, m, pf, prereg=True) for m in SCALAR + DIST}
            for m in SCALAR + DIST:
                per[kind][m].append(cl[kind][m])
                per[kind]["prereg_" + m].append(clp[kind][m])
            per[kind]["_val_h2"].append(ph["h2"])
            per[kind]["_val_f1"].append(ph["f1"])
        if use:
            deltas.append(float(np.mean([cl["E"][m] - cl["C"][m] for m in use])))
            deltas_pre.append(float(np.mean([clp["E"][m] - clp["C"][m] for m in use])))
    summ = {k: {m: {"mean": float(np.nanmean(v)) if not np.all(np.isnan(v)) else float("nan"),
                    "sd": float(np.nanstd(v, ddof=1)) if np.sum(~np.isnan(v)) > 1 else float("nan")} for m, v in per[k].items()} for k in per}
    return {"src": src_side, "n_src": len(src), "n_tfit": len(tfit), "n_tho": len(tho),
            "metrics_used": use, "gaps": gaps,
            "values": {"S_h2": ps["h2"], "T_h2": pt["h2"], "S_f1": ps["f1"], "T_f1": pt["f1"],
                       "Tfit_h2": pf["h2"], "Tfit_f1": pf["f1"]},
            "closure": summ, "tiers": {k: dict(v) for k, v in tiers.items()},
            "delta_mean": float(np.mean(deltas)) if deltas else float("nan"),
            "delta_mean_prereg_formula": float(np.mean(deltas_pre)) if deltas_pre else float("nan"),
            "delta_sd": float(np.std(deltas, ddof=1)) if len(deltas) > 1 else float("nan")}


def closure_insample(ps, ph, pt, m):
    if m in SCALAR:
        return 1.0 - abs(ph[m] - pt[m]) / abs(ps[m] - pt[m])
    return 1.0 - js_counter(ph[m], pt[m]) / js_counter(ps[m], pt[m])


def swap_analysis(tokens, seeds=SWAP_SEEDS, insample=False):
    d = {s: swap_direction(tokens, s, seeds, insample) for s in ("A", "B")}
    ds = [d[s]["delta_mean"] for s in d if not math.isnan(d[s]["delta_mean"])]
    delta = float(np.mean(ds)) if ds else float("nan")
    dp = [d[s]["delta_mean_prereg_formula"] for s in d if not math.isnan(d[s]["delta_mean_prereg_formula"])]
    delta_pre = float(np.mean(dp)) if dp else float("nan")
    return {"A_to_B": d["A"], "B_to_A": d["B"], "delta": delta, "label": swap_label(delta),
            "delta_prereg_formula": delta_pre, "label_prereg_formula": swap_label(delta_pre)}


def swap_label(delta):
    if math.isnan(delta):
        return "NO GAP"
    return "EDGE" if delta >= 0.25 else "CORE" if delta <= -0.25 else "MIXED"


# ------------------------------------------------------------------ plants
def _h(s):
    return int(hashlib.md5(s.encode()).hexdigest(), 16)


def plant_edges(i, f):
    im = {"ch": "sh", "sh": "qo", "qo": "ch"}
    fm = {"y": "n", "n": "r", "r": "y"}
    return im.get(i, i), fm.get(f, f)


def plant_core(core, inv, phi=0.5, salt="pc84"):
    key = salt + "|" + ".".join(core)
    h = _h(key)
    if (h % 10000) / 10000.0 >= phi:
        return core
    rng = random.Random(h)
    j = rng.randrange(len(core))
    choices = [u for u in inv if u != core[j]]
    c = list(core)
    c[j] = rng.choice(choices)
    return tuple(c)


def substitution_key(letters, seed=1):
    alpha = sorted(letters)
    perm = alpha[:]
    random.Random(seed).shuffle(perm)
    return dict(zip(alpha, perm))
