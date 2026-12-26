# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 102 shared code: corpora as unit lists, carvings, merges, the I1 held-out code length,
the I2 distinction-information test, nulls and secondary metrics.  See PREREG102_GLYPH_GROUPS.md.

CPU only; numpy + stdlib (+ lib10).  Every held-out quantity uses 5 folds by page (seed 102).
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "2")
import collections
import json
import math
import pathlib
import random
import re
import sys

import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
MAIN = main_root()
sys.path.insert(0, str(BASE / "scripts10"))
sys.path.insert(0, str(BASE / "scripts23"))
import lib10 as L  # noqa: E402

RES = BASE / "results102"
DATA = BASE / "data102"
SEED = 102
NFOLD = 5
RARE_MIN = 20
RARE = "RARE"


def dump(p, o):
    p = pathlib.Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(o, indent=1, default=float))


def first_existing(*rels):
    for r in rels:
        for root in (BASE, MAIN):
            p = root / r
            if p.exists():
                return p
    return None


# ------------------------------------------------------------------ corpora
_RARE_RX = re.compile(r"(@\d+;|')")
B0_MULTI = list(L.MULTI_B)                       # cth ckh cph cfh tch pch fch dch sch ch sh qo
B1_MULTI = ["cth", "ckh", "cph", "cfh", "ch", "sh", "qo"]
S1_MULTI = ["ckh", "cph", "cth", "cfh", "ch", "sh"]


def carve(word, multi, runs=None):
    """10b-style: @nnn; and ' are single units; the rest greedy over `multi`.  runs: letter whose runs
    of 2 or 3 become units ('ii', 'iii')."""
    out = []
    for part in _RARE_RX.split(word):
        if not part:
            continue
        if part[0] == "@":
            out.append(part[:-1])
        elif part == "'":
            out.append(part)
        else:
            m = list(multi)
            if runs:
                m = [runs * 3, runs * 2] + m
            m.sort(key=len, reverse=True)
            out.extend(L._greedy(part, m))
    return out


CARVINGS = {
    "C0": dict(multi=B0_MULTI),
    "C1": dict(multi=B1_MULTI),
    "C2": dict(multi=S1_MULTI),
    "C3": dict(multi=S1_MULTI + ["aiin", "iin"]),
    "C4": dict(multi=S1_MULTI + ["aiin", "iin", "qo", "eey"]),
    "C5": dict(multi=B1_MULTI, runs="i"),
    "C6": dict(multi=B1_MULTI, runs="e"),
}


def para_first_lines(toks):
    s = set()
    for t in toks:
        if t.get("pi"):
            s.add(t["ln"])
    return s


def word_records(toks, units_fn=None):
    """Compact records: dict(u=list, pg, ln, li, lf, pf (para-first line), pi, hd, se, cu)."""
    pfl = para_first_lines(toks)
    out = []
    for t in toks:
        u = units_fn(t) if units_fn else list(t["u"])
        out.append(dict(u=u, w=t["w"], pg=t["pg"], ln=t["ln"], li=bool(t["li"]), lf=bool(t["lf"]),
                        pf=t["ln"] in pfl, pi=bool(t.get("pi")), hd=t.get("hd"), se=t.get("se"), cu=t.get("cu")))
    return out


def voynich(carving="C0"):
    toks = L.load_corpus("voynich_running", version="10b")
    c = CARVINGS[carving]
    return word_records(toks, lambda t: carve(t["w"], c["multi"], c.get("runs")))


def control(name):
    if name == "encrypted_bede":
        toks = L.substitution_encrypt(L.load_corpus("latin_bede"), seed=1)[0]
    elif name == "timm":
        from sf23.nulls import timm_tokens
        voy = L.load_corpus("voynich_running", version="10b")
        toks = timm_tokens(voy, 8)
    elif name == "shuffled_voynich":
        voy = L.load_corpus("voynich_running", version="10b")
        toks = L.shuffle_tokens(voy, "within_page", 20261117)
    else:
        toks = L.load_corpus(name)
    return word_records(toks)


def rare_map(recs, min_count=RARE_MIN):
    c = collections.Counter(u for r in recs for u in r["u"])
    rare = {u for u, n in c.items() if n < min_count}
    for r in recs:
        r["u"] = [RARE if u in rare else u for u in r["u"]]
    return rare


def folds(recs, seed=SEED, k=NFOLD):
    pages = sorted({r["pg"] for r in recs})
    rng = random.Random(seed)
    rng.shuffle(pages)
    f = {p: i % k for i, p in enumerate(pages)}
    return [f[r["pg"]] for r in recs]


