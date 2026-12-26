"""Glyph carvings behind one parameter: carve(word, carving, alphabet) -> list of units.

A carving decides where one glyph ends and the next begins inside a word.  Word boundaries are never
touched here (the transcription's spaces are a separate axis: transcriptions.load(spaces=...)).
Every carving keeps ZL rare-glyph codes "@NNN;" as ONE unit "@NNN" (corpus-10b rule) and the ZL
apostrophe as its own unit.

    glyph    the standard: lib10.tokenize(word, "10b") (greedy longest match over lib10.MULTI_B:
             cth ckh cph cfh tch pch fch dch sch ch sh qo).  Corpus 10b's own units.
    glyph10  the original round-10 tokenizer lib10.tokenize(word) (lib10.MULTI; splits cph, cfh).
    s1       round 8 re-carving S1 (scripts8/81_segmentation.py): units {ch sh ckh cph cth cfh};
             qo splits, tch/dch/sch/pch/fch split into letter + ch.
    s2       round 8 S2: S1 plus {iin, aiin}.
    s3       round 8 S3: S2 plus {qo, eey}.
    stolfi   round 114 "Stolfi elements (our reading)" (scripts114/lib114.stolfi_carve): benches,
             benched gallows, e-runs and i-runs ending in n r l m as single elements.
    raw      every character is a unit (EVA letters; for v101 / Currier / FSG files, the file's own
             symbols, which is their native carving).

The round-8 and round-114 carvings are EVA-specific.  For a non-EVA alphabet only "raw" applies;
any other carving raises NotApplicable (a grid marks such cells "n/a" instead of inventing a mapping).
"""
import re

from . import paths

CARVINGS = ("glyph", "glyph10", "s1", "s2", "s3", "stolfi", "raw")
STANDARD = "glyph"
EVA_ONLY = frozenset(c for c in CARVINGS if c != "raw")

# Round 8 (scripts8/81_segmentation.py, UNITS; tokenizer tries 4, then 3, then 2 letters).  Copied
# verbatim because importing that script runs the round-8 battery; test_carvings checks the copy
# against the source file's own tokenize() on every word of the corpus.
ROUND8_UNITS = {
    "s1": {"ch", "sh", "ckh", "cph", "cth", "cfh"},
    "s2": {"ch", "sh", "ckh", "cph", "cth", "cfh", "iin", "aiin"},
    "s3": {"ch", "sh", "ckh", "cph", "cth", "cfh", "iin", "aiin", "qo", "eey"},
}
_RARE = re.compile(r"(@\d+;|')")


class NotApplicable(ValueError):
    """The carving is defined over EVA letters and the transcription is in another alphabet."""


def check_applicable(carving, alphabet):
    if carving not in CARVINGS:
        raise KeyError(f"unknown carving {carving!r}; known: {CARVINGS}")
    if alphabet != "eva" and carving in EVA_ONLY:
        raise NotApplicable(f"carving {carving!r} is EVA-specific; alphabet {alphabet!r} supports only 'raw'")


def _round8(s, units):
    out, i = [], 0
    while i < len(s):
        hit = None
        for n in (4, 3, 2):
            if s[i:i + n] in units:
                hit = s[i:i + n]
                break
        if hit is None:
            out.append(s[i])
            i += 1
        else:
            out.append(hit)
            i += len(hit)
    return out


def _parts(word):
    """Split off rare codes and apostrophes: [(is_special, text)]."""
    return [(p[0] in "@'", p) for p in _RARE.split(word) if p]


def _with_specials(word, fn):
    out = []
    for special, p in _parts(word):
        if special:
            out.append(p[:-1] if p[0] == "@" else p)
        else:
            out.extend(fn(p))
    return out


_LIB114 = None


def _stolfi(word):
    global _LIB114
    if _LIB114 is None:
        import importlib
        import sys
        paths.ensure_lib10()
        sys.path.insert(0, str(paths.BASE / "scripts114"))
        _LIB114 = importlib.import_module("lib114")
    return [u[:-1] if u.startswith("@") else u for u in _LIB114.stolfi_carve(word)]


def carve(word, carving=STANDARD, alphabet="eva"):
    """Units of one word under a carving (see module docstring)."""
    check_applicable(carving, alphabet)
    if carving == "raw":
        if alphabet == "eva":
            return _with_specials(word, list)
        out = []
        for p in re.split(r"(@\d+;)", word):
            if p.startswith("@") and p.endswith(";"):
                out.append(p[:-1])
            else:
                out.extend(p)
        return out
    if carving == "glyph":
        return paths.ensure_lib10().tokenize(word, "10b")
    if carving == "glyph10":
        L = paths.ensure_lib10()
        return _with_specials(word, L.tokenize)
    if carving in ROUND8_UNITS:
        units = ROUND8_UNITS[carving]
        return _with_specials(word, lambda s: _round8(s, units))
    if carving == "stolfi":
        return _with_specials(word, _stolfi)
    raise KeyError(carving)


def recarve(tokens, carving, alphabet="eva"):
    """Copy of a token list with u recomputed from w under another carving (word order and metadata kept)."""
    out = []
    for t in tokens:
        t = dict(t)
        if t.get("u") is not None:
            t["u"] = carve(t.get("gl", t["w"]), carving, alphabet)
        out.append(t)
    return out
