#!/usr/bin/env python3
"""Round 114 Part 1c: one font per researcher alphabet, built only from our font v3 traced outlines
(results95/font_v3, Beinecke MS 408 images, OFL). Each code of an alphabet is a composite of our glyphs for its EVA
equivalent (voynich.nu Table 1 where it defines one; else the modal EVA string of the ZL alignment, round 114 1b,
if it holds >= 50% of >= 5 aligned occurrences; else a hollow box). Marks drawn here (not traced):
  - a thin bar under a code that covers more than one of our glyphs ("one sign in this alphabet");
  - 1-6 dots under a code that this alphabet distinguishes from a more frequent code with the same EVA reading
    (e.g. v101's several codes for EVA sh).
Also writes the per-page text of every alphabet (results114/alphabet_layers.json) and the font map
(results114/fonts/fontmap.json).
"""
import collections
import copy
import json

from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable

import lib114 as K

BASE_TTF = K.BASE / "results95/font_v3/fonts/VoynichWorkshop/VoynichWorkshop.ttf"
FDIR = K.OUT / "fonts"
BENCH = {"cth": "lig_cth", "ckh": "lig_ckh", "cph": "lig_cph", "cfh": "lig_cfh", "ch": "lig_ch", "sh": "lig_sh"}

NAMES = {
    "eva": "EVA (ZL3b)", "takahashi": "Takahashi (IT)", "rf1b": "Reference RF1b", "currier": "Currier",
    "fsg": "FSG (Friedman)", "bennett": "Bennett", "v101": "v101 (Claston)", "stolfi": "Stolfi elements",
}


def eva_glyphs(s, font_glyphs):
    """EVA string -> our glyph names (benches as one glyph, @NNN; as atNNN, ' as plume)"""
    out = []
    for u in K.carve_letters(s, list(BENCH)):
        if u in BENCH:
            out.append(BENCH[u])
        elif u.startswith("@"):
            g = "at" + u[1:-1]
            out.append(g if g in font_glyphs else "qbox")
        elif u == "'":
            out.append("plume")
        elif u in font_glyphs:
            out.append(u)
        else:
            out.append("qbox")
    return out


def code_map(alpha, inv):
    """code -> (EVA string or None, source)"""
    m = {}
    if alpha in ("currier", "fsg", "bennett"):
        col = K.COL[alpha]
        for eva, row in K.TABLE1.items():
            c = row[col]
            if c and len(c) == 1:
                m[c] = (eva, "Table 1")
    if alpha == "fsg":
        m["Z"] = ("ch", "Table 1: the pedestal of a benched gallows (drawn as our bench)")
    if alpha == "bennett":
        m["C"] = ("e", "Table 1: C is EVA e and the left stroke of every bench")
        m["T"] = ("h", "Table 1: T is the right stroke of every bench")
        m["E"] = ("c'", "Table 1: E is the plumed left stroke of sh")
    for c, d in (inv or {}).items():
        if c in m or c == "?":
            continue
        if d["n"] >= 5 and d["modal_share"] >= 0.5 and d["modal_eva"]:
            m[c] = (d["modal_eva"], f"ZL alignment (modal {d['modal_share']:.0%} of {d['n']})")
        else:
            m[c] = (None, f"unresolved (n={d['n']})")
    return m


def draw_rect(pen, x0, y0, x1, y1):
    pen.moveTo((x0, y0)); pen.lineTo((x0, y1)); pen.lineTo((x1, y1)); pen.lineTo((x1, y0)); pen.closePath()


def add_simple(font, name, draw, adv):
    pen = TTGlyphPen(None)
    draw(pen)
    font["glyf"][name] = pen.glyph()
    font["hmtx"][name] = (adv, 0)
    font.setGlyphOrder(font.getGlyphOrder() + [name]) if name not in font.getGlyphOrder() else None


def dot(pen, cx, cy, r=34):
    import math
    pts = [(cx + r * math.cos(math.pi * k / 4), cy + r * math.sin(math.pi * k / 4)) for k in range(8)]
    pen.moveTo(pts[0])
    for p in pts[1:]:
        pen.lineTo(p)
    pen.closePath()


