"""Positive-control builders for test 5: per-paragraph keys indicated by the
paragraph-first word.  Inputs are language controls on the pseudo (Voynich) skeleton;
the first word of each paragraph is REPLACED by the key word, so the skeleton is kept.
"""
import random
import string
from collections import Counter

from .common import par_ids

ALPHA = string.ascii_lowercase


def key_sequence(tokens, voynich, seed, pool_filter=lambda w: True):
    """One key word per paragraph start of `tokens`, repeating with the multiplicities
    of the Voynich paragraph-first words (the k-th Voynich type maps to one key word).
    Key words are types of the text itself with 5 to 9 letters."""
    rng = random.Random(seed)
    vocab = sorted({t["w"] for t in tokens if 5 <= len(t["w"]) <= 9 and pool_filter(t["w"])})
    rng.shuffle(vocab)
    vpi = [t["w"] for t in voynich if t["pi"]]
    mapping, seq = {}, []
    for w in vpi:
        if w not in mapping:
            mapping[w] = vocab[len(mapping) % len(vocab)]
        seq.append(mapping[w])
    rng.shuffle(seq)
    return seq


def _mono_table(key):
    seen = []
    for c in key + ALPHA:
        if c not in seen:
            seen.append(c)
    return dict(zip(ALPHA, seen))


def _vig(word, key, pos):
    out = []
    for c in word:
        out.append(ALPHA[(ALPHA.index(c) + ALPHA.index(key[pos % len(key)])) % 26])
        pos += 1
    return "".join(out), pos


def apply_keys(tokens, keys, cipher="none", span=None, fixed_key="fortuna"):
    """cipher: "none" (key word placed, body untouched), "mono", "vigenere".
    span: number of body words under the paragraph key; later words use `fixed_key`
    (None = whole body).  Paragraph starts beyond len(keys) are left alone."""
    pid = par_ids(tokens)
    out, k, cur, key, pos, nbody, prev = [], -1, None, None, 0, 0, None
    for t, p in zip(tokens, pid):
        t = dict(t)
        here = (t["pg"], p)
        if t["pi"]:
            k += 1
            key = keys[k] if k < len(keys) else None
            cur, pos, nbody = here, 0, 0
            if key:
                t["w"], t["u"] = key, list(key)
            out.append(t)
            continue
        if key and here == cur and cipher != "none":
            nbody += 1
            use = key if span is None or nbody <= span else fixed_key
            if span is not None and nbody == span + 1:
                pos = 0
            if cipher == "mono":
                tab = _mono_table(use)
                w = "".join(tab[c] for c in t["w"])
            else:
                w, pos = _vig(t["w"], use, pos)
            t["w"], t["u"] = w, list(w)
        out.append(t)
    return out


def confound_mix(tok_a, tok_b, voynich, seed):
    """Section-confound control.  Pages alternate in blocks of ten between text A and
    text B (same skeleton, so page k of either text has the same layout).  First words
    come from pool a-l for A and m-z for B.  No keying.  `se` holds the source."""
    # lay text B on text A's layout (the two pseudo skeletons have different page orders)
    tok_b = [dict(ta, w=tb["w"], u=tb["u"]) for ta, tb in zip(tok_a, tok_b)]
    pages = []
    for t in tok_a:
        if not pages or pages[-1] != t["pg"]:
            pages.append(t["pg"])
    src = {p: ("A" if (i // 10) % 2 == 0 else "B") for i, p in enumerate(pages)}
    keys_a = key_sequence(tok_a, voynich, seed, lambda w: w[0] <= "l")
    keys_b = key_sequence(tok_b, voynich, seed + 1, lambda w: w[0] >= "m")
    a = apply_keys(tok_a, keys_a)
    b = apply_keys(tok_b, keys_b)
    out = []
    for ta, tb in zip(a, b):
        t = dict(ta if src[ta["pg"]] == "A" else tb)
        t["se"] = src[ta["pg"]]
        out.append(t)
    return out
