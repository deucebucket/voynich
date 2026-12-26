#!/usr/bin/env python3
"""Shared statistics helpers for the Voynich run.
All sequences are lists of tokens (glyphs for Voynich, letters for Latin/Italian).
"""
import math, collections

def unigram_entropy(seq):
    n = len(seq)
    c = collections.Counter(seq)
    return -sum((v / n) * math.log2(v / n) for v in c.values())

def bigram_conditional_entropy(seq):
    """H(X2|X1) over adjacent pairs in the stream."""
    pairs = collections.Counter(zip(seq, seq[1:]))
    first = collections.Counter(seq[:-1])
    n = sum(pairs.values())
    h = 0.0
    for (a, b), v in pairs.items():
        p_ab = v / n
        p_b_given_a = v / first[a]
        h -= p_ab * math.log2(p_b_given_a)
    return h

def trigram_conditional_entropy(seq):
    triples = collections.Counter(zip(seq, seq[1:], seq[2:]))
    pairs = collections.Counter(zip(seq, seq[1:]))
    n = sum(triples.values())
    h = 0.0
    for (a, b, c), v in triples.items():
        p = v / n
        h -= p * math.log2(v / pairs[(a, b)])
    return h

def word_length_distribution(words):
    """words: list of token-lists. Returns dict len->count."""
    return dict(sorted(collections.Counter(len(w) for w in words).items()))

def zipf(words):
    """words: list of hashable word-forms. Returns (types, tokens, top list, hapax count)."""
    c = collections.Counter(words)
    hapax = sum(1 for v in c.values() if v == 1)
    return len(c), sum(c.values()), c.most_common(20), hapax

def positional(words):
    """Glyph frequency at word start / word end / word middle."""
    start = collections.Counter(w[0] for w in words if w)
    end = collections.Counter(w[-1] for w in words if len(w) >= 1)
    mid = collections.Counter(g for w in words for g in w[1:-1])
    return start, end, mid

def adjacent_repeat_rate(words):
    """Fraction of adjacent word pairs that are identical, and trigram version."""
    if len(words) < 2:
        return 0.0, 0.0
    rep2 = sum(1 for a, b in zip(words, words[1:]) if a == b) / (len(words) - 1)
    rep3 = 0.0
    if len(words) > 2:
        rep3 = sum(1 for a, b, c in zip(words, words[1:], words[2:]) if a == b == c) / (len(words) - 2)
    return rep2, rep3

def near_duplicate_rate(words, sample_limit=None):
    """words: list of token-lists. Fraction of word tokens whose form differs by
    one token-edit from the previous word token (Timm-style self-citation signature)."""
    def one_edit(a, b):
        if a == b:
            return False
        la, lb = len(a), len(b)
        if abs(la - lb) > 1:
            return False
        if la == lb:
            return sum(1 for x, y in zip(a, b) if x != y) == 1
        # insertion/deletion
        if la > lb:
            a, b = b, a
            la, lb = lb, la
        i = j = edits = 0
        while i < la and j < lb:
            if a[i] == b[j]:
                i += 1; j += 1
            else:
                j += 1; edits += 1
                if edits > 1:
                    return False
        return True
    ws = words if sample_limit is None else words[:sample_limit]
    if len(ws) < 2:
        return 0.0
    hits = sum(1 for a, b in zip(ws, ws[1:]) if one_edit(a, b))
    return hits / (len(ws) - 1)

def summarize(name, glyph_stream, words):
    """Full stat block for a glyph stream + word segmentation."""
    start, end, mid = positional(words)
    types, tokens, top, hapax = zipf([tuple(w) for w in words])
    top = [[" ".join(map(str, k)), v] for k, v in top]
    rep2, rep3 = adjacent_repeat_rate([tuple(w) for w in words])
    out = {
        "name": name,
        "tokens_glyphs": len(glyph_stream),
        "glyph_inventory": len(set(glyph_stream)),
        "H1_unigram_bits": round(unigram_entropy(glyph_stream), 3),
        "H2_cond_bigram_bits": round(bigram_conditional_entropy(glyph_stream), 3),
        "H3_cond_trigram_bits": round(trigram_conditional_entropy(glyph_stream), 3),
        "word_tokens": len(words),
        "word_types": types,
        "hapax_rate": round(hapax / types, 3) if types else 0,
        "word_length_dist": word_length_distribution(words),
        "mean_word_len": round(sum(len(w) for w in words) / max(1, len(words)), 2),
        "adjacent_identical_word_rate": round(rep2, 4),
        "top20_words": top,
        "top_start_glyphs": start.most_common(8),
        "top_end_glyphs": end.most_common(8),
    }
    return out
