#!/usr/bin/env python3
"""Round 32 / issue #183, part 1: symbology reference library (DATA ONLY, no Voynich matching).

Builds data32/<system>/{svg,png,index.json}, data32/index.json, data32/symbollab_sets.json.
Glyph outlines come from OFL fonts (Noto Sans Symbols/Runic, Junicode) fetched to a cache dir
(not committed) or drawn here (Cistercian geometry as in scripts27/270_numeral_systems.py).
Usage: python3 scripts32/320_build_symbology.py [--fonts DIR]   (needs network only to fetch fonts; PNG via ImageMagick/rsvg)
"""
import argparse, json, subprocess, sys, unicodedata, urllib.request, zipfile, io
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "data32"
ap = argparse.ArgumentParser(); ap.add_argument("--fonts", default=str(BASE / "data32" / "_fonts_cache"))
args = ap.parse_args()
FD = Path(args.fonts); FD.mkdir(parents=True, exist_ok=True)

NOTO = "https://github.com/notofonts/notofonts.github.io/raw/main/fonts/%s/hinted/ttf/%s-Regular.ttf"
for fam in ["SansSymbols", "SansSymbols2", "SansRunic"]:
    f = FD / f"Noto{fam}-Regular.ttf"
    if not f.exists(): f.write_bytes(urllib.request.urlopen(NOTO % ("Noto" + fam, "Noto" + fam)).read())
jf = FD / "Junicode-Regular.ttf"
if not jf.exists():
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen("https://github.com/psb1558/Junicode-font/releases/download/v2.100/Junicode_2.100.zip").read()))
    jf.write_bytes(z.read("Junicode_2.100/TTF/Junicode-Regular.ttf"))
FONTS = {n: TTFont(FD / n) for n in ["NotoSansSymbols-Regular.ttf", "NotoSansSymbols2-Regular.ttf", "NotoSansRunic-Regular.ttf", "Junicode-Regular.ttf"]}
FLIC = {"NotoSansSymbols-Regular.ttf": "SIL OFL 1.1 (Noto Sans Symbols)", "NotoSansSymbols2-Regular.ttf": "SIL OFL 1.1 (Noto Sans Symbols 2)",
        "NotoSansRunic-Regular.ttf": "SIL OFL 1.1 (Noto Sans Runic)", "Junicode-Regular.ttf": "SIL OFL 1.1 (Junicode 2.100, Peter S. Baker)"}
CHK = 1000  # em box
W = 800     # glyph fits inside W x W, centred

def glyph_svg(cp, order):
    for fn in order:
        f = FONTS[fn]; cm = f.getBestCmap()
        if cp in cm:
            gs = f.getGlyphSet(); g = cm[cp]
            bp = BoundsPen(gs); gs[g].draw(bp)
            if not bp.bounds: continue
            x0, y0, x1, y1 = bp.bounds; s = W / max(x1 - x0, y1 - y0)
            ox = (CHK - (x1 - x0) * s) / 2 - x0 * s; oy = (CHK + (y1 - y0) * s) / 2 + y0 * s
            sp = SVGPathPen(gs, ntos=lambda v: ("%.1f" % v).rstrip("0").rstrip("."))
            gs[g].draw(TransformPen(sp, (s, 0, 0, -s, ox, oy)))
            d = sp.getCommands()
            return fn, f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CHK} {CHK}" width="{CHK}" height="{CHK}"><path fill="#000" d="{d}"/></svg>\n'
    return None, None

def lines_svg(segs, sw=55):
    xs = [p[0] for a, b in segs for p in (a, b)]; ys = [p[1] for a, b in segs for p in (a, b)]
    s = W / max(max(xs) - min(xs), max(ys) - min(ys)); cx = (min(xs) + max(xs)) / 2; cy = (min(ys) + max(ys)) / 2
    f = lambda p: (500 + (p[0] - cx) * s, 500 - (p[1] - cy) * s)
    d = "".join("M%.1f %.1fL%.1f %.1f" % (*f(a), *f(b)) for a, b in segs)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CHK} {CHK}" width="{CHK}" height="{CHK}"><path fill="none" stroke="#000" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" d="{d}"/></svg>\n'

