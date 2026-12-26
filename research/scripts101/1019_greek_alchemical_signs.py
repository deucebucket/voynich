#!/usr/bin/env python3
"""Round 101: Greek (Byzantine) alchemical signs, Marcianus gr. 299 sign list, via Berthelot 1887 Plate I.

Input: the Internet Archive scan collectiondesanc01bert.pdf (Berthelot & Ruelle, Collection des anciens
alchimistes grecs, Introduction, Paris 1887). PDF page 138 = printed p. 104 = Figure 3 = Planche I
(photogravure of Marcianus gr. 299, fol. 6). The glosses are on printed pp. 105-106 (PDF 139-140).

Usage: python3 1019_greek_alchemical_signs.py PATH/TO/collectiondesanc01bert.pdf WORKDIR
Writes data101/greek_alchemical_signs/{svg/,crops/,index.json,symbollab_set.json,contact.png,README.md}.
potrace is not installed here, so outlines are OpenCV contours (as in 1018_build_cipher_set.py).
"""
import json, subprocess, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "data101" / "greek_alchemical_signs"
PDF_PAGE = 138
DPI = 400
THR = 165
BAND = 48

# row centre y (400 dpi render), from the horizontal ink profile of the Greek text column
LROWS = [978,1069,1158,1252,1347,1442,1529,1623,1717,1816,1902,1995,2087,2181,2277,2376,2459,2550,2647,2736,2829,2921,3018,3112,3203,3295]
RLINES = list(range(1, 8)) + list(range(10, 28))
RROWS = [967,1057,1152,1251,1338,1430,1526] + [1763,1854,1943,2031,2123,2212,2304,2394,2486,2573,2666,2763,2851,2942,3030,3119,3213,3301]
LZONE, RZONE = (700, 846), (1548, 1672)
# second signs printed at the right end of a row: (x0, y0, x1, y1) in render pixels
EXTRAS = {"L03x": (1390,1085,1495,1195), "L05x": (1415,1295,1500,1370), "L12x": (1485,1925,1545,2010),
          "L14x": (1458,2150,1502,2210), "L21x": (1450,2800,1525,2880), "R14x": (2395,2065,2465,2145)}

