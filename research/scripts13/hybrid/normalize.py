"""Root normalizations for the repeated-phrase test.  Each maps a unit tuple to a key
tuple.  None of them claims to find a real root; they are different ways of throwing
an ending (or a beginning) away, applied identically to every corpus."""
import collections

LATIN_QUE_KEEP = {"atque", "quoque", "neque", "itaque", "absque", "denique", "undique", "usque",
                  "uterque", "utique", "quique", "quisque", "plerumque", "namque", "quinque"}
LATIN_NOUN = ["ibus", "ius", "ae", "am", "as", "em", "es", "ia", "is", "nt", "os", "ud", "um", "us",
              "a", "e", "i", "o", "u"]
LATIN_VERB = ["iuntur", "beris", "erunt", "untur", "iunt", "mini", "ntur", "stis", "bor", "ero",
              "mur", "mus", "ris", "sti", "tis", "tur", "unt", "bo", "ns", "nt", "ri", "m", "r", "s", "t"]
ITALIAN = ["amente", "mente", "zione", "zioni", "ando", "endo", "are", "ere", "ire", "ato", "ata",
           "ati", "ate", "uto", "uta", "uti", "ute", "ito", "ita", "iti", "ite", "ava", "eva", "iva",
           "ono", "ano", "a", "e", "i", "o"]


def _strip_list(w, sufs, min_stem):
    for s in sorted(sufs, key=len, reverse=True):
        if w.endswith(s) and len(w) - len(s) >= min_stem:
            return w[:-len(s)]
    return None


def stem_latin(units):
    """Schinke-style Latin stemmer (noun list first, verb list second), u/v and i/j folded."""
    w = "".join(units).replace("v", "u").replace("j", "i")
    if w.endswith("que") and w not in LATIN_QUE_KEEP and len(w) > 4:
        w = w[:-3]
    s = _strip_list(w, LATIN_NOUN, 2)
    if s is None:
        s = _strip_list(w, LATIN_VERB, 2)
    return tuple(s if s is not None else w)


def stem_italian(units):
    w = "".join(units)
    s = _strip_list(w, ITALIAN, 3)
    return tuple(s if s is not None else w)


STEMMERS = {"latin": stem_latin, "italian": stem_italian}


def split_stem(units, lang):
    """(stem, ending) under the language stemmer; used by the ending-scramble control."""
    w = "".join(units)
    st = "".join(STEMMERS[lang](units))
    if lang == "latin":
        w = w.replace("v", "u").replace("j", "i")
    return (st, w[len(st):]) if w.startswith(st) else (w, "")


def affix_tables(tokens):
    """Data-driven affix lists by token count: top 2-unit endings (words of >= 3 units),
    top 1-unit endings and top first units (words of >= 2 units)."""
    s2, s1, p1 = collections.Counter(), collections.Counter(), collections.Counter()
    for t in tokens:
        u = t["u"]
        if len(u) >= 3:
            s2[tuple(u[-2:])] += 1
        if len(u) >= 2:
            s1[u[-1]] += 1
            p1[u[0]] += 1
    return {"suf2": [k for k, _ in s2.most_common(10)], "suf1": [k for k, _ in s1.most_common(5)],
            "pre1": [k for k, _ in p1.most_common(5)]}


def make_norms(tokens, lang=None):
    """{name: fn(unit tuple) -> key tuple}.  lang in (None, 'latin', 'italian')."""
    aff = affix_tables(tokens)
    top5 = set(aff["suf2"][:5]); top10 = set(aff["suf2"]); s1 = set(aff["suf1"]); p1 = set(aff["pre1"])

    def suf5(u):
        return u[:-2] if len(u) >= 3 and u[-2:] in top5 else u

    def suf10(u):
        if len(u) >= 3 and u[-2:] in top10:
            return u[:-2]
        if len(u) >= 2 and u[-1] in s1:
            return u[:-1]
        return u

    def both(u):
        v = suf10(u)
        return v[1:] if len(v) >= 3 and v[0] in p1 else v

    norms = {"exact": lambda u: u, "trunc2": lambda u: u[:2], "trunc3": lambda u: u[:3],
             "trunc4": lambda u: u[:4], "suf5": suf5, "suf10": suf10, "both": both}
    if lang:
        norms["stem"] = STEMMERS[lang]
    return norms, aff