def cist_segments(n):  # same geometry as scripts27/270_numeral_systems.py
    def quad(d):
        s = []
        if d in (1, 5, 7, 9): s.append(((0, 3), (1, 3)))
        if d in (2, 8, 9): s.append(((0, 2), (1, 2)))
        if d == 3: s.append(((0, 3), (1, 2)))
        if d in (4, 5): s.append(((0, 2), (1, 3)))
        if d in (6, 7, 8, 9): s.append(((1, 3), (1, 2)))
        return s
    segs = [((0, 0), (0, 3))]
    th = [n // 1000 % 10, n // 100 % 10, n // 10 % 10, n % 10]
    for d, (fx, fy) in zip(th, [(-1, -1), (1, -1), (-1, 1), (1, 1)]):
        for (x0, y0), (x1, y1) in quad(d):
            if fy < 0: y0, y1 = 3 - y0, 3 - y1
            segs.append(((fx * x0, y0), (fx * x1, y1)))
    return segs

SYSTEMS = {}  # id -> dict(meta, items)
def add_system(sid, name, **meta): SYSTEMS[sid] = dict(id=sid, name=name, **meta, items=[]); return SYSTEMS[sid]

def add_item(sid, iid, name, meaning, svg, date, region, sources, licence, glyph_source, pre1450, note="", extra=None):
    d = OUT / sid; (d / "svg").mkdir(parents=True, exist_ok=True); (d / "png").mkdir(exist_ok=True)
    (d / "svg" / f"{iid}.svg").write_text(svg)
    it = dict(id=f"{sid}.{iid}", name=name, meaning=meaning, date=date, pre1450=pre1450, region=region, sources=sources,
              licence=licence, glyph_source=glyph_source, svg=f"{sid}/svg/{iid}.svg", png=f"{sid}/png/{iid}.png", note=note)
    if extra: it.update(extra)
    SYSTEMS[sid]["items"].append(it)

U = lambda cp: f"U+{cp:04X}"
def D(text, a=None, b=None): return dict(text=text, start=a, end=b)

# ---------------------------------------------------------------- 1. alchemical (Unicode block 1F700-1F773)
S_ALCH = ["https://www.unicode.org/charts/PDF/U1F700.pdf", "https://en.wikipedia.org/wiki/Alchemical_symbol", "https://en.wikipedia.org/wiki/Alchemical_Symbols_(Unicode_block)"]
add_system("alchemical", "Alchemical symbols (Unicode block U+1F700-1F773)", region="Greek-Byzantine, Arabic, Latin Europe",
    system_date=D("Greek alchemical MSS (e.g. Marcianus gr. 299, 10th-11th c., copying late-antique material) to 18th c.; the Unicode block is a compilation across all periods", 300, 1800),
    caveat="The Unicode block merges signs from many periods and authors; this build does NOT verify per-sign first attestation. Every sign is flagged pre1450='unverified' unless a specific source was checked (none was at sign level).")
cm = FONTS["NotoSansSymbols-Regular.ttf"].getBestCmap()
for cp in range(0x1F700, 0x1F774):
    if cp not in cm: continue
    nm = unicodedata.name(chr(cp)); mean = nm.replace("ALCHEMICAL SYMBOL FOR ", "").replace("ALCHEMICAL SYMBOLS FOR ", "").lower()
    fn, svg = glyph_svg(cp, ["NotoSansSymbols-Regular.ttf"])
    add_item("alchemical", f"u{cp:X}", nm.title().replace("Alchemical Symbol For ", "Alchemical symbol for "), mean, svg,
             D("per-sign date not verified; block spans c. 300-1800 CE", None, None), "Greek/Arabic/Latin alchemical tradition", S_ALCH,
             FLIC[fn] + "; outline = Unicode character " + U(cp), f"font {fn}, {U(cp)} (modern typographic form)", "unverified",
             "Meaning is the Unicode character name, not a sourced reading.")

# ---------------------------------------------------------------- 2. planetary and zodiac
S_AST = ["https://en.wikipedia.org/wiki/Astronomical_symbols", "https://en.wikipedia.org/wiki/Astrological_symbol", "https://www.unicode.org/charts/PDF/U2600.pdf"]
MAU = "Maunder, A. S. D. (1934) 'The origin of the symbols of the planets', The Observatory 57, 238-247 (cited via Wikipedia 'Astronomical symbols'; not read in full)"
add_system("planetary_zodiac", "Planetary, lunar-node and zodiac signs", region="Greek-Byzantine, Arabic, Latin Europe",
    system_date=D("planet signs in Byzantine Greek codices c. 10th c. (earlier papyri use letter abbreviations); zodiac glyphs in Greek horoscopes and medieval Latin astronomical MSS", 100, 1500),
    caveat="Shapes rendered are the modern Unicode (Noto) forms. Medieval forms differ for Jupiter (4-like), Saturn and Mars in some hands; only the Jupiter 4-form is added, as a schematic redraw (flagged). Exact first-attestation dates per sign not verified here.")
PL = [(0x2609, "Sun", "Sun (gold)", "pre1450 attested: planet signs in Byzantine codices (Maunder 1934 via Wikipedia)"),
      (0x263D, "Moon", "Moon (silver)", ""), (0x263F, "Mercury", "Mercury (quicksilver)", ""), (0x2640, "Venus", "Venus (copper)", ""),
      (0x2642, "Mars", "Mars (iron)", ""), (0x2643, "Jupiter", "Jupiter (tin)", "Modern form; medieval Jupiter often 4-like, see jupiter_4form"),
      (0x2644, "Saturn", "Saturn (lead)", "Modern form; medieval Saturn shape differs"),
      (0x260A, "Ascending node", "Caput draconis (ascending lunar node)", ""), (0x260B, "Descending node", "Cauda draconis (descending lunar node)", "")]
for cp, nm, mean, note in PL:
    fn, svg = glyph_svg(cp, ["NotoSansSymbols-Regular.ttf", "NotoSansSymbols2-Regular.ttf"])
    add_item("planetary_zodiac", f"u{cp:X}", nm, mean, svg, D("medieval astronomical/astrological MSS; Byzantine codices from c. 10th c.", 900, 1500), "Byzantine Greek / Latin Europe",
             S_AST + [MAU], FLIC[fn], f"font {fn}, {U(cp)}", "yes" if cp < 0x260A or cp > 0x260B else "likely", note)
ZOD = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
for i, z in enumerate(ZOD):
    cp = 0x2648 + i; fn, svg = glyph_svg(cp, ["NotoSansSymbols-Regular.ttf"])
    add_item("planetary_zodiac", f"u{cp:X}", z, f"zodiac sign {z}", svg, D("Greek horoscopes (c. 1st-4th c. CE) onward; medieval Latin MSS", 100, 1500), "Greek / Byzantine / Latin Europe",
             S_AST, FLIC[fn], f"font {fn}, {U(cp)}", "likely", "Glyph shape is modern; medieval hands vary. Sign existence pre-1450 is general knowledge, per-form dating not checked.")
J4 = [((0.62, 0.0), (0.12, 0.62)), ((0.12, 0.62), (0.9, 0.62)), ((0.62, 0.22), (0.62, 1.0))]
add_item("planetary_zodiac", "jupiter_4form", "Jupiter (medieval 4-like form, schematic)", "Jupiter (tin)", lines_svg([((a[0], 1 - a[1]), (b[0], 1 - b[1])) for a, b in J4]),
         D("4-like Jupiter sign in medieval Latin MSS (derived from Greek zeta, Zeus); exact manuscript range not checked", 1000, 1500), "Latin Europe",
         ["https://en.wikipedia.org/wiki/Astronomical_symbols", MAU], "CC0 (drawn for this library)", "schematic redraw from a verbal description; NOT a tracing of any manuscript", "likely",
         "Schematic: proportions are mine. Use only to test the '4 = Jupiter' idea, not as a facsimile.")

# ---------------------------------------------------------------- 3. apothecary
S_APO = ["https://en.wikipedia.org/wiki/Apothecaries%27_system", "https://en.wikipedia.org/wiki/%E2%84%9E", "https://www.unicode.org/charts/PDF/U2100.pdf"]
add_system("apothecary", "Apothecary weight and recipe signs", region="Latin Europe (Greek/Arabic pharmacy roots)",
    system_date=D("signs in widespread use 16th-19th c.; medieval Latin pharmacy MSS (Antidotarium Nicolai, 12th c.; Mesue) used weight names and some signs; per-sign earliest dates not verified", 1100, 1850),
    caveat="Pre-1450 status of each sign is 'unverified': the weight system (libra, uncia, drachma, scrupulum, granum) is medieval; the specific printed signs are mostly attested in later print. Do not treat as pre-1450 without a manuscript check.")
AP = [(0x211E, "Recipe", "Latin 'recipe' = take (head of a prescription)", "℞"), (0x2125, "Ounce (uncia)", "apothecary ounce (1/12 or 1/16 pound)", "℥"),
      (0x292, "Dram (drachma)", "apothecary drachm = 1/8 ounce (3 scruples)", "ʒ"), (0x2108, "Scruple (scrupulum)", "apothecary scruple = 20 grains", "℈"),
      (0x2114, "Pound (libra)", "libra, pound (l b with bar)", "℔")]
for cp, nm, mean, ch in AP:
    fn, svg = glyph_svg(cp, ["Junicode-Regular.ttf"])
    add_item("apothecary", f"u{cp:X}", nm, mean, svg, D("first attestation not verified in this build; common 16th-19th c.", None, None), "Latin Europe", S_APO,
             FLIC[fn], f"font {fn}, {U(cp)}", "unverified", "Shape is the Junicode rendering." + (" ʒ is Latin ezh used for drachm." if cp == 0x292 else ""))

# ---------------------------------------------------------------- 4. Latin scribal abbreviation marks (Unicode medieval letters; meanings after Cappelli)
S_CAP = ["https://archive.org/details/lexiconabbreviat00capp", "https://en.wikipedia.org/wiki/Adriano_Cappelli", "https://en.wikipedia.org/wiki/Scribal_abbreviation",
         "https://www.unicode.org/charts/PDF/UA720.pdf"]
add_system("scribal_abbreviation", "Latin scribal abbreviation marks (precomposed Unicode medieval letters)", region="Latin Europe",
    system_date=D("Roman notae and Tironian roots; Insular and Carolingian development; mass use 12th-15th c. (Cappelli, Lexicon abbreviaturarum, Milan 1899/1912, public domain)", 700, 1500),
    caveat="Meanings follow Unicode/Wikipedia/MUFI usage notes and general palaeographic knowledge; Cappelli's own plates were NOT vectorised or re-read in this build (the Lexicon's sign list is the intended reference). Rendering is a modern font's reading of the sign, not a facsimile. Combining abbreviation marks (macron, superscripts, hooks) are skipped: they are modifiers, not stand-alone signs. Meanings vary by scribe and context.")
AB = [(0xA751, "p with stroke through descender", "per, par"), (0xA753, "p with flourish", "pro"), (0xA757, "q with stroke through descender", "qui / quia / quae (varies; check Cappelli)"),
      (0xA759, "q with diagonal stroke", "quod"), (0xA76F, "con", "con- / -cum (Tironian-derived)"), (0xA770, "us (superscript 9-form)", "-us, -os ending"),
      (0xA76B, "et (Latin small letter et)", "et"), (0xA76D, "is", "-is ending"), (0xA75D, "rum rotunda", "-rum ending"), (0xA75B, "r rotunda", "r after round letters (letter variant, not an abbreviation)"),
      (0xA765, "thorn with stroke", "that / þat (Old English-influenced abbreviation)"), (0x204A, "Tironian et", "et (and)")]
for cp, nm, mean in AB:
    fn, svg = glyph_svg(cp, ["Junicode-Regular.ttf"])
    add_item("scribal_abbreviation", f"u{cp:X}", nm, mean, svg, D("medieval Latin MSS; Cappelli lists all by dated example (individual first dates not recorded here)", 700, 1500), "Latin Europe", S_CAP,
             FLIC[fn], f"font {fn}, {U(cp)}", "yes", "pre1450 = sign class is attested in medieval MSS (Cappelli); precise first date not recorded.")

# ---------------------------------------------------------------- 5. Tironian notes
add_system("tironian", "Tironian notes (Roman shorthand)", region="Roman Empire; Carolingian and later monasteries",
    system_date=D("traditionally Tiro, 1st c. BCE; Carolingian Tironian psalters and dictionaries 8th-11th c.; the et sign persists to the 15th c.", -63, 1500),
    caveat="Only the one Unicode-encoded sign (et) is included. The ~4,000 notes of the Tironian dictionaries exist only as manuscript images; none vectorised here (see README: skipped).")
fn, svg = glyph_svg(0x204A, ["Junicode-Regular.ttf"])
add_item("tironian", "et", "Tironian sign et", "et (and)", svg, D("1st c. BCE origin; common in Insular and medieval MSS to 15th c.", -63, 1500), "Roman Empire / medieval Europe",
         ["https://en.wikipedia.org/wiki/Tironian_notes", "https://www.unicode.org/charts/PDF/U2000.pdf", "https://en.wikipedia.org/wiki/Tironian_et"], FLIC[fn], f"font {fn}, U+204A", "yes", "")

# ---------------------------------------------------------------- 6. Cistercian numerals (geometry as in data27)
S_CIS = ["https://en.wikipedia.org/wiki/Cistercian_numerals", "data27/numeral_systems.json (id cistercian, in this repo)"]
add_system("cistercian", "Cistercian numerals (units, tens, hundreds, thousands primitives)", region="Cistercian monasteries (France, England, Germany, Italy, Scandinavia)",
    system_date=D("attributed to Cistercian monks, c. 13th c.; in use to c. 15th c.", 1200, 1500),
    caveat="Drawn from the published quadrant geometry (same as data27); stroke proportions are mine. Date range is as given by Wikipedia/data27, secondary.")
for pw, nmx in [(1, "units"), (10, "tens"), (100, "hundreds"), (1000, "thousands")]:
    for d in range(1, 10):
        n = d * pw
        add_item("cistercian", str(n), f"Cistercian {n}", f"number {n} ({nmx} quadrant, digit {d})", lines_svg(cist_segments(n)), D("c. 13th-15th c.", 1200, 1500),
                 "Cistercian monasteries", S_CIS, "CC0 (drawn for this library)", "drawn from published quadrant geometry (data27)", "yes", "")

# ---------------------------------------------------------------- 7. runes
S_RUN = {"elder": ["https://en.wikipedia.org/wiki/Elder_Futhark", "https://www.unicode.org/charts/PDF/U16A0.pdf"],
         "younger": ["https://en.wikipedia.org/wiki/Younger_Futhark", "https://www.unicode.org/charts/PDF/U16A0.pdf"],
         "futhorc": ["https://en.wikipedia.org/wiki/Anglo-Saxon_runes", "https://www.unicode.org/charts/PDF/U16A0.pdf"],
         "medieval": ["https://en.wikipedia.org/wiki/Medieval_runes", "https://www.unicode.org/charts/PDF/U16A0.pdf"]}
add_system("runes", "Runes: Elder Futhark, Younger Futhark, Anglo-Saxon futhorc, medieval runes", region="Germanic Europe (Scandinavia, Britain, Frisia)",
    system_date=D("Elder c. 150-800 CE; futhorc c. 5th-11th c.; Younger c. 800-1100 and later; medieval runes c. 1100-1500", 150, 1500),
    caveat="Dates are per-alphabet ranges from Wikipedia (secondary); Page 2006 and Barnes 2012 are the scholarly anchors but were not read here. Glyph = Noto Sans Runic rendering of Unicode runes, i.e. a standardised shape; real inscriptions vary widely. Medieval set = dotted/extra runes and Unicode calendar symbols, attested but per-sign dating not checked; Q and X are Latin-letter equivalents.")
ELD = [(0x16A0, "fehu", "f", "wealth, cattle"), (0x16A2, "uruz", "u", "aurochs"), (0x16A6, "thurisaz", "th", "giant / thorn"), (0x16A8, "ansuz", "a", "god (mouth)"),
       (0x16B1, "raido", "r", "ride, journey"), (0x16B2, "kaunan", "k", "torch / ulcer (reconstructed)"), (0x16B7, "gebo", "g", "gift"), (0x16B9, "wunjo", "w", "joy"),
       (0x16BA, "hagalaz", "h", "hail"), (0x16BE, "naudiz", "n", "need"), (0x16C1, "isaz", "i", "ice"), (0x16C3, "jera", "j", "year, harvest"), (0x16C7, "eihwaz", "ei", "yew"),
       (0x16C8, "perthro", "p", "unknown (reconstruction disputed)"), (0x16C9, "algiz", "z", "elk / protection"), (0x16CA, "sowilo", "s", "sun"), (0x16CF, "tiwaz", "t", "the god Tyr"),
       (0x16D2, "berkanan", "b", "birch"), (0x16D6, "ehwaz", "e", "horse"), (0x16D7, "mannaz", "m", "man"), (0x16DA, "laguz", "l", "water, lake"), (0x16DC, "ingwaz", "ng", "the god Ing"),
       (0x16DE, "dagaz", "d", "day"), (0x16DF, "othala", "o", "heritage, estate")]
for cp, rn, snd, mn in ELD:
    fn, svg = glyph_svg(cp, ["NotoSansRunic-Regular.ttf"])
    add_item("runes", f"elder_{rn}", f"Elder Futhark {rn}", f"sound /{snd}/; reconstructed Proto-Germanic name '{rn}' = {mn}", svg, D("c. 150-800 CE (Elder Futhark)", 150, 800), "Germanic Europe (Scandinavia, continental Germanic)", S_RUN["elder"], FLIC[fn],
             f"font {fn}, {U(cp)}", "yes", "Rune names are reconstructed (not attested for Elder); meanings from the later rune poems via Wikipedia.")
YNG = [(0x16A0, "fe", "f", "long-branch"), (0x16A2, "ur", "u", "long-branch"), (0x16A6, "thurs", "th", "long-branch"), (0x16AC, "oss", "o/a", "long-branch"), (0x16B1, "reid", "r", "long-branch"),
       (0x16B4, "kaun", "k", "long-branch"), (0x16BC, "hagall", "h", "long-branch"), (0x16BE, "naud", "n", "long-branch"), (0x16C1, "is", "i", "long-branch"), (0x16C5, "ar", "a", "long-branch"),
       (0x16CB, "sol", "s", "long-branch"), (0x16CF, "tyr", "t", "long-branch"), (0x16D2, "bjarkan", "b", "long-branch"), (0x16D8, "madr", "m", "long-branch"), (0x16DA, "logr", "l", "long-branch"),
       (0x16E6, "yr", "R", "long-branch"),
       (0x16AD, "oss", "o/a", "short-twig"), (0x16BD, "hagall", "h", "short-twig"), (0x16BF, "naud", "n", "short-twig"), (0x16C6, "ar", "a", "short-twig"), (0x16CC, "sol", "s", "short-twig"),
       (0x16D0, "tyr", "t", "short-twig"), (0x16D3, "bjarkan", "b", "short-twig"), (0x16D9, "madr", "m", "short-twig"), (0x16E7, "yr", "R", "short-twig")]
for cp, rn, snd, var in YNG:
    fn, svg = glyph_svg(cp, ["NotoSansRunic-Regular.ttf"])
    add_item("runes", f"younger_{var.split('-')[0]}_{rn}", f"Younger Futhark {var} {rn}", f"sound /{snd}/; Old Norse rune name '{rn}'", svg, D("c. 800-1100 CE and later (Younger Futhark)", 800, 1100), "Scandinavia", S_RUN["younger"], FLIC[fn],
             f"font {fn}, {U(cp)}", "yes", "Variant shown is the Unicode-distinct long-branch or short-twig form; shared shapes (fe, ur, thurs) appear only once.")
FTH = [(0x16A0, "feoh", "f"), (0x16A2, "ur", "u"), (0x16A6, "thorn", "th"), (0x16A9, "os", "o"), (0x16B1, "rad", "r"), (0x16B3, "cen", "c/k"), (0x16B7, "gyfu", "g"), (0x16B9, "wynn", "w"),
       (0x16BB, "haegl", "h"), (0x16BE, "nyd", "n"), (0x16C1, "is", "i"), (0x16C4, "ger", "j"), (0x16C7, "eoh", "eo/ï"), (0x16C8, "peorth", "p"), (0x16C9, "eolhx", "x"), (0x16CB, "sigel", "s"),
       (0x16CF, "tir", "t"), (0x16D2, "beorc", "b"), (0x16D6, "eh", "e"), (0x16D7, "mann", "m"), (0x16DA, "lagu", "l"), (0x16DD, "ing", "ng"), (0x16DE, "daeg", "d"), (0x16DF, "ethel", "oe"),
       (0x16AA, "ac", "a"), (0x16AB, "aesc", "ae"), (0x16A3, "yr", "y"), (0x16E0, "ear", "ea"), (0x16E1, "ior", "io"), (0x16E2, "cweorth", "cw"), (0x16E3, "calc", "k"), (0x16E4, "cealc", "k"),
       (0x16E5, "stan", "st"), (0x16B8, "gar", "g")]
for cp, rn, snd in FTH:
    fn, svg = glyph_svg(cp, ["NotoSansRunic-Regular.ttf"])
    add_item("runes", f"futhorc_{rn}", f"Anglo-Saxon futhorc {rn}", f"sound /{snd}/; Old English rune name '{rn}'", svg, D("5th-11th c. (Anglo-Saxon futhorc)", 450, 1100), "Anglo-Saxon England, Frisia", S_RUN["futhorc"], FLIC[fn],
             f"font {fn}, {U(cp)}", "yes", "Some letters (stan, gar, calc, cealc, cweorth) are attested late or rarely.")
for cp, rn, snd in [(0x16F4, "franks_casket_os", "o"), (0x16F5, "franks_casket_is", "i"), (0x16F6, "franks_casket_eh", "e"), (0x16F7, "franks_casket_ac", "a"), (0x16F8, "franks_casket_aesc", "ae")]:
    fn, svg = glyph_svg(cp, ["NotoSansRunic-Regular.ttf"])
    add_item("runes", f"futhorc_{rn}", f"Franks Casket form {rn.split('_', 2)[2]}", f"sound /{snd}/; special forms on the Franks Casket (Northumbria, c. 700 CE)", svg, D("c. 700 CE", 700, 750), "Northumbria", S_RUN["futhorc"], FLIC[fn],
             f"font {fn}, {U(cp)}", "yes", "")
MED = [(0x16C0, "dotted_n"), (0x16D4, "dotted_p"), (0x16DB, "dotted_l"), (0x16D5, "open_p"), (0x16C2, "e"), (0x16CD, "c"), (0x16CE, "z"), (0x16D1, "d"), (0x16B5, "g"), (0x16E9, "q"), (0x16EA, "x"),
       (0x16E8, "icelandic_yr"), (0x16EE, "arlaug"), (0x16EF, "tvimadur"), (0x16F0, "belgthor")]
for cp, rn in MED:
    fn, svg = glyph_svg(cp, ["NotoSansRunic-Regular.ttf"])
    cal = cp in (0x16EE, 0x16EF, 0x16F0)
    add_item("runes", f"medieval_{rn}", f"Medieval rune {rn}", ("runic calendar golden-number symbol (Unicode name %s)" % unicodedata.name(chr(cp)).split()[1]) if cal else f"medieval extension for /{rn.split('_')[-1]}/ (Unicode: {unicodedata.name(chr(cp)).title()})", svg,
             D("c. 1100-1500 (medieval runes; calendar symbols c. 13th-15th c.)", 1100, 1500), "Scandinavia", S_RUN["medieval"], FLIC[fn], f"font {fn}, {U(cp)}", "partly",
             "Per-sign attestation not checked; Q/X are Latin-letter equivalents, some entries may be post-1450 or editorial.")

# ---------------------------------------------------------------- write PNGs + indexes
def png(svg, out):
    subprocess.run(["magick", "-background", "none", "-density", "96", str(svg), "-resize", "128x128", str(out)], check=True, stderr=subprocess.DEVNULL)

for s in SYSTEMS.values():
    for it in s["items"]: png(OUT / it["svg"], OUT / it["png"])
    cnt = {"yes": 0, "likely": 0, "partly": 0, "unverified": 0, "no": 0}
    for it in s["items"]: cnt[it["pre1450"]] += 1
    s["n_signs"] = len(s["items"]); s["pre1450_counts"] = cnt
    (OUT / s["id"] / "index.json").write_text(json.dumps(s, ensure_ascii=False, indent=1))
SKIPPED = [
 dict(id="masons_marks", reason="no clearly public-domain, dated, machine-fetchable sign sheet found; Wikimedia API was rate-limited at build; candidates (Rziha 1883 Studien ueber Steinmetz-Zeichen, Wikimedia 'Steinmetzzeichen' files) need licence check and manual vectorising"),
 dict(id="charakteres", reason="no Unicode encoding; sources are manuscript images (Picatrix Latin 1256 and Arabic; Key of Solomon MSS 14th-17th c.; Agrippa 1533 is later). Mathers 1888 plates (Wikimedia, public domain) are whole pentacles of 16th-17th c. MSS, not a sign inventory. Not vectorised."),
 dict(id="cipher_alphabets", reason="Meister 1902 plates (and Cappelli's plates) are scans needing manual vectorising; no Unicode encoding. Candidate pre-1450 targets: Gabriele de Lavinde nomenclator (1379), Simeone de Crema (Mantua, 1401). Not done."),
 dict(id="tironian_notes_full", reason="only the Unicode-encoded et sign is included; the dictionary notes exist only as MS images"),
 dict(id="merchants_marks", reason="belongs to issue #181 (Hudd); not part of this task"),
 dict(id="numeral_systems_other", reason="the other 57 data27 numeral systems stay in data27/ (PNG only); only Cistercian was re-emitted as SVG here")]
allidx = dict(meta=dict(issue=183, built_by="scripts32/320_build_symbology.py", em_box=CHK, note="Data only. No Voynich matching. pre1450 values: yes / likely / partly / unverified; 'unverified' means NOT shown to be pre-1450, not that it is post-1450."),
              systems=[{k: v for k, v in s.items() if k != "items"} for s in SYSTEMS.values()], skipped=SKIPPED)
(OUT / "index.json").write_text(json.dumps(allidx, ensure_ascii=False, indent=1))
sets = [dict(set_id=s["id"], name=s["name"], items=[dict(id=i["id"], name=i["name"], svg_path=i["svg"], meaning=i["meaning"], date=i["date"]["text"] + f" [pre1450: {i['pre1450']}]",
        source=i["sources"][0]) for i in s["items"]]) for s in SYSTEMS.values()]
(OUT / "symbollab_sets.json").write_text(json.dumps(sets, ensure_ascii=False, indent=1))
for s in SYSTEMS.values(): print(s["id"], s["n_signs"], s["pre1450_counts"])
