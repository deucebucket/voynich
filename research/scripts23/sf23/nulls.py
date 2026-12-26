"""Nulls: unit shuffles that keep every boundary, and the Timm-style fake."""
import random, collections
import numpy as np


def shuffle_units(st, level, seed):
    """Permute the units (with their gold labels) inside every line or page."""
    key = st["line"] if level == "line" else st["page"]
    rng = np.random.default_rng(seed)
    perm = np.lexsort((rng.random(len(key)), key))
    out = dict(st)
    out["u"], out["gold"] = st["u"][perm], st["gold"][perm]
    return out


def shuffle_words(st, seed):
    """Diagnostic null for sub-word units: permute whole WORDS inside every line, each word
    keeping its own units in order (the within-line unit shuffle also destroys word-internal
    order, which every text has)."""
    rng = np.random.default_rng(seed)
    wkey = rng.random(int(st["word"].max()) + 1)[st["word"]]
    perm = np.lexsort((np.arange(len(wkey)), wkey, st["line"]))
    out = dict(st)
    for f in ("u", "gold", "word"):
        out[f] = st[f][perm]
    return out


def timm_tokens(tokens, seed):
    """Round-1 Timm-style self-citation generator (scripts2/10_build_corpora2.py logic),
    seeded, on the given tokens' skeleton: each new word is an edited copy of one of the
    last 40 generated words.  All metadata is copied, only w/u change."""
    words = [t["u"] for t in tokens]
    freq = collections.Counter(g for w in words for g in w)
    top = [g for g, _ in freq.most_common(15)]
    rng = random.Random(seed)
    gen = [list(w) for w in words[:60]]

    def edit(word):
        w = list(word)
        for _ in range(rng.choice([0, 1, 1, 1, 2])):
            op = rng.choice(["sub", "ins", "del"])
            if op == "sub" and w:
                w[rng.randrange(len(w))] = rng.choice(top)
            elif op == "ins" and len(w) < 10:
                w.insert(rng.randrange(len(w) + 1), rng.choice(top))
            elif op == "del" and len(w) > 1:
                del w[rng.randrange(len(w))]
        return w

    while len(gen) < len(words):
        gen.append(edit(gen[rng.randrange(max(0, len(gen) - 40), len(gen))]))
    out = []
    for t, u in zip(tokens, gen):
        t = dict(t)
        t["u"], t["w"] = u, "".join(u)
        out.append(t)
    return out
