#!/usr/bin/env python3
"""Round 83 shared code (prereg scripts83/PREREG83_SQUEEZE_FINAL_SIGN.md, issues #330 #155).

Length-matched sources (arm IT: Italian prose with orthographic units; arm LA: Bede with scribal
abbreviation + contraction), line-bounded laying (one source word skipped after each Voynich line),
squeeze to K keys with a final sign written at rate p from a separate final alphabet
(fin_letter / fin_key; token / type mode), the nine metrics (round 76's seven + close + cpl),
widened yardstick distances.

The seven word-level metrics are common76.metrics unchanged. close = common53.y_break excess MI;
cpl = common80.analyze ED1 lag-1 obs/null ratio.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, math, zlib, pathlib, collections
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
for sub in ("scripts76", "scripts80", "scripts53"):
    sys.path.insert(0, str(BASE / sub))
import common76 as C  # noqa: E402

L = C.L
RES = BASE / "results83"
RES.mkdir(exist_ok=True)
W7 = ["h2", "wl", "ttr", "hapax", "dbl", "F1", "edge"]
LINE = ["close", "cpl"]
M9 = W7 + LINE
TRIANGLE = ["h2", "wl", "ttr"]
KS = list(range(6, 15))
PGRID = [round(0.50 + 0.05 * i, 2) for i in range(9)]
PSWEEP = [0.0, 0.25] + PGRID + [1.0]
VARIANTS = ["fin_letter", "fin_key"]
MODES = ["token", "type"]
ARMS = ["IT", "LA"]
ARM_TEXT = {"IT": "italian_prose", "LA": "latin_bede"}
PC_K, PC_P, PC_SEED = 9, 0.75, 8309
ZCAP = 10.0
_CACHE = {}


def lazy(name):
    if name not in _CACHE:
        if name == "c53":
            import common53 as M
        elif name == "c80":
            import common80 as M
        _CACHE[name] = M
    return _CACHE[name]


# ------------------------------------------------------------------ units (prereg "Data")
IT_DIGRAPHS = ("sch", "ch", "gh", "gn", "gl", "qu", "sc")


def italian_units(w):
    U, i = [], 0
    while i < len(w):
        for dg in IT_DIGRAPHS:
            if w.startswith(dg, i):
                U.append(dg)
                i += len(dg)
                break
        else:
            if i + 1 < len(w) and w[i + 1] == w[i]:
                U.append(w[i] * 2)
                i += 2
            else:
                U.append(w[i])
                i += 1
    return U


LA_SIGLA = {"et": ["&"], "est": ["\u00f7"], "quod": ["qd"], "qui": ["q~"], "quae": ["q;"], "que": ["q;"],
            "enim": ["e~"], "autem": ["a~"], "non": ["n~"], "per": ["p-"], "pro": ["p9"], "esse": ["ee~"],
            "sunt": ["st~"], "sed": ["s;"], "cum": ["c~"], "dominus": ["dns~"], "deus": ["ds~"],
            "sanctus": ["scs~"], "eius": ["ei9"], "nobis": ["nob~"], "uel": ["ul~"], "quia": ["qa~"],
            "secundum": ["scd~"]}  # each siglum is one sign (one unit)
LA_PREFIX = (("prae", "p^"), ("per", "p-"), ("pro", "p9"), ("con", "9"), ("com", "9"))
LA_ENDINGS = (("orum", ["o", "r~"]), ("arum", ["a", "r~"]), ("ibus", ["i", "b9"]), ("tur", ["t~"]),
              ("que", ["q;"]), ("us", ["9"]), ("um", ["u~"]), ("am", ["a~"]), ("em", ["e~"]))
VOW = set("aeiou")


def latin_abbr(w):
    """Rules (i)-(iv) of the prereg."""
    if w in LA_SIGLA:
        return list(LA_SIGLA[w])
    U, i = [], 0
    for pf, sg in LA_PREFIX:
        if w.startswith(pf) and len(w) >= len(pf) + 2:
            U.append(sg)
            i = len(pf)
            break
    end, j = [], len(w)
    for sf, sg in LA_ENDINGS:
        if w.endswith(sf) and len(w) - len(sf) >= max(i, 1):
            end, j = list(sg), len(w) - len(sf)
            break
    mid, k = w[i:j], 0
    while k < len(mid):
        if mid.startswith("qu", k):
            U.append("qu")
            k += 2
            continue
        if mid.startswith("ae", k) or mid.startswith("oe", k):
            U.append("e")
            k += 2
            continue
        c = mid[k]
        if c in VOW and k + 2 < len(mid) and mid[k + 1] in "mn" and mid[k + 2] not in VOW:
            U.append(c + "~")
            k += 2
            continue
        U.append(c)
        k += 1
    return U + end


def latin_units(w, T):
    """Rules (i)-(v): abbreviation, then contraction of words longer than T units."""
    u = latin_abbr(w)
    if len(u) > T:
        u = u[:T - 2] + ["'"] + u[-1:]
    return u


def arm_words(arm, wl_target=None):
    """{'fit': [unit lists], 'eval': [...]} and info. LA picks T on the FIT text (closest to wl_target)."""
    th = C.text_halves(ARM_TEXT[arm])
    info = {}
    if arm == "IT":
        out = {h: [italian_units(w) for w in th[h]] for h in th}
    else:
        best = None
        for T in range(4, 10):
            wl = float(np.mean([len(latin_units(w, T)) for w in th["fit"]]))
            info[f"wl_fit_T{T}"] = wl
            if best is None or abs(wl - wl_target) < best[0]:
                best = (abs(wl - wl_target), T)
        info["T"] = best[1]
        out = {h: [latin_units(w, best[1]) for w in th[h]] for h in th}
    for h in out:
        info[f"wl_{h}_fulltext"] = float(np.mean([len(u) for u in out[h]]))
        info[f"n_words_{h}"] = len(out[h])
    return out, info


def arm_alpha(words_by_half):
    return sorted({u for h in words_by_half for w in words_by_half[h] for u in w})


# ------------------------------------------------------------------ laying
def line_lengths(tokens):
    out, prev = [], None
    for t in tokens:
        if t["ln"] != prev:
            out.append(0)
            prev = t["ln"]
        out[-1] += 1
    return out


def lay_words(tokens, words, gap=1):
    """Running order; after each Voynich line skip `gap` source words."""
    out, i = [], 0
    for n in line_lengths(tokens):
        seg = words[i:i + n]
        assert len(seg) == n, "source text too short for the skeleton"
        out.extend(seg)
        i += n + gap
    return out


def stable_u(s, seed):
    """Uniform in [0,1) from a string and a seed (independent of PYTHONHASHSEED)."""
    return (zlib.crc32(f"{seed}|{s}".encode()) & 0xFFFFFFFF) / 2.0 ** 32


# ------------------------------------------------------------------ squeeze with a final sign
class Source:
    """A laid source half (exactly skel.n words, unit lists) prepared for fast squeezing."""

    def __init__(self, words, alpha, tok_seed, type_seed=8302):
        self.alpha = list(alpha)
        ix = {c: i for i, c in enumerate(self.alpha)}
        keys = ["\x1f".join(w) for w in words]
        types = sorted(set(keys))
        tix = {k: i for i, k in enumerate(types)}
        self.tt = np.array([tix[k] for k in keys], np.int64)
        tw = [k.split("\x1f") for k in types]
        self.tl = np.array([len(w) for w in tw], np.int64)
        self.maxlen = int(self.tl.max())
        M = np.full((len(types), self.maxlen), -1, np.int64)
        for i, w in enumerate(tw):
            M[i, :len(w)] = [ix[c] for c in w]
        self.M = M
        self.lastu = M[np.arange(len(types)), self.tl - 1]
        self.lens = self.tl[self.tt]
        rows = np.repeat(self.tt, self.lens)
        cols = np.arange(int(self.lens.sum())) - np.repeat(np.cumsum(self.lens) - self.lens, self.lens)
        self.flat = rows * self.maxlen + cols
        self.ends = np.cumsum(self.lens) - 1
        self.u_tok = np.random.default_rng(tok_seed).random(len(self.tt))
        self.u_type = np.array([stable_u(k, type_seed) for k in types])
        self.letter_tokens = np.bincount(M[self.tt][M[self.tt] >= 0], minlength=len(self.alpha))
        rng = np.random.default_rng(8300)
        self.R = rng.integers(1, 2 ** 63, size=self.maxlen, dtype=np.uint64) | np.uint64(1)
        self.rowix = np.arange(len(types))

    def present(self):
        return np.nonzero(self.letter_tokens)[0]

    def squeeze(self, key, K, p, variant="fin_letter", mode="token"):
        S = np.where(self.M >= 0, key[np.maximum(self.M, 0)], -1)
        fin = K + (self.lastu if variant == "fin_letter" else key[self.lastu])
        Sf = S.copy()
        Sf[self.rowix, self.tl - 1] = fin
        h0 = ((S + 1).astype(np.uint64) * self.R[None, :]).sum(1)
        h1 = ((Sf + 1).astype(np.uint64) * self.R[None, :]).sum(1)
        f = (self.u_tok < p) if mode == "token" else (self.u_type[self.tt] < p)
        sym = S.ravel()[self.flat]
        sym[self.ends[f]] = fin[self.tt[f]]
        h = np.where(f, h1[self.tt], h0[self.tt])
        _, wid = np.unique(h, return_inverse=True)
        # compact symbol ids (h2 bincount size, rank ties by id as in round 76)
        _, sym = np.unique(sym, return_inverse=True)
        return C.Text(sym, self.lens, wid)


def text_units(t):
    out, o = [], 0
    for l in t.lens:
        out.append([int(x) for x in t.sym[o:o + l]])
        o += int(l)
    return out


def random_partition(rng, letters, K, nalpha):
    return C.random_partition(rng, letters, K, nalpha)


# ------------------------------------------------------------------ metrics
def line_metrics(tokens, n_null=200):
    c53, c80 = lazy("c53"), lazy("c80")
    close = c53.y_break(tokens)
    lines = c80.lines_from_tokens(tokens, cap=10 ** 9)
    r = c80.analyze(lines, block="pg", strat=True, n_null=n_null, seed=8001)
    e, x = r["measures"]["ED1"]["stats"]["L1"], r["measures"]["LEX"]["stats"]["L1"]
    return {"close": float(close[1]), "close_z": float(close[0]),
            "cpl": e["obs"] / e["null"] if e["null"] > 0 else float("nan"), "cpl_z": e["z"],
            "lex_ratio": x["obs"] / x["null"] if x["null"] > 0 else float("nan"), "lex_z": x["z"]}


def metrics9(t, skel):
    m = C.metrics(t, skel)
    m.update(line_metrics(C.lay(skel, [["s%d" % x for x in w] for w in text_units(t)[:skel.n]])))
    return m


def token_metrics9(tokens):
    sk = C.Skel(tokens)
    m = C.metrics(C.text_from_tokens(tokens), sk)
    m.update(line_metrics(tokens))
    return m


# ------------------------------------------------------------------ distances
def zvec(x, target, sd, ms):
    return {m: (x[m] - target[m]) / sd[m] if sd[m] > 0 else float("nan") for m in ms}


def jdist(z, ms):
    v = [min(abs(z[m]), ZCAP) if z[m] == z[m] else ZCAP for m in ms]
    return float(np.sqrt(np.mean(np.square(v))))


def allowance(zown, m):
    return max(2.0, abs(zown[m]))


def matched(z, zown, m):
    return abs(z[m]) <= allowance(zown, m)


def norm_p2(z):
    return math.erfc(abs(z) / math.sqrt(2))


def holm(pvals, alpha=0.01):
    order = sorted(range(len(pvals)), key=lambda i: pvals[i])
    out, m = [False] * len(pvals), len(pvals)
    for r, i in enumerate(order):
        if pvals[i] <= alpha / (m - r):
            out[i] = True
        else:
            break
    return out


def jdump(obj, path):
    C.jdump(obj, path)


def jload(path):
    with open(path) as f:
        return json.load(f)
