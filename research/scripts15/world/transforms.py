"""Transform families applied to a flat word list (list of unit lists).  Every transform
is fn(words, rng) -> words.  Sorting and markers are the round-12 functions
(scripts12/spacing/transforms.py), imported, not copied.

    abbr_trunc   abbreviation by truncation: a word longer than 4 units keeps its first 3
    abbr_susp    abbreviation by suspension: the 8 most frequent word-final unit pairs (in
                 words of >= 4 units) are each replaced by one suspension sign (S0..S7),
                 as with the medieval signs for -us, -um, -orum
    verbose      verbose substitution: each unit type becomes a fixed string of 1-3 glyphs
                 from a 14-glyph alphabet; written words stay the plaintext words
    naibbe       Naibbe-style: the letter stream is cut into 1- or 2-letter chunks
                 (p = 0.5 each) and every chunk is one written word; a first letter takes
                 its string from a 'prefix' table, a second from a 'suffix' table, with
                 two homophonic tables of each kind chosen at random per chunk
    alpha        alphagram: units sorted inside each word (round 12 `b_alpha`)
    mark_edge    Voynich-like edge markers, random per token (round 12 `c_edge_classes`)
    mark_type    the same incidence, fixed per word type
    abjad        vowels dropped except word-initially (Hebrew-script style orthography;
                 the stand-in used here for Judeo-Italian and Judeo-German)
"""
import random
import sys
from collections import Counter

from .paths import BASE
from .romanize import is_vowel

sys.path.insert(0, str(BASE / "scripts12"))
from spacing import transforms as T12  # noqa: E402

GLYPHS = [f"g{i:02d}" for i in range(14)]


def abbr_trunc(words, rng):
    return [w[:3] if len(w) > 4 else w for w in words]


def abbr_susp(words, rng, k=8):
    c = Counter(tuple(w[-2:]) for w in words if len(w) >= 4)
    sign = {s: f"S{i}" for i, (s, _) in enumerate(c.most_common(k))}
    return [w[:-2] + [sign[tuple(w[-2:])]] if len(w) >= 4 and tuple(w[-2:]) in sign else w for w in words]


def _table(units, rng, lengths):
    """Distinct glyph strings for the unit types, most frequent first."""
    used, tab = set(), {}
    for u in units:
        while True:
            s = tuple(rng.choice(GLYPHS) for _ in range(rng.choice(lengths)))
            if s not in used:
                used.add(s)
                tab[u] = list(s)
                break
    return tab


def _units_by_freq(words):
    return [u for u, _ in Counter(u for w in words for u in w).most_common()]


def verbose(words, rng):
    tab = _table(_units_by_freq(words), rng, (1, 2, 3))
    return [[g for u in w for g in tab[u]] for w in words]


def naibbe(words, rng):
    units = _units_by_freq(words)
    pre = [_table(units, rng, (1, 2)) for _ in range(2)]
    suf = [_table(units, rng, (1, 2)) for _ in range(2)]
    stream = [u for w in words for u in w]
    out, i, n = [], 0, len(stream)
    while i < n:
        k = 2 if (rng.random() < 0.5 and i + 1 < n) else 1
        w = list(pre[rng.randrange(2)][stream[i]])
        if k == 2:
            w += suf[rng.randrange(2)][stream[i + 1]]
        out.append(w)
        i += k
    return out


def abjad(words, rng):
    out = []
    for w in words:
        x = [u for i, u in enumerate(w) if i == 0 or not is_vowel(u)]
        out.append(x if x else w[:1])
    return out


TRANSFORMS = {
    "none": lambda w, r: w,
    "abbr_trunc": abbr_trunc,
    "abbr_susp": abbr_susp,
    "verbose": verbose,
    "naibbe": naibbe,
    "alpha": T12.b_alpha,
    "mark_edge": T12.c_edge_classes(False),
    "mark_type": T12.c_edge_classes(True),
    "abjad": abjad,
}


def apply(name, words, seed=0):
    return TRANSFORMS[name]([list(w) for w in words], random.Random(f"t15:{name}:{seed}"))
