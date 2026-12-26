"""Token-level operations used on Voynich itself (and on laid-out controls): respacing
inside written lines, stripping glyph classes, random removal, line-initial strip.
All respect lib10's adjacency rule: a `brk` flag is never bridged, and a dropped token
sets `brk` on the token that follows it."""
import random

from .common import L

GALLOWS = frozenset("tkpf")
GALLOWS_EXT = frozenset(["t", "k", "p", "f", "cth", "ckh"])
BENCHED = {"tch": "ch", "pch": "ch", "fch": "ch"}   # gallows part removed


def segments(tokens):
    """Runs of token indices inside one line with no brk inside the run."""
    out, cur = [], []
    for i, t in enumerate(tokens):
        if cur and (t["ln"] != tokens[cur[-1]]["ln"] or t.get("brk")):
            out.append(cur)
            cur = []
        cur.append(i)
    if cur:
        out.append(cur)
    return out


def _rebuild(src_first, words, retok):
    """Tokens for `words` carrying the line metadata of src_first."""
    out = []
    for j, u in enumerate(words):
        t = {k: src_first.get(k) for k in ("pg", "ln", "pi", "cu", "hd", "se")}
        w = "".join(u)
        t.update({"w": w, "u": L.tokenize(w) if retok else list(u), "li": False, "lf": False,
                  "brk": bool(src_first.get("brk")) if j == 0 else False,
                  "pi": bool(src_first.get("pi")) if j == 0 else False})
        out.append(t)
    return out


def respace(tokens, fn, seed, retok=False):
    """Apply a flat-word A-transform inside every line segment.  Units are kept as they
    are (retok=False), so the glyph stream is identical before and after."""
    rng = random.Random(seed)
    out = []
    for seg in segments(tokens):
        words = [tokens[i]["u"] for i in seg]
        new = fn(words, rng) if sum(len(w) for w in words) > 1 else words
        out += _rebuild(tokens[seg[0]], new, retok)
    return out


def map_units(tokens, fn):
    """fn(token, index_in_line) -> new unit list.  Empty results drop the token and set
    brk on the next one."""
    out, pending_brk, prev_ln, k = [], False, None, 0
    for t in tokens:
        k = 0 if t["ln"] != prev_ln else k + 1
        prev_ln = t["ln"]
        u = fn(t, k)
        if not u:
            pending_brk = True
            continue
        n = dict(t)
        n["u"], n["w"] = list(u), "".join(u)
        if pending_brk:
            n["brk"] = True
            pending_brk = False
        out.append(n)
    return out


def strip_units(tokens, units, line_initial=False, bench=False):
    """Delete every unit in `units`; with line_initial also delete the first glyph of
    each line; with bench also reduce tch/pch/fch to ch."""
    units = frozenset(units)

    def f(t, k):
        u = t["u"][1:] if (line_initial and k == 0) else t["u"]
        if bench:
            u = [BENCHED.get(x, x) for x in u]
        return [x for x in u if x not in units]
    return map_units(tokens, f)


def remove_random(tokens, n_remove, seed):
    """Delete n_remove glyph occurrences chosen uniformly at random."""
    total = sum(len(t["u"]) for t in tokens)
    kill = set(random.Random(seed).sample(range(total), min(n_remove, total)))
    pos = [0]

    def f(t, k):
        u = [x for j, x in enumerate(t["u"]) if pos[0] + j not in kill]
        pos[0] += len(t["u"])
        return u
    return map_units(tokens, f)


CLASSES = {
    "qo": dict(units=["qo"]),
    "n": dict(units=["n"]),
    "y": dict(units=["y"]),
    "gallows": dict(units=sorted(GALLOWS)),
    "line_initial": dict(units=[], line_initial=True),
}


def strip_classes(tokens, names):
    units, li, bench = set(), False, False
    for n in names:
        if n == "gallows_ext":
            units |= GALLOWS_EXT
            bench = True
        else:
            units |= set(CLASSES[n]["units"])
            li = li or CLASSES[n].get("line_initial", False)
    return strip_units(tokens, units, line_initial=li, bench=bench)


def n_glyphs(tokens):
    return sum(len(t["u"]) for t in tokens)
