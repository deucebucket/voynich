#!/usr/bin/env python3
"""Round 101: build data101/cipher_alphabets_1379_1450/ from the 1017 work dir.

Writes symbollab_set.json (one set object, provenance schema of 2026-11-22), index.json and svg/<id>.svg.
Each SVG is checked against its crop mask: the path is re-filled (even-odd) and compared with the mask (IoU).
`verified` is true only when the item's contact-sheet row was checked by eye against the Meister page render
(VERIFIED_BY_EYE below lists the keys/rows that were checked) AND the SVG/mask IoU >= 0.90.
Usage: 1018_build_cipher_set.py <work_dir> <out_set_dir>
"""
import sys, json, re, shutil, pathlib
import cv2, numpy as np

W = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
(OUT / "svg").mkdir(parents=True, exist_ok=True)
ex = json.loads((W / "extraction.json").read_text())

ARCH = "diegeheimschrift00meis"
WORK = ("Aloys Meister, Die Geheimschrift im Dienste der päpstlichen Kurie von ihren Anfängen bis zum Ende "
        "des XVI. Jahrhunderts (Paderborn: F. Schöningh, 1906; Quellen und Forschungen aus dem Gebiete der "
        "Geschichte 11)")
LIC = ("public domain: Meister 1906 (Aloys Meister, 1866-1925; published 1906, PD worldwide); scan by Internet "
       "Archive from the Getty Research Institute copy (archive.org item diegeheimschrift00meis); tracing CC0")

# Every key/row below was compared by eye, sign by sign, with the 150 dpi page render (contact sheets c1-c6 in
# the work dir; see README "Verification").  Nothing outside this list is marked verified.
VERIFIED_BY_EYE = {"lavinde1379.k01", "lavinde1379.k02", "lavinde1379.k03", "lavinde1379.k04", "lavinde1379.k05",
                   "lavinde1379.k06", "lavinde1379.k08", "lavinde1379.k09", "lavinde1379.k12", "lavinde1379.k13",
                   "lavinde1379.k14", "lavinde1379.k15", "lavinde1379.k17", "lavinde1379.k22", "lavinde1379.k23",
                   "lavinde1379.k24", "lavinde1379.k25", "lavinde1379.k26", "lavinde1379.k27",
                   "vatarmc78n6.14c", "petrus1363.p25", "petrus1363.p36", "petrus1363.p99"}

KEYS = {   # key -> (heading as printed by Meister, recipient/notes)
    "k01": "1. Et primo cum domino nostro papa Clemente.",
    "k02": "2. Ziffera cum Bertholamo secretario domini Raynalducii de Montevirdi domino civitatis Firmane.",
    "k03": "3. Ziffera cum Lapo de Ricasulis et Saulo nato suo, quando ivit ad cardinales italicos.",
    "k04": "4. Ziffera fr. Iohannis de Bononia offic. Reginalis cum qua scribere vult mihi.",
    "k05": "5. Ziffera quam dedi fr. Iohanni de Bononia, cum qua sibi scribere debeo.",
    "k06": "6. Ziffera cum fr. Iohane Guidonis de Forlinis ... [Wie Nr. 5; nur q = ...]",
    "k08": "8. Ziffera cum Fernando Sancii de moya Conchensis dioc. castellano Roche papalis Anchonitane ...",
    "k09": "9. Ziffera cum domino fratri Angelo Feduccio de Bibiena episcopo Pensauriensi ... [Alphabet und Trugchiffren gleich Nr. 1; nur n = ... und r = ...]",
    "k12": "12. Ziffera nova cum Alderico de Interminellis de Luca ...",
    "k13": "13. Zifera [Anonym].",
    "k14": "14. Ziffera domini abbatis Sti. B. de Ferraria.",
    "k15": "15. Ziffera cum domino episcopo Senorum et cum domino Gubernatori Paviensi. [Wie Nr. 12 und dazu noch y = ... und z = ...]",
    "k17": "17. Ziffera cum Gubernatori de Merlio magistro hospicii. [Wie Nr. 1 und dazu y = ... und z = ...]",
    "k22": "22. Ziffera domini abbatis Sti. Bertholdi prope Ferrariam. [Wie Nr. 17.] Nichil importantes: ...",
    "k23": "23. Ziffera magistri Petracini de Sassolo secretarii domini episcopi Castellani.",
    "k24": "24. Ziffera castellani Anchone cum domino archiepiscopo Ispalensi.",
    "k25": "25. Ziffera cum domino fratri Angelo de Spoleto generali ministro ordinis fratrum minorum ... [Wie Nr. 15.] Nichil importantes: ...",
    "k26": "26. Ziffera Guigonis Iarenti de Aquis ... Littere vocales mutate scilicet a e i o u",
    "k27": "27. Ziffera cum domino meo domino cardinali Sti. Eustacii mei Gabrielis de Lavinde de Parma. VIIIo octubris. [Wie Nr. 17.] Nichil importantes: ...",
}
NULL_PHRASE = {"k01": "Infrascripte ziffere posite cum aliis nichil habent importare",
               "k02": "Infrascripte posite cum aliis zifferis nichil habent importare",
               "k05": "Posite cum aliis zifferis nichil habent importare",
               "k08": "Posite cum aliis litteris infrascripte nichil habent importare",
               "k12": "Posite infra scripte cum aliis nichil habent importare",
               "k14": "Nichil importantes", "k22": "Nichil importantes", "k23": "Nichil importantes",
               "k25": "Nichil importantes", "k27": "Nichil importantes"}
