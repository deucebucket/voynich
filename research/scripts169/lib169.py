#!/usr/bin/env python3
"""Round 169 shared code (prereg PREREG169_H2_GAP_LIST_VS_RULE.md, issue #632, lead T1-1).

Question: is the 0.18-bit h2 gap (Voynich FIT 2.602 against the ~2.78 floor of the Proposal Z
lexicon-free generators) carried by a memorised word list or by a within-word rule?

Imported, not reimplemented:
  h2                  common76.h2 / text_from_tokens (lib10.H2 definition: plug-in H(X2|X1) on the
                      concatenated unit stream, no separator) -- the statistic Proposal Z used.
  halves, layout      lib107.half_pages / voynich / bede_words / lay_text / control sources (K51 timm,
                      lib10.substitution_encrypt), lib10.shuffle_tokens (within_page, glyph_within_word).
  v2 generator        scripts_z/z2b_null.py fit_tables / generate (Proposal Z NC-STRUCT-NULL v2) with its
                      frozen knobs (results_z/null_frozen_v2.json: persist 0.6, leaf_s 0, l1_q 0.6).
  smoothing           lm44.KN (round 44 interpolated Kneser-Ney: discounts, continuation counts, probs()).
                      New here: only the counting, which is restricted to within-word events (each word
                      padded with N-1 boundary symbols, boundary = end of word), see WordKN.

New code: the exact h2 within/join decomposition, the i.i.d.-word generators built on WordKN, the bank
ladders, the planted positive controls, and the self-simulation (parametric bootstrap) calibration of the
held-out generalisation gain.  No meanings are assigned anywhere.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import bisect
import collections
import importlib
import importlib.util
import json
import math
import pathlib
import random
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
for d in ("scripts119", "scripts168", "scripts163", "scripts165", "scripts154", "scripts150", "scripts144",
          "scripts44", "scripts107"):
    p = str(BASE / d)
    if p not in sys.path:
        sys.path.insert(0, p)

import lib107 as L107  # noqa: E402
import common76 as C76  # noqa: E402
import lm44  # noqa: E402

L = L107.L  # lib10
# pre-load the modules z2b imports so they come from this worktree, not the path z2b hardcodes
for _m in ("144_controls", "1501_proposal_l_markov_barcode", "1541_m4_lexicalized_barcode"):
    importlib.import_module(_m)
_sp = importlib.util.spec_from_file_location("z2b_null", str(BASE / "scripts_z" / "z2b_null.py"))
Z2B = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(Z2B)
V2_KNOBS = {"persist": 0.6, "leaf_s": 0.0, "l1_q": 0.6}   # results_z/null_frozen_v2.json

RES = BASE / "results169"
RES.mkdir(exist_ok=True)
SEED = 169000
OTHER_UNIT = "<OTHER>"
MAXLEN = 25

SUBSETS = ["all", "H1", "H2", "H3", "H4", "H5", "A", "B"]
CALL_SUBSETS = ["all", "H1", "H2", "H3", "A", "B"]          # H4, H5 descriptive only
REAL = ["voynich", "latin_bede", "italian_dante", "encrypted_bede", "timm", "shuffled"]


# =============================================================================
# h2 and its exact decomposition
# =============================================================================
def h2(tokens):
    return float(C76.h2(C76.text_from_tokens(tokens).sym))


def _Hc(c):
    c = np.asarray(c, np.float64)
    c = c[c > 0]
    n = c.sum()
    return float(np.log2(n) - (c * np.log2(c)).sum() / n) if n else 0.0


def h2_decomp(tokens):
    """h2 = H(B|X1) + p_w*h_within + p_j*h_join - H(B|X1,X2), B = 1 if the pair spans a word join.
    h_within = H(X2|X1, within-word pairs), h_join = H(X2|X1, join pairs).  Exact identity."""
    text = C76.text_from_tokens(tokens)
    sym = text.sym
    lens = text.lens
    ends = np.cumsum(lens) - 1                     # index of each word's last unit
    b = np.zeros(len(sym) - 1, np.int64)
    e = ends[ends < len(sym) - 1]
    b[e] = 1
    x1, x2 = sym[:-1], sym[1:]
    k = int(sym.max()) + 1
    H = lambda arr: _Hc(np.bincount(arr))
    hb_x1 = H(x1 * 2 + b) - H(x1)
    hb_x12 = H((x1 * k + x2) * 2 + b) - H(x1 * k + x2)
    out = {"h2": float(C76.h2(sym)), "H_B_given_X1": hb_x1, "H_B_given_X1X2": hb_x12}
    for nm, m in (("within", b == 0), ("join", b == 1)):
        out["p_" + nm] = float(m.mean())
        out["h_" + nm] = H(x1[m] * k + x2[m]) - H(x1[m])
    out["identity_check"] = (hb_x1 + out["p_within"] * out["h_within"] + out["p_join"] * out["h_join"]
                             - hb_x12)
    return out


# =============================================================================
# corpora on the Voynich layout
# =============================================================================
_C = {}


def fit_pages():
    if "fp" not in _C:
        _C["fp"] = L107.half_pages("fit")
    return _C["fp"]


def voy():
    if "voy" not in _C:
        _C["voy"] = [dict(t, u=list(t["u"])) for t in L107.voynich()]
        for t in _C["voy"]:
            t["w"] = "".join(t["u"])
    return _C["voy"]


def lay(run, words_u):
    return L107.lay_text(run, words_u)


def unit_freq_types(tokens):
    c = collections.Counter()
    for w in {tuple(t["u"]) for t in tokens}:
        c.update(w)
    return c


def pc_list(seed):
    """PC-LIST: every Voynich type relabelled as a random string of the same length, units i.i.d. from the
    Voynich unit distribution over types (order 0 inside words). Word order, frequencies, lengths and layout
    are Voynich's exactly; there is no within-word rule, only a fixed list."""
    rng = random.Random(SEED + 100 + seed)
    v = voy()
    uf = unit_freq_types(v)
    units, wts = zip(*sorted(uf.items()))
    cum = np.cumsum(wts) / sum(wts)
    used, mp = set(), {}
    for w in sorted({tuple(t["u"]) for t in v}):
        for _ in range(1000):
            cand = tuple(units[bisect.bisect_left(cum, rng.random())] for _ in range(len(w)))
            if cand not in used:
                break
        used.add(cand)
        mp[w] = list(cand)
    return lay(v, [mp[tuple(t["u"])] for t in v])


