#!/usr/bin/env python3
"""Round 21, Test B (#144): keyed reading orders.

Every order is a permutation of the word tokens inside each page.  Score:
  S1 = H(W[i+1] | W[i]) over adjacent pairs within a page (lib10.next_word_cond_entropy definition)
  S2 = top-50 mutual information at distance 1 (lib10.word_mi, top_k=50)
each against 100 within-page shuffles (lift1 = shuffle mean - S1, ratio1 = S1 / mean, ratio2 = S2 / mean).
Stages:  controls -> results21/testB_controls.json ;  voynich -> results21/testB_voynich.json
Criteria: results21/criteria.json + amendments 1-3.
"""
import sys, re, collections
import numpy as np
from common21 import L, VERSION, RES, dump, load, pmap, _G

NSHUF, NREP, NBOOT, NKEYPERM, NPLANTPERM = 100, 30, 300, 40, 200  # amendment 4
ZWIN = 3.5
_AT = re.compile(r"@\d+;?")
VCLASSES = ["gallows_all", "k", "t", "p", "f", "bench", "i", "e", "o", "a", "y", "d", "l", "r", "n", "m", "q", "s", "n_glyphs", "glyphs_first_word"]


# ------------------------------------------------------------------ corpus arrays
class Corp:
    def __init__(self, tokens, name, classes=None):
        self.name = name
        self.n = n = len(tokens)
        idx = {}
        self.wid = np.array([idx.setdefault(t["w"], len(idx)) for t in tokens], dtype=np.int64)
        self.V = len(idx)
        self.pg = L._run_ids(tokens, "pg")
        self.ln = L._run_ids(tokens, "ln")
        if "par" in tokens[0]:
            self.par = L._run_ids(tokens, "par")
        else:
            b = np.array([bool(t["pi"]) for t in tokens])
            b[1:] |= self.pg[1:] != self.pg[:-1]
            b[0] = True
            self.par = np.cumsum(b) - 1
        self.page_names = [tokens[i[0]]["pg"] for i in L.groups(tokens, "pg")]
        self.ulen = np.array([len(t["u"]) for t in tokens], dtype=np.int64)
        strs = [_AT.sub("", t["w"]) for t in tokens]
        if classes is None:  # Voynich glyph classes
            self.classes = VCLASSES
            cols = []
            for c in VCLASSES[:-2]:
                if c == "gallows_all":
                    cols.append([sum(s.count(g) for g in "ktpf") for s in strs])
                elif c == "bench":
                    cols.append([s.count("ch") + s.count("sh") for s in strs])
                elif c == "s":
                    cols.append([s.count("s") - s.count("sh") for s in strs])
                else:
                    cols.append([s.count(c) for s in strs])
        else:
            if classes == "auto":  # the corpus's 18 most frequent letters
                cnt = collections.Counter("".join(strs))
                classes = [a for a, _ in cnt.most_common(18)]
            self.classes = list(classes) + ["n_glyphs", "glyphs_first_word"]
            cols = [[s.count(c) for s in strs] for c in classes]
        self.C = np.array(cols, dtype=np.int64).T  # tokens x (classes - 2)
        self.finish()

    def finish(self):
        self._kc = {}
        self.lines = [np.array(g) for g in _runs(self.ln)]
        self.pars = [np.array(g) for g in _runs(self.par)]
        self.pages = [np.array(g) for g in _runs(self.pg)]
        self.line_pg = np.array([self.pg[l[0]] for l in self.lines])
        self.par_pg = np.array([self.pg[l[0]] for l in self.pars])
        self.npages = len(self.pages)
        cnt = np.bincount(self.wid, minlength=self.V)
        order = np.argsort(-cnt, kind="stable")
        self.remap = np.full(self.V, 50, dtype=np.int64)
        self.remap[order[:50]] = np.arange(min(50, self.V))
        self.same = self.pg[1:] == self.pg[:-1]

    def reindexed(self, perm, name):
        """token contents moved by perm (new[j] = old[perm[j]]); layout stays"""
        c = object.__new__(Corp)
        c.__dict__.update(self.__dict__)
        c.name, c.wid, c.ulen, c.C = name, self.wid[perm], self.ulen[perm], self.C[perm]
        c.finish()
        return c

    def subset(self, page_idx, name):
        keep = np.isin(self.pg, page_idx)
        c = object.__new__(Corp)
        c.__dict__.update(self.__dict__)
        c.name, c.n = name, int(keep.sum())
        c.wid, c.ulen, c.C = self.wid[keep], self.ulen[keep], self.C[keep]
        for k in ("pg", "ln", "par"):
            setattr(c, k, np.unique(getattr(self, k)[keep], return_inverse=True)[1])
        c.page_names = [self.page_names[i] for i in sorted(page_idx)]
        c.finish()
        return c

    # line / page keys from glyph-class counts
    def line_keys(self, ci):
        if ("l", ci) not in self._kc:
            self._kc[("l", ci)] = self._line_keys(ci)
        return self._kc[("l", ci)]

    def page_keys(self, ci):
        if ("p", ci) not in self._kc:
            self._kc[("p", ci)] = self._page_keys(ci)
        return self._kc[("p", ci)]

    def _line_keys(self, ci):
        if self.classes[ci] == "n_glyphs":
            return np.array([self.ulen[l].sum() for l in self.lines])
        if self.classes[ci] == "glyphs_first_word":
            return np.array([self.ulen[l[0]] for l in self.lines])
        return np.array([self.C[l, ci].sum() for l in self.lines])

    def _page_keys(self, ci):
        if self.classes[ci] == "n_glyphs":
            return np.array([self.ulen[p].sum() for p in self.pages])
        if self.classes[ci] == "glyphs_first_word":
            return np.array([self.ulen[p[0]] for p in self.pages])
        return np.array([self.C[p, ci].sum() for p in self.pages])


