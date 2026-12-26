#!/usr/bin/env python3
"""Round 74 shared code (prereg scripts74/PREREG74_BOUNDARY_CORES_CARVING.md).

- One-glyph boundary F1: round 44's definition (lm44.rank_map / to_stream / fold_split, KN order 2,
  boundary predicted when P(boundary | previous symbol) > 0.5, lm44.boundary_stats).  A vectorised
  level-2 KN boundary probability is used for speed; `check_fast()` verifies it against lm44.KN.
- Glyph-shuffle null (units permuted inside each word).
- Edge-unit identification and stripping, h2 measures (Part B).
- Simulator generation for rounds 37/47/53/54/58 with a local cache.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import sys, json, math, random, pathlib, collections, importlib
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE / "scripts44"))
sys.path.insert(0, str(BASE / "scripts10"))
import lm44 as M  # noqa: E402
import lib10 as L  # noqa: E402

RES = BASE / "results74"
RES.mkdir(exist_ok=True)
CACHE = RES / "cache"           # not committed (rebuildable)
CACHE.mkdir(exist_ok=True)
V = M.V
BND = M.BND
NULL_SEEDS = list(range(7401, 7431))


# ------------------------------------------------------------------ boundary F1
def kn2_pbnd(train, test):
    """P(boundary | previous symbol) at KN level 2 for every test position, identical to
    lm44.KN(train, 2).score(test)[1][2]."""
    train = np.asarray(train, dtype=np.int64)
    test = np.asarray(test, dtype=np.int64)
    big = np.zeros((V, V), dtype=np.int64)
    np.add.at(big, (train[:-1], train[1:]), 1)
    # level 2 (top order): raw bigram counts
    vals = big[big > 0]
    n1, n2 = int((vals == 1).sum()), int((vals == 2).sum())
    D2 = n1 / (n1 + 2 * n2) if n1 + 2 * n2 > 0 else 0.5
    # level 1: continuation counts (number of distinct left contexts)
    stat1 = (big > 0).sum(0)
    v1 = stat1[stat1 > 0]
    m1, m2 = int((v1 == 1).sum()), int((v1 == 2).sum())
    D1 = m1 / (m1 + 2 * m2) if m1 + 2 * m2 > 0 else 0.5
    tot1 = stat1.sum()
    typ1 = int((stat1 > 0).sum())
    p1 = max(stat1[BND] - D1, 0) / tot1 + D1 * typ1 / tot1 * (1.0 / V) if tot1 else 1.0 / V
    tot2 = big.sum(1)
    typ2 = (big > 0).sum(1)
    with np.errstate(divide="ignore", invalid="ignore"):
        p2 = np.where(tot2 > 0, np.maximum(big[:, BND] - D2, 0) / np.maximum(tot2, 1)
                      + D2 * typ2 / np.maximum(tot2, 1) * p1, p1)
    pb = np.empty(len(test))
    pb[0] = p1
    pb[1:] = p2[test[:-1]]
    return pb


def fast_splits(words, k=10):
    """Same train/val/test streams as lm44.fold_split(words, f) for f = 0..k-1, built from one
    full stream by slicing (checked against lm44.fold_split in check_splits)."""
    rmap = M.rank_map(words)
    s = M.to_stream(words, rmap)
    ends = np.cumsum([len(w) + 1 for w in words])
    starts = np.concatenate([[0], ends[:-1]])
    n = len(words)
    cut = [round(i * n / k) for i in range(k + 1)]
    off = lambda wi: int(starts[wi]) if wi < n else len(s)
    seg = lambda a, b: s[off(a):off(b)]
    out = []
    for f in range(k):
        g = (f + 1) % k
        a, b = cut[g], cut[g + 1]
        mid = a + (b - a) // 2
        te = seg(cut[f], cut[f + 1])
        va = seg(a, mid)
        parts = []
        for i in range(k):
            if i == f:
                continue
            parts.append(seg(mid, b) if i == g else seg(cut[i], cut[i + 1]))
        out.append((np.concatenate(parts), va, te))
    return out


def check_splits(words):
    fs = fast_splits(words)
    return all(all(np.array_equal(x, y) for x, y in zip(fs[f], M.fold_split(words, f))) for f in range(10))


def f1_folds(words, folds=range(10)):
    out = []
    sp = fast_splits(words)
    for f in folds:
        tr, va, te = sp[f]
        pb = kn2_pbnd(tr, te)
        out.append(M.boundary_stats(pb, te))
    return out


def f1_summary(words):
    fs = f1_folds(words)
    f1 = [r["f1"] for r in fs]
    return {"f1": float(np.mean(f1)), "f1_sd_folds": float(np.std(f1, ddof=1)), "f1_fold0": f1[0],
            "acc": float(np.mean([r["acc"] for r in fs])), "base": float(np.mean([r["base"] for r in fs])),
            "n_words": len(words), "n_units": int(sum(len(w) for w in words))}


def check_fast(named_words):
    """Compare the vectorised KN-2 boundary decisions with lm44.KN(train, 2) (folds 0 and 5)."""
    rep = {}
    for name, w in named_words.items():
        for f in (0, 5):
            tr, va, te = M.fold_split(w, f)
            kn = M.KN(tr, 2)
            _, pbs = kn.score(te)
            ref = pbs[2]
            fast = kn2_pbnd(tr, te)
            rep[f"{name}.f{f}"] = {"max_abs_diff": float(np.max(np.abs(ref - fast))),
                                   "f1_ref": M.boundary_stats(ref, te)["f1"],
                                   "f1_fast": M.boundary_stats(fast, te)["f1"],
                                   "decisions_equal": bool(np.array_equal(ref > 0.5, fast > 0.5))}
    return rep


def glyph_shuffle(words, seed):
    rng = random.Random(seed)
    out = []
    for w in words:
        w = list(w)
        rng.shuffle(w)
        out.append(w)
    return out


def null_summary(obs, vals):
    vals = np.asarray(vals, dtype=float)
    mu, sd = float(vals.mean()), float(vals.std(ddof=1))
    return {"obs": float(obs), "null_mean": mu, "null_sd": sd,
            "z": float((obs - mu) / sd) if sd > 0 else float("nan"),
            "ratio": float(obs / mu) if mu else float("nan"), "n_seeds": len(vals)}


def f1_with_null(words, seeds=NULL_SEEDS):
    s = f1_summary(words)
    nv = [f1_summary(glyph_shuffle(words, sd))["f1"] for sd in seeds]
    s["null"] = null_summary(s["f1"], nv)
    return s


# ------------------------------------------------------------------ Part B
def edge_sets(words, thr=0.70, nmin=100):
    n, ini, fin = collections.Counter(), collections.Counter(), collections.Counter()
    for w in words:
        if len(w) < 2:
            continue
        for g in w:
            n[g] += 1
        ini[w[0]] += 1
        fin[w[-1]] += 1
    I = sorted(g for g in n if n[g] >= nmin and ini[g] / n[g] >= thr)
    F = sorted(g for g in n if n[g] >= nmin and fin[g] / n[g] >= thr)
    info = {g: {"n": n[g], "init_share": ini[g] / n[g], "final_share": fin[g] / n[g]} for g in set(I) | set(F)}
    return I, F, info


def strip(words, I, F):
    I, F = set(I), set(F)
    out = []
    for w in words:
        w = list(w)
        if len(w) >= 2 and w[0] in I:
            w = w[1:]
        if len(w) >= 2 and w[-1] in F:
            w = w[:-1]
        out.append(w)
    return out


def h2_cat(words):
    return L.bigram_conditional_entropy([g for w in words for g in w])


def h2_in(words):
    """H(X2|X1) over adjacent unit pairs inside words only (plug-in)."""
    pc = collections.Counter()
    for w in words:
        for a, b in zip(w[:-1], w[1:]):
            pc[(a, b)] += 1
    if not pc:
        return 0.0
    cc = collections.Counter()
    for (a, _), v in pc.items():
        cc[a] += v
    return L._H_counts(list(pc.values())) - L._H_counts(list(cc.values()))


def shape(words):
    return {"inventory": len({g for w in words for g in w}),
            "mean_len": float(np.mean([len(w) for w in words])) if words else 0.0}


# ------------------------------------------------------------------ corpora
_C44 = {}


def c44():
    if not _C44:
        _C44.update(M.build_all())
    return _C44


def voynich_words():
    return [t["u"] for t in M.voynich_tokens()]


def voynich_halves():
    toks = M.voynich_tokens()
    n = len(toks)
    return {"voynich_currierA": [t["u"] for t in toks if t.get("cu") == "A"],
            "voynich_currierB": [t["u"] for t in toks if t.get("cu") == "B"],
            "voynich_first_half": [t["u"] for t in toks[:n // 2]],
            "voynich_second_half": [t["u"] for t in toks[n // 2:]]}


def pool_corpora():
    """15b pool corpora (no '__' variants), size-matched to Voynich's unit count."""
    nu = M.load_meta()["voynich_units"] if (M.CACHE / "meta44.json").exists() else None
    if nu is None:
        c44()
        nu = M.load_meta()["voynich_units"]
    out, flags = {}, {}
    for p in sorted(M.POOL15.glob("*.json")):
        name = p.stem
        if "__" in name:
            continue
        words = M._load_words("pool:" + name)
        tot = sum(len(w) for w in words)
        if tot >= nu:
            out[name] = M.size_match(words, nu)
            flags[name] = "size-matched"
        else:
            out[name] = words
            flags[name] = f"whole ({tot} units, {tot / nu:.2f} of Voynich)"
    return out, flags


