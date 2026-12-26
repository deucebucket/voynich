"""Spans in glyph units: which written symbols lie under a stroke, where the span ends, and
whether that end is a boundary (word gap, or just before a frequent ending).  Glyph sequences are
handled as strings of EVA symbols only; nothing is read as language."""
from . import config as C


def flatten(rec):
    """[(word index, glyph index, symbol, xa, xb)] over the checked words of a record."""
    out = []
    for wi, (us, bd) in enumerate(zip(rec["units"], rec["glyphs"])):
        for gi, (u, (xa, xb)) in enumerate(zip(us, bd)):
            out.append((wi, gi, u, xa, xb))
    return out


def span_end(flat, x):
    """Number of glyphs whose centre lies left of x: the span covers flat[:e]."""
    return sum(1 for (_, _, _, xa, xb) in flat if (xa + xb) / 2.0 <= x)


def ending_len(units):
    """Number of written symbols in the frequent ending of a word (0 if none, or if the ending is the whole word)."""
    w = "".join(units)
    for e in C.ENDINGS:
        if w.endswith(e) and len(w) > len(e):
            n, acc = 0, 0
            for u in reversed(units):
                acc += len(u)
                n += 1
                if acc >= len(e):
                    return n if acc == len(e) else 0
    return 0


def boundaries(rec):
    """{flattened index: kind}: 'gap' = a word gap (index of the first glyph of a later word),
    'ending' = just before a frequent ending."""
    out, k = {}, 0
    for wi, us in enumerate(rec["units"][:len(rec["glyphs"])]):
        if wi > 0:
            out[k] = "gap"
        n = ending_len(us)
        if n:
            out[k + len(us) - n] = "ending"
        k += len(us)
    out[k] = "gap"                                             # the end of the last checked word
    return out


def spanned_string(flat, start, e):
    """Transcription of the spanned segment, words separated by '.'."""
    s, last = [], None
    for (wi, gi, u, _, _) in flat[start:e]:
        if last is not None and wi != last:
            s.append(".")
        s.append(u)
        last = wi
    return "".join(s)
