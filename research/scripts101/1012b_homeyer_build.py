#!/usr/bin/env python3
"""Round 101: build the hausmarken_homeyer Symbol Lab set (index.json + symbollab_set.json).

Inputs: data101/hausmarken_homeyer/luebeck_text.tsv (eye transcription of Homeyer pp. 384-390),
        data101/hausmarken_homeyer/svg/ (1012a), var/work101/homeyer/cut_qa.json (1012a).
Usage: python3 -I 1012b_homeyer_build.py <repo root> <cut_qa.json>"""
import sys, csv, json, pathlib

root, qa_p = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
d = root / "data101" / "hausmarken_homeyer"
qa = json.loads(qa_p.read_text())
rows = [r for r in csv.reader((l for l in open(d / "luebeck_text.tsv", encoding="utf-8") if not l.startswith("#")), delimiter="\t")][1:]
IA = "https://archive.org/details/diehausundhofma00homegoog"
PLATE_LEAF = {"XIII": 482, "XIV": 483, "XV": 486, "XVI": 487}
TEXT_LEAF = {str(384 + i): 416 + i for i in range(7)}
BOOK = "C. G. Homeyer, Die Haus- und Hofmarken (Berlin: R. v. Decker, 1870)"
LIC = ("public domain (C. G. Homeyer, Die Haus- und Hofmarken, Berlin 1870; author d. 1874; scan of the Oxford copy "
       "digitised by Google, archive.org item diehausundhofma00homegoog, marked NOT_IN_COPYRIGHT)")
items = []
for no_s, page, entry, years, note in rows:
    no = int(no_s)
    q = qa[no_s]
    taf = q["plate"]
    ys = [int(y) for y in years.split(",") if y]
    open_end = "ff." in entry or " sq." in entry
    ds = min(ys) if ys else None
    de = (None if open_end else max(ys)) if ys else None
    if ys:
        pre = "yes" if ds < 1450 else "no"
        date_txt = (f"{ds}" + (f"-{de}" if de and de != ds else "") + (" and later ('ff.'/'sq.')" if open_end else "")
                    + f" (year of the charter, Homeyer p. {page})")
        basis = ("year of the charter (Urkunde) whose seal carries the mark, as listed by Homeyer for Milde's Lübeck "
                 "collection of seal marks")
        conf = "high"
    else:
        pre, date_txt, basis, conf = "unknown", f"no year for this number in Homeyer's text (p. {page})", "no date in source", "none"
    flags = []
    if "not assigned" in note or "not carried" in note:
        flags.append("neighbouring_year_not_assigned")
    if "smudged" in note or "heavily inked" in note:
        flags.append("year_digit_unclear_in_scan")
    if no == 110:
        flags.append("no_text_entry_for_number")
    if "beide" in note:
        flags.append("year_from_beide_both")
    owner = entry
    item = {
        "id": f"homeyer_luebeck_{no}",
        "name": f"Lübeck coll. no. {no}" + (f": {owner}" if owner else ""),
        "svg_path": f"svg/homeyer_luebeck_{no}.svg",
        "meaning": None,
        "date": date_txt,
        "source": f"{IA}/page/n{PLATE_LEAF[taf] - 1}",
        "citation": (f"{BOOK}, Taf. {taf} ('Lübsche Sammlung'), mark no. {no}; explanation: Erläuterungen der Anlagen, "
                     f"Tafeln XIII-XVI, p. {page}"),
        "url": f"{IA}/page/n{PLATE_LEAF[taf] - 1}",
        "date_start": ds,
        "date_end": de,
        "date_basis": basis,
        "date_confidence": conf,
        "date_source": f"{BOOK}, p. {page}: {IA}/page/n{TEXT_LEAF[page] - 1}" if ys else None,
        "pre1450": pre,
        "licence": LIC,
        "produced": "traced by agent from scan: 600 dpi bitonal plate image, OpenCV contours + approxPolyDP, evenodd path",
        "verified": True,
        "verified_note": ("plate number and outline checked by eye on contact sheets (scan crop with the printed number "
                          "beside the SVG rasterised back), all 364 marks; text entry and year transcribed by eye from the "
                          "page image (tesseract OCR used only as a draft)"),
        "meaning_source": None,
        "tags": ["hausmarke", "Lübeck collection (Milde)", f"Taf. {taf}"],
        "flags": flags,
    }
    items.append(item)
    item_idx = dict(item, entry_text=owner, text_note=note or None, plate_pdf_page=PLATE_LEAF[taf],
                    text_pdf_page=TEXT_LEAF[page], printed_page=int(page), mask_bbox_px=q["mask_bbox"],
                    trace_eps=q["trace_eps"], svg_bytes=q["svg_bytes"])
    items[-1] = (item, item_idx)
idx = [b for a, b in items]
items = [a for a, b in items]
setobj = {"set_id": "hausmarken_homeyer",
          "name": "House marks, Lübeck collection (Homeyer 1870, Taf. XIII-XVI)",
          "description": ("364 house/merchant marks from seals on Lübeck charters, collected by the painter Milde and "
                          "published by C. G. Homeyer (1870), plates XIII-XVI, with owner and charter year as Homeyer "
                          f"gives them (years {min(i['date_start'] for i in items if i['date_start'])}-"
                          f"{max(i['date_end'] or i['date_start'] for i in items if i['date_start'])}; "
                          f"{sum(1 for i in items if not i['date_start'])} numbers without a year). "
                          "Traced from the archive.org scan; every tracing and year checked by eye."),
          "items": items}
(d / "symbollab_set.json").write_text(json.dumps(setobj, ensure_ascii=False, indent=1) + "\n")
(d / "index.json").write_text(json.dumps(idx, ensure_ascii=False, indent=1) + "\n")
from collections import Counter
print(len(items), Counter(i["pre1450"] for i in items), min(i["date_start"] for i in items if i["date_start"]),
      max(i["date_end"] or i["date_start"] for i in items if i["date_start"]))
