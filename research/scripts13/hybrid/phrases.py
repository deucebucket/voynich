"""#68 repeated phrases.

An n-gram window is n consecutive word tokens on one page with no brk flag inside it
(lib10.pair_mask(tokens, n-1, "page")); windows may run over a line end, as in the
preliminary probe.  For every normalization the words are replaced by their key and

  cov    tokens lying inside at least one window whose key sequence occurs >= 2 times
  types  distinct repeated key sequences
  ge4    distinct key sequences that occur >= 4 times ('formula' candidates)
  max    the largest number of occurrences of any one key sequence

One-edit-tolerant repeats (exact words only): a window also counts as repeated if
another window is identical except at ONE position, where the two words are one glyph
substitution, insertion or deletion apart (lib10.one_edit semantics).

Line-aligned statistics use windows that lie inside one line:
  alL{n} tokens in line-internal n-grams that recur on a DIFFERENT page at the same
         distance from the line start;  alR{n} same, distance from the line end
  any{n} tokens in line-internal n-grams that recur on a different page anywhere
  tmpl3  pairs of lines on different pages that share >= 3 (position, word) matches
"""
import collections
import numpy as np
from .common import L
from . import normalize as NM

NS = (2, 3, 4, 5, 6)
_MULT = np.array([0x9E3779B97F4A7C15, 0xC2B2AE3D27D4EB4F, 0x165667B19E3779F9,
                  0x27D4EB2F165667C5, 0x85EBCA77C2B2AE63, 0xFF51AFD7ED558CCD], dtype=np.uint64)
_cache = {}


def _neighbors(types):
    """CSR (ptr, idx) of one-edit neighbours among `types` (list of unit tuples)."""
    key = hash(tuple(types))
    if key in _cache:
        return _cache[key]
    sub, full = collections.defaultdict(list), {t: i for i, t in enumerate(types)}
    for i, t in enumerate(types):
        for p in range(len(t)):
            sub[(p, t[:p] + t[p + 1:])].append(i)
    nb = [set() for _ in types]
    for ids in sub.values():                      # substitution: same string with position p removed
        if len(ids) > 1:
            for i in ids:
                nb[i].update(ids)
    for i, t in enumerate(types):                 # deletion / insertion
        for p in range(len(t)):
            j = full.get(t[:p] + t[p + 1:])
            if j is not None:
                nb[i].add(j); nb[j].add(i)
    for i in range(len(types)):
        nb[i].discard(i)
    ptr = np.zeros(len(types) + 1, int)
    ptr[1:] = np.cumsum([len(s) for s in nb])
    idx = np.fromiter((j for s in nb for j in sorted(s)), int, ptr[-1])
    _cache.clear()
    _cache[key] = (ptr, idx)
    return ptr, idx


def _hashes(g, n):
    h = np.zeros(len(g) - n + 1, np.uint64)
    for j in range(n):
        h += (g[j:len(g) - n + 1 + j].astype(np.uint64) + np.uint64(1)) * _MULT[j]
    return h


def _cover(starts, n, N):
    d = np.zeros(N + 1, int)
    np.add.at(d, starts, 1); np.add.at(d, starts + n, -1)
    return int((np.cumsum(d)[:N] > 0).sum())


def _repeat(g, valid, n, N, nb=None):
    h = _hashes(g, n)
    st = np.where(valid)[0]
    hv = h[st]
    uq, inv, cnt = np.unique(hv, return_inverse=True, return_counts=True)
    rep = cnt[inv] >= 2
    out = {"cov": _cover(st[rep], n, N), "types": int((cnt >= 2).sum()),
           "ge4": int((cnt >= 4).sum()), "max": int(cnt.max()) if len(cnt) else 0}
    if nb is not None:
        ptr, idx = nb
        near = rep.copy()
        for j in range(n):
            w = g[st + j]
            k = ptr[w + 1] - ptr[w]
            src = np.repeat(np.arange(len(st)), k)
            if len(src) == 0:
                continue
            offs = np.arange(len(src)) - np.repeat(np.cumsum(k) - k, k)
            x = idx[np.repeat(ptr[w], k) + offs]
            h2 = hv[src] + (x.astype(np.uint64) - w[src].astype(np.uint64)) * _MULT[j]
            pos = np.searchsorted(uq, h2)
            pos[pos == len(uq)] = 0
            near[src[uq[pos] == h2]] = True
        out["near_cov"] = _cover(st[near], n, N)
    return out


def _line_arrays(tokens):
    lines = L.groups(tokens, "ln")
    N = len(tokens)
    posL, posR, lid = np.zeros(N, int), np.zeros(N, int), np.zeros(N, int)
    for k, idx in enumerate(lines):
        idx = np.asarray(idx)
        posL[idx] = np.arange(len(idx)); posR[idx] = np.arange(len(idx))[::-1]; lid[idx] = k
    pg = {p: i for i, p in enumerate(dict.fromkeys(t["pg"] for t in tokens))}
    pid = np.array([pg[t["pg"]] for t in tokens])
    return posL, posR, lid, pid