# ------------------------------------------------------------------ KN unit n-gram + word mixture
BOS, EOS, UNK = "<s>", "</s>", "<unk>"


class KN:
    """Interpolated Kneser-Ney (absolute discount D) over unit sequences with word boundaries."""

    def __init__(self, seqs, order=4, D=0.75):
        self.n, self.D = order, D
        hi = collections.defaultdict(collections.Counter)
        for s in seqs:
            x = [BOS] * (order - 1) + list(s) + [EOS]
            for i in range(order - 1, len(x)):
                hi[tuple(x[i - order + 1:i])][x[i]] += 1
        self.tabs = {order: hi}
        cur = hi
        for m in range(order - 1, 0, -1):          # continuation counts for lower orders
            low = collections.defaultdict(collections.Counter)
            for ctx, cnt in cur.items():
                for u in cnt:
                    low[ctx[1:]][u] += 1
            self.tabs[m] = low
            cur = low
        self.vocab = set(self.tabs[1][()].keys()) | {UNK}
        self.V = len(self.vocab)
        self.stats = {m: {ctx: (sum(c.values()), len(c)) for ctx, c in t.items()} for m, t in self.tabs.items()}
        self._cache = {}

    def prob(self, ctx, u):
        key = (ctx, u)
        p = self._cache.get(key)
        if p is not None:
            return p
        p = 1.0 / self.V
        for m in range(1, self.n + 1):
            c = ctx[len(ctx) - (m - 1):] if m > 1 else ()
            st = self.stats[m].get(c)
            if st is None:
                continue
            tot, typ = st
            cnt = self.tabs[m][c].get(u, 0)
            p = max(cnt - self.D, 0) / tot + self.D * typ / tot * p
        self._cache[key] = p
        return p

    def logp_seq(self, s):
        x = [BOS] * (self.n - 1) + list(s) + [EOS]
        lp = 0.0
        for i in range(self.n - 1, len(x)):
            lp += math.log2(self.prob(tuple(x[i - self.n + 1:i]), x[i]))
        return lp


class WordModel:
    def __init__(self, seqs, order=4, D=0.75):
        self.kn = KN(seqs, order, D)
        self.lex = collections.Counter(tuple(s) for s in seqs)
        self.N = sum(self.lex.values())
        self.T = len(self.lex)
        self.lam = self.N / (self.N + self.T)
        self._c = {}

    def logp(self, s):
        s = tuple(s)
        v = self._c.get(s)
        if v is None:
            pc = 2.0 ** self.kn.logp_seq(s)
            v = self._c[s] = math.log2(self.lam * self.lex.get(s, 0) / self.N + (1 - self.lam) * pc)
        return v


def _pos(i, n):
    if n == 1:
        return "S"
    return "I" if i == 0 else ("F" if i == n - 1 else "M")


class VariantModel:
    """P(unit | class, context) with back-off; members per class from the partition."""

    def __init__(self, recs, cmap, members, min_obs=5):
        self.cmap, self.members, self.min_obs = cmap, members, min_obs
        self.tab = [collections.defaultdict(collections.Counter) for _ in range(4)]
        for r in recs:
            for key_list, u in self._keys(r):
                for lev, k in enumerate(key_list):
                    self.tab[lev][k][u] += 1

    def _keys(self, r):
        if not any(u in self.cmap for u in r["u"]):
            return
        cl = [self.cmap.get(u, u) for u in r["u"]]
        n = len(cl)
        for i, (u, c) in enumerate(zip(r["u"], cl)):
            if u not in self.cmap or len(self.members[c]) < 2:
                continue
            p = _pos(i, n)
            prv = cl[i - 1] if i else "^"
            nxt = cl[i + 1] if i < n - 1 else "$"
            yield ((c, p, prv, nxt, r["li"], r["pf"]), (c, p, r["li"], r["pf"]), (c, p), (c,)), u

    def logp(self, r):
        lp = 0.0
        for keys, u in self._keys(r):
            c = keys[3][0]
            mem = self.members[c]
            for lev, k in enumerate(keys):
                cnt = self.tab[lev].get(k)
                if cnt is not None and (sum(cnt.values()) >= self.min_obs or lev == 3):
                    break
            tot = sum(cnt.values()) if cnt else 0
            lp += math.log2(((cnt.get(u, 0) if cnt else 0) + 0.5) / (tot + 0.5 * len(mem)))
        return lp