# (key, greek gloss as printed by Berthelot, Berthelot's French, builder's English, group, hand note)
# hand note: None = same hand as list; 'later' = Berthelot says a later hand; 'old' = "ancienne ecriture"; 'unstated'
L = {
 1:("χρυσός","Or","gold","gold"), 2:("χρυσοῦ ῥίνημα","Limaille d'or","gold filings","gold"),
 3:("χρυσοῦ πέταλα","Feuilles d'or","gold leaf","gold"), 4:("χρυσὸς κεκαυμένος","Or calciné (fondu)","calcined (burnt) gold","gold"),
 5:("χρυσήλεκτρον","Electrum","gold-silver alloy (electrum)","gold"), 6:("χρυσόκολλα","Soudure d'or","gold solder","gold"),
 7:("μάλαγμα χρυσοῦ","Mélange d'or","mixture (malagma) of gold","gold"),
 8:("ἄργυρος","Argent","silver","silver"), 9:("ἀργύρου γῆ","Terre d'argent","silver earth (ore)","silver"),
 10:("ἀργύρου ῥίνημα","Limaille d'argent","silver filings","silver"), 11:("ἀργύρου πέταλα","Feuilles d'argent","silver leaf","silver"),
 12:("ἀργυροχρυσόκολλα","Soudure d'or et d'argent","gold-and-silver solder","silver"),
 13:("ἄργυρος κεκαυμένος","Argent calciné (fondu)","calcined (burnt) silver","silver"),
 14:("χαλκὸς κύπριος","Cuivre de Chypre","Cyprian copper","copper"), 15:("χαλκοῦ γῆ","Terre de cuivre (minerai)","copper earth (ore)","copper"),
 16:("χαλκοῦ ῥίνημα","Limaille de cuivre","copper filings","copper"), 17:("χαλκοῦ πέταλα","Feuilles de cuivre","copper leaf","copper"),
 18:("χαλκὸς κεκαυμένος","Cuivre calciné (oxydé)","calcined (oxidised) copper","copper"), 19:("ἰὸς χαλκοῦ","Rouille de cuivre","copper rust (verdigris)","copper"),
 20:("ὀρείχαλκος","Orichalque","orichalcum (brass-like alloy)","copper"),
 21:("σίδηρος","Fer","iron","iron"), 22:("σιδήρου γῆ","Terre de fer (minerai)","iron earth (ore)","iron"),
 23:("σιδήρου ῥίνημα","Limaille de fer","iron filings","iron"), 24:("σιδήρου πέταλον","Feuille de fer","iron leaf (sheet)","iron"),
 25:("σιδήρου ἰός","Rouille de fer","iron rust","iron"), 26:("μόλιβδος","Plomb","lead","lead"),
}
R = {
 1:("Ἥλιος χρυσός","Soleil, or","Sun, gold","planet"), 2:("Σελήνη ἄργυρος","Lune, argent","Moon, silver","planet"),
 3:("Κρόνος φαίνων μόλιβδος","Saturne brillant, plomb","Kronos (Saturn) the shining, lead","planet"),
 4:("Ζεὺς φαέθων ἤλεκτρος","Jupiter resplendissant, électrum","Zeus (Jupiter) the radiant, electrum","planet"),
 5:("Ἄρης πυρόεις σίδηρος","Mars enflammé, fer","Ares (Mars) the fiery, iron","planet"),
 6:("Ἀφροδίτη φωσφόρος χαλκός","Vénus lumineuse, cuivre","Aphrodite (Venus) the light-bringer, copper","planet"),
 7:("Ἑρμῆς στίλβων κασσίτερος","Mercure brillant, étain","Hermes (Mercury) the gleaming, tin","planet"),
 10:("μολίβδου γῆ","Terre de plomb (minerai)","lead earth (ore)","lead"), 11:("μολιβδόχαλκος","Molibdochalque","lead-copper (molybdochalkos)","lead"),
 12:("μολίβδου ῥίνημα","Limaille de plomb","lead filings","lead"), 13:("μόλιβδος κεκαυμένος","Plomb calciné","calcined (burnt) lead","lead"),
 14:("κασσίτερος","Étain","tin","tin"), 15:("κασσιτέρου γῆ","Terre d'étain (minerai)","tin earth (ore)","tin"),
 16:("κασσιτέρου ῥίνημα","Limaille d'étain","tin filings","tin"), 17:("κασσιτέρου πέταλα","Feuilles d'étain","tin leaf","tin"),
 18:("κασσίτερος κεκαυμένος","Étain calciné","calcined (burnt) tin","tin"), 19:("ὑδράργυρος","Mercure","quicksilver (mercury)","mercury"),
 20:("νεφέλη","Brouillard (vapeur condensée)","cloud (condensed vapour)","substance"),
 21:("λευκὴν πηγεῖσαν","Concrétion (coagulum) blanche","white concretion (coagulum)","substance"),
 22:("ξανθὴν πηγεῖσαν","Concrétion jaune","yellow concretion","substance"),
 23:("λιθάργυρος","Litharge","litharge (lead oxide)","substance"),
 24:("θεῖον ἄπυρον","Soufre apyre, n'ayant pas subi l'action du feu","sulphur not exposed to fire","substance"),
 25:("θεῖον","Soufre. — Matières sulfureuses","sulphur; sulphurous matter","substance"),
 26:("θεῖον ἄθικτον","Soufre natif","native (untouched) sulphur","substance"),
 27:("ἀφροσέληνον","Sélénite","selenite (aphroselenon)","substance"),
}
# hand notes for second signs, from Berthelot's French glosses (pp. 105-106)
EXTRA_INFO = {
 "L03x": ("χρυσοῦ πέταλα","Feuilles d'or — avec second signe à droite, d'une écriture plus récente","gold leaf (second sign, later hand per Berthelot)","gold","later"),
 "L05x": ("χρυσήλεκτρον","Electrum — avec 2e signe plus récent","electrum (second sign, later per Berthelot)","gold","later"),
 "L12x": ("ἀργυροχρυσόκολλα","Soudure d'or et d'argent — avec second signe récent","gold-and-silver solder (second sign, recent per Berthelot)","silver","later"),
 "L14x": ("χαλκὸς κύπριος","Cuivre de Chypre — avec second signe d'une ancienne écriture","Cyprian copper (second sign, 'old script' per Berthelot)","copper","old"),
 "L21x": ("σίδηρος ἄλλως","Fer. — Ἄλλως, autre signe","iron, 'otherwise' (another sign)","iron","unstated"),
 "R14x": ("κασσίτερος ἄλλο","Étain. — Ἄλλο, autre signe","tin, 'another' (another sign)","tin","unstated"),
}