SPECIAL_PT = {"sign7": "the sign printed '7' (Tironian et form)", "signcon": "the sign printed as the con-abbreviation (9-shaped)",
              "signR": "the sign printed as R with a crossed tail"}

def svg_mask(svg_text, shape):
    m = np.zeros(shape, np.uint8); polys = []
    d = re.search(r' d="([^"]*)"', svg_text).group(1)
    for sub in re.findall(r"M([^Z]*)Z", d):
        pts = np.array([[int(v) for v in p.split(",")] for p in sub.split("L")], np.int32)
        t = np.zeros(shape, np.uint8); cv2.fillPoly(t, [pts], 1); m ^= t
        polys.append(pts)
    # OpenCV contour vertices are the boundary ink pixels themselves (outer and hole contours), so add them back
    cv2.polylines(m, polys, True, 1, 1)
    return m

items = []; ious = []
for it in ex["items"]:
    iid = it["id"]; key = iid.rsplit(".", 1)[0]; fam = key.split(".")[0]; kind = it["kind"]; lab = it["plaintext"]
    src = W / "svg" / f"{iid}.svg"; svg = src.read_text()
    assert len(svg) < 64000 and "<script" not in svg and "href" not in svg
    rev = cv2.imread(str(W / "review" / f"{iid}.png"), 0); mask = (rev < 128).astype(np.uint8)
    sm = svg_mask(svg, mask.shape); iou = float((sm & mask).sum() / max(1, (sm | mask).sum())); ious.append(iou)
    shutil.copy(src, OUT / "svg" / f"{iid}.svg")
    pp, pdf = it["printed_page"], it["pdf_page"]
    url = f"https://archive.org/details/{ARCH}/page/n{pdf - 1}/mode/1up"
    if fam == "lavinde1379":
        k = key.split(".")[1]
        cit = (f"{WORK}, part II B I 'Chiffrenschlüssel des Gabriel de Lavinde. 1379' (Vat. Arch. Collect. 393 "
               f"f. 166-181), p. {pp}, key {k[1:].lstrip('0')}: '{KEYS[k]}'")
        if kind == "pt":
            pt = SPECIAL_PT.get(lab, f"'{lab}'")
            name = f"Lavinde 1379 key {k[1:].lstrip('0')}: cipher for {pt.strip(chr(39))}"
            meaning = f"plaintext {pt} (Meister 1906, p. {pp}, key {k[1:].lstrip('0')})"
        else:
            name = f"Lavinde 1379 key {k[1:].lstrip('0')}: null sign {lab}"
            meaning = (f"null (sign without value): key text '{NULL_PHRASE[k]}' (Meister 1906, p. {pp}, key "
                       f"{k[1:].lstrip('0')})")
        d0, d1, conf = 1379, 1379, "medium"
        basis = ("date Meister gives for Gabriel de Lavinde's key book ('Chiffrenschlüssel des Gabriel de Lavinde. "
                 "1379'); the individual keys are not separately dated")
        dsrc = f"{WORK}, p. 171 heading; also p. 21-23"
    elif fam == "vatarmc78n6":
        cit = (f"{WORK}, p. {pp}: oldest vowel system, signs 'aus den Armen des H-Zeichen gebildet', "
               f"{'upper' if kind == 'upper' else 'lower'} row; source document Vat. Arch. Arm. C fasc. 78 nr. 6 "
               f"('Ein länglicher Papierzettel aus dem XIV. Jahrhundert', p. 13 n. 3)")
        name = f"14th-c. papal vowel cipher (Arm. C fasc. 78 nr. 6): {lab}, {kind} row"
        meaning = f"plaintext vowel '{lab}' ({kind} row under the vowel; Meister 1906, p. {pp})"
        d0, d1, conf = 1300, 1399, "low"
        basis = "century only: Meister dates the slip 'aus dem XIV. Jahrhundert'; no year given"
        dsrc = f"{WORK}, p. 13 n. 3"
    else:   # petrus
        sysp = key.split(".")[1][1:]
        cit = (f"{WORK}, p. {pp}: vowel systems of archbishop Petrus (de Gratia) of Naples, system of letter-book "
               f"p. {sysp} (Vat. Arch. Arm. LIII tom. 9), {'upper' if kind == 'upper' else 'lower'} row under the plaintext letter")
        name = f"Petrus of Naples 1363-64, system p. {sysp}: {lab}, {kind} row"
        meaning = f"plaintext '{lab}' ({kind} row under the letter; Meister 1906, p. {pp}, system p. {sysp})"
        d0, d1, conf = 1363, 1364, "medium"
        basis = ("Meister: the cipher entries in Petrus' letter-book (Arm. LIII tom. 9) belong to his Neapolitan "
                 "years 1363 and 1364; per-system dates not given")
        dsrc = f"{WORK}, p. 15"
    ver = key in VERIFIED_BY_EYE and iou >= 0.90
    items.append({
        "id": iid, "name": name, "svg_path": f"svg/{iid}.svg", "meaning": meaning,
        "date": f"{d0}" if d0 == d1 else f"{d0}-{d1}", "source": url,
        "citation": cit + f"; PDF page {pdf} of archive.org {ARCH}",
        "url": url, "date_start": d0, "date_end": d1, "date_basis": basis, "date_confidence": conf,
        "date_source": dsrc, "pre1450": "yes", "licence": LIC,
        "produced": ("traced by agent from scan: OpenCV contour of the printed sign in Meister 1906 (500 dpi render); "
                     "the form is Meister's typeset rendering of the manuscript key, not a facsimile of the 14th-c. hand"),
        "verified": ver,
        "verified_note": (f"crop compared by eye with the page render (key row checked sign by sign); SVG re-filled vs crop "
                          f"mask IoU {iou:.3f}") if ver else f"not verified (by-eye row check missing or SVG/mask IoU {iou:.3f} < 0.90)",
        "meaning_source": f"{WORK}, p. {pp} (plaintext row printed above the cipher row)",
        "tags": ["cipher", fam, kind if kind != "pt" else "alphabet"],
        "flags": (["typeset_reproduction_not_facsimile"] + (["shared_sort_with_other_keys"] if fam == "lavinde1379" else [])),
    })

