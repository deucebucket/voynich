"""Glyph candidates + classes -> machine-readable transcription.

Per page -> line -> word -> glyph:  class id (cNNN), PUA codepoint, confidence, box.
Glyph confidence = class-assignment confidence * the weaker of its two boundary confidences.
Each word and line also carries its PUA text (words separated by U+0020).
"""
import collections
from . import font


def build(glyphs, cls, conf, line_info=None):
    """glyphs: candidates in reading order; cls / conf: arrays from cluster.Model.predict.
    line_info: optional {(page, line): dict(cy, xh, ...)} copied into the output."""
    pages = collections.OrderedDict()
    for g, c, cf in zip(glyphs, cls, conf):
        pg = pages.setdefault(g["page"], collections.OrderedDict())
        ln = pg.setdefault(g["line"], collections.OrderedDict())
        ln.setdefault(g["word"], []).append(dict(
            cls=font.glyph_name(c), cp="U+%04X" % font.codepoint(c),
            conf=round(float(cf) * min(g["bl"], g["br"]), 3), cls_conf=round(float(cf), 3),
            bl=g["bl"], br=g["br"], box=[g["x0"], g["y0"], g["x1"], g["y1"]]))
    out = []
    for page, lines in pages.items():
        pl = []
        for lid, words in lines.items():
            wl = []
            for wi in sorted(words):
                gl = sorted(words[wi], key=lambda d: d["box"][0])
                wl.append(dict(ids=[d["cls"] for d in gl], text="".join(chr(int(d["cp"][2:], 16)) for d in gl),
                               conf=round(min(d["conf"] for d in gl), 3), glyphs=gl,
                               x0=min(d["box"][0] for d in gl), x1=max(d["box"][2] for d in gl)))
            wl.sort(key=lambda w: w["x0"])
            rec = dict(line=lid, text=" ".join(w["text"] for w in wl), ids=[w["ids"] for w in wl], words=wl)
            if line_info and (page, lid) in line_info:
                rec.update(line_info[(page, lid)])
            pl.append(rec)
        out.append(dict(page=page, lines=pl))
    return out