CITE = ("Marcellin Berthelot and Ch.-Em. Ruelle, Collection des anciens alchimistes grecs, vol. 1: Introduction (Paris: G. Steinheil, 1887), "
        "'Signes alchimiques', Planche I = Figure 3, p. 104 (photogravure 'd'après le manuscrit de Saint-Marc, fol. 6'), glosses pp. 105-106; "
        "reproduces the sign list of Venice, Biblioteca Marciana, Marcianus graecus Z. 299 (coll. 584), fol. 6")
URL = "https://archive.org/details/collectiondesanc01bert"
DATE_SRC = ("Michèle Mertens, 'Graeco-Egyptian Alchemy in Byzantium' (orbi.uliege.be/handle/2268/14188): Marcianus gr. 299 'according to its handwriting, "
            "probably dates from the end of the tenth or the beginning of the eleventh century'; Berthelot 1887 p. 93 'fin du Xe ou commencement du XIe siècle'; "
            "Martelli 2021 (Asiatische Studien 75.2) 'late tenth century'")
LICENCE = ("public domain: Berthelot (d. 1907) and Ruelle (d. 1912), published 1887; the archive.org scan adds no rights; "
           "the Marcianus manuscript is a 10th/11th-c. work; tracing CC0")


def render(pdf, work):
    work.mkdir(parents=True, exist_ok=True)
    stem = work / "pl1"
    subprocess.run(["nice", "-n", "10", "pdftoppm", "-f", str(PDF_PAGE), "-l", str(PDF_PAGE), "-r", str(DPI), "-gray", str(pdf), str(stem)], check=True)
    f = next(work.glob("pl1-*.pgm"))
    return cv2.imread(str(f), 0)


def sign_mask(b, x0, y0, x1, y1, yc=None):
    sub = np.zeros_like(b); sub[y0:y1, x0:x1] = b[y0:y1, x0:x1]
    d = cv2.dilate(sub, np.ones((5, 5), np.uint8))[y0:y1, x0:x1]
    n, lab, st, _ = cv2.connectedComponentsWithStats(d)
    comps = [i for i in range(1, n) if st[i][4] >= 60]
    if not comps:
        return None
    big = max(comps, key=lambda i: st[i][4])
    keep = []
    for i in comps:
        x, y, w, h, a = st[i]
        touches_edge = (y == 0 or y + h >= (y1 - y0))
        has_centre = yc is None or (y + y0 <= yc <= y + y0 + h)
        if i != big and touches_edge and not has_centre:
            continue  # tail of a neighbouring row
        if i != big and a < 0.06 * st[big][4]:
            bx, by, bw, bh = st[big][:4]
            if not (bx - 30 <= x <= bx + bw + 30 and by - 50 <= y <= by + bh + 40):
                continue
        keep.append(i)
    m = np.zeros_like(b)
    sel = np.isin(lab, keep).astype(np.uint8)
    m[y0:y1, x0:x1] = sel & b[y0:y1, x0:x1]
    return m


def polygons(mask):
    cs, hier = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    return [cv2.approxPolyDP(c, 0.3, True)[:, 0, :] for c in cs if len(c) >= 3]