def partition(pairs_or_groups):
    """list of groups (iterables of units) -> cmap unit->class, members class->list."""
    cmap, members = {}, {}
    for g in pairs_or_groups:
        g = sorted(set(g))
        name = "=".join(g)
        for u in g:
            cmap[u] = name
        members[name] = g
    return cmap, members


def code_length(recs, fold_ids, groups=None, test_filter=None, order=4):
    """Held-out bits per word token.  groups=None: identity (units as given).  test_filter: function
    rec->bool restricting the scored test tokens (e.g. a hand).  Returns (bits/word, n tokens)."""
    cmap, members = partition(groups or [])
    tot, n = 0.0, 0
    for f in range(NFOLD):
        tr = [r for r, k in zip(recs, fold_ids) if k != f]
        te = [r for r, k in zip(recs, fold_ids) if k == f and (test_filter is None or test_filter(r))]
        if not te:
            continue
        wm = WordModel([[cmap.get(u, u) for u in r["u"]] for r in tr], order)
        vm = VariantModel(tr, cmap, members) if groups else None
        for r in te:
            lp = wm.logp([cmap.get(u, u) for u in r["u"]])
            if vm:
                lp += vm.logp(r)
            tot -= lp
            n += 1
    return tot / max(n, 1), n


def code_length_split(recs, train_mask, test_mask, groups=None, order=4):
    cmap, members = partition(groups or [])
    tr = [r for r, m in zip(recs, train_mask) if m]
    te = [r for r, m in zip(recs, test_mask) if m]
    wm = WordModel([[cmap.get(u, u) for u in r["u"]] for r in tr], order)
    vm = VariantModel(tr, cmap, members) if groups else None
    tot = 0.0
    for r in te:
        lp = wm.logp([cmap.get(u, u) for u in r["u"]])
        if vm:
            lp += vm.logp(r)
        tot -= lp
    return tot / max(len(te), 1), len(te)


# ------------------------------------------------------------------ nulls
def unit_counts(recs):
    return collections.Counter(u for r in recs for u in r["u"])


def matched_random_groups(groups, counts, rng, exclude=(RARE,), factor=2.0, tries=2000):
    """For each group (tuple of units), a random group of the same size whose members are frequency-
    matched (within `factor`) to the originals; groups disjoint, not equal to an original group."""
    pool = [u for u in counts if u not in exclude]
    orig = {frozenset(g) for g in groups}
    for _ in range(tries):
        used, out, ok = set(), [], True
        for g in groups:
            new = []
            for u in g:
                cu = counts[u]
                cand = [v for v in pool if v not in used and v not in new and cu / factor <= counts[v] <= cu * factor]
                if not cand:
                    ok = False
                    break
                v = rng.choice(cand)
                new.append(v)
            if not ok or len(set(new)) < len(new) or frozenset(new) in orig:
                ok = False
                break
            used.update(new)
            out.append(tuple(new))
        if ok:
            return out
    raise RuntimeError("no matched random groups for %r" % (groups,))


def zsumm(real, vals, lower_better=True):
    vals = np.asarray(vals, float)
    mu, sd = float(vals.mean()), float(vals.std(ddof=1)) if len(vals) > 1 else 0.0
    z = (real - mu) / sd if sd > 0 else 0.0
    if lower_better:
        p_emp = (1 + int((vals <= real).sum())) / (len(vals) + 1)
        p_norm = 0.5 * math.erfc(-z / math.sqrt(2))      # P(Z <= z)
    else:
        p_emp = (1 + int((vals >= real).sum())) / (len(vals) + 1)
        p_norm = 0.5 * math.erfc(z / math.sqrt(2))
    return dict(real=real, null_mean=mu, null_sd=sd, z=z, ratio=real / mu if mu else None,
                p_emp=p_emp, p_norm=p_norm, n_null=len(vals))


def holm(ps):
    """dict name->p  ->  dict name->Holm-adjusted p."""
    items = sorted(ps.items(), key=lambda kv: kv[1])
    m, out, run = len(items), {}, 0.0
    for i, (k, p) in enumerate(items):
        run = max(run, min(1.0, (m - i) * p))
        out[k] = run
    return out


# ------------------------------------------------------------------ secondary metrics
def _H(c):
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values() if v)


def _js(c1, c2):
    keys = set(c1) | set(c2)
    n1, n2 = sum(c1.values()), sum(c2.values())
    p = np.array([c1.get(k, 0) / n1 for k in keys])
    q = np.array([c2.get(k, 0) / n2 for k in keys])
    m = (p + q) / 2

    def kl(a, b):
        s = a > 0
        return float((a[s] * np.log2(a[s] / b[s])).sum())
    return 0.5 * kl(p, m) + 0.5 * kl(q, m)