def _runs(ids):
    cut = np.flatnonzero(np.diff(ids)) + 1
    return np.split(np.arange(len(ids)), cut)


# ------------------------------------------------------------------ scores
def _H(c):
    c = c[c > 0].astype(float)
    t = c.sum()
    return float(np.log2(t) - (c * np.log2(c)).sum() / t)


def S1(corp, w):
    x, y = w[:-1][corp.same], w[1:][corp.same]
    return _H(np.unique(x * corp.V + y, return_counts=True)[1]) - _H(np.bincount(x))


def S2(corp, w):
    r = corp.remap[w]
    x, y = r[:-1][corp.same], r[1:][corp.same]
    return _H(np.bincount(x)) + _H(np.bincount(y)) - _H(np.bincount(x * 51 + y))


def score(corp, perm):
    w = corp.wid[perm]
    return S1(corp, w), S2(corp, w)


# ------------------------------------------------------------------ order primitives
_PAT = {}


def _pattern(n, k):
    """(read, write) local permutations of a unit of n words for step k (cached)"""
    p = _PAT.get((n, k))
    if p is None:
        rd = np.concatenate([np.arange(r, n, k) for r in range(k)])
        wr = np.empty(n, dtype=np.int64)
        wr[rd] = np.arange(n)
        p = _PAT[(n, k)] = (rd, wr)
    return p


def step_read(idx, k):
    if k < 2 or len(idx) < k + 1:
        return idx
    return idx[_pattern(len(idx), int(k))[0]]


def step_write(idx, k):
    """inverse of step_read: step_write(step_read(x, k), k) == x"""
    if k < 2 or len(idx) < k + 1:
        return idx
    return idx[_pattern(len(idx), int(k))[1]]


def rot(idx, k):
    return np.roll(idx, -int(k % len(idx)))


def per_unit(units, fn, keys=None):
    if keys is None:
        return np.concatenate([fn(u) for u in units])
    return np.concatenate([fn(u, k) for u, k in zip(units, keys)])


def fixed_orders(c):
    o = {"original": np.arange(c.n)}
    o["reverse_words"] = per_unit(c.lines, lambda u: u[::-1])
    o["reverse_page"] = per_unit(c.pages, lambda u: u[::-1])
    lines_by_page = [[] for _ in range(c.npages)]
    for l in c.lines:
        lines_by_page[c.pg[l[0]]].append(l)
    o["reverse_lines"] = np.concatenate([np.concatenate(ls[::-1]) for ls in lines_by_page])
    col = []
    for ls in lines_by_page:
        m = max(len(l) for l in ls)
        col.append(np.array([l[j] for j in range(m) for l in ls if len(l) > j]))
    o["column"] = np.concatenate(col)
    for which, nm in ((1, "odd"), (0, "even")):
        o["boustrophedon_" + nm] = np.concatenate([np.concatenate([l[::-1] if i % 2 == which else l for i, l in enumerate(ls)]) for ls in lines_by_page])
    for scope, units in (("line", c.lines), ("paragraph", c.pars), ("page", c.pages)):
        for k in range(2, 13):
            o[f"step_{scope}_k{k}_read"] = per_unit(units, lambda u: step_read(u, k))
            o[f"step_{scope}_k{k}_write"] = per_unit(units, lambda u: step_write(u, k))
    return o