def build_char_font(alpha, cmap_codes, out_name):
    f = TTFont(str(BASE_TTF))
    for t in ("GSUB", "GPOS", "kern"):
        if t in f:
            del f[t]
    glyphs = set(f.getGlyphOrder())
    order = list(f.getGlyphOrder())
    glyf, hmtx = f["glyf"], f["hmtx"]

    def new_glyph(name, g, adv):
        order.append(name)
        glyf.glyphOrder = order
        glyf[name] = g
        hmtx[name] = (adv, 0)

    pen = TTGlyphPen(None); draw_rect(pen, 60, 0, 360, 400); draw_rect(pen, 110, 50, 310, 350)
    new_glyph("qbox", pen.glyph(), 420)
    glyphs.add("qbox")
    f.setGlyphOrder(order)
    cmap = {ord(" "): "space", ord("."): "space", ord(","): "narrow" if "narrow" in glyphs else "space",
            ord("-"): "space"}
    report = {}
    for code, (eva, src, ndots) in cmap_codes.items():
        if len(code) != 1:
            continue                                  # @NNN; codes are written as a box in the layer text
        comps = eva_glyphs(eva, glyphs) if eva else ["qbox"]
        pen = TTGlyphPen(f.getGlyphSet())
        x = 0
        for c in comps:
            pen.addComponent(c, (1, 0, 0, 1, x, 0))
            x += hmtx[c][0]
        adv = max(x, 200)
        # marks: drawn as contours in a separate glyph, added as a component
        marks = TTGlyphPen(None)
        has_mark = False
        if len(comps) > 1:
            draw_rect(marks, 40, -110, adv - 40, -75); has_mark = True
        for k in range(ndots):
            row, col = divmod(k, 3)
            dot(marks, adv / 2 + (col - 1) * 95, -190 - row * 90); has_mark = True
        if has_mark:
            mname = f"mk_{alpha}_{ord(code):04X}"
            new_glyph(mname, marks.glyph(), 0)
            f.setGlyphOrder(order)
            pen.addComponent(mname, (1, 0, 0, 1, 0, 0))
        gname = f"{alpha}_{ord(code):04X}"
        new_glyph(gname, pen.glyph(), adv)
        f.setGlyphOrder(order)
        cmap[ord(code)] = gname
        report[code] = {"eva": eva, "source": src, "glyphs": comps, "dots": ndots, "one_sign_bar": len(comps) > 1}
    cmap[ord("?")] = cmap.get(ord("?"), "qbox")
    cmap[ord("*")] = cmap.get(ord("*"), "qbox")
    # rebuild cmap (format 4 + 12)
    from fontTools.ttLib.tables._c_m_a_p import cmap_format_4, cmap_format_12
    t = newTable("cmap"); t.tableVersion = 0; t.tables = []
    for fmt, pid, eid in ((4, 3, 1), (12, 3, 10)):
        st = cmap_format_4(4) if fmt == 4 else cmap_format_12(12)
        st.platformID, st.platEncID, st.language = pid, eid, 0
        st.cmap = dict(cmap)
        t.tables.append(st)
    f["cmap"] = t
    f["maxp"].numGlyphs = len(order)
    if "post" in f:
        f["post"].formatType = 3.0
    name_font(f, alpha)
    out = FDIR / out_name
    out.parent.mkdir(parents=True, exist_ok=True)
    f.save(str(out) + ".ttf")
    f.flavor = "woff2"
    f.save(str(out) + ".woff2")
    return report


def name_font(f, alpha):
    fam = f"Voynich Workshop Alphabet {NAMES[alpha]}"
    desc = (f"Round 114: the {NAMES[alpha]} transliteration alphabet drawn with outlines traced from the Beinecke "
            "Library's open-access images of MS 408 (Voynich Workshop font v3). No outline from any other font. "
            "A bar under a glyph: one sign in this alphabet covers several of our glyphs. Dots under a glyph: this "
            "alphabet distinguishes it from a more frequent sign with the same EVA reading (a drawn mark, not a traced "
            "shape). SIL Open Font License 1.1.")
    nt = f["name"]
    for rec in list(nt.names):
        if rec.nameID in (1, 3, 4, 6, 16, 10):
            nt.removeNames(nameID=rec.nameID)
    ps = "VoynichWorkshopAlphabet-" + alpha
    for nid, s in ((1, fam), (4, fam + " Regular"), (6, ps), (3, ps + ";round114"), (10, desc)):
        nt.setName(s, nid, 3, 1, 0x409)
        nt.setName(s, nid, 1, 0, 0)


