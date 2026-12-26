#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 45, step 0: build the new reference sets (data only, no Voynich matching).

Sets written to data45/<set>/svg/<id>.svg (1000x1000 box, glyph fitted to 800, same convention as data32), data45/<set>/index.json,
data45/index.json and data45/symbollab_sets.json (new sets only; svg_path relative to data45/).  The Symbol Lab file data32/symbollab_sets.json
is extended by 451_merge_symbollab.py.
  gothic_textura_fonts      UnifrakturMaguntia, Texturina, Grenze Gotisch (OFL; Google Fonts)
  gothic_fraktur_fonts      Pirata One, UnifrakturCook, Fruktur (OFL; Google Fonts)
  cappelli_abbrev_signs     hand-drawn abbreviation signs cut from Cappelli, Lexicon abbreviaturarum (Leipzig, J. J. Weber, 1901), introduction pp. XXVI-XXXVI
  neumes_square_greciliae   Greciliae (Caeciliae adaptation, Gregorio 6.2.0, OFL): square-notation neume shapes
  neumes_adiastematic       Gregorio gregall (St Gall, Einsiedeln) + grelaon (Laon) neumes (OFL)
  freemasonic_later         pigpen cipher (26) + square-and-compasses, drawn by the builder; 17th-18th c., LABELLED LATER