def _rmap_of(words):
    return lm44.rank_map(words)


def pc_rule(seed):
    """PC-RULE: an order-2 within-word Markov source (WordKN, N=3) fitted on all Voynich running tokens;
    every token position gets a fresh i.i.d. word (open vocabulary, no list)."""
    v = voy()
    words = [t["u"] for t in v]
    m = WordKN(words, 3, _rmap_of(words))
    rng = random.Random(SEED + 200 + seed)
    return lay(v, [m.sample(rng) for _ in v])


def pc_order(seed):
    """PC-ORDER: PC-RULE with a planted join dependency: inside a line, with p = 0.5 a word is redrawn until
    its first unit equals the previous word's last unit (up to 200 tries)."""
    base = pc_rule(seed)
    v = voy()
    words = [t["u"] for t in v]
    m = WordKN(words, 3, _rmap_of(words))
    rng = random.Random(SEED + 300 + seed)
    out = [dict(t) for t in base]
    for i in range(1, len(out)):
        if out[i]["ln"] != out[i - 1]["ln"] or rng.random() >= 0.5:
            continue
        want = out[i - 1]["u"][-1]
        for _ in range(200):
            w = m.sample(rng)
            if w[0] == want:
                out[i] = dict(out[i], u=w, w="".join(w))
                break
    return out


def corpus(name, seed=0):
    v = voy()
    if name == "voynich":
        return [dict(t) for t in v]
    if name in ("latin_bede", "italian_dante"):
        return lay(v, L107.bede_words(name))
    if name == "encrypted_bede":
        enc = L.substitution_encrypt(L.load_corpus("latin_bede", version=L107.VERSION), seed=1)[0]
        return lay(v, [t["u"] for t in enc])
    if name == "timm":
        return lay(v, [t["u"] for t in L107.K51.control("timm")])
    if name == "shuffled":
        return L.shuffle_tokens(v, "within_page", 107300 + seed)
    if name == "pc_list":
        return pc_list(seed)
    if name == "pc_rule":
        return pc_rule(seed)
    if name == "pc_order":
        return pc_order(seed)
    raise ValueError(name)


