"""Positive-control corpus builders.  All return lib10-format token lists (dict copies)
plus ground truth carried in extra token keys."""
import collections, random
import numpy as np
from .common import L
from . import nullgen
from .normalize import split_stem


# ---------- #66 strata ----------
def mixed_vocab(tok_a, tok_b, p_a, seed, n_out=None):
    """Words of language a and b interleaved at random, share p_a from a.  src = 'a'/'b'."""
    out = L.interleave(tok_a, tok_b, mode="random", p=p_a, seed=seed, skeleton=L.skeleton_of(tok_a) * 2)
    return out[: n_out or len(tok_a)]


def type_truth(tokens, key):
    """type -> label, None when the type occurs under more than one label (shared spelling)."""
    seen = collections.defaultdict(set)
    for t in tokens:
        seen[t["w"]].add(t[key])
    return {w: (next(iter(s)) if len(s) == 1 else None) for w, s in seen.items()}


def borrowed_layer(tokens, frac, model, seed, donor_types=None):
    """Re-spell a random share `frac` of the TYPES under a different letter model.
       perm    one fixed random permutation of the whole alphabet (same letters, new phonotactics)
       swap4   a cyclic swap of only 4 of the 10 commonest letters (a mild dialect-like shift)
       donor   a fresh string of the same length drawn from the donor's order-2 letter model
    Every token gets layer = 0 (native) or 1 (borrowed)."""
    rng = random.Random(seed)
    types = sorted({t["w"] for t in tokens})
    chosen = set(rng.sample(types, int(round(frac * len(types)))))
    units = {t["w"]: tuple(t["u"]) for t in tokens}
    freq = collections.Counter(u for t in tokens for u in t["u"])
    if model == "perm":
        al = sorted(freq); sh = al[:]; rng.shuffle(sh); mp = dict(zip(al, sh))
        new = {w: tuple(mp[u] for u in units[w]) for w in chosen}
    elif model == "swap4":
        four = rng.sample([u for u, _ in freq.most_common(10)], 4)
        mp = {four[i]: four[(i + 1) % 4] for i in range(4)}
        new = {w: tuple(mp.get(u, u) for u in units[w]) for w in chosen}
    elif model == "donor":
        ch = sorted(chosen)
        nu, _ = nullgen.matched_null([units[w] for w in ch], 2, seed) if donor_types is None else \
            _donor_sample(donor_types, [len(units[w]) for w in ch], seed)
        new = dict(zip(ch, nu))
    else:
        raise ValueError(model)
    out = []
    for t in tokens:
        t = dict(t)
        if t["w"] in chosen:
            u = list(new[t["w"]]); t["u"], t["w"], t["layer"] = u, "".join(u), 1
        else:
            t["layer"] = 0
        out.append(t)
    return out


def _donor_sample(donor_types, lengths, seed):
    """One string per requested length from the donor's order-2 letter model."""
    pools, short = nullgen.sample_types(donor_types, 2, seed, need=collections.Counter(lengths),
                                        max_len=max(max(lengths), max(len(d) for d in donor_types)))
    alpha = sorted({u for d in donor_types for u in d})
    rng = random.Random(seed)
    out = []
    for l in lengths:
        p = pools.get(l) or []
        out.append(p.pop() if p else tuple(rng.choice(alpha) for _ in range(l)))
    return out, short