def raster(polys, w, h):
    acc = np.zeros((h, w), np.uint8)
    for p in polys:
        im = Image.new("1", (w, h), 0); ImageDraw.Draw(im).polygon([tuple(map(int, q)) for q in p], fill=1)
        acc ^= np.array(im, np.uint8)
    return acc


def main():
    pdf, work = Path(sys.argv[1]), Path(sys.argv[2])
    gray = render(pdf, work)
    b = (gray < THR).astype(np.uint8)
    (OUT / "svg").mkdir(parents=True, exist_ok=True); (OUT / "crops").mkdir(exist_ok=True)
    items, masks = [], {}
    keys = [(f"L{i:02d}", "L", LROWS[i-1], LZONE, i) for i in range(1, 27)]
    keys += [(f"R{ln:02d}", "R", y, RZONE, ln) for ln, y in zip(RLINES, RROWS)]
    for k, col, y, (x0, x1), ln in keys:
        if k == 'R12': x0 = 1566  # keep out of the neighbouring L12x second sign
        bd = 60 if k == 'R20' else BAND  # R20 carries a small epsilon above the N
        masks[k] = sign_mask(b, x0, y-bd, x1, y+bd, y)
    for k, (x0, y0, x1, y1) in EXTRAS.items():
        masks[k] = sign_mask(b, x0, y0, x1, y1)
    ious = []
    for k, m in masks.items():
        ys, xs = np.nonzero(m); pad = 4
        x, y, X, Y = xs.min()-pad, ys.min()-pad, xs.max()+1+pad, ys.max()+1+pad
        crop = m[y:Y, x:X]; w, h = crop.shape[1], crop.shape[0]
        sid = f"marc299.pl1.{k.lower()}"
        cv2.imwrite(str(OUT / "crops" / f"{sid}.png"), np.where(crop > 0, 0, 255).astype(np.uint8))
        ps = polygons(crop)
        d = "".join("M" + "L".join(f"{int(a)},{int(c)}" for a, c in p) + "Z" for p in ps)
        (OUT / "svg" / f"{sid}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><path fill="#000" fill-rule="evenodd" d="{d}"/></svg>')
        r = raster(ps, w, h); inter = int((r & crop).sum()); uni = int((r | crop).sum()); ious.append(inter / uni)
        extra = k.endswith("x")
        col, ln = k[0], int(k[1:3])
        if extra:
            g, fr, en, grp, hand = EXTRA_INFO[k]
        else:
            g, fr, en, grp = (L if col == "L" else R)[ln]; hand = None
        if col == "L":
            folio = "f. 6 (left column of Planche I)"; place = f"left column, line {ln}"
        elif ln <= 7:
            folio = "f. 6r (planet list, right column of Planche I)"; place = f"right column, line {ln}"
        else:
            folio = "f. 6v (right column, lines 10-27: 'le commencement du verso de la feuille 6', Berthelot p. 106)"; place = f"right column, line {ln}"
        if extra:
            place += ", second sign at right end of the row"
        flags = ["reproduction_1887_not_manuscript_image", "greek_transcribed_from_typeset_plate"]
        if hand in ("later", "old"):
            ds = de = None; conf = "none"; pre = "unknown"
            basis = ("no date: Berthelot's gloss says this second sign is " + ("'d'une écriture plus récente' (later hand)" if hand == "later" else "'d'une ancienne écriture' (an old script, undated)") +
                     "; it is not dated to the manuscript's hand")
            flags.append("second_sign_hand_differs_per_Berthelot")
        else:
            ds, de = 975, 1025; conf = "medium" if hand is None else "low"; pre = "yes"
            basis = ("palaeographic date of the codex (end of the 10th or beginning of the 11th century, by handwriting), applied to the sign list of f. 6; "
                     "not a colophon date" + ("" if hand is None else "; Berthelot does not say which hand wrote this second sign"))
        items.append({
            "id": sid,
            "name": f"Marcianus gr. 299 sign list, {place}: {en}",
            "svg_path": f"svg/{sid}.svg",
            "meaning": f"{g} [Greek as printed by Berthelot 1887]; Berthelot's French: {fr}; English (builder's translation, not a source): {en}",
            "date": "late 10th - early 11th century (codex); reproduced 1887",
            "source": URL,
            "citation": f"{CITE}; {place}; PDF page {PDF_PAGE} of archive.org collectiondesanc01bert",
            "url": URL, "date_start": ds, "date_end": de, "date_basis": basis, "date_confidence": conf, "date_source": DATE_SRC,
            "pre1450": pre, "licence": LICENCE,
            "produced": ("traced by agent from scan: OpenCV contour of the sign on Berthelot's 1887 Planche I (400 dpi render of the archive.org scan, "
                         "threshold 165); the plate is an 1887 photogravure of the manuscript, so the outline is the plate's, not the 10th/11th-c. ink; potrace not available"),
            "verified": True,
            "verified_note": ("outline checked by eye against the plate render (contact sheet, row by row); SVG refilled vs crop mask IoU %.3f. "
                              "Source is the 1887 plate: fidelity of the plate to the manuscript was not checked (no open manuscript image found)" % ious[-1]),
            "meaning_source": "Berthelot 1887 pp. 105-106 (Greek and French gloss of Planche I); English is the builder's",
            "gloss_greek": g, "gloss_french": fr, "gloss_english_builder": en, "folio": folio, "plate_line": ln,
            "tags": ["greek-alchemy", "marcianus-gr-299", grp, "byzantine"], "flags": flags,
        })
    # contact sheet
    tiles = []
    for it in items:
        c = cv2.imread(str(OUT / "crops" / f"{it['id']}.png"), 0)
        s = min(1.0, 96 / c.shape[0], 96 / c.shape[1]); c = cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        t = np.full((130, 110), 255, np.uint8); t[2:2+c.shape[0], 2:2+c.shape[1]] = c
        cv2.putText(t, it["id"].split(".")[-1].upper(), (3, 112), cv2.FONT_HERSHEY_SIMPLEX, 0.42, 0, 1)
        cv2.putText(t, it["gloss_english_builder"][:16], (3, 125), cv2.FONT_HERSHEY_SIMPLEX, 0.32, 80, 1)
        cv2.rectangle(t, (0, 0), (109, 129), 190, 1); tiles.append(t)
    cols = 10; rws = (len(tiles) + cols - 1) // cols
    S = np.full((rws * 130, cols * 110), 255, np.uint8)
    for i, t in enumerate(tiles):
        S[(i//cols)*130:(i//cols+1)*130, (i%cols)*110:(i%cols+1)*110] = t
    cv2.imwrite(str(OUT / "contact.png"), S)
    (OUT / "symbollab_set.json").write_text(json.dumps({
        "set_id": "greek_alchemical_signs", "name": "Greek alchemical signs, Marcianus gr. 299 (late 10th-early 11th c.), via Berthelot 1887",
        "description": ("Signs of the Greek alchemical sign list (planet/metal signs, filings, leaf, calcined, earth, rust, solders, sulphur and other substances) "
                        "of Venice, Marciana, Marcianus graecus Z. 299 fol. 6, as reproduced on Planche I of Berthelot's 1887 Introduction, with the Greek labels written beside them. "
                        "Data only: no comparison with any other script. English glosses are the builder's translation of Berthelot's French."),
        "items": items}, ensure_ascii=False, indent=1))
    (OUT / "index.json").write_text(json.dumps({"set_id": "greek_alchemical_signs", "count": len(items), "verified": all(i["verified"] for i in items),
        "pre1450_yes": sum(i["pre1450"] == "yes" for i in items), "pre1450_unknown": sum(i["pre1450"] == "unknown" for i in items),
        "svg_mask_iou_min": round(min(ious), 4), "svg_mask_iou_median": round(float(np.median(ious)), 4),
        "ids": [i["id"] for i in items]}, indent=1))
    print(len(items), "signs; min IoU", min(ious))


if __name__ == "__main__":
    main()
