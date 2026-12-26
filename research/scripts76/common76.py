#!/usr/bin/env python3
"""Round 76 shared code (prereg scripts76/PREREG76_T9_SQUEEZE.md): data, Voynich halves,
letter-to-key squeezes, the seven metrics, distances.

Metrics (all invariant to renaming symbols):
  h2     lib10.H2 definition (plug-in H(X2|X1), units concatenated, no separator)
  wl     mean units per word
  ttr    mean types/tokens over consecutive 2000-token windows
  hapax  mean lib10.hapax_share over the same windows
  dbl    lib10.adjacent_identical_rate(within="line") x 1000
  F1     one-glyph boundary F1, round-44/74 definition (lm44.rank_map, fold_split, KN order 2,
         P(boundary | previous symbol) > 0.5), mean over 10 folds; vectorised here and checked
         against lm44.KN exactly in 761_calibrate.py
  edge   I(unit; position class first/interior/last) / H(position class), words of >= 2 units

A text is held as arrays: sym (concatenated unit ids), lens (units per word), wid (word identity
ids, equal words equal ids). Candidates are laid on a Voynich half (its tokens, lines and brk
flags are kept, only the words change).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, json, re, random, pathlib, collections
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
for sub in ("scripts10", "scripts44", "scripts23"):
    sys.path.insert(0, str(BASE / sub))
import lib10 as L  # noqa: E402

RES = BASE / "results76"
RES.mkdir(exist_ok=True)
METRICS = ["h2", "wl", "ttr", "hapax", "dbl", "F1", "edge"]
VERDICT5 = ["h2", "wl", "ttr", "dbl", "F1"]
TRIANGLE = ["h2", "wl", "ttr"]
KS = list(range(6, 15))
VARIANTS = ["plain", "d_first", "d_last"]
WIN = 2000
ZCAP = 10.0
NFOLD = 10
VKN = 64  # lm44.V
_C = {}


def lm44():
    if "lm44" not in _C:
        import lm44 as M
        _C["lm44"] = M
    return _C["lm44"]


# ------------------------------------------------------------------ data
def voynich_tokens():
    """Corpus 10b voynich_running with round-44 units in 'u' (lm44.voynich_tokens)."""
    if "voy" not in _C:
        _C["voy"] = lm44().voynich_tokens()
    return [dict(t) for t in _C["voy"]]


def split_pages(tokens):
    """Primary split: pages in manuscript order; inside each (section, Currier) stratum the
    1st, 3rd, ... page -> fit, the 2nd, 4th, ... -> eval."""
    order, strat = [], {}
    for t in tokens:
        if t["pg"] not in strat:
            order.append(t["pg"])
            strat[t["pg"]] = (t.get("se"), t.get("cu"))
    seen = collections.Counter()
    half = {}
    for p in order:
        s = strat[p]
        half[p] = "fit" if seen[s] % 2 == 0 else "eval"
        seen[s] += 1
    return half


def halves(tokens, split=None):
    split = split or split_pages(tokens)
    return {h: [t for t in tokens if split[t["pg"]] == h] for h in ("fit", "eval")}


def source_words(name):
    """Full cleaned text as a list of words (strings of a-z); Latin folded v->u, j->i."""
    out = []
    for line in L.load_full_text(name):
        for w in line["w"]:
            w = re.sub(r"[^a-z]", "", w.lower())
            if name.startswith("latin"):
                w = w.replace("v", "u").replace("j", "i")
            if w:
                out.append(w)
    return out


def text_halves(name):
    w = source_words(name)
    n = len(w) // 2
    return {"fit": w[:n], "eval": w[n:]}


# ------------------------------------------------------------------ skeleton
class Skel:
    """A Voynich half: token count, same-line pair mask, windows, page groups."""

    def __init__(self, tokens):
        self.tokens = tokens
        self.n = len(tokens)
        self.pm_line = L.pair_mask(tokens, 1, "line")
        self.pages = [np.array(ix) for ix in L.groups(tokens, "pg")]
        self.wins = [(a, a + WIN) for a in range(0, self.n - WIN + 1, WIN)]


def lay(skel, words_units):
    """lib10 token dicts: skeleton metadata, words replaced (unit lists)."""
    assert len(words_units) >= skel.n
    out = []
    for t, u in zip(skel.tokens, words_units):
        t = dict(t)
        t["u"] = list(u)
        t["w"] = "".join(x if isinstance(x, str) else chr(0x4E00 + int(x)) for x in u)
        out.append(t)
    return out


# ------------------------------------------------------------------ text arrays
class Text:
    """sym, lens, wid arrays (+ optional symbol name order for rank ties)."""

    def __init__(self, sym, lens, wid, names=None):
        self.sym = np.asarray(sym, np.int64)
        self.lens = np.asarray(lens, np.int64)
        self.wid = np.asarray(wid, np.int64)
        self.names = names  # array: names[s] = sort key rank of symbol s (for rank ties)


def text_from_units(words_units, n=None):
    """Words as unit lists (strings) -> Text; symbol ids by sorted unit name."""
    if n is not None:
        words_units = words_units[:n]
    alpha = sorted({u for w in words_units for u in w})
    ix = {u: i for i, u in enumerate(alpha)}
    sym = [ix[u] for w in words_units for u in w]
    lens = [len(w) for w in words_units]
    wd = {}
    wid = [wd.setdefault(tuple(w), len(wd)) for w in words_units]
    return Text(sym, lens, wid, names=np.arange(len(alpha))), alpha


def text_from_tokens(tokens):
    return text_from_units([t["u"] for t in tokens])[0]


# ------------------------------------------------------------------ metrics
def _H(c):
    c = np.asarray(c, np.float64)
    c = c[c > 0]
    n = c.sum()
    return float(np.log2(n) - (c * np.log2(c)).sum() / n) if n else 0.0


def h2(sym):
    k = int(sym.max()) + 1
    pc = sym[:-1] * k + sym[1:]
    return _H(np.bincount(pc)) - _H(np.bincount(sym[:-1]))


def h1(sym):
    return _H(np.bincount(sym))


def win_ttr_hapax(wid, skel):
    tt, hh = [], []
    for a, b in skel.wins:
        _, c = np.unique(wid[a:b], return_counts=True)
        tt.append(len(c) / (b - a))
        hh.append(float((c == 1).sum()) / len(c))
    return float(np.mean(tt)), float(np.mean(hh))


def dbl(wid, skel):
    m = skel.pm_line
    return float((wid[:-1][m] == wid[1:][m]).mean()) * 1000.0


def edge_lockin(sym, lens):
    ends = np.cumsum(lens)
    starts = ends - lens
    cls = np.ones(len(sym), np.int64)
    ok = lens >= 2
    cls[starts[ok]] = 0
    cls[ends[ok] - 1] = 2
    keep = np.repeat(ok, lens)
    s, c = sym[keep], cls[keep]
    hp = _H(np.bincount(c, minlength=3))
    hu = _H(np.bincount(s))
    hj = _H(np.bincount(s * 3 + c))
    return (hp + hu - hj) / hp if hp > 0 else float("nan")


def rank_ids(t):
    """lm44.rank_map on symbols: rank by (-count, name); id 1..62, 63 for rarer."""
    cnt = np.bincount(t.sym)
    present = np.nonzero(cnt)[0]
    names = t.names if t.names is not None else np.arange(len(cnt))
    order = present[np.lexsort((names[present], -cnt[present]))]
    r = np.full(len(cnt), 63, np.int64)
    r[order[:62]] = np.arange(1, min(62, len(order)) + 1)
    return r


def stream(t):
    """lm44.to_stream: units by rank id, 0 after every word; also word start offsets."""
    r = rank_ids(t)
    n = len(t.lens)
    tot = int(t.lens.sum()) + n
    s = np.zeros(tot, np.int64)
    wend = np.cumsum(t.lens + 1)          # exclusive end (after boundary) per word
    wbeg = wend - t.lens - 1
    pos = np.repeat(wbeg, t.lens) + (np.arange(len(t.sym)) - np.repeat(np.cumsum(t.lens) - t.lens, t.lens))
    s[pos] = r[t.sym]
    return s, np.concatenate([[0], wend])


def _kn2_pbnd(tr):
    c = np.bincount(tr[:-1] * VKN + tr[1:], minlength=VKN * VKN).reshape(VKN, VKN).astype(np.float64)
    st1 = (c > 0).sum(0).astype(np.float64)
    tot1, typ1 = st1.sum(), float((st1 > 0).sum())
    n1, n2 = float((st1 == 1).sum()), float((st1 == 2).sum())
    D1 = n1 / (n1 + 2 * n2) if n1 + 2 * n2 > 0 else 0.5
    p1b = max(st1[0] - D1, 0) / tot1 + D1 * typ1 / tot1 * (1.0 / VKN)
    n1, n2 = float((c == 1).sum()), float((c == 2).sum())
    D2 = n1 / (n1 + 2 * n2) if n1 + 2 * n2 > 0 else 0.5
    tot2 = c.sum(1)
    typ2 = (c > 0).sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        p2 = np.maximum(c[:, 0] - D2, 0) / tot2 + D2 * typ2 / tot2 * p1b
    p2 = np.where(tot2 > 0, p2, p1b)
    return p1b, p2


def f1_folds(t, k=NFOLD):
    """Per-fold one-glyph boundary F1 (vectorised lm44 KN order 2, level 2)."""
    s, off = stream(t)
    n = len(t.lens)
    cut = [round(i * n / k) for i in range(k + 1)]
    sl = lambda a, b: s[off[a]:off[b]]
    out = []
    for f in range(k):
        g = (f + 1) % k
        mid = cut[g] + (cut[g + 1] - cut[g]) // 2
        parts = []
        for i in range(k):
            if i == f:
                continue
            parts.append(sl(mid, cut[g + 1]) if i == g else sl(cut[i], cut[i + 1]))
        tr = np.concatenate(parts)
        te = sl(cut[f], cut[f + 1])
        p1b, p2 = _kn2_pbnd(tr)
        pb = np.empty(len(te))
        pb[0] = p1b
        pb[1:] = p2[te[:-1]]
        pred, truth = pb > 0.5, te == 0
        tp = int((pred & truth).sum())
        fp = int((pred & ~truth).sum())
        fn = int((~pred & truth).sum())
        out.append(2 * tp / (2 * tp + fp + fn) if tp else 0.0)
    return out


def metrics(t, skel):
    """The seven metrics for a Text laid on a Skel (first skel.n words used)."""
    n = skel.n
    if len(t.lens) != n:
        nu = int(t.lens[:n].sum())
        t = Text(t.sym[:nu], t.lens[:n], t.wid[:n], t.names)
    tt, hh = win_ttr_hapax(t.wid, skel)
    return {"h2": h2(t.sym), "wl": float(t.lens.mean()), "ttr": tt, "hapax": hh,
            "dbl": dbl(t.wid, skel), "F1": float(np.mean(f1_folds(t))), "edge": edge_lockin(t.sym, t.lens)}


def extras(t, skel, seed0=7650, nshuf=10):
    """Reported beside the seven: h1, inventory, plain ttr, doubling ratio vs within-page shuffle."""
    n = skel.n
    nu = int(t.lens[:n].sum())
    sym, wid = t.sym[:nu], t.wid[:n]
    d0 = dbl(wid, skel)
    sh = []
    for s in range(nshuf):
        rng = np.random.default_rng(seed0 + s)
        w2 = wid.copy()
        for g in skel.pages:
            w2[g] = wid[g[rng.permutation(len(g))]]
        sh.append(dbl(w2, skel))
    return {"h1": h1(sym), "inventory": int(len(np.unique(sym))), "ttr_plain": len(np.unique(wid)) / n,
            "dbl_shuf_mean": float(np.mean(sh)), "dbl_ratio": d0 / np.mean(sh) if np.mean(sh) > 0 else float("nan")}


def near_copy_rate(tokens):
    return L.one_edit_adjacent_rate(tokens, within="line")


# ------------------------------------------------------------------ squeeze
class Source:
    """A source text half prepared for fast squeezing (letters -> ids)."""

    def __init__(self, words, n, alpha):
        words = words[:n]
        assert len(words) == n, "source half too short"
        self.alpha = list(alpha)
        ix = {c: i for i, c in enumerate(self.alpha)}
        types = sorted(set(words))
        tix = {w: i for i, w in enumerate(types)}
        self.tt = np.array([tix[w] for w in words], np.int64)
        self.tl = np.array([len(w) for w in types], np.int64)
        self.maxlen = int(self.tl.max())
        M = np.full((len(types), self.maxlen), -1, np.int64)
        for i, w in enumerate(types):
            M[i, :len(w)] = [ix[c] for c in w]
        self.M = M
        self.lens = self.tl[self.tt]
        rows = np.repeat(self.tt, self.lens)
        cols = np.arange(int(self.lens.sum())) - np.repeat(np.cumsum(self.lens) - self.lens, self.lens)
        self.flat = rows * self.maxlen + cols
        self.letter_tokens = np.bincount(M[self.tt][M[self.tt] >= 0], minlength=len(self.alpha))
        self.first = M[:, 0]
        self.last = M[np.arange(len(types)), self.tl - 1]
        rng = np.random.default_rng(7600)
        self.R = rng.integers(1, 2 ** 63, size=self.maxlen, dtype=np.uint64) | np.uint64(1)

    def interior_letters(self, variant):
        """Letters of this half that occur in a squeezed position (all letters in plain)."""
        mask = self.M >= 0
        if variant == "d_first":
            mask[:, 0] = False
        elif variant == "d_last":
            mask[np.arange(len(self.tl)), self.tl - 1] = False
        return np.unique(self.M[mask])

    def squeeze(self, key, K, variant="plain"):
        """key: array letter id -> key id (0..K-1; -1 allowed for letters never squeezed)."""
        S = np.where(self.M >= 0, key[np.maximum(self.M, 0)], -1)
        if variant == "d_first":
            S[:, 0] = K + self.first
        elif variant == "d_last":
            S[np.arange(len(self.tl)), self.tl - 1] = K + self.last
        h = ((S + 1).astype(np.uint64) * self.R[None, :]).sum(1)
        _, canon = np.unique(h, return_inverse=True)
        sym = S.ravel()[self.flat]
        return Text(sym, self.lens, canon[self.tt])

    def words_units(self, key, K, variant="plain"):
        t = self.squeeze(key, K, variant)
        out, o = [], 0
        for l in t.lens:
            out.append([int(x) for x in t.sym[o:o + l]])
            o += l
        return out


def random_partition(rng, letters, K, nalpha):
    key = np.full(nalpha, -1, np.int64)
    while True:
        a = rng.integers(0, K, size=len(letters))
        if len(np.unique(a)) == K:
            key[letters] = a
            return key


def balance(key, letters, K, freq):
    """Greedy: best single move or swap that reduces the variance of key totals, until none."""
    key = key.copy()
    while True:
        tot = np.bincount(key[letters], weights=freq[letters], minlength=K)
        cur = tot.var()
        best, bm = cur - 1e-9, None
        cnt = np.bincount(key[letters], minlength=K)
        for i in letters:
            ki = key[i]
            if cnt[ki] > 1:
                for k2 in range(K):
                    if k2 != ki:
                        t2 = tot.copy()
                        t2[ki] -= freq[i]
                        t2[k2] += freq[i]
                        v = t2.var()
                        if v < best:
                            best, bm = v, ("m", i, k2)
        for a in range(len(letters)):
            for b in range(a + 1, len(letters)):
                i, j = letters[a], letters[b]
                if key[i] != key[j]:
                    t2 = tot.copy()
                    t2[key[i]] += freq[j] - freq[i]
                    t2[key[j]] += freq[i] - freq[j]
                    v = t2.var()
                    if v < best:
                        best, bm = v, ("s", i, j)
        if bm is None:
            return key
        if bm[0] == "m":
            key[bm[1]] = bm[2]
        else:
            key[bm[1]], key[bm[2]] = key[bm[2]], key[bm[1]]


# ------------------------------------------------------------------ distances
def zvec(x, target, sd):
    return {m: (x[m] - target[m]) / sd[m] if sd[m] > 0 else float("nan") for m in METRICS}


def jdist(z):
    v = [min(abs(z[m]), ZCAP) if z[m] == z[m] else ZCAP for m in METRICS]
    return float(np.sqrt(np.mean(np.square(v))))


def matched(z, zown, m):
    return abs(z[m]) <= max(2.0, abs(zown[m]))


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