def glyph_orders(c, line_key_perm=None, page_key_perm=None):
    """glyph-count keyed orders.  *_perm: permutations of the key vectors (for the null)."""
    o = {}
    ll = np.array([len(l) for l in c.lines])
    for ci, cls in enumerate(c.classes):
        lk = c.line_keys(ci)
        if line_key_perm is not None:
            lk = lk[line_key_perm]
        k = lk % ll
        o[f"glyph_line_self_{cls}_read"] = per_unit(c.lines, step_read, k)
        o[f"glyph_line_self_{cls}_write"] = per_unit(c.lines, step_write, k)
        o[f"glyph_line_self_{cls}_rot"] = per_unit(c.lines, rot, k)
        pk = c.page_keys(ci)
        if page_key_perm is not None:
            pk = pk[page_key_perm]
        k = pk[c.line_pg] % ll
        o[f"glyph_page_mod_{cls}_read"] = per_unit(c.lines, step_read, k)
        o[f"glyph_page_mod_{cls}_write"] = per_unit(c.lines, step_write, k)
    return o


def plant_orders(c, keys):
    """keys: {name: per-page count vector}"""
    o = {}
    ll = np.array([len(l) for l in c.lines])
    lines_by_page = [[] for _ in range(c.npages)]
    for l in c.lines:
        lines_by_page[c.pg[l[0]]].append(l)

    def big(u, cnt):
        return int(cnt) if 2 <= cnt < len(u) else int(cnt % len(u))
    for nm, cv in keys.items():
        cv = np.asarray(cv).astype(np.int64)
        k = cv[c.line_pg] % ll
        o[f"plant_{nm}_line_mod_read"] = per_unit(c.lines, step_read, k)
        o[f"plant_{nm}_line_mod_write"] = per_unit(c.lines, step_write, k)
        o[f"plant_{nm}_line_rot"] = per_unit(c.lines, rot, k)
        o[f"plant_{nm}_page_step_read"] = per_unit(c.pages, lambda u, x: step_read(u, big(u, x)), cv)
        o[f"plant_{nm}_page_step_write"] = per_unit(c.pages, lambda u, x: step_write(u, big(u, x)), cv)
        o[f"plant_{nm}_par_step_read"] = per_unit(c.pars, lambda u, x: step_read(u, big(u, x)), cv[c.par_pg])
        o[f"plant_{nm}_par_step_write"] = per_unit(c.pars, lambda u, x: step_write(u, big(u, x)), cv[c.par_pg])
        o[f"plant_{nm}_page_rot"] = per_unit(c.pages, rot, cv)
        o[f"plant_{nm}_line_start"] = np.concatenate([np.concatenate(ls[int(x) % len(ls):] + ls[:int(x) % len(ls)]) for ls, x in zip(lines_by_page, cv)])
    return o


# ------------------------------------------------------------------ nulls (workers read _G["c"])
def _shuf(seed):
    c = _G["c"]
    rng = np.random.default_rng(seed)
    return score(c, np.lexsort((rng.random(c.n), c.pg)))


def _lineintact(seed):
    c = _G["c"]
    rng = np.random.default_rng(seed)
    lp = np.lexsort((rng.random(len(c.lines)), c.line_pg))
    flip = rng.random(len(c.lines)) < 0.5
    return score(c, np.concatenate([c.lines[i][::-1] if flip[i] else c.lines[i] for i in lp]))


def _boot(seed):
    c, P = _G["c"], _G["boot_perms"]
    rng = np.random.default_rng(seed)
    wts = np.bincount(rng.integers(0, c.npages, c.npages), minlength=c.npages).astype(float)
    pw = wts[c.pg[:-1][c.same]]
    out = []
    for inv_xy, inv_x in P:
        out.append(_H(np.bincount(inv_xy, weights=pw)) - _H(np.bincount(inv_x, weights=pw)))
    return out


