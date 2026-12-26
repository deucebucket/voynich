#!/usr/bin/env python3
"""Round 91 shared code (prereg scripts91/PREREG91_OPENER_KEY.md).

Corpora on the common voynich_running 10b skeleton, analysed paragraphs, opener / body
features, strata and nulls, and the 12 tests (T1a T1b T1c T2a T2b T3a T3b ISO T4 T5a T5b T6).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import sys, json, math, random, pathlib, itertools, collections, zlib
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
for sub in ("scripts37", "scripts42", "scripts10"):
    sys.path.insert(0, str(BASE / sub))
import lib10 as L  # noqa: E402
import sim37  # noqa: E402

RES = BASE / "results91"
RES.mkdir(exist_ok=True)

MIN_PAR = 21          # opener + at least 20 body tokens
N_PROF = 30           # profile units (+ other)
N_EDGE = 12
MIN_CLASS = 15
MAX_CLASS = 8
R_PERM = 1999
R_TOK = 1999       # prereg said 200; raised to 1999 (deviation 1, PREREG91b)
D_ABS = 0.75
EM_ROUNDS = 3
EPS = 1e-4
TESTS = ["T1a", "T1b", "T1c", "T2a", "T2b", "T3a", "T3b", "ISO", "T4", "T5a", "T5b", "T6"]
OPENER_TESTS = ["T1a", "T1b", "T1c", "T2a", "T2b", "T3a", "T5a", "T5b", "T6"]
TWO_SIDED = {"T4", "T5a"}
LOWER = {"ISO"}       # observed below the null is the effect
TOKEN_NULL = {"T3b", "ISO"}
ORDER_NAMES = ["O0_written", "O1_rev_lines", "O2_rtl", "O3_reverse", "O4_boustro", "O5_every2", "O6_every3",
               "O7_every2_inv", "O8_every3_inv"] + ["O%d_col3_%s" % (9 + i, "".join(map(str, k)))
                                                    for i, k in enumerate(itertools.permutations(range(3)))]


def seed_of(*parts):
    return zlib.crc32("|".join(str(p) for p in parts).encode()) & 0x7FFFFFFF


def holm(ps, alpha=0.05):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    m = len(ps)
    rej, adj, run = [False] * m, [1.0] * m, 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * ps[i]))
        adj[i] = run
    for rank, i in enumerate(order):
        if ps[i] <= alpha / (m - rank):
            rej[i] = True
        else:
            break
    return rej, adj


# ------------------------------------------------------------------ skeleton and paragraphs
_SK = {}


def skeleton():
    if "v" not in _SK:
        _SK["v"] = sim37.skeleton()
    return _SK["v"]


def paragraphs(toks=None):
    """Analysed paragraphs: list of token-index lists (opener first). Same for every laid corpus."""
    toks = toks or skeleton()
    P = collections.OrderedDict()
    for i, t in enumerate(toks):
        P.setdefault(t["par"], []).append(i)
    return [ix for ix in P.values() if toks[ix[0]]["pi"] and len(ix) >= MIN_PAR]


def strata(toks=None):
    """Per analysed paragraph: stratum S, bifolium, page labels (from the skeleton)."""
    import common42 as C42
    toks = toks or skeleton()
    zh = C42.zl_headers()
    first_par = {}
    for t in toks:
        first_par.setdefault(t["pg"], t["par"])
    S, B, PG = [], [], []
    for ix in paragraphs(toks):
        t = toks[ix[0]]
        S.append("%s|%s|%s|%d" % (t["se"], t["cu"], t["hd"], int(first_par[t["pg"]] == t["par"])))
        h = zh.get(t["pg"], {})
        B.append("%s%s" % (h.get("Q"), h.get("B")) if h else t["pg"])
        PG.append(t["pg"])
    return S, B, PG


# ------------------------------------------------------------------ corpora
def lang_words(name):
    ft = L.load_full_text(name)
    words = [w for line in ft for w in line["w"]]
    n = len(skeleton())
    assert len(words) >= n
    return [list(w) for w in words[:n]]


def lay_lang(name):
    return sim37.lay(lang_words(name))


def _set(t, units):
    t["u"] = list(units)
    t["w"] = "".join(t["u"])


def body_lines(toks, ix):
    """Body positions (0..m-1) grouped by line, in written order."""
    lines, cur, last = [], [], None
    for k, i in enumerate(ix[1:]):
        if toks[i]["ln"] != last and cur:
            lines.append(cur)
            cur = []
        cur.append(k)
        last = toks[i]["ln"]
    if cur:
        lines.append(cur)
    return lines


def order_perms(lines):
    """15 candidate reading orders for a body: list of position lists (reading sequence)."""
    m = sum(len(l) for l in lines)
    cat = lambda ls: [p for l in ls for p in l]  # noqa: E731
    ident = list(range(m))

    def every(k):
        return [p for s in range(k) for p in range(s, m, k)]

    def inv(pi):
        out = [0] * len(pi)
        for k, p in enumerate(pi):
            out[p] = k
        return out

    def col(key):
        n = len(key)
        h, r = m // n, m % n
        lens = [h + (c < r) for c in range(n)]
        st, acc = [0] * n, 0
        for c in key:
            st[c] = acc
            acc += lens[c]
        return [st[p % n] + p // n for p in range(m)]

    out = [ident, cat(lines[::-1]), cat([l[::-1] for l in lines]), ident[::-1],
           cat([l[::-1] if j % 2 else l for j, l in enumerate(lines)]),
           every(2), every(3), inv(every(2)), inv(every(3))]
    out += [col(k) for k in itertools.permutations(range(3))]
    return out


def alphabet_of(toks, pars):
    return sorted({g for ix in pars for i in ix for g in toks[i]["u"]})


def indicators(toks, pars, rng):
    c = collections.Counter(toks[i]["u"][0] for ix in pars for i in ix)
    tot = sum(c.values())
    cand = sorted(g for g, n in c.items() if n / tot >= 0.01)
    return rng.sample(cand, 6)


def keyed(lang, kind, seed):
    """Positive controls on a laid language text (prereg 'Controls')."""
    toks = [dict(t) for t in lay_lang(lang)]
    pars = paragraphs(toks)
    rng = random.Random(seed)
    alpha = alphabet_of(toks, pars)
    ind = indicators(toks, pars, rng)
    used = set()

    def keyword(i0, extra=None):
        while True:
            w = [i0] + (extra or []) + [rng.choice(alpha) for _ in range(rng.randint(2, 6) if extra is None
                                                                        else rng.randint(0, 3))]
            if "".join(w) not in used:
                used.add("".join(w))
                return w

    alphs = []
    for _ in range(6):
        p = alpha[:]
        rng.shuffle(p)
        alphs.append(dict(zip(alpha, p)))
    mixed = alpha[:]
    rng.shuffle(mixed)
    pos = {g: k for k, g in enumerate(mixed)}
    trn_orders = [1, 2, 4, 5, 6, 10]
    sel = set(range(len(pars)))
    if kind == "K-SUB-S25":
        sel = set(rng.sample(range(len(pars)), round(0.25 * len(pars))))
    for pidx, ix in enumerate(pars):
        if pidx not in sel:
            continue
        o, body = ix[0], ix[1:]
        if kind in ("K-SUB-S", "K-SUB-S25", "K-SUB-L", "K-ALB-S", "K-TRN-S"):
            k = rng.randrange(6)
            kw = keyword(ind[k])
            _set(toks[o], kw)
            if kind in ("K-SUB-S", "K-SUB-S25"):
                A = alphs[k]
                for i in body:
                    _set(toks[i], [A[g] for g in toks[i]["u"]])
            elif kind == "K-SUB-L":
                p = alpha[:]
                random.Random(zlib.crc32("".join(kw).encode())).shuffle(p)
                A = dict(zip(alpha, p))
                for i in body:
                    _set(toks[i], [A[g] for g in toks[i]["u"]])
            elif kind == "K-ALB-S":
                n = len(mixed)
                for wi, i in enumerate(body):
                    s = k + wi // 10
                    _set(toks[i], [mixed[(pos[g] + s) % n] for g in toks[i]["u"]])
            else:  # K-TRN-S
                pi = order_perms(body_lines(toks, ix))[trn_orders[k]]
                plain = [toks[i]["u"] for i in body]
                cip = [None] * len(body)
                for kk, p in enumerate(pi):
                    cip[p] = plain[kk]
                for i, u in zip(body, cip):
                    _set(toks[i], u)
        elif kind == "K-NUL":
            k = rng.randrange(6)
            n1, n2 = rng.sample(alpha, 2)
            _set(toks[o], keyword(ind[k], [n1, n2]))
            for i in body:
                out = []
                for g in toks[i]["u"]:
                    out.append(g)
                    if rng.random() < 0.08:
                        out.append(rng.choice((n1, n2)))
                _set(toks[i], out)
        elif kind == "HEAD":
            while True:
                w = [rng.choice(alpha)] + [rng.choice(alpha) for _ in range(rng.randint(3, 7))]
                if "".join(w) not in used:
                    used.add("".join(w))
                    break
            _set(toks[o], w)
        elif kind == "ECHO":
            cand = [toks[i]["u"] for i in body if len(toks[i]["u"]) >= 5] or \
                [max((toks[i]["u"] for i in body), key=len)]
            _set(toks[o], rng.choice(cand))
        else:
            raise ValueError(kind)
    return toks


def shuffled_openers(toks, seed):
    toks = [dict(t) for t in toks]
    pars = paragraphs(toks)
    S, _, _ = strata()
    rng = random.Random(seed)
    by = collections.defaultdict(list)
    for k, s in enumerate(S):
        by[s].append(k)
    orig = [(toks[ix[0]]["u"]) for ix in pars]
    for s, ks in by.items():
        p = ks[:]
        rng.shuffle(p)
        for a, b in zip(ks, p):
            _set(toks[pars[a][0]], orig[b])
    return toks


def build(name):
    if name == "voynich":
        return L.load_corpus("voynich_running", version="10b")
    if name == "latin":
        return lay_lang("latin_bede")
    if name == "italian":
        return lay_lang("italian_dante")
    if name == "subst_latin":
        return L.substitution_encrypt(lay_lang("latin_bede"), seed=1)[0]
    if name == "timm":
        return sim37.f3_timm(91001)
    if name == "shuffled_voynich":
        return L.shuffle_tokens(L.load_corpus("voynich_running", version="10b"), "within_page", 91002)
    if name == "shuffled_openers":
        return shuffled_openers(L.load_corpus("voynich_running", version="10b"), 91003)
    lang, kind = name.split(":")
    li = {"latin": "latin_bede", "italian": "italian_dante"}[lang]
    return keyed(li, kind, 91000 + seed_of(lang, kind) % 1000)


KEYED_KINDS = ["K-SUB-S", "K-SUB-L", "K-ALB-S", "K-NUL", "K-TRN-S", "K-SUB-S25", "HEAD", "ECHO"]
NEGATIVES = ["latin", "italian", "subst_latin", "timm", "shuffled_voynich", "shuffled_openers"]
CONTROLS = NEGATIVES + ["%s:%s" % (l, k) for k in KEYED_KINDS for l in ("latin", "italian")]


# ------------------------------------------------------------------ features
def jsd(p, q):
    p = p / p.sum()
    q = q / q.sum()
    m = 0.5 * (p + q)
    a = p > 0
    b = q > 0
    return 0.5 * float(np.sum(p[a] * np.log2(p[a] / m[a]))) + 0.5 * float(np.sum(q[b] * np.log2(q[b] / m[b])))


class Data:
    def __init__(self, toks):
        self.toks = toks
        self.pars = paragraphs(toks)
        n = self.n = len(self.pars)
        self.S, self.B, self.PG = strata()
        T = toks
        self.op = [tuple(T[ix[0]]["u"]) for ix in self.pars]
        self.opw = ["".join(u) for u in self.op]
        self.body = [[i for i in ix[1:]] for ix in self.pars]
        bc = collections.Counter(g for b in self.body for i in b for g in T[i]["u"])
        self.prof = [g for g, _ in bc.most_common(N_PROF)]
        self.pidx = {g: k for k, g in enumerate(self.prof)}
        fc = collections.Counter(T[i]["u"][0] for b in self.body for i in b)
        lc = collections.Counter(T[i]["u"][-1] for b in self.body for i in b)
        self.fi = {g: k for k, (g, _) in enumerate(fc.most_common(N_EDGE))}
        self.la = {g: k for k, (g, _) in enumerate(lc.most_common(N_EDGE))}
        # opener classes
        oc = collections.Counter(u[0] for u in self.op)
        cls = [g for g, c in oc.most_common() if c >= MIN_CLASS][:MAX_CLASS]
        self.classes = cls + ["other"]
        ci = {g: k for k, g in enumerate(cls)}
        self.cls = np.array([ci.get(u[0], len(cls)) for u in self.op])
        self.ncls = len(self.classes)
        self.big = [k for k in range(len(cls)) if (self.cls == k).sum() >= MIN_CLASS]
        # opener ids
        wid = {w: k for k, w in enumerate(sorted(set(self.opw)))}
        self.opid = np.array([wid[w] for w in self.opw])
        rems = ["".join(u[1:]) if len(u) >= 3 else None for u in self.op]
        rid = {w: k for k, w in enumerate(sorted({r for r in rems if r}))}
        self.remid = np.array([rid[r] if r else -1 - k for k, r in enumerate(rems)])
        self.counts = self.count_matrix([[T[i]["u"] for i in b] for b in self.body])
        self.edge = np.zeros((n, 2 * (N_EDGE + 1)))
        for k, b in enumerate(self.body):
            for i in b:
                u = T[i]["u"]
                self.edge[k, self.fi.get(u[0], N_EDGE)] += 1
                self.edge[k, N_EDGE + 1 + self.la.get(u[-1], N_EDGE)] += 1
        self.bodysets = [set(T[i]["w"] for i in b) for b in self.body]
        # opener unit vectors (all units seen in openers)
        ou = sorted({g for u in self.op for g in u})
        oi = {g: k for k, g in enumerate(ou)}
        OV = np.zeros((n, len(ou)))
        for k, u in enumerate(self.op):
            for g in u:
                OV[k, oi[g]] += 1
        OV /= np.linalg.norm(OV, axis=1, keepdims=True)
        self.OS = OV @ OV.T
        self.Rmask = np.zeros((n, N_PROF))
        for k, u in enumerate(self.op):
            for g in set(u[1:]):
                if g in self.pidx:
                    self.Rmask[k, self.pidx[g]] = 1
        self.groups = {}
        for lab, arr in (("N1", self.S), ("N2", self.B), ("N3", self.PG)):
            d = collections.defaultdict(list)
            for k, s in enumerate(arr):
                d[s].append(k)
            self.groups[lab] = [np.array(v) for v in d.values() if len(v) >= 2]
        sd = collections.defaultdict(list)
        for k, s in enumerate(self.S):
            sd[s].append(k)
        self.sgroups = sd
        pg = collections.defaultdict(list)
        for k, p in enumerate(self.PG):
            pg[p].append(k)
        self.multi = sorted(k for v in pg.values() if len(v) >= 2 for k in v)
        self.pagegroups = [v for v in pg.values() if len(v) >= 2]

    def count_matrix(self, bodies_units):
        M = np.zeros((len(bodies_units), N_PROF + 1))
        for k, b in enumerate(bodies_units):
            for u in b:
                for g in u:
                    M[k, self.pidx.get(g, N_PROF)] += 1
        return M


def hell(M):
    return np.sqrt(M / M.sum(axis=1, keepdims=True))


# ------------------------------------------------------------------ opener-permutation statistics
class OpenerStats:
    """All N1/N2/N3 statistics as functions of sigma (paragraph k gets opener sigma[k])."""

    def __init__(self, D):
        self.D = D
        n = D.n
        self.H = hell(D.counts)
        self.HE = hell(D.edge)
        self.sq = (self.H ** 2).sum()
        self.sqE = (self.HE ** 2).sum()
        # within-stratum pairs
        I, J = [], []
        for v in D.sgroups.values():
            for a, b in itertools.combinations(v, 2):
                I.append(a)
                J.append(b)
        self.I, self.J = np.array(I), np.array(J)
        dist = np.linalg.norm(self.H[:, None, :] - self.H[None, :, :], axis=2)
        self.dS = dist[self.I, self.J]
        self.simS = 1 - self.dS / math.sqrt(2)
        iu = np.triu_indices(n, 1)
        self.AI, self.AJ = iu[0].astype(np.int32), iu[1].astype(np.int32)
        self.dA = dist[iu]
        # T5 matrices
        rates = D.counts[:, :N_PROF] / D.counts.sum(axis=1, keepdims=True)
        E = np.zeros_like(rates)
        G5 = np.zeros((n, N_PROF))
        Ssum = {}
        for s, v in D.sgroups.items():
            Ssum[s] = (rates[v].sum(axis=0), len(v), D.counts[v].sum(axis=0))
        tot_r, tot_c = rates.sum(axis=0), D.counts.sum(axis=0)
        for k in range(n):
            rs, m, cs = Ssum[D.S[k]]
            if m >= 2:
                E[k] = (rs - rates[k]) / (m - 1)
                P = cs - D.counts[k]
            else:
                E[k] = (tot_r - rates[k]) / (n - 1)
                P = tot_c - D.counts[k]
            Gk = D.counts[k]
            d0 = jsd(Gk, P)
            for g in range(N_PROF):
                keep = np.ones(N_PROF + 1, bool)
                keep[g] = False
                if Gk[keep].sum() > 0 and P[keep].sum() > 0:
                    G5[k, g] = d0 - jsd(Gk[keep], P[keep])
        self.LR = np.log((rates + EPS) / (E + EPS))
        self.G5 = G5

    def pseudoF(self, H, sq, lab, k):
        n = len(lab)
        oh = np.zeros((k, n))
        oh[lab, np.arange(n)] = 1
        gs = oh @ H
        ng = oh.sum(axis=1)
        ok = ng > 0
        ssw = sq - float(((gs[ok] ** 2).sum(axis=1) / ng[ok]).sum())
        tot = H.sum(axis=0)
        sst = sq - float((tot ** 2).sum() / n)
        kk = int(ok.sum())
        return ((sst - ssw) / (kk - 1)) / (ssw / (n - kk))

    def stats(self, sig, b=None):
        D = self.D
        lab = D.cls[sig]
        out = {}
        out["T1a"] = self.pseudoF(self.H, self.sq, lab, D.ncls)
        out["T1b"] = self.pseudoF(self.HE, self.sqE, lab, D.ncls)
        a = D.OS[sig[self.I], sig[self.J]]
        out["T1c"] = float(np.corrcoef(a, self.simS)[0, 1]) if a.std() > 0 else 0.0
        same = lab[self.I] == lab[self.J]
        out["T2a"] = float(self.dS[~same].mean() - self.dS[same].mean()) if same.any() else float("nan")
        si, sj = sig[self.AI], sig[self.AJ]
        sameA = (D.opid[si] == D.opid[sj]) | (D.remid[si] == D.remid[sj])
        out["T2b"] = float(self.dA[~sameA].mean() - self.dA[sameA].mean()) if sameA.any() else float("nan")
        # T3a
        if len(D.big) >= 2:
            oh = np.zeros((D.ncls, D.n))
            oh[lab, np.arange(D.n)] = 1
            Pc = oh @ D.counts
            g = []
            for c, d in itertools.combinations(D.big, 2):
                g.append(jsd(Pc[c], Pc[d]) - jsd(np.sort(Pc[c])[::-1], np.sort(Pc[d])[::-1]))
            out["T3a"] = float(np.mean(g))
        else:
            out["T3a"] = float("nan")
        out["T4"] = float(self.echo[sig, np.arange(D.n)].sum())
        R = D.Rmask[sig]
        nr = R.sum(axis=1)
        ok = nr > 0
        out["T5a"] = float(((R * self.LR).sum(axis=1)[ok] / nr[ok]).mean())
        out["T5b"] = float(((R * self.G5).sum(axis=1)[ok] / nr[ok]).mean())
        if b is not None:
            out["T6"] = mi(lab, b)
        return out


def mi(x, y):
    n = len(x)
    c = collections.Counter(zip(x.tolist(), y.tolist()))
    cx = collections.Counter(x.tolist())
    cy = collections.Counter(y.tolist())
    return float(sum(v / n * math.log2(v * n / (cx[a] * cy[b])) for (a, b), v in c.items()))


def echo_matrix(D):
    n = D.n
    M = np.zeros((n, n), bool)
    for o in range(n):
        w = D.opw[o]
        r = "".join(D.op[o][1:]) if len(D.op[o]) >= 3 else None
        for k in range(n):
            bs = D.bodysets[k]
            M[o, k] = (w in bs) or (r is not None and r in bs)
    return M


def permute_within(groups, n, rng):
    sig = np.arange(n)
    for g in groups:
        sig[g] = g[rng.permutation(len(g))]
    return sig


# ------------------------------------------------------------------ reading order (T6)
def best_orders(D):
    T = D.toks
    seqs_base = [[T[i]["w"] for i in b] for b in D.body]
    perms = [order_perms(body_lines(T, ix)) for ix in D.pars]
    uni = collections.Counter(w for s in seqs_base for w in s)
    N = sum(uni.values())
    V = len(uni)
    choice = [0] * D.n
    for _ in range(EM_ROUNDS):
        seqs = [[s[p] for p in perms[k][choice[k]]] for k, s in enumerate(seqs_base)]
        C = collections.Counter()
        C1 = collections.Counter()
        for s in seqs:
            for a, b in zip(s, s[1:]):
                C[(a, b)] += 1
                C1[a] += 1
        N1p = collections.Counter(a for (a, b) in C)
        new = []
        for k, s in enumerate(seqs_base):
            own = collections.Counter(zip(seqs[k], seqs[k][1:]))
            own1 = collections.Counter(seqs[k][:-1])
            ownu = collections.Counter(s)
            lost = collections.Counter(a for (a, b), v in own.items() if C[(a, b)] == v)
            Nk, best, bestv = N - len(s), 0, -1e18
            for oi, pi in enumerate(perms[k]):
                q = [s[p] for p in pi]
                ll = 0.0
                for a, b in zip(q, q[1:]):
                    pu = (uni[b] - ownu[b] + 0.5) / (Nk + 0.5 * (V + 1))
                    c1 = C1[a] - own1[a]
                    if c1 > 0:
                        cab = C[(a, b)] - own[(a, b)]
                        lam = D_ABS * (N1p[a] - lost[a]) / c1
                        p = max(cab - D_ABS, 0) / c1 + lam * pu
                    else:
                        p = pu
                    ll += math.log(p)
                if ll > bestv + 1e-12:
                    best, bestv = oi, ll
            new.append(best)
        choice = new
    return np.array(choice)


# ------------------------------------------------------------------ token null (T3b, ISO)
def t3b_iso(D, counts, bodysets_words):
    """counts: n x 31 body count matrix; bodysets_words: per paragraph list of body words."""
    S = D.S
    Ssum = {s: counts[v].sum(axis=0) for s, v in D.sgroups.items()}
    tot = counts.sum(axis=0)
    g = []
    for k in D.multi:
        P = (Ssum[S[k]] - counts[k]) if len(D.sgroups[S[k]]) >= 2 else (tot - counts[k])
        g.append(jsd(counts[k], P) - jsd(np.sort(counts[k])[::-1], np.sort(P)[::-1]))
    df = collections.Counter()
    for ws in bodysets_words:
        df.update(set(ws))
    num = den = 0
    for k in D.multi:
        for w in bodysets_words[k]:
            den += 1
            num += df[w] >= 2
    return float(np.mean(g)), num / den


def token_null(D, seed):
    T = D.toks
    rng = random.Random(seed)
    bodies = [[T[i]["u"] for i in b] for b in D.body]
    for grp in D.pagegroups:
        pool = [u for k in grp for u in bodies[k]]
        rng.shuffle(pool)
        pos = 0
        for k in grp:
            m = len(bodies[k])
            bodies[k] = pool[pos:pos + m]
            pos += m
    counts = D.count_matrix(bodies)
    words = [["".join(u) for u in b] for b in bodies]
    return t3b_iso(D, counts, words)


# ------------------------------------------------------------------ driver
def summarise(obs, null, test):
    null = np.asarray([x for x in null if x == x], float)
    if obs != obs or len(null) == 0:
        return {"obs": obs, "p": 1.0, "z": float("nan")}
    mu, sd = float(null.mean()), float(null.std(ddof=1))
    z = (obs - mu) / sd if sd > 0 else 0.0
    R = len(null)
    if test in TWO_SIDED:
        p = (1 + int((np.abs(null - mu) >= abs(obs - mu) - 1e-12).sum())) / (R + 1)
    elif test in LOWER:
        p = (1 + int((null <= obs + 1e-12).sum())) / (R + 1)
    else:
        p = (1 + int((null >= obs - 1e-12).sum())) / (R + 1)
    return {"obs": obs, "null_mean": mu, "null_sd": sd, "z": z, "ratio": obs / mu if mu else None,
            "p": p, "R": R}


def analyse(name, toks, log=print):
    D = Data(toks)
    st = OpenerStats(D)
    st.echo = echo_matrix(D)
    b = best_orders(D)
    obs = st.stats(np.arange(D.n), b)
    res = {"name": name, "n_par": D.n, "classes": D.classes,
           "class_sizes": [int((D.cls == k).sum()) for k in range(D.ncls)],
           "best_order_counts": {ORDER_NAMES[k]: int((b == k).sum()) for k in range(len(ORDER_NAMES))},
           "share_written_best": float((b == 0).mean()), "nulls": {}}
    for lab in ("N1", "N2", "N3"):
        rng = np.random.default_rng(seed_of(name, lab))
        vals = collections.defaultdict(list)
        for _ in range(R_PERM):
            sig = permute_within(D.groups[lab], D.n, rng)
            for k, v in st.stats(sig, b).items():
                vals[k].append(v)
        res["nulls"][lab] = {t: summarise(obs[t], vals[t], t) for t in obs}
        log("%s %s done" % (name, lab))
    o3b, oiso = t3b_iso(D, D.counts, [[toks[i]["w"] for i in bb] for bb in D.body])
    v3b, viso = [], []
    for s in range(R_TOK):
        a, c = token_null(D, seed_of(name, "tok", s))
        v3b.append(a)
        viso.append(c)
    res["nulls"]["TOK"] = {"T3b": summarise(o3b, v3b, "T3b"), "ISO": summarise(oiso, viso, "ISO")}
    prim = {}
    for t in TESTS:
        prim[t] = res["nulls"]["TOK"][t] if t in TOKEN_NULL else res["nulls"]["N1"][t]
    rej, adj = holm([prim[t]["p"] for t in TESTS])
    res["primary"] = {t: dict(prim[t], holm_sig=bool(r), p_holm=a) for t, r, a in zip(TESTS, rej, adj)}
    # descriptive: openers seen anywhere in bodies vs mid-body words
    allbody = collections.Counter(toks[i]["w"] for bb in D.body for i in bb)
    res["desc_opener_in_bodies"] = float(np.mean([allbody[w] > 0 for w in D.opw]))
    mids = [toks[bb[len(bb) // 2]]["w"] for bb in D.body]
    res["desc_midword_in_other_bodies"] = float(np.mean([allbody[w] > 1 for w in mids]))
    return res


def jdump(obj, path):
    with open(path, "w") as f:
        json.dump(obj, f, indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
