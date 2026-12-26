"""Round 15d mixers.  Pure functions on flat word lists (each word = list of glyph units), seeded.
Every mixer returns (words, src) with exactly N words; src[i] is 'a' (matrix/major language), 'b' (second
language) or 'f' (fused word).  Streams are consumed sequentially so within-source word order is kept.

Grains (criteria.json):
  seg    sentence/line switching: runs of 6..20 words (uniform), language drawn per run with P(a)=p
  word   word alternation: shifted-geometric runs; minor language mean run 2.0, major 2.0*p/(1-p)
  matrix matrix language a, its content words replaced by language b content words (type level, rank-matched)
         function words = the 100 most frequent types of a; content = the rest
  fused  each fused word = stem of a (a's own frequent prefix/suffix stripped) + prefix/suffix drawn from b's
         empirical (prefix, suffix) pattern; a fraction q of tokens are fused, the rest stay pure a
"""
import random
from collections import Counter

N_FUNC = 100
SEG_LO, SEG_HI = 6, 20
WORD_MINOR_MEAN = 2.0


def _geom_run(rng, mean):
    """Run length >= 1 with the given mean."""
    if mean <= 1.0:
        return 1
    q = 1.0 - 1.0 / mean
    n = 1
    while rng.random() < q:
        n += 1
    return n


def _take(stream, pos, k):
    """k words from stream starting at pos, wrapping (only matters if a source is short)."""
    n = len(stream)
    return [stream[(pos + i) % n] for i in range(k)]


def mix_runs(A, B, p, n, rng, run_len):
    """run_len(lang, rng) -> run length.  Returns words, src."""
    out, src, pa, pb = [], [], 0, 0
    while len(out) < n:
        lang = "a" if rng.random() < p else "b"
        k = min(run_len(lang, rng), n - len(out))
        if lang == "a":
            out += _take(A, pa, k); pa += k
        else:
            out += _take(B, pb, k); pb += k
        src += [lang] * k
    return out, src


def mix_seg(A, B, p, n, rng):
    return mix_runs(A, B, p, n, rng, lambda lang, r: r.randint(SEG_LO, SEG_HI))


def mix_word(A, B, p, n, rng):
    ma = WORD_MINOR_MEAN * p / (1 - p) if p > 0.5 else WORD_MINOR_MEAN
    mb = WORD_MINOR_MEAN * (1 - p) / p if p < 0.5 else WORD_MINOR_MEAN
    means = {"a": ma, "b": mb}
    return _alternate(A, B, p, n, rng, means)


def _alternate(A, B, p, n, rng, means):
    """Strict alternation of runs a, b, a, b ... with geometric lengths; shares come out at p by the mean lengths."""
    out, src, pa, pb = [], [], 0, 0
    lang = "a" if rng.random() < p else "b"
    while len(out) < n:
        k = min(_geom_run(rng, means[lang]), n - len(out))
        if lang == "a":
            out += _take(A, pa, k); pa += k
        else:
            out += _take(B, pb, k); pb += k
        src += [lang] * k
        lang = "b" if lang == "a" else "a"
    return out, src


def _types_by_freq(words):
    return [w for w, _ in Counter(map(tuple, words)).most_common()]


def mix_matrix(A, B_pool, share, n, rng, n_func=N_FUNC):
    """A: matrix stream (>= n words).  B_pool: donor word list (any length).  share = target fraction of tokens
    that become donor words (capped by the content-word share of A).  Returns words, src, info."""
    a = [tuple(w) for w in A[:n]]
    cnt = Counter(a)
    ranked = [w for w, _ in cnt.most_common()]
    func = set(ranked[:n_func])
    content = [w for w in ranked if w not in func]           # frequency order
    content_tokens = sum(cnt[w] for w in content)
    donor_all = _types_by_freq(B_pool)
    dfunc = set(donor_all[:n_func])
    donor_content = [w for w in donor_all if w not in dfunc]
    # rank-matched donor type for every matrix content type
    ratio = len(donor_content) / len(content)
    donor_of = {w: donor_content[min(int(i * ratio), len(donor_content) - 1)] for i, w in enumerate(content)}
    order = content[:]
    rng.shuffle(order)
    target = share * n
    chosen, acc = set(), 0
    for w in order:
        if acc >= target:
            break
        chosen.add(w); acc += cnt[w]
    out = [list(donor_of[w]) if w in chosen else list(w) for w in a]
    src = ["b" if w in chosen else "a" for w in a]
    return out, src, {"content_token_share": content_tokens / n, "replaced_types": len(chosen), "content_types": len(content)}


def affixes(words, n_pre=8, n_suf=15):
    """Frequent prefixes (1-2 units) and suffixes (1-3 units) of a word list, counts weighted by length."""
    pre, suf = Counter(), Counter()
    for w in words:
        w = tuple(w)
        for k in (1, 2):
            if len(w) >= k + 2:
                pre[w[:k]] += k
        for k in (1, 2, 3):
            if len(w) >= k + 2:
                suf[w[-k:]] += k
    P = [x for x, _ in pre.most_common(n_pre)]
    S = [x for x, _ in suf.most_common(n_suf)]
    P.sort(key=len, reverse=True)
    S.sort(key=len, reverse=True)
    return P, S


def split_word(w, P, S):
    w = tuple(w)
    pre = next((x for x in P if len(w) - len(x) >= 2 and w[:len(x)] == x), ())
    rest = w[len(pre):]
    suf = next((x for x in S if len(rest) - len(x) >= 2 and rest[-len(x):] == x), ())
    stem = rest[:len(rest) - len(suf)] if suf else rest
    return pre, stem, suf


def mix_fused(A, B, q, n, rng):
    """q = fraction of tokens that are fused (stem of A + affixes from B's pattern)."""
    a = [tuple(w) for w in A[:n]]
    PA, SA = affixes(a)
    b = [tuple(w) for w in B[:n]]
    PB, SB = affixes(b)
    pattern = Counter()
    for w in b:
        pre, stem, suf = split_word(w, PB, SB)
        pattern[(pre, suf)] += 1
    keys = list(pattern)
    wts = [pattern[k] for k in keys]
    out, src = [], []
    for w in a:
        if rng.random() < q:
            _, stem, _ = split_word(w, PA, SA)
            pre, suf = rng.choices(keys, wts)[0]
            out.append(list(pre + stem + suf)); src.append("f")
        else:
            out.append(list(w)); src.append("a")
    return out, src, {"B_prefixes": [list(x) for x in PB], "B_suffixes": [list(x) for x in SB],
                      "A_prefixes": [list(x) for x in PA], "A_suffixes": [list(x) for x in SA],
                      "B_no_affix_share": pattern[((), ())] / len(b)}


def build(grain, A, B, param, n, seed):
    """grain in seg, word, matrix, fused.  param = P(a) for seg/word, embedded share for matrix, fused fraction for fused."""
    rng = random.Random(seed)
    if grain == "seg":
        w, s = mix_seg(A, B, param, n, rng); info = {}
    elif grain == "word":
        w, s = mix_word(A, B, param, n, rng); info = {}
    elif grain == "matrix":
        w, s, info = mix_matrix(A, B, param, n, rng)
    elif grain == "fused":
        w, s, info = mix_fused(A, B, param, n, rng)
    else:
        raise ValueError(grain)
    c = Counter(s)
    info = dict(info)
    info["share"] = {k: c[k] / len(s) for k in "abf"}
    info["n"] = len(w)
    return w, info
