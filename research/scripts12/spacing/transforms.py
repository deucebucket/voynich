# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Transforms for hypotheses A, B and C on flat word lists.

A word list is a list of unit lists.  Every transform is fn(words, rng) -> words with
rng a random.Random.  Registries A, B, C map a short name to (fn, description).
`combo(a, b, c)` chains them in the order B (scramble inside the true words), C (markers
at the true word edges), A (move the written spaces).  Marker symbols are digits, which
never occur in the language corpora."""
import random
from itertools import accumulate

from .common import VOWELS

MARKERS = ("1", "2", "3", "4")


# ---------------------------------------------------------------- helpers
def _stream(words):
    return [u for w in words for u in w]


def _cut(stream, bounds):
    """bounds: sorted interior cut positions (after unit index b-1)."""
    out, s = [], 0
    for b in bounds:
        if s < b <= len(stream):
            out.append(stream[s:b])
            s = b
    if s < len(stream):
        out.append(stream[s:])
    return out


def _bounds(words):
    return list(accumulate(len(w) for w in words))[:-1]


# ---------------------------------------------------------------- A: respacing
def a_random(words, rng):
    """Same number of words, boundaries placed uniformly at random."""
    s = _stream(words)
    k = min(len(words) - 1, len(s) - 1)
    return _cut(s, sorted(rng.sample(range(1, len(s)), k)))


def a_shift(k):
    def f(words, rng):
        """Every boundary moved k glyphs to the right ('the red cat' -> 'ther edc at' for k=+1)."""
        s = _stream(words)
        return _cut(s, sorted({b + k for b in _bounds(words) if 0 < b + k < len(s)}))
    return f


def a_chunk_fixed(k):
    def f(words, rng):
        s = _stream(words)
        return [s[i:i + k] for i in range(0, len(s), k)]
    return f


def a_chunk_lendist(lengths):
    """Re-chunk the stream with word lengths drawn i.i.d. from `lengths` (the Voynich
    word-length sample)."""
    def f(words, rng):
        s = _stream(words)
        out, i = [], 0
        while i < len(s):
            n = rng.choice(lengths)
            out.append(s[i:i + n])
            i += n
        return out
    return f


def a_merge(p):
    def f(words, rng):
        """Delete each space with probability p."""
        out = [list(words[0])]
        for w in words[1:]:
            if rng.random() < p:
                out[-1] = out[-1] + list(w)
            else:
                out.append(list(w))
        return out
    return f


def a_split(p):
    def f(words, rng):
        """With probability p, put one extra space at a random place inside a word."""
        out = []
        for w in words:
            if len(w) >= 2 and rng.random() < p:
                c = rng.randrange(1, len(w))
                out += [w[:c], w[c:]]
            else:
                out.append(w)
        return out
    return f


def a_syllable(words, rng):
    """Deterministic syllable-like split: a new unit starts at each consonant that is
    followed by a vowel, once the current unit already holds a vowel."""
    out = []
    for w in words:
        cur, has_v = [], False
        for i, u in enumerate(w):
            nxt_v = i + 1 < len(w) and w[i + 1] in VOWELS
            if cur and has_v and u not in VOWELS and nxt_v:
                out.append(cur)
                cur, has_v = [], False
            cur.append(u)
            has_v = has_v or u in VOWELS
        if cur:
            out.append(cur)
    return out


def a_merge_short(maxlen=2):
    def f(words, rng):
        """Attach every word of at most maxlen units to the following word."""
        out, pend = [], []
        for w in words:
            if len(w) <= maxlen:
                pend = pend + list(w)
            else:
                out.append(pend + list(w))
                pend = []
        if pend:
            out.append(pend)
        return out
    return f


def a_jitter(p):
    def f(words, rng):
        """Each boundary moves one glyph left or right with probability p."""
        s = _stream(words)
        bs = set()
        for b in _bounds(words):
            if rng.random() < p:
                b += rng.choice((-1, 1))
            if 0 < b < len(s):
                bs.add(b)
        return _cut(s, sorted(bs))
    return f


# ---------------------------------------------------------------- B: scrambling
def _per_word(fn):
    return lambda words, rng: [fn(list(w), rng) for w in words]


def _shuf(w, rng):
    rng.shuffle(w)
    return w


def b_shuffle_p(p):
    return _per_word(lambda w, rng: _shuf(w, rng) if rng.random() < p else w)


def b_shuffle_type(words, rng):
    """Each word TYPE gets one fixed random order (a consistent scramble dictionary)."""
    salt = rng.random()
    cache = {}
    out = []
    for w in words:
        k = tuple(w)
        if k not in cache:
            x = list(w)
            random.Random(f"{salt}:{''.join(w)}").shuffle(x)
            cache[k] = x
        out.append(list(cache[k]))
    return out


def b_alpha(words, rng):
    return [sorted(w) for w in words]


def b_keysort(words, rng):
    """Sort each word by a seeded random glyph order (alphagram under an arbitrary key)."""
    alpha = sorted({u for w in words for u in w})
    rng.shuffle(alpha)
    rank = {u: i for i, u in enumerate(alpha)}
    return [sorted(w, key=rank.__getitem__) for w in words]


def b_reverse(words, rng):
    return [w[::-1] for w in words]


def b_rotate1(words, rng):
    return [w[1:] + w[:1] for w in words]


def b_keyperm(words, rng):
    """One fixed (seeded) permutation of positions for each word length."""
    salt = rng.random()
    perms = {}
    out = []
    for w in words:
        n = len(w)
        if n not in perms:
            p = list(range(n))
            random.Random(f"{salt}:{n}").shuffle(p)
            perms[n] = p
        out.append([w[i] for i in perms[n]])
    return out


def b_vowels_first(words, rng):
    return [[u for u in w if u in VOWELS] + [u for u in w if u not in VOWELS] for w in words]


def b_cons_first(words, rng):
    return [[u for u in w if u not in VOWELS] + [u for u in w if u in VOWELS] for w in words]


def b_swap1(words, rng):
    """One random adjacent pair swapped in each word of length >= 2."""
    out = []
    for w in words:
        w = list(w)
        if len(w) >= 2:
            i = rng.randrange(len(w) - 1)
            w[i], w[i + 1] = w[i + 1], w[i]
        out.append(w)
    return out


def b_cross_window(k):
    def f(words, rng):
        """Cross-boundary scramble: letters shuffled over each run of k words, word
        lengths kept ('the red cat' -> 'teh dre cta')."""
        out = []
        for i in range(0, len(words), k):
            grp = words[i:i + k]
            s = _stream(grp)
            rng.shuffle(s)
            j = 0
            for w in grp:
                out.append(s[j:j + len(w)])
                j += len(w)
        return out
    return f


def b_cross_swap(words, rng):
    """Deterministic cross-boundary scramble: at every second space the last letter of
    the left word and the first letter of the right word change places."""
    out = [list(w) for w in words]
    for i in range(0, len(out) - 1, 2):
        out[i][-1], out[i + 1][0] = out[i + 1][0], out[i][-1]
    return out


# ---------------------------------------------------------------- C: markers / nulls
def c_prefix(words, rng):
    return [["1"] + list(w) for w in words]


def c_suffix(words, rng):
    return [list(w) + ["2"] for w in words]


def c_both(words, rng):
    return [["1"] + list(w) + ["2"] for w in words]


def c_edge_classes(by_type):
    """Voynich-like incidence: prefix '1' on 15% of words (qo), suffix '2' on 40% (y) or
    '3' on 16% (n).  by_type=True makes the choice a fixed property of the word type."""
    def f(words, rng):
        salt = rng.random()
        out = []
        for w in words:
            r = random.Random(f"{salt}:{''.join(w)}") if by_type else rng
            a, b = r.random(), r.random()
            w = (["1"] if a < 0.15 else []) + list(w)
            w += ["2"] if b < 0.40 else (["3"] if b < 0.56 else [])
            out.append(w)
        return out
    return f


def c_every_k(k):
    def f(words, rng):
        """Null '1' after every k-th glyph of the stream, word boundaries ignored."""
        out, n = [], 0
        for w in words:
            x = []
            for u in w:
                x.append(u)
                n += 1
                if n % k == 0:
                    x.append("1")
            out.append(x)
        return out
    return f


def c_null_p(p):
    def f(words, rng):
        """A null ('1' or '2') inserted after each glyph with probability p."""
        out = []
        for w in words:
            x = []
            for u in w:
                x.append(u)
                if rng.random() < p:
                    x.append(rng.choice(("1", "2")))
            out.append(x)
        return out
    return f


def c_space_marker(respace):
    """The marker '1' REPLACES every space; the written spaces are then placed by the
    A-transform `respace` (so the written words are not the plaintext words)."""
    def f(words, rng):
        marked = [list(w) + ["1"] for w in words]
        return respace(marked, rng)
    return f


def strip_symbols(words, symbols):
    """Inverse of the insert-only C transforms: delete the symbols, drop empty words."""
    out = [[u for u in w if u not in symbols] for w in words]
    return [w for w in out if w]


def split_on_marker(words, marker):
    """Inverse of c_space_marker: de-space, then end a word at each marker."""
    out, cur = [], []
    for u in _stream(words):
        if u == marker:
            if cur:
                out.append(cur)
            cur = []
        else:
            cur.append(u)
    if cur:
        out.append(cur)
    return out


# ---------------------------------------------------------------- registries
def build(voy_lengths):
    """Registries need the Voynich word-length sample for the length-matched chunker."""
    chunk_voy = a_chunk_lendist(voy_lengths)
    A = {
        "random": (a_random, "spaces at random, same word count"),
        "shift+1": (a_shift(1), "every space one glyph late"),
        "shift-1": (a_shift(-1), "every space one glyph early"),
        "shift+2": (a_shift(2), "every space two glyphs late"),
        "chunk4": (a_chunk_fixed(4), "fixed chunks of 4"),
        "chunk_voy": (chunk_voy, "chunks with Voynich word lengths, i.i.d."),
        "merge10": (a_merge(0.10), "10% of spaces deleted"),
        "merge30": (a_merge(0.30), "30% of spaces deleted"),
        "split30": (a_split(0.30), "30% of words cut in two at random "),
        "syllable": (a_syllable, "deterministic syllable-like split"),
        "merge_short": (a_merge_short(2), "words of <=2 letters attached to the next"),
        "jitter20": (a_jitter(0.20), "20% of spaces off by one"),
        "jitter50": (a_jitter(0.50), "50% of spaces off by one"),
    }
    B = {
        "shuffle": (b_shuffle_p(1.0), "random order in every token"),
        "shuffle30": (b_shuffle_p(0.3), "random order in 30% of tokens"),
        "shuffle_type": (b_shuffle_type, "one fixed random order per word type"),
        "alpha": (b_alpha, "alphabetical sort (alphagram)"),
        "keysort": (b_keysort, "sort by a random glyph order (keyed alphagram)"),
        "reverse": (b_reverse, "reversed"),
        "rotate1": (b_rotate1, "first letter moved to the end"),
        "keyperm": (b_keyperm, "fixed permutation per word length"),
        "vowels_first": (b_vowels_first, "vowels, then consonants"),
        "cons_first": (b_cons_first, "consonants, then vowels"),
        "swap1": (b_swap1, "one adjacent swap per word"),
        "cross2": (b_cross_window(2), "letters shuffled across word pairs, lengths kept"),
        "cross8": (b_cross_window(8), "letters shuffled across 8-word runs"),
        "cross_swap": (b_cross_swap, "edge letters swapped across every second space"),
    }
    C = {
        "prefix": (c_prefix, "marker before every word"),
        "suffix": (c_suffix, "marker after every word"),
        "both": (c_both, "marker before and after every word"),
        "edge_classes": (c_edge_classes(False), "prefix 15%, suffix 40%/16%, random per token"),
        "edge_classes_type": (c_edge_classes(True), "same incidence, fixed per word type"),
        "every3": (c_every_k(3), "null after every 3rd glyph"),
        "null10": (c_null_p(0.10), "two nulls, inserted at random, 10%"),
        "space_marker_voy": (c_space_marker(chunk_voy), "marker replaces spaces; Voynich-length chunks"),
        "space_marker_rand": (c_space_marker(a_random), "marker replaces spaces; random spaces"),
    }
    return A, B, C


PLANTED = {  # marker symbols each C transform plants
    "prefix": {"1"}, "suffix": {"2"}, "both": {"1", "2"}, "edge_classes": {"1", "2", "3"},
    "edge_classes_type": {"1", "2", "3"}, "every3": {"1"}, "null10": {"1", "2"},
    "space_marker_voy": {"1"}, "space_marker_rand": {"1"},
}

# combinations used by the joint fit: A x B x C over these short lists
COMBO_A = ["syllable", "merge_short", "chunk_voy"]
COMBO_B = ["alpha", "keysort", "vowels_first"]
COMBO_C = ["both", "edge_classes", "edge_classes_type"]


def combo(A, B, C, a=None, b=None, c=None):
    """Chain B -> C -> A.  Any of a, b, c may be None."""
    fns = [B[b][0]] if b else []
    fns += [C[c][0]] if c else []
    fns += [A[a][0]] if a else []

    def f(words, rng):
        for fn in fns:
            words = fn(words, rng)
        return words
    return f


def combo_name(a, b, c):
    parts = [f"B:{b}" if b else None, f"C:{c}" if c else None, f"A:{a}" if a else None]
    return "+".join(p for p in parts if p) or "none"


def single_transforms(A, B, C):
    """{name: fn} for the untransformed text and every single transform."""
    out = {"none": lambda w, r: w}
    for fam, reg in (("A", A), ("B", B), ("C", C)):
        for k, (fn, _) in reg.items():
            out[f"{fam}:{k}"] = fn
    return out


def combo_transforms(A, B, C):
    """{name: fn} for every pair and triple over COMBO_A x COMBO_B x COMBO_C."""
    out = {}
    for a in [None] + COMBO_A:
        for b in [None] + COMBO_B:
            for c in [None] + COMBO_C:
                if sum(x is not None for x in (a, b, c)) >= 2:
                    out[combo_name(a, b, c)] = combo(A, B, C, a, b, c)
    return out
