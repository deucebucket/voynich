"""Paragraph starts and line contents from the transcription (scripts10/lib10, voynich_running).
Words are used only as ordered, counted units; nothing is interpreted."""
import collections
import json
from . import config as C
import lib10 as L

# rough relative advance widths of EVA glyphs, used only as a fallback split of a word blob
NOMINAL_W = collections.defaultdict(lambda: 1.0, {
    "i": 0.5, "e": 0.6, "q": 0.8, "c": 0.7, "h": 0.9, "n": 1.0, "m": 1.3, "r": 0.9,
    "p": 1.6, "t": 1.6, "k": 1.6, "f": 1.6, "ch": 1.8, "sh": 1.8,
    "cth": 2.6, "ckh": 2.6, "pch": 3.2, "tch": 3.2, "fch": 3.2, "dch": 2.6, "sch": 2.6})


def glyphs_first_split(units):
    """Glyph list with the EVA pairs that are two written symbols split (qo, pch, tch, fch, dch, sch)."""
    out = []
    for u in units:
        if u == "qo":
            out += ["q", "o"]
        elif u in ("pch", "tch", "fch", "dch", "sch"):
            out += [u[0], "ch"]
        else:
            out.append(u)
    return out


def first_gallows(word):
    """(gallows glyph, index of the written symbol it is) of the first gallows in a word, or (None, None)."""
    i = n = 0
    while i < len(word):
        for g in C.GALLOWS:
            if word.startswith(g, i):
                return g, n
        step = 2 if word.startswith(("ch", "sh"), i) else 1
        i += step
        n += 1
    return None, None


def page_lines():
    """{page: [line dicts in order]} from data/eva_lines.jsonl (all locus types)."""
    pg = collections.OrderedDict()
    with open(C.LINES_FILE) as f:
        for row in f:
            l = json.loads(row)
            pg.setdefault(l["page_id"], []).append(l)
    for v in pg.values():
        v.sort(key=lambda l: l["line_index"])
    return pg


def running_lines():
    """{line_id: dict(words, units, pi, pg, hd, cu, se, par, sa)} for every running-text line."""
    out = collections.OrderedDict()
    for t in L.load_corpus("voynich_running"):
        d = out.setdefault(t["ln"], dict(words=[], units=[], sa=[], pi=False, pg=t["pg"], hd=t["hd"],
                                         cu=t["cu"], se=t["se"], par=t["par"], brk=False))
        if not d["words"]:
            d["pi"] = bool(t["pi"])
        elif t["brk"]:
            d["brk"] = True                       # a token was dropped inside this line
        d["words"].append(t["w"])
        d["units"].append(glyphs_first_split(t["u"]))
        d["sa"].append(t["sa"])
    return out


def paragraph_sizes(rl=None):
    """{par id: (n lines, n words)}."""
    rl = rl or running_lines()
    n = collections.defaultdict(lambda: [0, 0])
    for d in rl.values():
        n[d["par"]][0] += 1
        n[d["par"]][1] += len(d["words"])
    return {k: tuple(v) for k, v in n.items()}