def _glyphnull(seed):
    c = _G["c"]
    rng = np.random.default_rng(seed)
    o = glyph_orders(c, rng.permutation(len(c.lines)), rng.permutation(c.npages))
    return min(S1(c, c.wid[p]) for p in o.values())


def _plantnull(seed):
    c, keys = _G["c"], _G["plant_keys"]
    rng = np.random.default_rng(seed)
    pp = rng.permutation(c.npages)
    o = plant_orders(c, {k: np.asarray(v)[pp] for k, v in keys.items()})
    return min(S1(c, c.wid[p]) for p in o.values())


def _summ(real, vals, higher=True):
    vals = np.asarray(vals, float)
    m, s = float(vals.mean()), float(vals.std(ddof=1))
    p = (1 + ((vals >= real) if higher else (vals <= real)).sum()) / (len(vals) + 1)
    return {"real": float(real), "null_mean": m, "null_sd": s, "z": (real - m) / s if s > 1e-12 else None,
            "ratio": real / m if abs(m) > 1e-12 else None, "null_max": float(vals.max()), "null_min": float(vals.min()), "p": float(p), "n": len(vals)}


# ------------------------------------------------------------------ analysis
def analyze(c, glyph=True, plant_keys=None, seed0=0, maxnull=False, glyphnull=False):
    """checkpointed: a finished corpus is read back from results21/_testB_partial.json"""
    import json, os
    pf = RES / "_testB_partial.json"
    done = json.load(open(pf)) if os.path.exists(pf) else {}
    if c.name not in done:
        done[c.name] = _analyze(c, glyph, plant_keys, seed0, maxnull, glyphnull)
        prev = json.load(open(pf)) if os.path.exists(pf) else {}
        prev[c.name] = done[c.name]
        with open(pf, "w") as f:
            json.dump(prev, f, default=lambda o: o.item() if hasattr(o, "item") else str(o))
        done = json.load(open(pf))
    return done[c.name]