def code_switch(tok_a, tok_b, skeleton, seed, mode="phrase", lo=2, hi=12, n_out=None):
    """Code-switched text: alternating RUNS of language a and language b, each run a
    stretch of consecutive words of its source (so each run keeps its own word order).
       phrase    run lengths uniform on lo..hi words
       sentence  each run is one natural sentence (tokens must carry the natural
                 segmentation in `ln`, i.e. load_corpus(..., seg="natural"))
    Laid on `skeleton`; every token carries src = 'a' / 'b'."""
    rng = random.Random(seed)
    if mode == "sentence":
        blocks = {"a": [[tok_a[i] for i in g] for g in L.groups(tok_a, "ln")],
                  "b": [[tok_b[i] for i in g] for g in L.groups(tok_b, "ln")]}
    pos = {"a": 0, "b": 0}
    src = {"a": tok_a, "b": tok_b}
    recs, s = [], "a"
    cap = n_out or sum(n for pg in skeleton for n, _ in pg["lines"])
    while len(recs) < cap:
        if mode == "sentence":
            if pos[s] >= len(blocks[s]):
                break
            run = blocks[s][pos[s]]; pos[s] += 1
        else:
            n = rng.randint(lo, hi)
            run = src[s][pos[s]:pos[s] + n]; pos[s] += n
            if len(run) < n:
                break
        for t in run:
            t = dict(t); t["src"] = s
            recs.append(t)
        s = "b" if s == "a" else "a"
    return L.apply_skeleton(recs[:cap], skeleton, prefix="cs")


# ---------- #67 compounds ----------
def merge_adjacent(tokens, rate, seed):
    """Join adjacent word pairs (same line, no brk between them, non-overlapping) with
    probability `rate` per eligible pair.  Merged tokens get merged=True."""
    rng = random.Random(seed)
    out, i, n = [], 0, len(tokens)
    while i < n:
        t = dict(tokens[i]); t["merged"] = False
        if i + 1 < n and tokens[i + 1]["ln"] == t["ln"] and not tokens[i + 1]["brk"] and rng.random() < rate:
            b = tokens[i + 1]
            t["u"] = list(t["u"]) + list(b["u"]); t["w"] = t["w"] + b["w"]
            t["lf"] = b["lf"]; t["merged"] = True
            i += 2
        else:
            i += 1
        out.append(t)
    return out


# ---------- #68 phrases ----------
def scramble_endings(tokens, lang, seed):
    """Replace every token's ending (as cut by the language stemmer) with an ending drawn
    at random from the corpus's own token-weighted ending distribution.  Lemma-level
    repeats survive; surface repeats mostly do not."""
    rng = random.Random(seed)
    parts = [split_stem(t["u"], lang) for t in tokens]
    endings = [e for _, e in parts]
    out = []
    for t, (st, _) in zip(tokens, parts):
        t = dict(t)
        w = st + rng.choice(endings)
        t["w"], t["u"] = w, list(w)
        out.append(t)
    return out


def inject_formulas(tokens, n_formulas, copies, seed, length=4, inflect=None, aligned=False):
    """Overwrite `copies` random places with each of `n_formulas` fixed word sequences.
    Formula words are mid-frequency types (count 5..50, >= 4 units) of the corpus itself.
    inflect   list of 2-unit endings: every copy gets the last two units of each word
              replaced by a random ending from the list (an 'inflected formula')
    aligned   copies start at the first word of a line, each on a different page
    Places are inside one line and never touch a brk; injected tokens get formula=id."""
    rng = random.Random(seed)
    cnt = collections.Counter(t["w"] for t in tokens)
    units = {t["w"]: list(t["u"]) for t in tokens}
    pool = sorted(w for w, c in cnt.items() if 5 <= c <= 50 and len(units[w]) >= 4)
    out = [dict(t) for t in tokens]
    for t in out:
        t["formula"] = None
    lines = [idx for idx in L.groups(tokens, "ln") if len(idx) >= length
             and not any(tokens[i]["brk"] for i in idx[1:])]
    rng.shuffle(lines)
    used_pages, li = set(), 0
    for f in range(n_formulas):
        words = rng.sample(pool, length)
        used_pages = set()
        placed = 0
        while placed < copies and li < len(lines):
            idx = lines[li]; li += 1
            pg = tokens[idx[0]]["pg"]
            if aligned and pg in used_pages:
                continue
            used_pages.add(pg)
            s = 0 if aligned else rng.randrange(0, len(idx) - length + 1)
            for j, w in enumerate(words):
                u = list(units[w])
                if inflect:
                    u = u[:-2] + list(rng.choice(inflect))
                o = out[idx[s + j]]
                o["u"], o["w"], o["formula"] = u, "".join(u), f
            placed += 1
    return out