Network: fonts and Cappelli page images are fetched once into data45/_cache (not committed).
"""
import json, os, re, subprocess, sys, tarfile, time, urllib.request, urllib.parse
from pathlib import Path
import numpy as np, cv2
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib45 import BASE, D45, mask_to_path, svg_wrap

CACHE = D45 / "_cache"; CACHE.mkdir(parents=True, exist_ok=True)
UA = "research-symbol-library/1.0 (low volume)"

def fetch(url, dest, sleep=1.0):
    dest = Path(dest)
    if dest.exists() and dest.stat().st_size > 0: return dest
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r: dest.write_bytes(r.read())
    time.sleep(sleep); return dest

sets = {}      # set_id -> dict(name, description, items=[...])

def add_item(sid, iid, svg, **kw):
    d = D45 / sid / "svg"; d.mkdir(parents=True, exist_ok=True)
    (d / (iid + ".svg")).write_text(svg)
    sets[sid]["items"].append(dict(id=sid + "." + iid, svg_path="%s/svg/%s.svg" % (sid, iid), **kw))

def glyph_svg(font, gname):
    gs = font.getGlyphSet(); bp = BoundsPen(gs); gs[gname].draw(bp)
    if bp.bounds is None: return None
    x0, y0, x1, y1 = bp.bounds; w, h = x1 - x0, y1 - y0
    if w <= 0 or h <= 0: return None
    s = 800 / max(w, h); tx = 500 - (x0 + w / 2) * s; ty = 500 + (y0 + h / 2) * s
    sp = SVGPathPen(gs, ntos=lambda v: "%.1f" % v); gs[gname].draw(TransformPen(sp, (s, 0, 0, -s, tx, ty)))
    return svg_wrap(sp.getCommands(), fill_rule="nonzero")

# ---------------------------------------------------------------- A. Gothic fonts
GF = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FONTS = {  # id: (set, url path, display, lineage note)
 "unifrakturmaguntia": ("gothic_textura_fonts", "unifrakturmaguntia/UnifrakturMaguntia-Book.ttf", "UnifrakturMaguntia", "after the Gutenberg Bible textura (Mainz, c.1455)"),
 "texturina": ("gothic_textura_fonts", "texturina/Texturina%5Bopsz%2Cwght%5D.ttf", "Texturina", "textura-style text face (default instance)"),
 "grenzegotisch": ("gothic_textura_fonts", "grenzegotisch/GrenzeGotisch%5Bwght%5D.ttf", "Grenze Gotisch", "Gothic display face (default instance)"),
 "pirataone": ("gothic_fraktur_fonts", "pirataone/PirataOne-Regular.ttf", "Pirata One", "blackletter display face"),
 "unifrakturcook": ("gothic_fraktur_fonts", "unifrakturcook/UnifrakturCook-Bold.ttf", "UnifrakturCook", "Fraktur (16th c. type tradition)"),
 "fruktur": ("gothic_fraktur_fonts", "fruktur/Fruktur-Regular.ttf", "Fruktur", "Fraktur-style display face"),
}
CHARS = list("abcdefghijklmnopqrstuvwxyz") + ["ſ"] + list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
def build_gothic():
    for sid, nm, desc in [("gothic_textura_fonts", "Gothic textura-style typefaces, Latin letters", "Letters a-z, long s, A-Z from three OFL typefaces in the textura/textualis style."),
                          ("gothic_fraktur_fonts", "Gothic Fraktur/blackletter typefaces, Latin letters", "Letters a-z, long s, A-Z from three OFL blackletter typefaces (Fraktur family).")]:
        sets[sid] = dict(name=nm, description=desc + " Modern digital typefaces modelled on Gothic book hands: NOT facsimiles of pre-1450 letters; Fraktur forms are 16th c. and later. No cursiva or bastarda face is included (none found with a free licence).", items=[])
    for fid, (sid, path, disp, note) in FONTS.items():
        f = fetch(GF + path, CACHE / (fid + ".ttf")); fetch(GF + path.split("/")[0] + "/OFL.txt", CACHE / (fid + "_OFL.txt"), 0.3)
        font = TTFont(f); cmap = font.getBestCmap()
        for ch in CHARS:
            gn = cmap.get(ord(ch))
            if not gn: continue
            svg = glyph_svg(font, gn)
            if svg is None: continue
            cp = "u%04X" % ord(ch)
            add_item(sid, "%s.%s" % (fid, cp), svg, name="%s %s" % (disp, ch), meaning=ch,
                     date="typeface design 21st c.; letterform tradition: %s [pre1450: partly]" % note,
                     source="https://github.com/google/fonts/tree/main/ofl/" + path.split("/")[0] + " (SIL OFL 1.1)",
                     font=disp, pre1450="partly", licence="SIL OFL 1.1 (font); builder outline rendering")

# ---------------------------------------------------------------- B. Cappelli
CAP_ID = "lexiconabbreviat00capp"
PAGES = {31: "XXVI", 32: "XXVII", 36: "XXXI", 37: "XXXII", 38: "XXXIII", 39: "XXXIV", 40: "XXXV"}
# per page: (max left x of a sign row, y range kept (fractions of H), max component width px)
CAP_RULE = {31: (600, (0.07, 0.62), 170), 32: (600, (0.07, 0.30), 170), 36: (235, (0.07, 0.90), 170), 37: (360, (0.07, 0.90), 170),
            38: (250, (0.07, 0.90), 170), 39: (400, (0.07, 0.87), 170), 40: (300, (0.07, 0.80), 170)}
def build_cappelli():
    sid = "cappelli_abbrev_signs"
    sets[sid] = dict(name="Cappelli abbreviation signs (hand-drawn, Lexicon abbreviaturarum 1901)", description=(
        "Abbreviation signs and their variants as drawn by Adriano Cappelli in the introduction (pp. XXVI-XXXVI) of the Lexicon abbreviaturarum (Leipzig: J. J. Weber, 1901, German-language edition; "
        "public domain; Internet Archive %s). The drawings imitate abbreviation marks of medieval Latin manuscripts, especially Gothic hands of the 14th-15th c. (Cappelli's text); individual drawings are NOT dated "
        "and are Cappelli's 1901 hand, so pre1450 = partly. Cut automatically from page scans, meaning = OCR of the printed gloss (may be wrong)." % CAP_ID), items=[])
    import pytesseract
    crops = []
    for n, rn in PAGES.items():
        f = fetch("https://archive.org/download/%s/page/n%d_w1600.jpg" % (CAP_ID, n), CACHE / ("capp_n%d.jpg" % n))
        im = cv2.imread(str(f), 0); H, W = im.shape
        _, b = cv2.threshold(im, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        maxleft, (ya, yb), maxw = CAP_RULE[n]
        keep = np.zeros_like(b); y0, y1 = int(ya * H), int(yb * H); x0 = int(.05 * W); x1 = int(.40 * W) if n != 32 else int(.40 * W)
        keep[y0:y1, x0:x1] = b[y0:y1, x0:x1]
        dil = cv2.dilate(keep, np.ones((9, 17), np.uint8))
        nc, lab, st, _ = cv2.connectedComponentsWithStats(dil)
        comps = []
        for i in range(1, nc):
            x, y, w, h, a = st[i]
            if x - x0 > maxleft or w > maxw or h > 190 or h < 22: continue
            m = (keep[y:y + h, x:x + w] > 0) & (lab[y:y + h, x:x + w] == i)
            if m.sum() < 220 or h < 28: continue
            cnts, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            hull = cv2.contourArea(cv2.convexHull(np.vstack(cnts)))
            if hull > 0 and m.sum() / hull > 0.80: continue          # solid blobs (rules, black wedges), not pen strokes
            comps.append((y, x, w, h, m))
        comps.sort(key=lambda c: (c[0] // 60, c[1]))
        for k, (y, x, w, h, m) in enumerate(comps):
            # meaning: OCR of the printed gloss to the right of the sign column on the same text line
            ys0, ys1 = max(0, y - 12), min(H, y + h + 12)
            strip = im[ys0:ys1, int(.40 * W):int(.95 * W)]
            try: txt = pytesseract.image_to_string(strip, config="--psm 7").strip().replace("\n", " ")
            except Exception: txt = ""
            txt = re.sub(r"^[=\-— ]+", "", txt)[:50]
            crops.append((n, rn, k, m, txt, (x, y, w, h)))
    EXCL = {'pXXVI_11', 'pXXXI_02', 'pXXXI_03', 'pXXXI_05', 'pXXXI_09', 'pXXXI_10', 'pXXXI_11', 'pXXXII_01', 'pXXXII_02', 'pXXXIV_04', 'pXXXV_07'}  # manual: words, blobs, typeset (checked on contact sheet)
    for n, rn, k, m, txt, box in crops:
        if 'p%s_%02d' % (rn, k) in EXCL: continue
        mm = cv2.dilate(m.astype(np.uint8) * 255, np.ones((2, 2), np.uint8))
        d = mask_to_path(mm, eps=1.2)
        if not d: continue
        add_item(sid, "p%s_%02d" % (rn, k), svg_wrap(d), name="Cappelli p. %s sign %d" % (rn, k), meaning=("OCR gloss: " + txt) if txt else None,
                 date="drawn 1901 after medieval MSS (esp. Gothic, 14th-15th c., per Cappelli); individual forms undated [pre1450: partly]",
                 source="https://archive.org/details/%s (page image n%d, intro p. %s)" % (CAP_ID, n, rn), pre1450="partly", licence="public domain (Cappelli d. 1949; 1901 print)",
                 crop_box_px=list(map(int, box)))

# ---------------------------------------------------------------- C. neumes
GREG = "https://github.com/gregorio-project/gregorio/releases/download/v6.2.0/gregorio-6.2.0.tar.bz2"
def build_neumes():
    tb = fetch(GREG, CACHE / "gregorio-6.2.0.tar.bz2", 0.5)
    outd = CACHE / "greg"; outd.mkdir(exist_ok=True)
    if not (outd / "greciliae.ttf").exists():
        with tarfile.open(tb) as t:
            for m in t.getmembers():
                if m.name.endswith(("fonts/greciliae.ttf", "fonts/gregall.ttf", "fonts/grelaon.ttf", "fonts/fonts_README.md", "COPYING.md")) and m.isfile():
                    m.name = os.path.basename(m.name); t.extract(m, outd)
    sets["neumes_square_greciliae"] = dict(name="Square-notation neume shapes (Greciliae font)", description=(
        "Neume shapes (punctum, virga, podatus, clivis, torculus, porrectus, scandicus, climacus, quilisma, oriscus, liquescents, clefs, custos, divisiones) from the Greciliae font of Gregorio 6.2.0 "
        "(an adaptation of Caeciliae; SIL OFL 1.1). The sign classes are those of square notation (12th c. onward, standard by c.1300-1400); the outlines are a 20th-century engraving font, "
        "so no outline is a facsimile of a pre-1450 manuscript. Gothic (Hufnagel) notation is not covered: no free font found."), items=[])
    sets["neumes_adiastematic"] = dict(name="Adiastematic neumes (St Gall, Einsiedeln, Laon; Gregorio fonts)", description=(
        "Glyphs of the Gregorio fonts gregall (drawn from St Gallen and Einsiedeln manuscripts, 10th-11th c., via e-codices) and grelaon (Laon neumes, 10th c.), SIL OFL 1.1. "
        "Early staffless neumes, older than square notation; included because the project owner asked for Gregorian notation. Only glyphs whose names carry no letter-annotation suffix are kept."), items=[])
    g = TTFont(outd / "greciliae.ttf")
    keep_re = re.compile(r"^(Punctum|Virga|Podatus|Clivis|Torculus|Porrectus|Scandicus|Climacus|Quilisma|Oriscus|Salicus|Pes|Flexus|Pressus|Stropha|Bivirga|Trivirga|Distropha|Tristropha|CClef|FClef|Custos|Divisio|Accentus|Circulus|Auctum|Descendens|Ascendens|Vertical|Flat|Natural|Sharp)")
    n = 0
    for gn in g.getGlyphOrder():
        if not keep_re.match(gn) or re.search(r"(Line|Alt|Hollow|Hole|Dotted|Backing|Change|Two|Three|Four|Five|Long|Medium|Short|Up|Down|Mora|Haec|Quad|Dominican|Paren|Flat|Natural|Sharp|Circulus|Minima|Inimia|Nothing|Debilis|Open|Scopus)", gn): continue
        svg = glyph_svg(g, gn)
        if svg: add_item("neumes_square_greciliae", gn, svg, name=gn, meaning=None, date="sign class: square notation 12th-15th c.; outline: 20th-c. font [pre1450: partly]",
                         source="https://github.com/gregorio-project/gregorio (fonts/greciliae.ttf, v6.2.0, SIL OFL 1.1)", pre1450="partly", licence="SIL OFL 1.1"); n += 1
    for fn, tag, date in [("gregall", "St Gall / Einsiedeln", "c. 900-1100 (manuscript images behind the font: St Gallen and Einsiedeln, e-codices) [pre1450: yes]"),
                          ("grelaon", "Laon", "c. 930-950 (Laon, BM 239) [pre1450: yes]")]:
        f = TTFont(outd / (fn + ".ttf"))
        for gn in f.getGlyphOrder():
            if gn in (".notdef", ".null", "nonmarkingreturn", "space") or re.search(r"(ls|su|sun|pp|Epi|Epr|Ecl|Epo)", gn) or len(gn) > 7: continue
            svg = glyph_svg(f, gn)
            if svg: add_item("neumes_adiastematic", fn + "." + gn, svg, name="%s %s" % (tag, gn), meaning=None, date=date,
                             source="https://github.com/gregorio-project/gregorio (fonts/%s.ttf, v6.2.0, SIL OFL 1.1; fonts_README.md)" % fn, pre1450="yes", licence="SIL OFL 1.1")
    for sid in ("neumes_square_greciliae", "neumes_adiastematic"): print(sid, len(sets[sid]["items"]))

# ---------------------------------------------------------------- D. later Freemasonic
PIG = {}
def build_freemasonic():
    sid = "freemasonic_later"
    sets[sid] = dict(name="Freemasonic and pigpen signs (LATER: 17th-18th c.)", description=(
        "LABELLED LATER SET, not medieval. Pigpen (Freemasons') cipher: documented in print from the 18th c. (earlier Rosicrucian/Masonic use is claimed, not shown here), and the square and compasses as a Masonic emblem "
        "(speculative Freemasonry, 17th-18th c.). Included only because the project owner asked for masonic signs; speculative Freemasonry is not operative medieval masonry. Drawn by the builder from the standard geometry (CC0)."), items=[])
    def sv(body): return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" width="128" height="128"><g fill="none" stroke="#000" stroke-width="70" stroke-linecap="butt" stroke-linejoin="miter">%s</g></svg>' % body
    L, R, T, B, M1, M2 = 200, 800, 200, 800, 400, 600
    def seg(*pts): return '<polyline points="%s"/>' % " ".join("%d,%d" % p for p in pts)
    cell = {  # grid cells: (left?, right?, top?, bottom?) which sides are drawn
        0: [(L, T, L, B), (L, B, R, B), (R, B, R, T)],   # placeholder, replaced below
    }
    def square(l, t, r, b, sides):  # sides subset of 'ltrb'
        out = []
        if 'l' in sides: out.append(seg((l, t), (l, b)))
        if 'r' in sides: out.append(seg((r, t), (r, b)))
        if 't' in sides: out.append(seg((l, t), (r, t)))
        if 'b' in sides: out.append(seg((l, b), (r, b)))
        return "".join(out)
    dot = '<circle cx="500" cy="500" r="65" fill="#000" stroke="none"/>'
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    # grid 1 (A-I, no dot) and grid 2 (J-R, dot): the # lattice cells, left-to-right top-to-bottom
    grid_sides = ["rb", "lrb", "lb", "trb", "ltrb", "ltb", "tr", "ltr", "lt"]
    cells = []
    for i, s in enumerate(grid_sides): cells.append((letters[i], square(250, 250, 750, 750, s), ""))
    for i, s in enumerate(grid_sides): cells.append((letters[9 + i], square(250, 250, 750, 750, s), dot))
    # X-shaped: S T U V (no dot), W X Y Z (dot): angle shapes
    ang = {"top": [(150, 150), (500, 850), (850, 150)], "left": [(850, 150), (150, 500), (850, 850)], "right": [(150, 150), (850, 500), (150, 850)], "bottom": [(150, 850), (500, 150), (850, 850)]}
    order = ["top", "left", "right", "bottom"]
    for i, k in enumerate(order): cells.append((letters[18 + i], seg(*ang[k]), ""))
    for i, k in enumerate(order): cells.append((letters[22 + i], seg(*ang[k]), '<circle cx="%d" cy="%d" r="65" fill="#000" stroke="none"/>' % ({"top": (500, 330), "left": (620, 500), "right": (380, 500), "bottom": (500, 650)}[k])))
    for ch, body, extra in cells:
        add_item(sid, "pigpen_" + ch, sv(body + extra), name="Pigpen cipher %s" % ch, meaning=ch, date="18th c. (pigpen in print); [pre1450: no]",
                 source="standard pigpen geometry; https://en.wikipedia.org/wiki/Pigpen_cipher (secondary)", pre1450="no", licence="CC0 (builder drawing)")
    sc = sv('<polyline points="500,150 250,820"/><polyline points="500,150 750,820"/><polyline points="300,520 700,520" stroke-width="45"/>') \
        .replace("</g></svg>", '<polyline points="150,880 150,300 700,880" stroke-width="45"/></g></svg>')
    add_item(sid, "square_compasses", sc, name="Square and compasses (schematic)", meaning="Masonic emblem", date="speculative Freemasonry, 17th-18th c. [pre1450: no]",
             source="https://en.wikipedia.org/wiki/Square_and_Compasses (secondary); schematic redraw", pre1450="no", licence="CC0 (builder drawing)")

def main():
    build_gothic(); build_cappelli(); build_neumes(); build_freemasonic()
    index = {}
    for sid, s in sets.items():
        json.dump(s["items"], open(D45 / sid / "index.json", "w"), indent=1, ensure_ascii=False)
        index[sid] = dict(name=s["name"], n=len(s["items"]), pre1450={k: sum(1 for i in s["items"] if i["pre1450"] == k) for k in ("yes", "likely", "partly", "unverified", "no")})
        print(sid, len(s["items"]))
    json.dump(index, open(D45 / "index.json", "w"), indent=1)
    lab = [dict(set_id=sid, name=s["name"], description=s["description"],
                items=[dict(id=i["id"], name=i["name"], svg_path=i["svg_path"], meaning=i.get("meaning"), date=i["date"], source=i["source"]) for i in s["items"]]) for sid, s in sets.items()]
    json.dump(lab, open(D45 / "symbollab_sets.json", "w"), indent=1, ensure_ascii=False)

if __name__ == "__main__":
    main()