def _analyze(c, glyph, plant_keys, seed0, maxnull, glyphnull):
    _G["c"] = c
    orders = fixed_orders(c)
    if glyph:
        orders.update(glyph_orders(c))
    if plant_keys:
        orders.update(plant_orders(c, plant_keys))
    names = list(orders)
    M = len(names) - 1
    sc = {nm: score(c, orders[nm]) for nm in names}
    s1o, s2o = sc["original"]
    # shuffle null (one null serves every within-page order) and max-of-M nulls
    nsh = NREP * M if maxnull else NSHUF
    sh = np.array(pmap(_shuf, [seed0 + 10_000 + i for i in range(nsh)]))
    m1, sd1, m2, sd2 = sh[:NSHUF, 0].mean(), sh[:NSHUF, 0].std(ddof=1), sh[:NSHUF, 1].mean(), sh[:NSHUF, 1].std(ddof=1)
    rows = {}
    for nm in names:
        a, b = sc[nm]
        rows[nm] = {"S1": a, "lift1": m1 - a, "ratio1": a / m1, "z1": (a - m1) / sd1, "S2": b, "ratio2": b / m2, "z2": (b - m2) / sd2,
                    "D": s1o - a, "D2": b - s2o, "moved": float(np.mean(orders[nm] != np.arange(c.n)))}
    alts = [nm for nm in names if nm != "original" and rows[nm]["moved"] > 0]
    ranked = sorted(alts, key=lambda nm: rows[nm]["S1"])
    # bootstrap sd of D for candidates: every order with D > 0 plus the five best alternatives
    cand = sorted(set(ranked[:5]) | {nm for nm in alts if rows[nm]["D"] > 0}, key=lambda nm: rows[nm]["S1"])[:60]
    P = []
    for nm in ["original"] + cand:
        w = c.wid[orders[nm]]
        x, y = w[:-1][c.same], w[1:][c.same]
        P.append((np.unique(x * c.V + y, return_inverse=True)[1], x))
    _G["boot_perms"] = P
    bt = np.array(pmap(_boot, [seed0 + 500_000 + i for i in range(NBOOT)]))
    for j, nm in enumerate(cand):
        d = bt[:, 0] - bt[:, j + 1]
        sd = float(d.std(ddof=1))
        rows[nm]["D_boot_sd"] = sd
        rows[nm]["D_z"] = rows[nm]["D"] / sd if sd > 1e-12 else None
        rows[nm]["wins"] = bool(rows[nm]["D"] > 0 and sd > 1e-12 and rows[nm]["D"] / sd >= ZWIN and rows[nm]["D2"] > 0)
    winners = [nm for nm in cand if rows[nm].get("wins")]
    best = ranked[0]
    out = {"name": c.name, "n_tokens": c.n, "n_pages": c.npages, "n_orders_searched": M, "n_orders_that_move_tokens": len(alts),
           "shuffle_null": {"n": NSHUF, "S1_mean": m1, "S1_sd": sd1, "S2_mean": m2, "S2_sd": sd2},
           "original": rows["original"], "best_alternative": dict(rows[best], order=best),
           "rank_of_original_by_S1": 1 + sum(rows[nm]["S1"] < s1o for nm in alts),
           "orders_with_D_gt_0": [nm for nm in alts if rows[nm]["D"] > 0], "winners": winners,
           "best_alt_lift_over_original_lift": rows[best]["lift1"] / rows["original"]["lift1"] if abs(rows["original"]["lift1"]) > 1e-9 else None,
           "transposition_supported": bool(any(rows[nm]["lift1"] >= 1.5 * rows["original"]["lift1"] for nm in winners)),
           "top10": [dict(rows[nm], order=nm) for nm in ranked[:10]]}
    # best order that really changes reading (moves at least half the tokens)
    far = [nm for nm in ranked if rows[nm]["moved"] >= 0.5]
    out["best_far_order"] = dict(rows[far[0]], order=far[0])
    if maxnull:
        mx = sh.reshape(NREP, M, 2)
        out["max_stat_null_random_orderings"] = {
            "lift1_best_alt": _summ(rows[best]["lift1"], m1 - mx[:, :, 0].min(1)), "S2_best_alt": _summ(rows[best]["S2"], mx[:, :, 1].max(1)),
            "lift1_best_far": _summ(rows[far[0]]["lift1"], m1 - mx[:, :, 0].min(1)),
            "lift1_original": _summ(rows["original"]["lift1"], m1 - mx[:, :, 0].min(1))}
        li = np.array(pmap(_lineintact, [seed0 + 2_000_000 + i for i in range(NREP * M)])).reshape(NREP, M, 2)
        out["max_stat_null_line_intact_orderings"] = {
            "lift1_best_alt": _summ(rows[best]["lift1"], m1 - li[:, :, 0].min(1)), "lift1_original": _summ(rows["original"]["lift1"], m1 - li[:, :, 0].min(1)),
            "single_line_intact_ordering_lift1_mean": float(m1 - li[:, :, 0].mean())}
    if glyph:
        g = [nm for nm in alts if nm.startswith("glyph_")]
        gb = min(g, key=lambda nm: rows[nm]["S1"])
        out["glyph_key_family"] = {"n_orders": len(g), "best": dict(rows[gb], order=gb)}
        if glyphnull:
            nl = pmap(_glyphnull, [seed0 + 3_000_000 + i for i in range(NKEYPERM)])
            out["glyph_key_family"]["permuted_key_null_best_lift1"] = _summ(rows[gb]["lift1"], m1 - np.array(nl))
    if plant_keys:
        _G["plant_keys"] = plant_keys
        g = [nm for nm in alts if nm.startswith("plant_")]
        gb = min(g, key=lambda nm: rows[nm]["S1"])
        nl = pmap(_plantnull, [seed0 + 4_000_000 + i for i in range(NPLANTPERM)])
        out["plant_key_family"] = {"n_orders": len(g), "keys": list(plant_keys), "best": dict(rows[gb], order=gb),
                                   "permuted_count_null_best_lift1": _summ(rows[gb]["lift1"], m1 - np.array(nl)),
                                   "all": {nm: rows[nm] for nm in g}}
    out["all_orders"] = rows
    return out


def brief(r):
    o, b = r["original"], r["best_alternative"]
    s = f"{r['name']:<34} n={r['n_tokens']} orig lift1={o['lift1']:.3f} r1={o['ratio1']:.3f} r2={o['ratio2']:.2f} | best alt {b['order']} lift1={b['lift1']:.3f} D={b['D']:+.3f} z={b.get('D_z')} | rank orig {r['rank_of_original_by_S1']} winners {r['winners']}"
    print(s, flush=True)