def build_eva_font(alpha, extra_sep=False):
    f = TTFont(str(BASE_TTF))
    if extra_sep:
        order = list(f.getGlyphOrder())
        pen = TTGlyphPen(None); dot(pen, 60, 200, 26)
        order.append("elemsep"); f.setGlyphOrder(order); f["glyf"].glyphOrder = order
        f["glyf"]["elemsep"] = pen.glyph(); f["hmtx"]["elemsep"] = (120, 0)
        f["maxp"].numGlyphs = len(order)
        for st in f["cmap"].tables:
            if st.isUnicode():
                st.cmap[0xB7] = "elemsep"
    name_font(f, alpha)
    out = FDIR / f"VoynichWorkshopAlphabet-{alpha}"
    out.parent.mkdir(parents=True, exist_ok=True)
    f.save(str(out) + ".ttf")
    f.flavor = "woff2"
    f.save(str(out) + ".woff2")


def dots_for(m, inv):
    """rank codes that share an EVA reading by frequency: most frequent 0 dots, next 1, ..."""
    by = collections.defaultdict(list)
    for c, (eva, src) in m.items():
        if eva:
            by[eva].append((-(inv.get(c, {}).get("n", 0)), c))
    nd = {}
    for eva, cs in by.items():
        for k, (_, c) in enumerate(sorted(cs)):
            nd[c] = min(k, 6)
    return nd


def layer_text(alpha):
    """{page: [[line n, text]]} from the alphabet's own file (Bennett: ZL converted; Stolfi: ZL carved)."""
    src = "eva" if alpha in ("bennett", "stolfi") else alpha
    pages = collections.OrderedDict()
    for r in K.read_ivtff(src):
        t = K.clean(r["raw"])
        if alpha == "bennett":
            t = ".".join(K.table1_convert(w, "bennett")[0] for w in K.words(t))
        elif alpha == "stolfi":
            t = ".".join("·".join(K.stolfi_carve(w)) for w in K.words(t))
        if K.FILES.get(src, ("", "eva"))[1] == "char":
            t = K.RARE.sub("?", t)              # extended codes: shown as a box
        t = t.replace(".", " ").replace(",", " ")
        n = r["loc"].split(".", 1)[1]
        pages.setdefault(r["pg"], []).append([n, " ".join(t.split())])
    return pages


def main():
    al = json.loads((K.OUT / "alphabets.json").read_text())["alphabets"]
    fontmap = {}
    for alpha in ("currier", "fsg", "bennett", "v101"):
        inv = al.get(alpha, {}).get("inventory", {})
        m = code_map(alpha, inv)
        nd = dots_for(m, inv) if alpha == "v101" else {}
        codes = {c: (eva, src, nd.get(c, 0)) for c, (eva, src) in m.items()}
        fontmap[alpha] = build_char_font(alpha, codes, f"VoynichWorkshopAlphabet-{alpha}")
        print(alpha, len(fontmap[alpha]), "codes")
    for alpha in ("eva", "takahashi", "rf1b"):
        build_eva_font(alpha)
    build_eva_font("stolfi", extra_sep=True)
    K.dump(FDIR / "fontmap.json", fontmap)
    layers = {a: layer_text(a) for a in ("eva", "takahashi", "rf1b", "currier", "fsg", "bennett", "v101", "stolfi")}
    (K.OUT / "alphabet_layers.json").write_text(json.dumps(layers, ensure_ascii=False, separators=(",", ":")))
    print({a: sum(len(v) for v in p.values()) for a, p in layers.items()})


if __name__ == "__main__":
    main()
