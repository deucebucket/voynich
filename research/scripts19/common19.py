#!/usr/bin/env python3
"""Round 19 shared code: array text object, shuffles, near-copy lookup, synthetic-text
builders for positive controls, and a fork-based pool (max 4 workers).

All corpora come from lib10.load_corpus(name, version="10b") (corrected round-10b corpus).
Word units are the lib10 units (glyphs for Voynich, letters for controls and synthetic texts).
"""
import sys, json, pathlib, random, collections, multiprocessing as mp
import numpy as np
from scipy.stats import rankdata

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts10"))
import lib10 as L  # noqa: E402

RES = BASE / "results19"
RES.mkdir(exist_ok=True)
VERSION = "10b"
LANG = ["latin_bede", "latin_caesar", "italian_dante", "italian_prose"]
MAXW = 4


# ------------------------------------------------------------------ text object
class Text:
    """Array view of a token list.  wid: word id per token; types[wid] = unit tuple."""

    def __init__(self, tokens, name=""):
        self.name = name
        self.tokens = tokens
        idx, types, strs = {}, [], []
        wid = np.empty(len(tokens), dtype=np.int64)
        for i, t in enumerate(tokens):
            k = idx.get(t["w"])
            if k is None:
                k = idx[t["w"]] = len(types)
                types.append(tuple(t["u"]))
                strs.append(t["w"])
            wid[i] = k
        self.wid, self.types, self.strs, self.V = wid, types, strs, len(types)
        self.widx = idx
        n = len(tokens)
        self.n = n
        self.pg = self._ids("pg")
        self.ln = self._ids("ln")
        self.li = np.array([bool(t["li"]) for t in tokens])
        self.lf = np.array([bool(t["lf"]) for t in tokens])
        self.pi = np.array([bool(t["pi"]) for t in tokens])
        self.brk = np.array([bool(t.get("brk")) for t in tokens])
        self.cu = np.array([t.get("cu") or "" for t in tokens])
        self.se = np.array([t.get("se") or "" for t in tokens])
        self.cbrk = np.cumsum(self.brk)
        # same-line adjacent pair usable: i, i+1
        self.M = (self.ln[:-1] == self.ln[1:]) & ~self.brk[1:]
        self._nk = None

    def _ids(self, key):
        out = np.empty(len(self.tokens), dtype=np.int64)
        k, prev = -1, object()
        for i, t in enumerate(self.tokens):
            if t[key] != prev:
                k += 1
                prev = t[key]
            out[i] = k
        return out

    @property
    def npages(self):
        return int(self.pg.max()) + 1

    def pair_ok(self, o):
        """same line and no brk in (i, i+o]  for i in 0..n-o-1"""
        return (self.ln[:-o] == self.ln[o:]) & ((self.cbrk[o:] - self.cbrk[:-o]) == 0)

    # near-copy lookup -------------------------------------------------------
    def near_keys(self):
        if self._nk is None:
            S, D = collections.defaultdict(list), collections.defaultdict(list)
            for k, t in enumerate(self.types):
                for i in range(len(t)):
                    S[t[:i] + ("*",) + t[i + 1:]].append(k)
                    D[t[:i] + t[i + 1:]].append(k)
            pairs = set()
            for lst in S.values():
                if len(lst) > 1:
                    for a in lst:
                        for b in lst:
                            if a != b:
                                pairs.add((a, b))
            for k, t in enumerate(self.types):
                for b in D.get(t, ()):  # t is a deletion-variant of b
                    if b != k:
                        pairs.add((k, b))
                        pairs.add((b, k))
            keys = np.array(sorted(a * self.V + b for a, b in pairs), dtype=np.int64)
            self._nk = keys
        return self._nk

    def near(self, a, b, include_identical=False):
        K = self.near_keys()
        key = a.astype(np.int64) * self.V + b
        if len(K) == 0:
            hit = np.zeros(len(key), dtype=bool)
        else:
            pos = np.searchsorted(K, key)
            pos[pos >= len(K)] = len(K) - 1
            hit = K[pos] == key
        if include_identical:
            hit |= (a == b)
        return hit

    # paragraph structure ----------------------------------------------------
    def para_ids(self):
        brk = self.pi.copy()
        brk[1:] |= self.pg[1:] != self.pg[:-1]
        brk[0] = True
        return np.cumsum(brk) - 1

    def para_final(self):
        pf = np.zeros(self.n, dtype=bool)
        pf[-1] = True
        pf[:-1] = self.pi[1:] | (self.pg[1:] != self.pg[:-1])
        return pf


def load_text(name, seg="pseudo"):
    return Text(L.load_corpus(name, seg=seg, version=VERSION), name)


def page_perm(T, rng):
    """order such that new_wid = wid[order] is a within-page shuffle (pages contiguous)."""
    return np.lexsort((rng.random(T.n), T.pg))


def shuffled_wid(T, seed, kind="within_page"):
    rng = np.random.default_rng(seed)
    if kind == "within_page":
        return T.wid[page_perm(T, rng)]
    if kind == "within_line":
        return T.wid[np.lexsort((rng.random(T.n), T.ln))]
    raise ValueError(kind)


# ------------------------------------------------------------------ stats helpers
def summ(real, vals):
    vals = np.asarray(vals, dtype=float)
    vals = vals[~np.isnan(vals)]
    if len(vals) < 2 or real is None or (isinstance(real, float) and np.isnan(real)):
        return {"real": None if real is None else float(real), "null_mean": None, "null_sd": None, "z": None, "ratio": None, "n_seeds": int(len(vals))}
    m, s = float(vals.mean()), float(vals.std(ddof=1))
    return {"real": float(real), "null_mean": m, "null_sd": s,
            "z": (float(real) - m) / s if s > 1e-12 else None,
            "ratio": float(real) / m if abs(m) > 1e-12 else None,
            "null_min": float(vals.min()), "null_max": float(vals.max()), "n_seeds": int(len(vals))}


def spearman(x, y):
    if len(x) < 5:
        return float("nan")
    rx, ry = rankdata(x), rankdata(y)
    rx, ry = rx - rx.mean(), ry - ry.mean()
    d = np.sqrt((rx ** 2).sum() * (ry ** 2).sum())
    return float((rx * ry).sum() / d) if d > 0 else float("nan")


# ------------------------------------------------------------------ pool (fork, globals)
_G = {}


def set_globals(**kw):
    _G.update(kw)


def _call(args):
    fn, a = args
    return fn(a)


def pmap(fn, items, workers=MAXW):
    """fork pool; fn must be a module-level function reading shared data from _G."""
    workers = min(workers, MAXW)
    ctx = mp.get_context("fork")
    with ctx.Pool(workers) as p:
        return p.map(_call, [(fn, a) for a in items], chunksize=1)


def dump(obj, name):
    with open(RES / name, "w") as f:
        json.dump(obj, f, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))


# ------------------------------------------------------------------ synthetic text builders
def tokens_like(tokens, words):
    """Copy the skeleton of tokens, replacing words (strings); units = letters."""
    out = []
    for t, w in zip(tokens, words):
        t = dict(t)
        t["w"], t["u"] = w, list(w)
        t["brk"] = False
        out.append(t)
    return out


def bede_tokens():
    return L.load_corpus("latin_bede", seg="pseudo", version=VERSION)


def unigram_sampler(tokens, rng):
    c = collections.Counter(t["w"] for t in tokens)
    words = list(c)
    p = np.array([c[w] for w in words], dtype=float)
    p /= p.sum()
    return words, p