def subset(tokens, s):
    if s == "all":
        return tokens
    if s in ("A", "B"):
        return [t for t in tokens if t.get("cu") == s]
    return [t for t in tokens if t.get("hd") == s[1:]]


def halves(tokens):
    fp = fit_pages()
    return [t for t in tokens if t["pg"] in fp], [t for t in tokens if t["pg"] not in fp]


# =============================================================================
# within-word Kneser-Ney (lm44.KN estimator, within-word counting)
# =============================================================================
class WordKN(lm44.KN):
    """lm44.KN with counts restricted to within-word events.  Each word w is padded as
    BND*(N-1) + w + BND and only the k-grams that end on a real unit or on the final BND (the
    end-of-word event) are counted, so no context crosses a word join.  probs() is lm44.KN's."""

    def __init__(self, words, N, rmap):
        self.N = N
        self.rmap = rmap
        inv = {}
        for g, r in rmap.items():
            inv.setdefault(r, g)
        inv[lm44.OTHER] = OTHER_UNIT
        self.inv = inv
        cnt = [None] + [collections.Counter() for _ in range(N)]
        for w in words:
            s = chr(48 + lm44.BND) * (N - 1) + "".join(chr(48 + rmap.get(g, lm44.OTHER)) for g in w) \
                + chr(48 + lm44.BND)
            for i in range(N - 1, len(s)):
                for k in range(1, N + 1):
                    cnt[k][s[i - k + 1:i + 1]] += 1
        stat = [None] * (N + 1)
        stat[N] = cnt[N]
        for k in range(1, N):
            c = collections.Counter()
            for g in cnt[k + 1]:
                c[g[1:]] += 1
            stat[k] = c
        self.stat, self.tot, self.typ, self.D = stat, [None] * (N + 1), [None] * (N + 1), [None] * (N + 1)
        for k in range(1, N + 1):
            tot, typ = collections.Counter(), collections.Counter()
            for g, v in stat[k].items():
                tot[g[:-1]] += v
                typ[g[:-1]] += 1
            self.tot[k], self.typ[k] = tot, typ
            vals = collections.Counter(stat[k].values())
            n1, n2 = vals.get(1, 0), vals.get(2, 0)
            # lm44 rule, except n1 == 0 (no singletons, D would be 0 and an unseen unit would get p = 0):
            # use lm44's own fallback 0.5 (deviation D1, disclosed in the report)
            self.D[k] = n1 / (n1 + 2 * n2) if n1 > 0 else 0.5
        self.alpha = sorted({c for c in cnt[1]})        # symbols that occur as predicted events
        self._cache = {}

    def _dist(self, ctx):
        d = self._cache.get(ctx)
        if d is None:
            p = np.array([self.probs(ctx, a)[-1] for a in self.alpha])
            d = (np.cumsum(p) / p.sum()).tolist()
            self._cache[ctx] = d
        return d

    def sample(self, rng):
        bnd = chr(48 + lm44.BND)
        ctx = bnd * (self.N - 1)
        out = []
        while len(out) < MAXLEN:
            d = self._dist(ctx[len(ctx) - (self.N - 1):] if self.N > 1 else "")
            a = self.alpha[min(bisect.bisect_left(d, rng.random()), len(d) - 1)]
            if a == bnd:
                if out:
                    break
                continue                    # an empty word is not a word; redraw the first unit
            out.append(self.inv[ord(a) - 48])
            ctx += a
        return out

    def ce_bits(self, words):
        """Mean bits per predicted event (units + end of word) of the words, each word counted once as given."""
        bnd = chr(48 + lm44.BND)
        tot, n = 0.0, 0
        for w in words:
            s = bnd * (self.N - 1) + "".join(chr(48 + self.rmap.get(g, lm44.OTHER)) for g in w) + bnd
            for i in range(self.N - 1, len(s)):
                ctx = s[i - self.N + 1:i] if self.N > 1 else ""
                tot -= math.log2(self.probs(ctx, s[i])[-1])
                n += 1
        return tot / max(n, 1)


