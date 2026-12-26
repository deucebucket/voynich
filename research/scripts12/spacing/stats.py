# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""The statistic suite.  Every function takes lib10 tokens.

    mi_within   MI (bits) between adjacent units inside written words
    mi_across   MI between the last unit of a word and the first unit of the next word
                on the same line (no brk between them)
    mi_ratio    mi_across / mi_within.  Both MIs are Miller-Madow corrected; the raw
                plug-in values are kept as *_raw (the preliminary probe used raw)
    rigidity    round 7 position-boundness: occurrence-weighted mean, over units with
                >= 50 occurrences, of the largest of the initial/medial/final shares
                (one-unit words count as initial)
    h2          lib10.H2 (conditional unit entropy, no word separator)
    wl_mean/sd  word length in units
    nwce        lib10.next_word_cond_entropy; nwce_ratio is real / mean of within-page
                shuffles (lift over own shuffle)
    ttr, hapax  lib10.type_token_ratio, lib10.hapax_share
    h_first/h_last          entropy of the word-initial / word-final unit
    order_consistency       share of ordered unit pairs (i<j inside a word, different
                            units) that agree with the best single glyph order found
    anagram_share           share of word types that have an anagram among the types
    doubled_rate            share of within-word adjacent pairs with equal units
"""
import math
from collections import Counter, defaultdict

import numpy as np

from .common import L


def _H(counts):
    return L._H_counts(counts)


def _mi(x, y, k):
    """(raw plug-in MI, Miller-Madow corrected MI) of paired int codes < k."""
    n = len(x)
    if n == 0:
        return 0.0, 0.0
    cx, cy = np.bincount(x, minlength=k), np.bincount(y, minlength=k)
    cxy = np.unique(x.astype(np.int64) * k + y, return_counts=True)[1]
    raw = _H(cx) + _H(cy) - _H(cxy)
    kx, ky, kxy = (cx > 0).sum(), (cy > 0).sum(), len(cxy)
    # MM: H_true ~ H_plug + (K-1)/(2N ln2) for each term, so
    # MI_true ~ MI_plug + [(kx-1) + (ky-1) - (kxy-1)] / (2N ln2)
    corr = raw + ((kx - 1) + (ky - 1) - (kxy - 1)) / (2 * n * math.log(2))
    return float(raw), float(corr)


def encode(tokens):
    idx = {}
    codes = [[idx.setdefault(u, len(idx)) for u in t["u"]] for t in tokens]
    return codes, idx


def mi_parts(tokens, mask=None):
    """Within-word and across-space unit MI.  mask (optional bool array over across
    pairs i -> i+1) restricts the across pairs further (used for certain/uncertain)."""
    codes, idx = encode(tokens)
    k = len(idx)
    wx, wy = [], []
    for c in codes:
        wx.extend(c[:-1])
        wy.extend(c[1:])
    m = L.pair_mask(tokens, 1, within="line")
    if mask is not None:
        m = m & mask
    first = np.array([c[0] for c in codes])
    last = np.array([c[-1] for c in codes])
    ax, ay = last[:-1][m], first[1:][m]
    wr, wc = _mi(np.array(wx, dtype=np.int64), np.array(wy, dtype=np.int64), k)
    ar, ac = _mi(ax, ay, k)
    return {"mi_within": wc, "mi_across": ac, "mi_ratio": ac / wc if wc > 1e-9 else 0.0,
            "mi_within_raw": wr, "mi_across_raw": ar,
            "mi_ratio_raw": ar / wr if wr > 1e-9 else 0.0,
            "n_within": len(wx), "n_across": int(m.sum())}


def position_table(tokens):
    """{unit: [initial, medial, final]} counts, round 7 convention."""
    pos = defaultdict(lambda: [0, 0, 0])
    for t in tokens:
        u = t["u"]
        n = len(u)
        for i, x in enumerate(u):
            pos[x][0 if i == 0 else (2 if i == n - 1 else 1)] += 1
    return pos


def rigidity(tokens, min_count=50):
    acc = tot = 0
    for c in position_table(tokens).values():
        s = sum(c)
        if s >= min_count:
            acc += max(c)
            tot += s
    return acc / tot if tot else 0.0


def edge_entropies(tokens):
    f = Counter(t["u"][0] for t in tokens)
    l = Counter(t["u"][-1] for t in tokens)
    return _H(list(f.values())), _H(list(l.values()))


def _best_order_score(C):
    """Max over glyph orders of the pair mass that agrees with the order (local search
    from the row-minus-column ranking).  C[a][b] = pairs with a before b."""
    k = C.shape[0]
    tot = C.sum()
    if tot == 0:
        return 1.0
    net = (C.sum(1) - C.sum(0)) / np.maximum(C.sum(1) + C.sum(0), 1)
    order = list(np.argsort(-net))

    def score(o):
        return np.triu(C[np.ix_(o, o)], 1).sum()
    best = score(order)
    improved = True
    while improved:
        improved = False
        for i in range(k):
            x = order[i]
            rest = order[:i] + order[i + 1:]
            # gain of putting x at each position j of rest
            before = C[rest, x]          # rest element before x agrees
            after = C[x, rest]           # x before rest element agrees
            pre = np.concatenate([[0], np.cumsum(before)])
            suf = np.concatenate([np.cumsum(after[::-1])[::-1], [0]])
            gains = pre + suf
            j = int(np.argmax(gains))
            if gains[j] > gains[i] + 1e-9:
                order = rest[:j] + [x] + rest[j:]
                improved = True
        new = score(order)
        if new <= best + 1e-9:
            best = max(best, new)
            break
        best = new
    return float(best / tot)


def order_and_anagram(tokens):
    types = Counter(tuple(t["u"]) for t in tokens)
    idx = {}
    for w in types:
        for u in w:
            idx.setdefault(u, len(idx))
    C = np.zeros((len(idx), len(idx)))
    bags = Counter()
    for w, n in types.items():
        c = [idx[u] for u in w]
        for i in range(len(c)):
            for j in range(i + 1, len(c)):
                if c[i] != c[j]:
                    C[c[i], c[j]] += n
        bags[tuple(sorted(w))] += 1
    shared = sum(1 for w in types if bags[tuple(sorted(w))] > 1)
    return _best_order_score(C), shared / len(types)


def doubled_rate(tokens):
    d = n = 0
    for t in tokens:
        u = t["u"]
        for a, b in zip(u, u[1:]):
            n += 1
            d += a == b
    return d / n if n else 0.0


def _nwce_arrays(tokens):
    wid, _ = L.word_ids(tokens)
    pg = L._run_ids(tokens, "pg")
    m = L.pair_mask(tokens, 1, "page")
    return wid, pg, m


def _nwce(wid, m):
    x, y = wid[:-1][m], wid[1:][m]
    if len(x) == 0:
        return 0.0
    v = int(wid.max()) + 1
    return _H(np.unique(x * v + y, return_counts=True)[1]) - _H(np.unique(x, return_counts=True)[1])


def nwce_ratio(tokens, perms=5, seed=0):
    """next-word conditional entropy and its ratio to within-page shuffles.  Fast array
    version of lib10.null_dist(next_word_cond_entropy, kind='within_page'): words are
    permuted among the token positions of each page, brk positions stay in place."""
    wid, pg, m = _nwce_arrays(tokens)
    real = _nwce(wid, m)
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(perms):
        order = np.lexsort((rng.random(len(wid)), pg))
        vals.append(_nwce(wid[order], m))
    null = float(np.mean(vals))
    return real, (real / null if null > 1e-12 else 0.0)


def light(tokens):
    """The glyph-level statistics Owner named for the strip test (no word-order part)."""
    out = mi_parts(tokens)
    lens = np.array([len(t["u"]) for t in tokens])
    out.update({"rigidity": rigidity(tokens), "h2": L.H2(tokens),
                "wl_mean": float(lens.mean()), "wl_sd": float(lens.std()),
                "n_tokens": len(tokens), "n_units": int(lens.sum())})
    return out


def suite(tokens, perms=5, seed=0):
    out = light(tokens)
    out["nwce"], out["nwce_ratio"] = nwce_ratio(tokens, perms, seed)
    out["ttr"] = L.type_token_ratio(tokens)
    out["hapax"] = L.hapax_share(tokens)
    out["h_first"], out["h_last"] = edge_entropies(tokens)
    out["order_consistency"], out["anagram_share"] = order_and_anagram(tokens)
    out["doubled_rate"] = doubled_rate(tokens)
    return out


def suite_no_null(tokens):
    """Suite without the internal shuffle, for use as the stat_fn of lib10.null_dist."""
    out = light(tokens)
    out["nwce"] = L.next_word_cond_entropy(tokens)
    out["ttr"] = L.type_token_ratio(tokens)
    out["hapax"] = L.hapax_share(tokens)
    out["h_first"], out["h_last"] = edge_entropies(tokens)
    out["order_consistency"], out["anagram_share"] = order_and_anagram(tokens)
    out["doubled_rate"] = doubled_rate(tokens)
    return out


def length_distribution(tokens, maxlen=15):
    c = Counter(min(len(t["u"]), maxlen) for t in tokens)
    n = sum(c.values())
    return [c.get(i, 0) / n for i in range(1, maxlen + 1)]


def tv_distance(p, q):
    return 0.5 * float(sum(abs(a - b) for a, b in zip(p, q)))