def apply_groups(recs, groups):
    cmap, _ = partition(groups or [])
    return [dict(r, u=[cmap.get(u, u) for u in r["u"]]) for r in recs]


def secondary(recs, rng_seed=0):
    """Secondary metrics on the (already mapped) records."""
    uni = collections.Counter()
    big = collections.Counter()
    pos = collections.Counter()
    for r in recs:
        u = r["u"]
        x = ["#"] + u + ["#"]
        for a, b in zip(x, x[1:]):
            big[(a, b)] += 1
        for i, s in enumerate(u):
            uni[s] += 1
            pos[(s, _pos(i, len(u)))] += 1
    # H2 = H(next | prev) over the boundary stream
    prev = collections.Counter()
    for (a, b), v in big.items():
        prev[a] += v
    H2 = _H(big) - _H(prev)
    types = collections.Counter(tuple(r["u"]) for r in recs)
    A = len(uni) + 1
    mdl = sum((len(t) + 1) * math.log2(A) for t in types) + sum(types.values()) * _H(types)
    # positional sharpness: MI(unit; position) / H(unit)
    pc = collections.Counter()
    for (s, p), v in pos.items():
        pc[p] += v
    mi = _H(uni) + _H(pc) - _H(pos)
    sharp = mi / _H(uni)
    # line start / end effects
    f_li = collections.Counter(r["u"][0] for r in recs if r["li"] and r["u"])
    f_ot = collections.Counter(r["u"][0] for r in recs if not r["li"] and r["u"])
    l_lf = collections.Counter(r["u"][-1] for r in recs if r["lf"] and r["u"])
    l_ot = collections.Counter(r["u"][-1] for r in recs if not r["lf"] and r["u"])
    # Currier A/B separation (bigram JS / page-permutation mean); page bigram counters summed
    cur = None
    if any(r.get("cu") in ("A", "B") for r in recs):
        pbg = collections.defaultdict(collections.Counter)
        lab = {}
        for r in recs:
            if r.get("cu") in ("A", "B"):
                x = ["#"] + r["u"] + ["#"]
                pbg[r["pg"]].update(zip(x, x[1:]))
                lab[r["pg"]] = r["cu"]
        pages = sorted(pbg)

        def js_for(m):
            a, b = collections.Counter(), collections.Counter()
            for p_ in pages:
                (a if m[p_] == "A" else b).update(pbg[p_])
            return _js(a, b)
        real = js_for(lab)
        rng = random.Random(rng_seed)
        labs = [lab[p_] for p_ in pages]
        vals = []
        for _ in range(30):
            rng.shuffle(labs)
            vals.append(js_for(dict(zip(pages, labs))))
        cur = real / float(np.mean(vals))
    return dict(H2=H2, types=len(types), mdl_bits=mdl, pos_sharp=sharp,
                line_start_js=_js(f_li, f_ot), line_end_js=_js(l_lf, l_ot), currier_sep=cur)


# ------------------------------------------------------------------ I2: information in a distinction
FEATURES = ["pf", "pi_word", "li", "lf", "pos", "se", "hd", "cu", "wlen", "next", "prev"]


def _wlen(n):
    return "1-3" if n <= 3 else ("4-5" if n <= 5 else "6+")


def instances(recs, base_of, label_of):
    """Occurrences of units u with base_of(u) not None.  Returns list of dicts with label, base, frame,
    features, page.  base_of(u) -> base class name; label_of(u) -> label (e.g. 'bent')."""
    out = []
    for r in recs:
        u = r["u"]
        n = len(u)
        for i, s in enumerate(u):
            b = base_of(s)
            if b is None:
                continue
            fr = tuple(u[:i]) + ("_",) + tuple(u[i + 1:])
            out.append(dict(label=label_of(s), base=b, frame=fr, pg=r["pg"],
                            f=dict(pf=r["pf"], pi_word=r["pi"], li=r["li"], lf=r["lf"], pos=_pos(i, n),
                                   se=r.get("se"), hd=r.get("hd"), cu=r.get("cu"), wlen=_wlen(n),
                                   next=u[i + 1] if i < n - 1 else "$", prev=u[i - 1] if i else "^")))
    return out


def _codes(vals):
    m = {}
    return np.array([m.setdefault(v, len(m)) for v in vals], np.int64), len(m)