# =============================================================================
# generators (i.i.d. words laid on the EVAL layout)
# =============================================================================
def oov_share(words_u, fit_types):
    return float(np.mean([tuple(w) not in fit_types for w in words_u])) if words_u else float("nan")


def bank(fit_tokens, n):
    c = collections.Counter(tuple(t["u"]) for t in fit_tokens)
    top = c.most_common(n) if n is not None else c.most_common()
    words, wts = zip(*top)
    share = sum(wts) / sum(c.values())
    return list(words), np.cumsum(wts) / sum(wts), share


def apply_bank(words_u, bk, rng):
    words, cum, share = bk
    out = []
    for w in words_u:
        if rng.random() < share:
            out.append(list(words[min(bisect.bisect_left(cum, rng.random()), len(words) - 1)]))
        else:
            out.append(w)
    return out


def gen_list(fit_tokens, n, rng):
    fw = [t["u"] for t in fit_tokens]
    return [list(fw[rng.randrange(len(fw))]) for _ in range(n)]


def gen_v2(fit_tokens, eval_tokens, seed):
    T = Z2B.fit_tables(fit_tokens)
    g = Z2B.generate(T, eval_tokens, V2_KNOBS, seed)
    return [t["u"] for t in g]


def novel_only(model, fit_types, n, rng, tries=100):
    out = []
    for _ in range(n):
        w = model.sample(rng)
        for _ in range(tries):
            if tuple(w) not in fit_types:
                break
            w = model.sample(rng)
        out.append(w)
    return out


# =============================================================================
# held-out generalisation gain (arm B)
# =============================================================================
def unseen_types(fit_words, eval_words):
    ft = {tuple(w) for w in fit_words}
    return sorted({tuple(w) for w in eval_words} - ft)


def gain_unseen(fit_words, eval_words, rmap, N, train="type"):
    """bits/event of a unigram (N=1) minus an order-(N-1) WordKN, both trained on FIT (types each once if
    train == 'type', else tokens), scored on EVAL types not in FIT (each once)."""
    tr = sorted({tuple(w) for w in fit_words}) if train == "type" else fit_words
    un = unseen_types(fit_words, eval_words)
    ce0 = WordKN(tr, 1, rmap).ce_bits(un)
    ceN = WordKN(tr, N, rmap).ce_bits(un)
    return {"ce0": ce0, "ceN": ceN, "gain": ce0 - ceN, "n_unseen": len(un)}


def selfsim_gain(fit_words, n_fit, n_eval, rmap, N, train, seed):
    """Parametric bootstrap under the rule hypothesis: the token-trained order-(N-1) WordKN fitted on FIT
    generates a synthetic FIT' and EVAL' of the real sizes; the gain is recomputed on them."""
    gm = WordKN(fit_words, N, rmap)
    rng = random.Random(seed)
    f2 = [gm.sample(rng) for _ in range(n_fit)]
    e2 = [gm.sample(rng) for _ in range(n_eval)]
    r = gain_unseen(f2, e2, rmap, N, train)
    ft = {tuple(w) for w in f2}
    r["oov_tok"] = oov_share(e2, ft)
    return r


def summ(vals):
    a = np.asarray(vals, float)
    return {"mean": float(a.mean()), "sd": float(a.std(ddof=1)) if len(a) > 1 else 0.0, "n": int(len(a)),
            "min": float(a.min()), "max": float(a.max())}


def jdump(obj, path):
    def clean(o):
        if isinstance(o, dict):
            return {str(k): clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if isinstance(o, (np.floating, float)):
            return None if not np.isfinite(o) else round(float(o), 6)
        if isinstance(o, np.integer):
            return int(o)
        if isinstance(o, np.bool_):
            return bool(o)
        return o
    pathlib.Path(path).write_text(json.dumps(clean(obj), indent=1))