def _aligned(g, tokens, arr, n):
    posL, posR, lid, pid = arr
    N = len(g)
    valid = L.pair_mask(tokens, n - 1, "line") if n > 1 else np.ones(N, bool)
    st = np.where(valid)[0]
    h = _hashes(g, n)[st]
    out = {}
    for name, extra in (("any", None), ("alL", posL[st]), ("alR", posR[st + n - 1])):
        key = h if extra is None else h + extra.astype(np.uint64) * np.uint64(0x9FB21C651E98DF25)
        # repeated on a different page <=> the key occurs on >= 2 distinct pages
        pk = np.unique(np.stack([key, pid[st].astype(np.uint64)], 1), axis=0)
        uq, c = np.unique(pk[:, 0], return_counts=True)
        multi = uq[c >= 2]
        hit = np.isin(key, multi)
        out[f"{name}{n}"] = _cover(st[hit], n, N)
    return out


def _templates(g, arr, min_match=3):
    posL, _, lid, pid = arr
    key = g.astype(np.int64) * 64 + np.minimum(posL, 63)
    order = np.argsort(key, kind="stable")
    ks, ls = key[order], lid[order]
    bounds = np.flatnonzero(np.diff(ks)) + 1
    pairs = []
    for a, b in zip(np.r_[0, bounds], np.r_[bounds, len(ks)]):
        m = b - a
        if m < 2 or m > 400:          # a (position, word) cell shared by > 400 lines is skipped
            continue
        x = ls[a:b]
        i, j = np.triu_indices(m, 1)
        pairs.append(x[i].astype(np.int64) * 100000 + x[j])
    if not pairs:
        return 0
    allp = np.concatenate(pairs)
    uq, c = np.unique(allp, return_counts=True)
    uq = uq[c >= min_match]
    line_pg = np.zeros(lid.max() + 1, int)
    line_pg[lid] = pid
    return int((line_pg[uq // 100000] != line_pg[uq % 100000]).sum())


def phrase_stats(tokens, lang=None, light=False):
    """Flat {name: value}.  Usable as a lib10.null_dist stat_fn (via functools.partial).
    lang   None / 'latin' / 'italian' adds the language stemmer normalization
    light  skip the one-edit and aligned statistics"""
    N = len(tokens)
    cnt = collections.Counter(tuple(t["u"]) for t in tokens)
    types = sorted(cnt)
    tid = {t: i for i, t in enumerate(types)}
    w = np.array([tid[tuple(t["u"])] for t in tokens])
    norms, _ = NM.make_norms(tokens, lang)
    valid = {n: np.r_[L.pair_mask(tokens, n - 1, "page")] for n in NS}
    out = {}
    gmap = {}
    for name, fn in norms.items():
        keys = {}
        m = np.array([keys.setdefault(fn(t), len(keys)) for t in types])
        g = gmap[name] = m[w]
        for n in NS:
            r = _repeat(g, valid[n], n, N, _neighbors(types) if (name == "exact" and not light) else None)
            for k, v in r.items():
                out[f"{name}|n{n}|{k}"] = v
    if not light:
        arr = _line_arrays(tokens)
        for name in ("exact", "trunc3"):
            for n in (2, 3):
                for k, v in _aligned(gmap[name], tokens, arr, n).items():
                    out[f"{name}|{k}"] = v
            out[f"{name}|tmpl3"] = _templates(gmap[name], arr)
    return out


def stats_plain(tokens):
    return phrase_stats(tokens)


def stats_latin(tokens):
    return phrase_stats(tokens, "latin")


def stats_italian(tokens):
    return phrase_stats(tokens, "italian")


def stats_light(tokens):
    return phrase_stats(tokens, light=True)


def stats_light_latin(tokens):
    return phrase_stats(tokens, "latin", light=True)


def stats_light_italian(tokens):
    return phrase_stats(tokens, "italian", light=True)


def rotate_lines(tokens, seed):
    """Alignment null: every line is rotated by a random offset.  Most within-line
    adjacencies survive; the distance of a phrase from the line edges does not."""
    import random
    rng = random.Random(seed)
    out = [dict(t) for t in tokens]
    for idx in L.groups(tokens, "ln"):
        if len(idx) < 2:
            continue
        k = rng.randrange(1, len(idx))
        for a, b in zip(idx, idx[k:] + idx[:k]):
            out[a]["w"], out[a]["u"] = tokens[b]["w"], tokens[b]["u"]
    return out


def top_repeats(tokens, norm_fn, n, k=8):
    """The k most repeated key sequences (as strings of keys), for the report."""
    m = L.pair_mask(tokens, n - 1, "page")
    c = collections.Counter(tuple("".join(norm_fn(tuple(tokens[i + j]["u"]))) for j in range(n))
                            for i in np.where(m)[0])
    return [(" ".join(s), v) for s, v in c.most_common(k) if v >= 2]