def lib_check(tokens, c):
    for t in tokens:
        t["brk"] = False
    a, b = L.next_word_cond_entropy(tokens), L.word_mi(tokens, 1, "page", 50)
    x, y = score(c, np.arange(c.n))
    assert abs(a - x) < 1e-9 and abs(b - y) < 1e-9, (a, x, b, y)


def herbal_keys(c, hand=False):
    """count vectors for the pages of c that have counts; returns (page index list, keys)"""
    auto = load("part_counts.json")["counts"]
    h = load("hand_counts.json")
    t = {"f3v": h["dev_reference"]["f3v"]}
    t.update(h["val"])
    t.update(h["ext"])
    if hand:
        idx = [i for i, p in enumerate(c.page_names) if p in t]
        ks = {"hand_leaves": [t[c.page_names[i]]["leaves"] for i in idx], "hand_knots": [t[c.page_names[i]]["knots"] for i in idx],
              "hand_total": [sum(t[c.page_names[i]][k] for k in ("leaves", "flowers", "knots")) for i in idx]}
    else:
        idx = [i for i, p in enumerate(c.page_names) if p in auto]
        ks = {k: [auto[c.page_names[i]][k] for i in idx] for k in ("green_count", "knot_count", "total_count")}
    return idx, ks


def controls():
    out = {}
    bede_t = L.load_corpus("latin_bede", version=VERSION)
    bede = Corp(bede_t, "latin_bede", classes="auto")
    lib_check(bede_t, bede)
    fo = fixed_orders(bede)
    # ---- negatives: unscrambled language controls
    out["latin_bede"] = analyze(bede, seed0=1, maxnull=True, glyphnull=True)
    brief(out["latin_bede"])
    for nm in ("latin_caesar", "italian_dante", "italian_prose"):
        out[nm] = analyze(Corp(L.load_corpus(nm, version=VERSION), nm, classes="auto"), seed0=2)
        brief(out[nm])
    enc_t = L.substitution_encrypt(L.load_corpus("latin_bede", version=VERSION), seed=1)[0]
    enc = Corp(enc_t, "encrypted_latin_bede", classes="auto")
    out["encrypted_latin_bede"] = analyze(enc, seed0=1)
    brief(out["encrypted_latin_bede"])
    # ---- positive: step-k scrambles
    for scope, k in (("page", 5), ("paragraph", 7), ("line", 3)):
        nm = f"PC_step_{scope}_k{k}"
        r = analyze(bede.reindexed(fo[f"step_{scope}_k{k}_read"], nm), seed0=3)
        want = f"step_{scope}_k{k}_write"
        r["expected_order"] = want
        r["pc_pass"] = bool(r["best_alternative"]["order"] == want and r["best_alternative"]["lift1"] >= 0.95 * out["latin_bede"]["original"]["lift1"] and want in r["winners"])
        out[nm] = r
        brief(r)
        print("   expected", want, "pass", r["pc_pass"], flush=True)
    # ---- positive: glyph (letter e) line key
    ci = bede.classes.index("e")
    k = bede.line_keys(ci) % np.array([len(l) for l in bede.lines])
    r = analyze(bede.reindexed(per_unit(bede.lines, step_read, k), "PC_glyph_line_self_e"), seed0=4, glyphnull=True)
    want = "glyph_line_self_e_write"
    r["expected_order"] = want
    r["pc_pass"] = bool(r["glyph_key_family"]["best"]["order"] == want and r["best_alternative"]["lift1"] >= 0.95 * out["latin_bede"]["original"]["lift1"]
                        and want in r["winners"] and r["glyph_key_family"]["permuted_key_null_best_lift1"]["p"] <= 0.01)
    out["PC_glyph_line_self_e"] = r
    brief(r)
    print("   expected", want, "pass", r["pc_pass"], flush=True)
    # ---- positive: plant key (herbal count vector laid on the first pages of the Latin skeleton)
    counts = load("part_counts.json")["counts"]
    cv = [counts[p]["green_count"] for p in load("page_sets.json")["pages"]]
    sub = bede.subset(list(range(len(cv))), "latin_bede_first_119_pages")
    keys = {"green_count": cv, "total_count": [counts[p]["total_count"] for p in load("page_sets.json")["pages"]],
            "knot_count": [counts[p]["knot_count"] for p in load("page_sets.json")["pages"]]}
    out["latin_bede_first_119_pages_plant_keys"] = analyze(sub, glyph=False, plant_keys=keys, seed0=5)
    brief(out["latin_bede_first_119_pages_plant_keys"])
    scr = plant_orders(sub, {"green_count": cv})["plant_green_count_line_mod_read"]
    r = analyze(sub.reindexed(scr, "PC_plant_line_mod"), glyph=False, plant_keys=keys, seed0=6)
    want = "plant_green_count_line_mod_write"
    r["expected_order"] = want
    r["pc_pass"] = bool(r["plant_key_family"]["best"]["order"] == want and r["plant_key_family"]["permuted_count_null_best_lift1"]["p"] <= 0.01 and want in r["winners"])
    out["PC_plant_line_mod"] = r
    brief(r)
    print("   expected", want, "pass", r["pc_pass"], r["plant_key_family"]["permuted_count_null_best_lift1"], flush=True)
    neg = ["latin_bede", "latin_caesar", "italian_dante", "italian_prose", "encrypted_latin_bede", "latin_bede_first_119_pages_plant_keys"]
    out["status"] = {"negatives": {n: {"original_rank": out[n]["rank_of_original_by_S1"], "winners": out[n]["winners"], "ok": not out[n]["winners"]} for n in neg},
                     "positives": {n: out[n]["pc_pass"] for n in out if n.startswith("PC_")}}
    out["status"]["gate_passed"] = bool(all(v["ok"] for v in out["status"]["negatives"].values()) and all(out[n]["pc_pass"] for n in out if n.startswith("PC_step")))
    print(out["status"])
    dump(out, "testB_controls.json")