def plant_terminal(words, p, seed, cls=("X", "Y", "Z")):
    rng = random.Random(seed)
    return [list(w) + [rng.choice(cls)] if rng.random() < p else list(w) for w in words]


# ------------------------------------------------------------------ simulators
SIM_MODULES = {"37": ("scripts37", "sim37"), "47": ("scripts47", "sim47"), "53": ("scripts53", "sim53"),
               "54": ("scripts54", "sim54"), "58": ("scripts58", "sim58")}


def sim_module(r):
    d, m = SIM_MODULES[r]
    sys.path.insert(0, str(BASE / d))
    return importlib.import_module(m)


def sim_settings(r):
    mod = sim_module(r)
    return [s[1] if r == "37" else s[0] for s in mod.SETTINGS]


def sim_family(r, name):
    if r == "37":
        fam = {"F1": "verbose", "F2": "abbreviation", "F3": "selfcite", "F4": "grille", "F5": "negative"}
        return fam[sim_module("37").FAMILY[name]]
    if name.startswith("VOY_"):
        return "negative"
    if r == "47":
        f = sim_module("47").FAMILY[name]
        return {"F1": "verbose", "F2": "abbreviation", "F3": "selfcite", "F4": "grille", "GSC": "selfcite"}[f]
    if r == "53":
        return {"LG_grille": "grille", "LG_abbr": "abbreviation"}.get(name, "selfcite")
    if r == "54":
        return {"W_rugg": "grille", "W_slot": "grille", "W_timmL": "selfcite", "W_abbrLat": "abbreviation",
                "W_abbrIt": "abbreviation", "W_verbLat": "verbose"}.get(name, "grille")
    if r == "58":
        return "abbreviation" if name.startswith("A_") else "verbose"
    raise KeyError(r)


LINE_GRAMMAR_GRILLE = {("53", "LG_grille"), ("54", "W_grilleF"), ("54", "W_grilleF_G53"),
                       ("54", "W_grilleF_noPO"), ("54", "W_rugg"), ("54", "W_slot")}


def sim_words(r, name, seed):
    f = CACHE / f"sim_{r}_{name}_{seed}.json"
    if f.exists():
        return json.load(open(f))
    mod = sim_module(r)
    toks = mod.make(name, seed)
    words = [list(t["u"]) for t in toks if t.get("u")]
    json.dump(words, open(f, "w"))
    return words


def jdump(obj, path):
    def clean(o):
        if isinstance(o, dict):
            return {str(k): clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, float) and not math.isfinite(o):
            return None
        return o
    pathlib.Path(path).write_text(json.dumps(clean(obj), indent=1))