class I2Data:
    """Integer-coded instances for fast MI / IG / shuffles."""

    def __init__(self, inst, features):
        self.n = len(inst)
        self.base, self.nb = _codes([x["base"] for x in inst])
        self.label, self.nl = _codes([x["label"] for x in inst])
        self.feat = {f: _codes([x["f"][f] for x in inst]) for f in features}
        self.hand, _ = _codes([x["f"].get("hd") for x in inst])
        self.k0, _ = _codes([(x["base"], x["f"]["pos"], x["f"]["li"], x["f"]["pf"]) for x in inst])
        self.k1, _ = _codes([(x["base"], x["f"]["pos"], x["f"]["li"], x["f"]["pf"], x["frame"]) for x in inst])
        pages = sorted({x["pg"] for x in inst})
        rng = random.Random(SEED)
        rng.shuffle(pages)
        fm = {p: i % NFOLD for i, p in enumerate(pages)}
        self.fold = np.array([fm[x["pg"]] for x in inst], np.int64)

    def cond_mi(self, feat, label=None):
        lab = self.label if label is None else label
        fc, nf = self.feat[feat]
        nb, nl = self.nb, self.nl
        j = np.bincount((self.base * nl + lab) * nf + fc, minlength=nb * nl * nf).reshape(nb, nl, nf).astype(float)
        tot = 0.0
        for b in range(nb):
            t = j[b]
            n = t.sum()
            if n == 0:
                continue
            px, py = t.sum(1), t.sum(0)
            nz = t > 0
            mi = (t[nz] / n * np.log2(t[nz] * n / np.outer(px, py)[nz])).sum()
            corr = ((px > 0).sum() - 1 + (py > 0).sum() - 1 - (nz.sum() - 1)) / (2 * n * math.log(2))
            tot += n / self.n * (mi + corr)
        return float(tot)

    def ig_frame(self, label=None):
        lab = self.label if label is None else label
        K_ = self.nl
        h0 = h1 = 0.0
        for f in range(NFOLD):
            tr, te = self.fold != f, self.fold == f
            n0 = np.bincount(self.k0[tr] * K_ + lab[tr], minlength=(self.k0.max() + 1) * K_).reshape(-1, K_)
            n1 = np.bincount(self.k1[tr] * K_ + lab[tr], minlength=(self.k1.max() + 1) * K_).reshape(-1, K_)
            a = n0[self.k0[te]]
            p0 = (a[np.arange(len(a)), lab[te]] + 0.5) / (a.sum(1) + 0.5 * K_)
            b = n1[self.k1[te]]
            nb_ = b.sum(1)
            tb = (b > 0).sum(1)
            lam = np.where(nb_ >= 2, nb_ / np.maximum(nb_ + tb, 1), 0.0)
            p1 = lam * b[np.arange(len(b)), lab[te]] / np.maximum(nb_, 1) + (1 - lam) * p0
            h0 -= np.log2(p0).sum()
            h1 -= np.log2(p1).sum()
        return float((h0 - h1) / self.n)

    def shuffle(self, rng, within_hand=True):
        key = self.base * 1000 + (self.hand if within_hand else 0)
        order = np.lexsort((rng.random(self.n), key))
        lab = self.label.copy()
        # permute labels within each key group
        ks = key[order]
        out = np.empty_like(lab)
        out[order] = lab[order][np.lexsort((rng.random(self.n), ks))]
        return out


def i2_report(inst, n_null=100, seed=SEED, features=FEATURES):
    d = I2Data(inst, features)
    rng = np.random.default_rng(seed)
    real = {f: d.cond_mi(f) for f in features}
    real_ig = d.ig_frame()
    nulls = {f: [] for f in features}
    nig = []
    for s in range(n_null):
        sl_h = d.shuffle(rng, True)
        sl_b = d.shuffle(rng, False)
        for f in features:
            nulls[f].append(d.cond_mi(f, sl_b if f == "hd" else sl_h))
        if s < 30:
            nig.append(d.ig_frame(sl_h))
    feats = {f: zsumm(real[f], nulls[f], lower_better=False) for f in features}
    hp = holm({f: v["p_norm"] for f, v in feats.items()})
    for f in feats:
        feats[f]["holm"] = hp[f]
    return dict(n=len(inst), label_counts={str(k): int(v) for k, v in collections.Counter(x["label"] for x in inst).items()},
                ig_frame=zsumm(real_ig, nig, lower_better=False), features=feats)