def voynich():
    st = load("testB_controls.json")["status"]
    out = {"controls_status": st}
    if not st["gate_passed"]:
        print("gate failed; Voynich numbers are not quoted")
        dump(out, "testB_voynich.json")
        return
    vt = L.load_corpus("voynich_running", version=VERSION)
    out["reference_original_with_brk_respected"] = {"S1": L.next_word_cond_entropy(vt), "S2_top50": L.word_mi(vt, 1, "page", 50)}
    voy = Corp(vt, "voynich_running")
    lib_check([dict(t) for t in vt], voy)
    fo = fixed_orders(voy)
    # own-text controls first
    sh = voy.reindexed(np.lexsort((np.random.default_rng(20261117).random(voy.n), voy.pg)), "voynich_token_shuffled")
    out["voynich_token_shuffled"] = analyze(sh, seed0=11, maxnull=True)
    brief(out["voynich_token_shuffled"])
    r = analyze(voy.reindexed(fo["step_page_k5_read"], "PC_own_step_page_k5"), seed0=12)
    out["PC_own_step_page_k5"] = r
    brief(r)
    out["voynich_running"] = analyze(voy, seed0=13, maxnull=True, glyphnull=True)
    brief(out["voynich_running"])
    r["pc_pass"] = bool(r["best_alternative"]["order"] == "step_page_k5_write" and r["best_alternative"]["lift1"] >= 0.95 * out["voynich_running"]["original"]["lift1"] and "step_page_k5_write" in r["winners"])
    print("   own PC pass", r["pc_pass"])
    for hand in (False, True):
        idx, keys = herbal_keys(voy, hand)
        sub = voy.subset(idx, "voynich_herbal_" + ("hand_37_pages" if hand else "auto_119_pages"))
        rr = analyze(sub, glyph=False, plant_keys=keys, seed0=14 + hand)
        out[sub.name] = rr
        brief(rr)
        print("   plant family best", rr["plant_key_family"]["best"]["order"], round(rr["plant_key_family"]["best"]["lift1"], 4), rr["plant_key_family"]["permuted_count_null_best_lift1"])
    for sec in ("A", "B"):
        idx = sorted({voy.pg[i] for i, t in enumerate(vt) if t["cu"] == sec})
        rr = analyze(voy.subset(idx, "voynich_currier_" + sec), seed0=20)
        out[rr["name"]] = rr
        brief(rr)
    dump(out, "testB_voynich.json")


if __name__ == "__main__":
    {"controls": controls, "voynich": voynich}[sys.argv[1]]()