problems = ex["problems"]
s = {"set_id": "cipher_alphabets_1379_1450",
     "name": "Papal-curia cipher signs, 1363-1379 (Meister 1906)",
     "description": ("Cipher signs with their plaintext values as printed by Aloys Meister (1906) from Vatican "
                     "Archive keys: Gabriel de Lavinde's key book of 1379 (keys 1-27, alphabets, variants and nulls), "
                     "a 14th-century vowel system (Arm. C fasc. 78 nr. 6) and the vowel systems of Petrus of Naples "
                     "(1363-64). Signs are Meister's printed sorts. Data only: no comparison with any other script."),
     "items": items}
(OUT / "symbollab_set.json").write_text(json.dumps(s, indent=1, ensure_ascii=False) + "\n")
idx = {"set_id": s["set_id"], "count": len(items), "verified": sum(i["verified"] for i in items),
       "pre1450": {k: sum(i["pre1450"] == k for i in items) for k in ("yes", "no", "unknown")},
       "date_range": [min(i["date_start"] for i in items), max(i["date_end"] for i in items)],
       "by_source": {f: sum(i["id"].startswith(f) for i in items) for f in ("lavinde1379", "vatarmc78n6", "petrus1363")},
       "svg_mask_iou_min": round(min(ious), 3), "svg_mask_iou_median": round(float(np.median(ious)), 3),
       "extraction_problems": problems,
       "items": [{"id": i["id"], "svg": i["svg_path"], "plaintext_or_role": i["meaning"], "page": i["citation"].split("; PDF page")[1].strip()} for i in items]}
(OUT / "index.json").write_text(json.dumps(idx, indent=1, ensure_ascii=False) + "\n")
print(idx["count"], "items", idx["verified"], "verified", idx["pre1450"], idx["date_range"], idx["svg_mask_iou_min"], idx["svg_mask_iou_median"])
