"""#67 compounds: do long word types split into two or more attested shorter types?

Vocabulary = every type of the corpus (as unit tuples) with token count >= min_count.
A long type 'splits' if it can be cut into >= 2 parts, each an attested type of at
least min_part units.  'Bigram-attested' is the stricter statistic: a 2-part split
(A, B) such that A and B also stand next to each other as two separate words somewhere
in the text (same page, no brk between them)."""
import collections, random
import numpy as np
from .common import L
from . import nullgen

LMINS = (4, 6, 7, 8)          # 'long' = at least this many units (4 = every type that could split)
PARTS = (2, 3)                # minimum units per part


def can_split(u, vocab, min_part):
    """True iff u = p1+...+pm, m >= 2, every p in vocab and len(p) >= min_part."""
    n = len(u)
    if n < 2 * min_part:
        return False
    ok = [False] * (n + 1)
    ok[0] = True
    for j in range(min_part, n + 1):
        for i in range(0, j - min_part + 1):
            if ok[i] and (i > 0 or j < n) and u[i:j] in vocab:
                ok[j] = True
                break
    return ok[n]


def two_splits(u, vocab, min_part):
    return [(u[:i], u[i:]) for i in range(min_part, len(u) - min_part + 1)
            if u[:i] in vocab and u[i:] in vocab]


def tables(tokens, min_count=1):
    cnt = collections.Counter(tuple(t["u"]) for t in tokens)
    vocab = {u for u, c in cnt.items() if c >= min_count}
    return cnt, vocab


def adjacent_pairs(tokens):
    m = L.pair_mask(tokens, 1, "page")
    return {(tuple(tokens[i]["u"]), tuple(tokens[i + 1]["u"])) for i in np.where(m)[0]}


def split_stats(tokens, test_types=None, vocab=None, with_bigram=True, min_count=1):
    """Flat dict of split statistics.
    test_types  {unit tuple: token count} to test (default: the corpus's own types)
    vocab       dictionary of attested types (default: the corpus's own types)"""
    cnt, own = tables(tokens, min_count)
    vocab = own if vocab is None else vocab
    test = cnt if test_types is None else test_types
    pairs = adjacent_pairs(tokens) if with_bigram else None
    out = {}
    for mp_ in PARTS:
        sp = {u: can_split(u, vocab, mp_) for u in test if len(u) >= 2 * mp_}
        bg = {u: any(s in pairs for s in two_splits(u, vocab, mp_)) for u in sp} if with_bigram else {}
        for lm in LMINS:
            if lm < 2 * mp_:
                continue
            long_ = [u for u in sp if len(u) >= lm]
            k = f"L{lm}|m{mp_}"
            out[k + "|n_long_types"] = len(long_)
            out[k + "|frac_types_split"] = float(np.mean([sp[u] for u in long_])) if long_ else 0.0
            out[k + "|tok_split"] = float(sum(test[u] for u in long_ if sp[u]))
            if with_bigram:
                out[k + "|frac_types_bigram"] = float(np.mean([bg[u] for u in long_])) if long_ else 0.0
                out[k + "|tok_bigram"] = float(sum(test[u] for u in long_ if bg[u]))
    return out


def stats_own(tokens):
    """stat_fn for lib10.null_dist (word-order and glyph-within-word nulls)."""
    return split_stats(tokens)


def stats_nobigram(tokens):
    return split_stats(tokens, with_bigram=False)


def null_long_shuffle(tokens, seed):
    """Type-consistent null: glyphs shuffled inside each type that is being tested; the
    dictionary stays the real vocabulary.  Lengths and glyph composition are kept."""
    rng = random.Random(seed)
    cnt, vocab = tables(tokens)
    test = collections.Counter()
    for u, c in cnt.items():
        v = list(u); rng.shuffle(v); test[tuple(v)] += c
    return split_stats(tokens, test_types=test, vocab=vocab, with_bigram=False)


def null_markov(tokens, seed, order=2):
    """Pseudo-types of the same lengths from ONE order-2 letter model fitted on the
    corpus's types; dictionary = real vocabulary.  Asks: do long words split more often
    than word-like strings that were not built from words?"""
    cnt, vocab = tables(tokens)
    us = list(cnt)
    nu, _ = nullgen.matched_null(us, order, seed)
    test = collections.Counter()
    for u, v in zip(us, nu):
        test[v] += cnt[u]
    return split_stats(tokens, test_types=test, vocab=vocab, with_bigram=False)
