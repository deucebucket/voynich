#!/usr/bin/env python3
"""Round 94 shared code (prereg scripts94/PREREG94_OPENER_SLOTS_CLOSERS.md).

Corpora on the voynich_running 10b skeleton, token positions (OP PF LI LF MID), the 19 tests of
family 1 (A1-A4, B1-B6, C1-C4, D1-D5) and the 7 tests of family 2 (E1a-E1d, E2, E3, E3b).
Structure only: no slot, closer or daiin is given a meaning.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import sys, json, math, random, pathlib, collections, zlib
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
for sub in ("scripts37", "scripts42", "scripts10"):
    sys.path.insert(0, str(BASE / sub))
import lib10 as L  # noqa: E402
import sim37  # noqa: E402

RES = BASE / "results94"
RES.mkdir(exist_ok=True)

R = 1999
GALLOWS12 = ["p", "t", "k", "f", "pch", "tch", "kch", "fch", "cph", "cth", "ckh", "cfh"]
F1 = ["A1", "A2", "A3", "A4", "B1", "B2", "B3", "B4", "B5", "B6", "C1", "C2", "C3", "C4",
      "D1", "D2", "D3", "D4", "D5"]
F2 = ["E1a", "E1b", "E1c", "E1d", "E2", "E3", "E3b"]
F2T = ["E1aT", "E1bT", "E1cT", "E1dT", "E2", "E3", "E3b"]   # addendum PREREG94b (family 2 restated)
LOWER = {"E2"}
PER = ["#", "."]
PAR = ["#", "|"]
VOY_LIKE = {"voynich", "shuffled_voynich", "shuffled_closers", "shuffled_openers", "timm"}


def seed_of(*parts):
    return zlib.crc32("|".join(str(p) for p in parts).encode()) & 0x7FFFFFFF


def holm(ps, alpha=0.05):
    idx = [i for i, p in enumerate(ps) if p is not None]
    order = sorted(idx, key=lambda i: ps[i])
    m = len(order)
    rej, adj, run = [False] * len(ps), [None] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * ps[i]))
        adj[i] = run
    for rank, i in enumerate(order):
        if ps[i] <= alpha / (m - rank):
            rej[i] = True
        else:
            break
    return rej, adj


# ------------------------------------------------------------------ skeleton, headers
_C = {}


def skeleton():
    if "sk" not in _C:
        _C["sk"] = sim37.skeleton()
    return _C["sk"]


def bifolium_of():
    if "bf" not in _C:
        import common42 as C42
        zh = C42.zl_headers()
        _C["bf"] = {pg: ("%s%s" % (h.get("Q"), h.get("B")) if h.get("B") else pg) for pg, h in zh.items()}
    return _C["bf"]


def _set(t, units):
    t["u"] = list(units)
    t["w"] = "".join(t["u"])


def par_index(toks):
    P = collections.OrderedDict()
    for i, t in enumerate(toks):
        P.setdefault(t["par"], []).append(i)
    return [ix for ix in P.values() if toks[ix[0]]["pi"]]


# ------------------------------------------------------------------ corpora
def lang_words(name, n):
    ft = L.load_full_text(name)
    words = [list(w) for line in ft for w in line["w"]]
    while len(words) < n:
        words = words + words
    return words[:n]


def lay_lang(name):
    return sim37.lay(lang_words(name, len(skeleton())))


def pick_words(toks, rng, k, lo=20, hi=60, same_last=True, exclude=()):
    c = collections.Counter(tuple(t["u"]) for t in toks)
    cand = sorted(u for u, n in c.items() if lo <= n <= hi and len(u) >= 2 and "".join(u) not in exclude)
    if same_last:
        by = collections.defaultdict(list)
        for u in cand:
            by[u[-1]].append(u)
        lasts = sorted(l for l, us in by.items() if len(us) >= k)
        last = rng.choice(lasts)
        return [list(u) for u in rng.sample(by[last], k)]
    by = collections.defaultdict(list)
    for u in cand:
        by[u[-1]].append(u)
    lasts = rng.sample(sorted(by), k)
    return [list(rng.choice(by[l])) for l in lasts]


def top_opener_units(toks, k=4):
    c = collections.Counter(toks[ix[0]]["u"][0] for ix in par_index(toks))
    return [g for g, _ in c.most_common(k)]


def plant(base, kind, seed):
    """Positive controls on a laid language text (prereg 'Controls')."""
    toks = [dict(t) for t in base]
    pars = par_index(toks)
    rng = random.Random(seed)
    alpha = sorted({g for t in toks for g in t["u"]})
    g4 = top_opener_units(toks)
    letters = rng.sample(alpha, 8)
    if kind == "PC-SLOT":
        rests = [[rng.choice(alpha) for _ in range(rng.randint(1, 3))] for _ in range(5)]
        for ix in pars:
            if rng.random() < 0.5:
                o = toks[ix[0]]
                _set(o, [o["u"][0], "o"] + rng.choice(rests))
    elif kind == "PC-COV":
        secs = sorted({toks[ix[0]]["se"] for ix in pars})
        smap = {s: rng.choice(alpha) for s in secs}
        lens = sorted(len(ix) for ix in pars)
        t1, t2 = lens[len(lens) // 3], lens[2 * len(lens) // 3]
        lmap = letters[:3]
        pmap = letters[3:5]
        gmap = {}
        first = {}
        for ix in pars:
            first.setdefault(toks[ix[0]]["pg"], ix[0])
        for ix in pars:
            o = toks[ix[0]]
            rule = rng.randrange(4)
            if rule == 0:
                x = smap[o["se"]]
            elif rule == 1:
                x = lmap[0 if len(ix) < t1 else 1 if len(ix) < t2 else 2]
            elif rule == 2:
                x = pmap[0 if first[o["pg"]] == ix[0] else 1]
            else:
                x = gmap.setdefault(o["u"][0], rng.choice(alpha))
            _set(o, [o["u"][0], x] + o["u"][2:])
    elif kind == "PC-SEQ":
        c4 = letters[:4]
        bypg = collections.OrderedDict()
        for ix in pars:
            bypg.setdefault(toks[ix[0]]["pg"], []).append(ix)
        for pg, ixs in bypg.items():
            s = rng.randrange(4)
            for j, ix in enumerate(ixs):
                if rng.random() < 0.7:
                    o = toks[ix[0]]
                    _set(o, [g4[(s + j) % 4], c4[(s + j) % 4]] + o["u"][2:])
    elif kind == "PC-CYC":
        g7 = [g4[i] for i in (0, 1, 2, 3, 0, 2, 1)]
        c7 = [letters[i] for i in (0, 1, 2, 3, 4, 1, 5)]
        for n, ix in enumerate(pars):
            o = toks[ix[0]]
            u = list(o["u"])
            if rng.random() < 0.6:
                u = [g7[n % 7]] + u[1:]
            if rng.random() < 0.6:
                u = u[:1] + [c7[n % 7]] + u[2:]
            _set(o, u)
    elif kind in ("PC-CLOSE", "PC-LINEEND"):
        W = pick_words(toks, rng, 3)
        if kind == "PC-CLOSE":
            targets = [ix[-1] for ix in pars]
        else:
            targets = [i for i, t in enumerate(toks) if t["lf"]]
        for i in targets:
            if rng.random() < 0.4:
                _set(toks[i], rng.choice(W))
    elif kind == "PC-PAIR":
        W = pick_words(toks, rng, 4, same_last=False)
        wm = dict(zip(g4, W))
        for ix in pars:
            g = toks[ix[0]]["u"][0]
            if g in wm and rng.random() < 0.5:
                _set(toks[ix[-1]], wm[g])
    else:
        raise ValueError(kind)
    return toks


def period_stream(name):
    """Sentence stream with PER after each sentence, PAR at natural paragraph ends.
    Returns (stream of unit lists, set of sentence-start positions)."""
    ft = L.load_full_text(name)
    stream, starts = [], []
    for k, line in enumerate(ft):
        if not line["w"]:
            continue
        starts.append(len(stream))
        stream.extend(list(w) for w in line["w"])
        nxt_pi = (k + 1 < len(ft) and ft[k + 1]["pi"]) or k + 1 == len(ft)
        stream.append(list(PAR if nxt_pi else PER))
    return stream, starts


def pc_period(name, seed):
    sk = skeleton()
    stream, starts = period_stream(name)
    import bisect
    rng = random.Random(seed)
    out, p = [], 0
    N = len(stream)
    for t in sk:
        t = dict(t)
        jump = t["pi"] or (t["li"] and rng.random() < 0.3)
        if jump:
            j = bisect.bisect_left(starts, p)
            p = starts[j] if j < len(starts) else starts[0]
        _set(t, stream[p])
        p = (p + 1) % N
        out.append(t)
    for ix in par_index(out):
        if rng.random() < 0.1:
            _set(out[ix[-1]], PAR)
    return out


def shuffled_slot(toks, which, seed):
    toks = [dict(t) for t in toks]
    pars = par_index(toks)
    S4 = strata4(toks, pars)
    rng = random.Random(seed)
    by = collections.defaultdict(list)
    for k, s in enumerate(S4):
        by[s].append(k)
    pos = (lambda ix: ix[0]) if which == "open" else (lambda ix: ix[-1])
    orig = [list(toks[pos(ix)]["u"]) for ix in pars]
    for s, ks in by.items():
        p = ks[:]
        rng.shuffle(p)
        for a, b in zip(ks, p):
            _set(toks[pos(pars[a])], orig[b])
    return toks


def strata4(toks, pars):
    first = {}
    for ix in pars:
        first.setdefault(toks[ix[0]]["pg"], ix[0])
    return ["%s|%s|%s|%d" % (toks[ix[0]]["se"], toks[ix[0]]["cu"], toks[ix[0]]["hd"],
                             int(first[toks[ix[0]]["pg"]] == ix[0])) for ix in pars]


PC_KINDS = ["PC-SLOT", "PC-COV", "PC-SEQ", "PC-CYC", "PC-CLOSE", "PC-LINEEND", "PC-PAIR"]
NEGATIVES = ["latin", "italian", "subst_latin", "timm", "shuffled_voynich", "shuffled_closers", "shuffled_openers"]
POSITIVES = ["%s:%s" % (l, k) for k in PC_KINDS for l in ("latin", "italian")] + ["period:latin", "period:italian"]
CONTROLS = NEGATIVES + POSITIVES


def build(name):
    V = lambda: L.load_corpus("voynich_running", version="10b")  # noqa: E731
    if name == "voynich":
        return V()
    if name == "latin":
        return lay_lang("latin_bede")
    if name == "italian":
        return lay_lang("italian_dante")
    if name == "subst_latin":
        return L.substitution_encrypt(lay_lang("latin_bede"), seed=1)[0]
    if name == "timm":
        return sim37.f3_timm(94001)
    if name == "shuffled_voynich":
        return L.shuffle_tokens(V(), "within_page", 94002)
    if name == "shuffled_closers":
        return shuffled_slot(V(), "close", 94003)
    if name == "shuffled_openers":
        return shuffled_slot(V(), "open", 94004)
    a, b = name.split(":")
    if a == "period":
        return pc_period({"latin": "latin_bede", "italian": "italian_prose"}[b], 94005 + seed_of(b) % 1000)
    base = lay_lang({"latin": "latin_bede", "italian": "italian_dante"}[a])
    return plant(base, b, 94000 + seed_of(a, b) % 1000)


# ------------------------------------------------------------------ statistics
def gstat3(s, a, b, ns, na, nb):
    """Sum over strata s of the G statistic of the a x b table. Inputs: int arrays."""
    T = np.bincount((s * na + a) * nb + b, minlength=ns * na * nb).reshape(ns, na, nb).astype(float)
    Rw = T.sum(2, keepdims=True)
    Cl = T.sum(1, keepdims=True)
    N = T.sum((1, 2), keepdims=True)
    E = Rw * Cl / np.where(N > 0, N, 1)
    m = T > 0
    return 2.0 * float((T[m] * np.log(T[m] / E[m])).sum())


def codes(xs):
    u = {v: k for k, v in enumerate(sorted(set(xs), key=str))}
    return np.array([u[v] for v in xs], dtype=np.int64), len(u)


class Permuter:
    """Permute a label array within groups: perm(rng, x) -> x permuted within groups."""

    def __init__(self, groups):
        g, _ = codes(groups)
        self.g = g
        self.base = np.argsort(g, kind="stable")

    def perm(self, rng, x):
        key = rng.random(len(self.g))
        order = np.lexsort((key, self.g))
        out = np.empty_like(x)
        out[self.base] = x[order]
        return out


def summarise(obs, null, lower=False):
    null = np.asarray([v for v in null if v == v], float)
    if obs is None or obs != obs or len(null) == 0:
        return {"obs": None, "p": None, "na": True}
    mu, sd = float(null.mean()), float(null.std(ddof=1))
    z = (obs - mu) / sd if sd > 0 else 0.0
    if lower:
        p = (1 + int((null <= obs + 1e-12).sum())) / (len(null) + 1)
    else:
        p = (1 + int((null >= obs - 1e-12).sum())) / (len(null) + 1)
    return {"obs": float(obs), "null_mean": mu, "null_sd": sd, "z": z,
            "ratio": (obs / mu) if mu else None, "p": p, "R": len(null)}


def perm_test(name, test, labels, stat, groups, lower=False):
    """labels: int array permuted within groups; stat(labels) -> float."""
    obs = stat(labels)
    P = Permuter(groups)
    rng = np.random.default_rng(seed_of(name, test))
    null = [stat(P.perm(rng, labels)) for _ in range(R)]
    return summarise(obs, null, lower)


# ------------------------------------------------------------------ positions and features
class Data:
    def __init__(self, name, toks):
        self.name, self.T = name, toks
        T = toks
        n = len(T)
        self.pars = par_index(T)
        self.np = len(self.pars)
        bf = bifolium_of()
        self.bif = [bf.get(t["pg"], t["pg"]) for t in T]
        isop = np.zeros(n, bool)
        ispf = np.zeros(n, bool)
        self.parof = np.full(n, -1)
        for k, ix in enumerate(self.pars):
            isop[ix[0]] = True
            ispf[ix[-1]] = True
            self.parof[ix] = k
        li = np.array([t["li"] for t in T])
        lf = np.array([t["lf"] for t in T])
        self.OP, self.PF = isop, ispf
        self.LI = li & ~isop
        self.LF = lf & ~ispf
        self.MID = ~li & ~lf & ~isop & ~ispf
        lnc = collections.Counter(t["ln"] for t in T)
        self.lnlen = np.array([lnc[t["ln"]] for t in T])
        if name in VOY_LIKE:
            self.gal = list(GALLOWS12)
            self.base = {g: g[0] if g[0] in "ptkf" else g[1] for g in GALLOWS12}
            self.base.update({"cph": "p", "cth": "t", "ckh": "k", "cfh": "f"})
        else:
            self.gal = top_opener_units(T)
            self.base = {g: g for g in self.gal}
        self.s1 = [t["u"][0] for t in T]
        self.s2 = [t["u"][1] if len(t["u"]) > 1 else "$" for t in T]
        self.rest = ["".join(t["u"][2:]) for t in T]
        self.isgal = np.array([s in self.gal for s in self.s1])
        self.gop = [k for k, ix in enumerate(self.pars) if self.isgal[ix[0]]]
        c2 = collections.Counter(self.s2[self.pars[k][0]] for k in self.gop)
        top6 = [v for v, _ in c2.most_common(6)]
        self.s2cls = lambda v: v if v in top6 else "other"  # noqa: E731
        self.top6 = top6
        first = {}
        for ix in self.pars:
            first.setdefault(T[ix[0]]["pg"], ix[0])
        self.pagefirst = [int(first[T[ix[0]]["pg"]] == ix[0]) for ix in self.pars]
        self.S3 = ["%s|%s|%s" % (T[ix[0]]["se"], T[ix[0]]["cu"], T[ix[0]]["hd"]) for ix in self.pars]
        self.S4 = ["%s|%d" % (s, f) for s, f in zip(self.S3, self.pagefirst)]
        self.parbif = [self.bif[ix[0]] for ix in self.pars]

    # ---------------- part 1a
    def slot_test(self, test, comp, which):
        T = self.T
        ops = [ix[0] for ix in self.pars if self.isgal[ix[0]]]
        cmask = (self.MID if comp == "MID" else self.LI) & self.isgal
        cs = list(np.nonzero(cmask)[0])
        idx = ops + cs
        lab = np.array([1] * len(ops) + [0] * len(cs))
        if which == "s2":
            strat = [self.s1[i] for i in idx]
            val = [self.s2[i] for i in idx]
        else:
            strat = ["%s|%s" % (self.s1[i], self.s2[i]) for i in idx]
            val = [self.rest[i] for i in idx]
        # keep only strata where both openers and comparators occur
        have = collections.defaultdict(set)
        for s, l in zip(strat, lab):
            have[s].add(int(l))
        keep = [k for k, s in enumerate(strat) if len(have[s]) == 2]
        idx = [idx[k] for k in keep]
        lab = lab[keep]
        strat = [strat[k] for k in keep]
        val = [val[k] for k in keep]
        s, ns = codes(strat)
        v, nv = codes(val)
        groups = ["%s|%s" % (self.bif[i], st) for i, st in zip(idx, strat)]
        stat = lambda l: gstat3(s, l, v, ns, 2, nv)  # noqa: E731
        r = perm_test(self.name, test, lab, stat, groups)
        r.update({"n_open": int(lab.sum()), "n_comp": int(len(lab) - lab.sum())})
        return r

    # ---------------- part 1b
    def cov_test(self, test, covar, within):
        T = self.T
        ks = self.gop
        y, ny = codes([self.s2cls(self.s2[self.pars[k][0]]) for k in ks])
        if covar == "section":
            x = [T[self.pars[k][0]]["se"] for k in ks]
        elif covar == "hand":
            x = [T[self.pars[k][0]]["hd"] for k in ks]
        elif covar == "currier":
            x = [T[self.pars[k][0]]["cu"] for k in ks]
        elif covar == "length":
            lens = sorted(len(ix) for ix in self.pars)
            t1, t2 = lens[len(lens) // 3], lens[2 * len(lens) // 3]
            x = [0 if len(self.pars[k]) < t1 else 1 if len(self.pars[k]) < t2 else 2 for k in ks]
        elif covar == "pagepos":
            x = [self.pagefirst[k] for k in ks]
        else:
            x = [self.base[self.s1[self.pars[k][0]]] for k in ks]
        xc, nx = codes(x)
        z = np.zeros(len(ks), np.int64)
        groups = [self.S3[k] for k in ks] if within else ["all"] * len(ks)
        stat = lambda l: gstat3(z, xc, l, 1, nx, ny)  # noqa: E731
        r = perm_test(self.name, test, y, stat, groups)
        r["n"] = len(ks)
        return r

    def cov_table(self, covar, mask_kind):
        """descriptive: slot-2 class by covariate for openers or MID gallows words."""
        T = self.T
        if mask_kind == "OP":
            idx = [self.pars[k][0] for k in self.gop]
        else:
            idx = list(np.nonzero(self.MID & self.isgal)[0])
        key = {"section": "se", "hand": "hd", "currier": "cu"}[covar]
        tab = collections.defaultdict(collections.Counter)
        for i in idx:
            tab[T[i][key]][self.s2cls(self.s2[i])] += 1
        return {str(k): dict(v) for k, v in sorted(tab.items(), key=lambda kv: str(kv[0]))}

    # ---------------- part 1c
    def par_value(self, kind):
        out = []
        for ix in self.pars:
            i = ix[0]
            if not self.isgal[i]:
                out.append("none")
            elif kind == "s2":
                out.append(self.s2cls(self.s2[i]))
            else:
                out.append(self.base[self.s1[i]])
        return out

    def seq_test(self, test, kind):
        vals = self.par_value(kind)
        pg = [self.T[ix[0]]["pg"] for ix in self.pars]
        v, nv = codes(vals)
        pairs = [k for k in range(self.np - 1) if pg[k] == pg[k + 1]]
        if kind == "s2":
            pairs = [k for k in pairs if vals[k] != "none" and vals[k + 1] != "none"]
        a = np.array(pairs)
        b = a + 1
        z = np.zeros(len(a), np.int64)
        stat = lambda l: gstat3(z, l[a], l[b], 1, nv, nv)  # noqa: E731
        groups = ["first%d" % k if self.pagefirst[k] else pg[k] for k in range(self.np)]
        r = perm_test(self.name, test, v, stat, groups)
        r["n_pairs"] = len(pairs)
        return r

    def cyc_test(self, test, kind):
        vals = self.par_value(kind)
        v, _ = codes(vals)

        def A(l, L_):
            return float((l[:-L_] == l[L_:]).mean())

        def stat(l):
            a = {L_: A(l, L_) for L_ in range(1, 14)}
            return max(a[L_] - 0.5 * (a[L_ - 1] + a[L_ + 1]) for L_ in range(2, 13))

        r = perm_test(self.name, test, v, stat, self.parbif)
        a = {L_: A(v, L_) for L_ in range(1, 14)}
        r["peaks"] = {L_: a[L_] - 0.5 * (a[L_ - 1] + a[L_ + 1]) for L_ in range(2, 13)}
        r["best_lag"] = max(r["peaks"], key=r["peaks"].get)
        return r

    # ---------------- part 2
    def closer_pool(self):
        idx = np.nonzero(self.PF | self.LF)[0]
        lab = self.PF[idx].astype(np.int64)
        return idx, lab

    def closer_test(self, test, feature, lenbin=False):
        idx, lab = self.closer_pool()
        T = self.T
        if feature == "word":
            c = collections.Counter(T[i]["w"] for i in idx)
            val = [T[i]["w"] if c[T[i]["w"]] >= 5 else "<other>" for i in idx]
        else:
            val = [T[i]["u"][-1] for i in idx]
        v, nv = codes(val)
        z = np.zeros(len(idx), np.int64)
        if lenbin:
            lb = lambda n: 0 if n <= 3 else 1 if n <= 6 else 2 if n <= 9 else 3  # noqa: E731
            groups = ["%s|%d" % (self.bif[i], lb(self.lnlen[i])) for i in idx]
        else:
            groups = [self.bif[i] for i in idx]
        stat = lambda l: gstat3(z, l, v, 1, 2, nv)  # noqa: E731
        r = perm_test(self.name, test, lab, stat, groups)
        r.update({"n_pf": int(lab.sum()), "n_lf": int(len(lab) - lab.sum())})
        return r

    def word_enrichment(self, words):
        idx, lab = self.closer_pool()
        T = self.T
        w = np.array([T[i]["w"] for i in idx])
        groups = [self.bif[i] for i in idx]
        P = Permuter(groups)
        rng = np.random.default_rng(seed_of(self.name, "enrich"))
        perms = [P.perm(rng, lab) for _ in range(R)]
        out = {}
        npf, nlf = int(lab.sum()), int(len(lab) - lab.sum())
        for word in words:
            m = (w == word)
            a = int((m & (lab == 1)).sum())
            b = int((m & (lab == 0)).sum())
            null = [int((m & (p == 1)).sum()) for p in perms]
            s = summarise(a, null)
            out[word] = {"pf": a, "lf": b, "pf_rate": a / npf, "lf_rate": b / nlf,
                         "ratio_pf_lf": (a / npf) / (b / nlf) if b else None,
                         "book": int(sum(1 for t in T if t["w"] == word)), "p": s["p"], "z": s.get("z")}
        return out

    def pair_test(self, test, kind):
        T = self.T
        if kind == "class":
            op = [("none" if not self.isgal[ix[0]] else
                   "%s|%s" % (self.base[self.s1[ix[0]]], self.s2cls(self.s2[ix[0]]))) for ix in self.pars]
            c = collections.Counter(T[ix[-1]]["w"] for ix in self.pars)
            top = {w for w, _ in c.most_common(10)}
            cl = [T[ix[-1]]["w"] if T[ix[-1]]["w"] in top else "<other>" for ix in self.pars]
        else:
            op = [self.base[self.s1[ix[0]]] if self.isgal[ix[0]] else "none" for ix in self.pars]
            cl = [T[ix[-1]]["u"][-1] for ix in self.pars]
        o, no = codes(op)
        c_, nc = codes(cl)
        z = np.zeros(self.np, np.int64)
        stat = lambda l: gstat3(z, o, l, 1, no, nc)  # noqa: E731
        return perm_test(self.name, test, c_, stat, self.S4)

    # ---------------- part 3
    def targets(self):
        T = self.T
        c = collections.Counter(T_["w"] for T_ in T)
        if self.name.startswith("period:"):
            per, par = "".join(PER), "".join(PAR)
            excl = {per, par}
            ordinary = min((w for w in c if w not in excl), key=lambda w: abs(c[w] - c[per]))
            return per, par, ordinary, excl
        if self.name in VOY_LIKE and c.get("daiin", 0) >= 100 and c.get("odaiin", 0) >= 10:
            return "daiin", "odaiin", None, {"daiin", "odaiin"}
        d = min(c, key=lambda w: abs(c[w] - 816))
        od = min((w for w in c if w != d), key=lambda w: abs(c[w] - 58))
        return d, od, None, {d, od}

    def scores(self):
        if "_sc" in self.__dict__:
            return self._sc
        T = self.T
        half = np.array([seed_of(t["pg"]) % 2 for t in T])
        onset = ["%s+%s" % (a, b) for a, b in zip(self.s1, self.s2)]
        V = sorted(set(onset))
        vi = {o: k for k, o in enumerate(V)}
        on = np.array([vi[o] for o in onset])
        sc = {}
        for lab, pos in (("LS", self.LI), ("PS", self.OP)):
            s = np.zeros(len(T))
            for h in (0, 1):
                tr = half != h
                cp = np.bincount(on[tr & pos], minlength=len(V)) + 0.5
                cm = np.bincount(on[tr & self.MID], minlength=len(V)) + 0.5
                lr = np.log(cp / cp.sum()) - np.log(cm / cm.sum())
                s[half == h] = lr[on[half == h]]
            sc[lab] = s
        self._sc = sc
        return sc

    def after_test(self, test, target, comps, score, excl):
        T = self.T
        n = len(T)
        sc = self.scores()[score]
        w = [t["w"] for t in T]
        inst, lab = [], []
        cset = set(comps)
        for i in range(n - 1):
            if not self.MID[i] or T[i + 1]["ln"] != T[i]["ln"]:
                continue
            if w[i] == target:
                inst.append(i)
                lab.append(1)
            elif w[i] in cset:
                inst.append(i)
                lab.append(0)
        lab = np.array(lab, np.int64)
        if lab.sum() < 3 or (lab == 0).sum() < 3:
            return {"obs": None, "p": None, "na": True, "n_target": int(lab.sum())}
        y = sc[np.array(inst) + 1]
        stat = lambda l: float(y[l == 1].mean() - y[l == 0].mean())  # noqa: E731
        r = perm_test(self.name, test, lab, stat, [self.bif[i] for i in inst])
        r.update({"n_target": int(lab.sum()), "n_comp": int((lab == 0).sum()),
                  "mean_target": float(y[lab == 1].mean()), "mean_comp": float(y[lab == 0].mean())})
        return r

    def after_type_test(self, target, score, excl, suffix=None):
        """Addendum PREREG94b: type-level reference.  Mean after-word score of the target vs the
        per-type means of every other word type with >= 30 MID tokens and >= 20 MID next-on-line
        instances (suffix: only types ending in it)."""
        T = self.T
        sc = self.scores()[score]
        acc = collections.defaultdict(list)
        for i in range(len(T) - 1):
            if self.MID[i] and T[i + 1]["ln"] == T[i]["ln"]:
                acc[T[i]["w"]].append(sc[i + 1])
        cm = collections.Counter(T[i]["w"] for i in np.nonzero(self.MID)[0])
        if target not in acc or len(acc[target]) < 3:
            return {"obs": None, "p": None, "na": True}
        ref = {w: float(np.mean(v)) for w, v in acc.items()
               if w != target and w not in excl and cm[w] >= 30 and len(v) >= 20
               and (suffix is None or w.endswith(suffix))}
        if len(ref) < 3:
            return {"obs": None, "p": None, "na": True, "n_ref": len(ref)}
        obs = float(np.mean(acc[target]))
        vals = np.array(list(ref.values()))
        mu, sd = float(vals.mean()), float(vals.std(ddof=1))
        p = (1 + int((vals >= obs - 1e-12).sum())) / (len(vals) + 1)
        rank = 1 + int((vals > obs).sum())
        top = sorted(ref.items(), key=lambda kv: -kv[1])[:5]
        return {"obs": obs, "null_mean": mu, "null_sd": sd, "z": (obs - mu) / sd if sd > 0 else 0.0,
                "p": p, "rank": rank, "n_ref": len(vals), "n_target": len(acc[target]), "top_ref": top}

    def comparators(self, target, excl, mode):
        T = self.T
        cm = collections.Counter(T[i]["w"] for i in np.nonzero(self.MID)[0])
        if mode == "freq":
            cand = [w for w in cm if w not in excl and w != target]
            cand.sort(key=lambda w: (abs(cm[w] - cm[target]), w))
            return cand[:20]
        tu = None
        for t in T:
            if t["w"] == target:
                tu = t["u"]
                break
        suf = "iin" if target in ("daiin", "odaiin") else "".join(tu[-2:])
        cand = sorted(w for w in cm if w.endswith(suf) and cm[w] >= 30 and w not in excl and w != target)
        return cand

    def gaps(self, is_t):
        pos = np.nonzero(is_t)[0]
        if len(pos) < 3:
            return np.array([])
        same = self.parof[pos[1:]] == self.parof[pos[:-1]]
        same &= self.parof[pos[1:]] >= 0
        return (np.diff(pos) - 1)[same]

    def gap_test(self, test, target):
        T = self.T
        w = np.array([t["w"] for t in T])
        is_t = (w == target)

        def cv(m):
            g = self.gaps(m)
            if len(g) < 5 or g.mean() == 0:
                return float("nan")
            return float(g.std() / g.mean())

        obs = cv(is_t)
        P = Permuter([t["pg"] for t in T])
        rng = np.random.default_rng(seed_of(self.name, test))
        null = [cv(P.perm(rng, is_t)) for _ in range(R)]
        r = summarise(obs, null, lower=True)
        g = self.gaps(is_t)
        r["n_gaps"] = int(len(g))
        r["gap_mean"] = float(g.mean()) if len(g) else None
        r["gap_hist"] = {str(k): int(v) for k, v in sorted(collections.Counter(np.minimum(g, 60).tolist()).items())}
        r["share_gap0"] = float((g == 0).mean()) if len(g) else None
        return r

    def pf_count_test(self, test, target):
        idx, lab = self.closer_pool()
        T = self.T
        m = np.array([T[i]["w"] == target for i in idx])
        stat = lambda l: float((m & (l == 1)).sum())  # noqa: E731
        r = perm_test(self.name, test, lab, stat, [self.bif[i] for i in idx])
        r.update({"pf": int((m & (lab == 1)).sum()), "lf": int((m & (lab == 0)).sum()),
                  "n_pf": int(lab.sum()), "n_lf": int(len(lab) - lab.sum())})
        return r


def analyse(name, toks, log=print):
    D = Data(name, toks)
    res = {"name": name, "n_par": D.np, "gallows_units": D.gal, "slot2_top6": D.top6, "tests": {}}
    t = res["tests"]
    t["A1"] = D.slot_test("A1", "MID", "s2")
    t["A2"] = D.slot_test("A2", "LI", "s2")
    t["A3"] = D.slot_test("A3", "MID", "rest")
    t["A4"] = D.slot_test("A4", "LI", "rest")
    log("%s A done" % name)
    for k, cov, within in (("B1", "section", False), ("B2", "hand", False), ("B3", "currier", False),
                           ("B4", "length", True), ("B5", "pagepos", True), ("B6", "gallows", True)):
        t[k] = D.cov_test(k, cov, within)
    t["C1"] = D.seq_test("C1", "s2")
    t["C2"] = D.seq_test("C2", "gal")
    t["C3"] = D.cyc_test("C3", "s2")
    t["C4"] = D.cyc_test("C4", "gal")
    log("%s B C done" % name)
    t["D1"] = D.closer_test("D1", "word")
    t["D2"] = D.closer_test("D2", "word", lenbin=True)
    t["D3"] = D.closer_test("D3", "last")
    t["D4"] = D.pair_test("D4", "class")
    t["D5"] = D.pair_test("D5", "last")
    log("%s D done" % name)
    d, od, ordinary, excl = D.targets()
    res["targets"] = {"daiin_role": d, "odaiin_role": od, "ordinary": ordinary}
    fc = D.comparators(d, excl, "freq")
    sc = D.comparators(d, excl, "suffix")
    res["comparators"] = {"freq": fc, "suffix": sc}
    t["E1a"] = D.after_test("E1a", d, fc, "LS", excl)
    t["E1b"] = D.after_test("E1b", d, fc, "PS", excl)
    t["E1c"] = D.after_test("E1c", d, sc, "LS", excl) if len(sc) >= 3 else {"obs": None, "p": None, "na": True}
    t["E1d"] = D.after_test("E1d", od, D.comparators(od, excl, "freq"), "LS", excl)
    t["E2"] = D.gap_test("E2", d)
    suf = "iin" if d in ("daiin", "odaiin") else (d[-2:] if len(d) >= 2 else d)
    t["E1aT"] = D.after_type_test(d, "LS", excl)
    t["E1bT"] = D.after_type_test(d, "PS", excl)
    t["E1cT"] = D.after_type_test(d, "LS", excl, suffix=suf)
    t["E1dT"] = D.after_type_test(od, "LS", excl)
    t["E3"] = D.pf_count_test("E3", od)
    t["E3b"] = D.pf_count_test("E3b", d)
    if ordinary:
        ex2 = excl | {ordinary}
        fco = D.comparators(ordinary, ex2, "freq")
        res["ordinary_word"] = {"word": ordinary,
                                "E1a": D.after_test("E1a_ord", ordinary, fco, "LS", ex2),
                                "E1b": D.after_test("E1b_ord", ordinary, fco, "PS", ex2),
                                "E2": D.gap_test("E2_ord", ordinary),
                                "E1aT": D.after_type_test(ordinary, "LS", ex2),
                                "E1bT": D.after_type_test(ordinary, "PS", ex2),
                                "E3": D.pf_count_test("E3_ord", ordinary)}
    log("%s E done" % name)
    for fam, names in (("F1", F1), ("F2", F2), ("F2T", F2T)):
        ps = [t[k].get("p") for k in names]
        rej, adj = holm(ps)
        res.setdefault("holm", {})[fam] = {k: {"sig": bool(r_), "p_holm": a_} for k, r_, a_ in zip(names, rej, adj)}
        for k, r_, a_ in zip(names, rej, adj):
            if fam != "F2T" or k not in t or "holm_sig" not in t[k]:
                t[k]["holm_sig"] = bool(r_)
                t[k]["p_holm"] = a_
    if name == "voynich" or name in ("shuffled_voynich", "timm"):
        res["descriptive"] = describe(D)
    return res


def describe(D):
    T = D.T
    out = {}
    tab = {}
    for lab, mask in (("OP", D.OP), ("LI", D.LI), ("MID", D.MID)):
        m = mask & D.isgal
        idx = np.nonzero(m)[0]
        c = collections.Counter(D.s2[i] for i in idx)
        n = len(idx)
        tab[lab] = {"n": n, "share": {k: v / n for k, v in c.most_common(10)}}
    out["slot2_after_gallows"] = tab
    bybase = {}
    for b in "ptkf":
        bybase[b] = {}
        for lab, mask in (("OP", D.OP), ("LI", D.LI), ("MID", D.MID)):
            idx = [i for i in np.nonzero(mask & D.isgal)[0] if D.base[D.s1[i]] == b]
            c = collections.Counter(D.s2[i] for i in idx)
            bybase[b][lab] = {"n": len(idx), "top": {k: v / max(1, len(idx)) for k, v in c.most_common(6)}}
    out["slot2_by_base"] = bybase
    out["opener_starts"] = collections.Counter(
        "".join(T[ix[0]]["u"][:2]) for ix in D.pars).most_common(15)
    out["cov_tables_OP"] = {c: D.cov_table(c, "OP") for c in ("section", "hand", "currier")}
    out["cov_tables_MID"] = {c: D.cov_table(c, "MID") for c in ("section", "hand", "currier")}
    pfc = collections.Counter(T[ix[-1]]["w"] for ix in D.pars)
    words = [w for w, _ in pfc.most_common(15)]
    for w in ("daiin", "odaiin", "cheody", "olor", "am"):
        if w not in words:
            words.append(w)
    out["closer_enrichment"] = D.word_enrichment(words)
    # D1 per section / hand (secondary)
    sec = {}
    for key in ("se", "hd"):
        sec[key] = {}
        vals = collections.Counter(T[ix[0]][key] for ix in D.pars)
        for v, cnt in vals.items():
            if cnt < 30:
                continue
            sub = [dict(t) for t in T]
            keepmask = np.array([t[key] == v for t in T])
            idx, lab = D.closer_pool()
            sel = keepmask[idx]
            idx2, lab2 = idx[sel], lab[sel]
            c = collections.Counter(T[i]["w"] for i in idx2)
            val = [T[i]["w"] if c[T[i]["w"]] >= 5 else "<other>" for i in idx2]
            vv, nv = codes(val)
            z = np.zeros(len(idx2), np.int64)
            stat = lambda l, vv=vv, nv=nv, z=z: gstat3(z, l, vv, 1, 2, nv)  # noqa: E731
            r = perm_test(D.name, "D1_%s_%s" % (key, v), lab2, stat, [D.bif[i] for i in idx2])
            r["n_par"] = cnt
            sec[key][v] = r
            del sub
    out["D1_by_stratum"] = sec
    # what follows mid-line daiin
    w = [t["w"] for t in T]
    aft = collections.Counter("%s+%s" % (D.s1[i + 1], D.s2[i + 1]) for i in range(len(T) - 1)
                              if w[i] == "daiin" and D.MID[i] and T[i + 1]["ln"] == T[i]["ln"])
    out["after_daiin_onsets"] = aft.most_common(12)
    allmid = collections.Counter("%s+%s" % (D.s1[i], D.s2[i]) for i in np.nonzero(D.MID)[0])
    tot = sum(allmid.values())
    out["mid_onsets"] = [(k, v / tot) for k, v in allmid.most_common(12)]
    li = collections.Counter("%s+%s" % (D.s1[i], D.s2[i]) for i in np.nonzero(D.LI)[0])
    tl = sum(li.values())
    out["li_onsets"] = [(k, v / tl) for k, v in li.most_common(12)]
    return out


# ------------------------------------------------------------------ natural closer check
def natural_units():
    d = json.load(open(BASE / "data63" / "units63.json"))
    out = {}
    rec = []
    for doc in d["docs"]:
        if doc["id"] in ("forme_of_cury", "good_huswife_1587", "widowes_treasure_1588", "gentlewoman_1653"):
            us = [u["t"] for u in doc["units"] if u["k"] == "p" and len(u["t"]) >= 8]
            out[doc["id"]] = us
            rec.extend(us)
    out["recipes_all"] = rec
    ft = L.load_full_text("latin_bede")
    pars, cur = [], []
    for line in ft:
        if line["pi"] and cur:
            pars.append(cur)
            cur = []
        cur.extend(line["w"])
    if cur:
        pars.append(cur)
    out["bede_paragraphs"] = [p for p in pars if len(p) >= 8]
    return out


def wrap_units(units):
    """Each unit becomes a paragraph; lines get token counts cycled from the Voynich lines."""
    sk = skeleton()
    lens = list(collections.Counter(t["ln"] for t in sk).values())
    toks, li_ptr = [], 0
    for k, u in enumerate(units):
        pos, ln = 0, 0
        while pos < len(u):
            L_ = lens[li_ptr % len(lens)]
            li_ptr += 1
            seg = u[pos:pos + L_]
            for j, w in enumerate(seg):
                toks.append({"w": w, "u": list(w), "pg": "blk%d" % (k // 40), "ln": "u%d:%d" % (k, ln),
                             "li": j == 0, "lf": j == len(seg) - 1, "pi": pos == 0 and j == 0,
                             "par": "u%d" % k, "se": "x", "cu": "x", "hd": "x"})
            pos += L_
            ln += 1
    return toks


def natural_check(name, units):
    toks = wrap_units(units)
    D = Data(name, toks)
    D.bif = [t["pg"] for t in toks]
    out = {"n_units": len(units), "D1": D.closer_test("D1", "word"), "D3": D.closer_test("D3", "last")}
    pfc = collections.Counter(toks[ix[-1]]["w"] for ix in D.pars)
    out["top_closers"] = pfc.most_common(10)
    out["enrichment"] = D.word_enrichment([w for w, _ in pfc.most_common(8)])
    return out


def jdump(obj, path):
    def conv(o):
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        raise TypeError(type(o))
    with open(path, "w") as f:
        json.dump(obj, f, indent=1, default=conv)
