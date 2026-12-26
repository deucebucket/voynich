#!/usr/bin/env python3
"""Round 49 shared code (prereg scripts49/PREREG49_READ_ORDER.md, issue #144).

A reading order is a permutation of the word tokens inside each block (page or paragraph).
The page/line/paragraph skeleton stays where it is; only the words move.  So the number of
usable adjacent pairs, the within-page shuffle null and the frequency spectrum are the same
for every order of one corpus, and next-word conditional entropy (nwce) can be compared
across orders directly.

Metrics are imported, not reimplemented:
  nwce          equals lib10.next_word_cond_entropy (checked in selftest), vectorised here
                for the key search
  battery       scripts15/world/features.word_order_stats / glyph_stats / invariant_stats /
                assemble, distance world.rank.dist with the round-15b scale and F8-zero weights
  line edges    scripts14/positional/profile.profile_stat  (round-37 M21/M22 js_first/js_last)
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import itertools
import json
import math
import pathlib
import random
import sys

import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
for sub in ("scripts10", "scripts15b", "scripts14"):
    sys.path.insert(0, str(BASE / sub))
import lib10 as L  # noqa: E402
import w15b as W  # noqa: E402
from world import features as F  # noqa: E402
from world import rank as K  # noqa: E402
from positional.profile import profile_stat  # noqa: E402

RES = BASE / "results49"
RES.mkdir(exist_ok=True)
N_TOK = W.FULL_N                      # 34,873, the round-15b size
N_NULL = 30
N_WORKERS = 4
KEY_LENGTHS = range(2, 9)
EXHAUSTIVE_MAX = 6
HC_RESTARTS = 8
CONTROL_LANGS = ["latin_bede", "italian_dante", "italian_prose", "hebrew_biblical", "arabic_quran"]

R15 = json.load(open(BASE / "results15b" / "ranking.json"))["full"]
S15 = np.array([R15["scale"][f] for f in W.FEATURES])


def _pool():
    pool = {}
    for line in open(BASE / "results15b" / "battery_full.jsonl"):
        r = json.loads(line)
        n, t, k = r["job"]
        if t == "none" and k == "full" and n != "voynich" and n in W.load_manifest() \
                and not W.load_manifest()[n]["variant_of"]:
            pool[n] = K.vec(r["features"])
    return pool


POOL = _pool()


# ------------------------------------------------------------------ corpora
def voynich():
    return [dict(t) for t in W.voynich10b()]


def language(name, offset=0):
    """Pool language on its round-15b skeleton; offset rotates the word list (PC seeds)."""
    words = list(W.WL._words(name))
    if offset:
        offset %= len(words)
        words = words[offset:] + words[:offset]
    recs = [{"w": "".join(u), "u": list(u)} for u in words[:N_TOK]]
    skel = L.shuffled_skeleton(W.WL._skel(), 15000 + W.WL._order().index(name))
    return L.apply_skeleton(recs, skel)


def shuffled_voynich(seed):
    return L.shuffle_tokens(voynich(), "within_page", 49000 + seed)


def timm(seed):
    sys.path.insert(0, str(BASE / "scripts37"))
    import sim37
    return [dict(t) for t in sim37.f3_timm(49100 + seed)[:N_TOK]]


# ------------------------------------------------------------------ structure
class Corpus:
    def __init__(self, tokens, label=""):
        self.tokens = tokens
        self.label = label
        self.n = len(tokens)
        w, idx = L.word_ids(tokens)
        self.w = w.astype(np.int64)
        self.V = len(idx)
        self.mask = L.pair_mask(tokens, 1, "page")
        self.pages = [np.array(p) for p in L.groups(tokens, "pg")]
        self.lines = {}               # page index -> list of line index arrays (page order)
        self.pars = []                # paragraph index arrays
        for pi_, p in enumerate(self.pages):
            ls, cur = [], [p[0]]
            for a, b in zip(p[:-1], p[1:]):
                if tokens[b]["ln"] != tokens[a]["ln"]:
                    ls.append(np.array(cur))
                    cur = []
                cur.append(b)
            ls.append(np.array(cur))
            self.lines[pi_] = ls
            cur = []
            for i in p:
                if tokens[i]["pi"] and cur:
                    self.pars.append(np.array(cur))
                    cur = []
                cur.append(i)
            self.pars.append(np.array(cur))
        self._units = {"page": self._unit_arrays(self.pages), "paragraph": self._unit_arrays(self.pars)}

    @staticmethod
    def _unit_arrays(blocks):
        pos = np.concatenate([np.arange(len(b)) for b in blocks])
        bid = np.concatenate([np.full(len(b), k) for k, b in enumerate(blocks)])
        tok = np.concatenate(blocks)
        lens = np.array([len(b) for b in blocks])
        start = np.array([b[0] for b in blocks])     # blocks are contiguous runs
        return {"pos": pos, "bid": bid, "tok": tok, "lens": lens, "start": start}

    # ---- fast nwce on a permutation (new position i reads word at perm[i])
    def nwce(self, perm=None):
        w = self.w if perm is None else self.w[perm]
        x, y = w[:-1][self.mask], w[1:][self.mask]
        hxy = _H(np.unique(x * self.V + y, return_counts=True)[1])
        hx = _H(np.bincount(x)[np.bincount(x) > 0])
        return hxy - hx

    def apply(self, perm, glyph_rev=False):
        out = []
        for i, t in enumerate(self.tokens):
            s = self.tokens[perm[i]]
            u = list(s["u"])[::-1] if glyph_rev else list(s["u"])
            d = dict(t)
            d["u"], d["w"] = u, "".join(u)
            out.append(d)
        return out


def _H(c):
    c = c[c > 0].astype(np.float64)
    p = c / c.sum()
    return float(-(p * np.log2(p)).sum())


# ------------------------------------------------------------------ fixed orders
def _perm_from_blocks(C, seqs):
    """seqs: list of (block positions in place order, source positions in reading order)."""
    perm = np.arange(C.n)
    for place, src in seqs:
        perm[place] = src
    return perm


def inverse(perm):
    inv = np.empty_like(perm)
    inv[perm] = np.arange(len(perm))
    return inv


def order_rev_lines(C):
    return _perm_from_blocks(C, [(C.pages[k], np.concatenate(C.lines[k][::-1])) for k in range(len(C.pages))])


def order_rtl(C):
    return _perm_from_blocks(C, [(C.pages[k], np.concatenate([l[::-1] for l in C.lines[k]])) for k in range(len(C.pages))])


def order_rev_page(C):
    return _perm_from_blocks(C, [(p, p[::-1]) for p in C.pages])


def order_boustro(C, which):
    return _perm_from_blocks(C, [(C.pages[k], np.concatenate([l[::-1] if j % 2 == which else l for j, l in enumerate(C.lines[k])]))
                                 for k in range(len(C.pages))])


def order_decimate(C, k):
    return _perm_from_blocks(C, [(p, np.concatenate([p[r::k] for r in range(k)])) for p in C.pages])


def _colwise(lines):
    m = max(len(l) for l in lines)
    return np.array([l[c] for c in range(m) for l in lines if c < len(l)])


def order_col_page(C):
    return _perm_from_blocks(C, [(C.pages[k], _colwise(C.lines[k])) for k in range(len(C.pages))])


def order_col_par(C):
    seqs = []
    lines_all = [l for k in range(len(C.pages)) for l in C.lines[k]]
    start_line = {}
    for l in lines_all:
        for i in l:
            start_line[i] = l
    for par in C.pars:
        ls, seen = [], set()
        for i in par:
            l = start_line[i]
            key = int(l[0])
            if key not in seen:
                seen.add(key)
                ls.append(np.array([x for x in l if par[0] <= x <= par[-1]]))
        seqs.append((par, _colwise(ls)))
    return _perm_from_blocks(C, seqs)


def fixed_orders(C):
    """Families A, C, D (word orders).  Each entry: name -> perm."""
    A = {"rev_lines": order_rev_lines(C), "rtl": order_rtl(C), "rev_page": order_rev_page(C),
         "boustro_odd": order_boustro(C, 1), "boustro_even": order_boustro(C, 0)}
    Cf = {}
    for k in range(2, 9):
        p = order_decimate(C, k)
        Cf[f"every{k}"] = p
        Cf[f"every{k}_inv"] = inverse(p)
    pc, pp = order_col_page(C), order_col_par(C)
    D = {"col_page": pc, "col_page_inv": inverse(pc), "col_par": pp, "col_par_inv": inverse(pp)}
    return {"A_line": A, "C_every_nth": Cf, "D_column": D}


# ------------------------------------------------------------------ columnar transposition
def columnar_perm(C, unit, key):
    """Decrypt a columnar transposition applied per block: the block was written in rows of
    width n=len(key) and read out column by column in key order (column key[0] first).
    Returns perm with new position (row i, col c) <- cipher position of that cell."""
    U = C._units[unit]
    n = len(key)
    key = np.asarray(key)
    h, r = U["lens"] // n, U["lens"] % n
    lens = h[:, None] + (np.arange(n)[None, :] < r[:, None])          # B x n, by column index
    lk = lens[:, key]                                                   # in read-out order
    st = np.zeros_like(lens)
    st[:, key] = np.cumsum(lk, axis=1) - lk                             # start of each column
    col, row = U["pos"] % n, U["pos"] // n
    src = U["start"][U["bid"]] + st[U["bid"], col] + row
    perm = np.arange(C.n)
    perm[U["tok"]] = src
    return perm


def _all_keys(n):
    return [tuple(p) for p in itertools.permutations(range(n))]


def _hillclimb(C, unit, n, rng, restarts=HC_RESTARTS):
    best_overall = None
    evals = 0
    for _ in range(restarts):
        key = list(range(n))
        rng.shuffle(key)
        cur = C.nwce(columnar_perm(C, unit, key))
        evals += 1
        while True:
            cand = []
            for i in range(n):
                for j in range(i + 1, n):
                    k2 = key[:]
                    k2[i], k2[j] = k2[j], k2[i]
                    cand.append(k2)
                for j in range(n):
                    if j != i:
                        k2 = key[:]
                        x = k2.pop(i)
                        k2.insert(j, x)
                        cand.append(k2)
            scores = [C.nwce(columnar_perm(C, unit, k)) for k in cand]
            evals += len(cand)
            b = int(np.argmin(scores))
            if scores[b] < cur - 1e-12:
                key, cur = cand[b], scores[b]
            else:
                break
        if best_overall is None or cur < best_overall[1]:
            best_overall = (tuple(key), cur)
    return best_overall, evals


def columnar_search(C, seed):
    """Family E: units page and paragraph, key lengths 2..8; exhaustive for n <= 6,
    steepest-descent hill climb (swap + relocate moves, HC_RESTARTS restarts) for n = 7, 8.
    Returns per (unit, n) the best key and its nwce, and the overall best."""
    rng = random.Random(seed)
    out = {}
    for unit in ("page", "paragraph"):
        for n in KEY_LENGTHS:
            if n <= EXHAUSTIVE_MAX:
                keys = _all_keys(n)
                sc = np.array([C.nwce(columnar_perm(C, unit, k)) for k in keys])
                b = int(np.argmin(sc))
                out[f"{unit}|{n}"] = {"key": list(keys[b]), "nwce": float(sc[b]), "evals": len(keys),
                                      "second": float(np.partition(sc, 1)[1]) if len(sc) > 1 else None}
            else:
                (k, s), ev = _hillclimb(C, unit, n, rng)
                out[f"{unit}|{n}"] = {"key": list(k), "nwce": float(s), "evals": ev}
    best = min(out, key=lambda q: out[q]["nwce"])
    return {"cells": out, "best": best, "best_key": out[best]["key"], "best_nwce": out[best]["nwce"]}


# ------------------------------------------------------------------ battery / scores
def null_means(tokens, n_seeds=N_NULL):
    """Within-page and glyph-within-word null means of the battery raw stats (30 seeds)."""
    wo = L.null_dist(F.word_order_stats, tokens, "within_page", n_seeds)
    gl = L.null_dist(F.glyph_stats, tokens, "glyph_within_word", n_seeds)
    nw = L.null_dist(L.next_word_cond_entropy, tokens, "within_page", n_seeds, keep_values=True)
    return {"wo": {k: v["null_mean"] for k, v in wo.items()}, "gl": {k: v["null_mean"] for k, v in gl.items()},
            "nwce_null_mean": nw["null_mean"], "nwce_null_sd": nw["null_sd"], "nwce_real": nw["real"]}


def battery_features(tokens, nm):
    wo = F.word_order_stats(tokens)
    gl = F.glyph_stats(tokens)
    inv = F.invariant_stats(tokens)
    return F.assemble(inv, wo, nm["wo"], gl, nm["gl"]), wo, gl


def d_nearest(feats, exclude_language=None):
    v = K.vec(feats)
    best = None
    for n, pv in POOL.items():
        if exclude_language and K.LANGUAGE_OF.get(n, n) == exclude_language:
            continue
        d = K.dist(v, pv, S15, W.W8)
        if best is None or d < best[0]:
            best = (d, n)
    return {"D": float(best[0]), "nearest": best[1]}


def full_score(tokens, nm, exclude_language=None):
    feats, wo, gl = battery_features(tokens, nm)
    dn = d_nearest(feats, exclude_language)
    p = profile_stat(tokens)
    return {"D_nearest": dn["D"], "nearest": dn["nearest"], "nwce": wo["nwce"],
            "nwce_ratio": wo["nwce"] / nm["nwce_null_mean"], "mi1_excess": wo["mi1"] - nm["wo"]["mi1"],
            "h2": gl["h2"], "lfirst_js": p.get("all|L_first_nonpi|js_first", float("nan")),
            "llast_js": p.get("all|L_last|js_last", float("nan"))}


def language_of(label):
    return K.LANGUAGE_OF.get(label, label) if label in POOL else None


# ------------------------------------------------------------------ one corpus, all families
def search_corpus(tokens, label, seed, nm=None, battery=True):
    """Run every word-order family and the glyph family on one corpus.
    Gains are original minus order (positive = more structure / closer to a language)."""
    C = Corpus(tokens, label)
    if nm is None:
        nm = null_means(tokens)
    base_nwce = C.nwce()
    den = nm["nwce_null_mean"]
    res = {"label": label, "seed": seed, "nwce_orig": base_nwce, "nwce_null_mean": den,
           "ratio_orig": base_nwce / den, "families": {}}
    perms = {}
    for fam, orders in fixed_orders(C).items():
        sc = {o: C.nwce(p) for o, p in orders.items()}
        b = min(sc, key=sc.get)
        res["families"][fam] = {"scores": {o: s / den for o, s in sc.items()}, "best": b,
                                "best_ratio": sc[b] / den, "gain": (base_nwce - sc[b]) / den}
        perms[fam] = orders[b]
    cs = columnar_search(C, seed)
    res["families"]["E_columnar"] = {"cells": {k: {**v, "ratio": v["nwce"] / den} for k, v in cs["cells"].items()},
                                     "best": cs["best"], "best_key": cs["best_key"],
                                     "best_ratio": cs["best_nwce"] / den, "gain": (base_nwce - cs["best_nwce"]) / den}
    unit, n = cs["best"].split("|")
    perms["E_columnar"] = columnar_perm(C, unit, cs["best_key"])
    if battery:
        excl = language_of(label)
        orig = full_score(tokens, nm, excl)
        res["orig_score"] = orig
        for fam, p in perms.items():
            s = full_score(C.apply(p), nm, excl)
            res["families"][fam]["best_score"] = s
            res["families"][fam]["D_gain"] = orig["D_nearest"] - s["D_nearest"]
        # family B: glyph orders, chosen by battery D (word-level stats are invariant under
        # glyph reversal; mirror = glyph reversal + right-to-left within the line)
        gs = {"glyph_rev": full_score(C.apply(np.arange(C.n), glyph_rev=True), nm, excl),
              "mirror": full_score(C.apply(order_rtl(C), glyph_rev=True), nm, excl)}
        b = min(gs, key=lambda o: gs[o]["D_nearest"])
        res["families"]["B_glyph"] = {"scores": gs, "best": b, "best_score": gs[b],
                                      "D_gain": orig["D_nearest"] - gs[b]["D_nearest"],
                                      "gain": orig["D_nearest"] - gs[b]["D_nearest"]}
    return res


def selftest():
    v = voynich()
    C = Corpus(v, "voynich")
    a, b = C.nwce(), L.next_word_cond_entropy(v)
    assert abs(a - b) < 1e-9, (a, b)
    for unit in ("page", "paragraph"):
        for key in ([2, 0, 1], [3, 1, 4, 0, 2], [6, 2, 5, 0, 3, 1, 4]):
            p = columnar_perm(C, unit, key)
            assert sorted(p.tolist()) == list(range(C.n))
            enc = inverse(p)
            # encrypt then decrypt is the identity
            assert np.array_equal(enc[p], np.arange(C.n))
    for fam, orders in fixed_orders(C).items():
        for o, p in orders.items():
            assert sorted(p.tolist()) == list(range(C.n)), o
            for pg in C.pages:            # orders stay inside the page
                assert set(p[pg].tolist()) == set(pg.tolist()), o
    print("selftest ok", a, len(C.pages), len(C.pars))


if __name__ == "__main__":
    selftest()
