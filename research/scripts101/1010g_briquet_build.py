#!/usr/bin/env python3
"""Round 101: build the watermarks_briquet_1350_1450 Symbol Lab set (index.json + symbollab_set.json).

Inputs: eligible.json (1010d), ocr2.json (1010e), cut_qa.json (1010f), the eye-check file
data101/watermarks_briquet_1350_1450/eye_check.json ({"checked": [numbers], "rejected": {number: reason}, "flags": {number: [flag]}}).
Rejected numbers are left out of the set and their SVGs deleted; numbers not in "checked" stay verified=false.
Motif: Briquet's text pages carry the motif only in the running head (one per page), and the OCR does not
reliably catch the section headings inside a page, so an entry near a section boundary can carry the
neighbouring motif.  The item name therefore gives no motif; tags carry "running head: X" (the selection
class).  index.json keeps the raw OCR of the last heading-like line above the entry (subheading_ocr).
Usage: python3 -I 1010g_briquet_build.py <repo root> <eligible.json> <ocr2.json> <cut_qa.json>"""
import sys, json, pathlib
from collections import Counter

root = pathlib.Path(sys.argv[1])
elig = {e["no"]: e for e in json.loads(open(sys.argv[2]).read())}
ocr2 = {r["no"]: r for r in json.loads(open(sys.argv[3]).read())}
cut = json.loads(open(sys.argv[4]).read())
d = root / "data101" / "watermarks_briquet_1350_1450"
eye = json.loads((d / "eye_check.json").read_text())
checked = set(eye["checked"]); rejected = {int(k): v for k, v in eye["rejected"].items()}
VOLS = {1: "A-Ch", 2: "Ci-K", 3: "L-O", 4: "P-Z"}
BOOK = "C.-M. Briquet, Les filigranes. Dictionnaire historique des marques du papier (Geneva: A. Jullien, 1907)"


def ia(vol, pdf_page):
    return f"https://archive.org/details/BriquetLesFiligranes{vol}/page/n{pdf_page - 1}"


items, idx = [], []
for k in sorted(cut["kept"], key=lambda k: k["no"]):
    no = k["no"]
    if no in rejected:
        p = d / "svg" / f"briquet_{no}.svg"
        if p.exists():
            p.unlink()
        continue
    e = elig[no]
    ds, de = e["date_start"], e["date_end"]
    pp = e["printed_page"]
    page_txt = f"p. {pp}" if pp else f"text page (pdf page {e['pdf_page']})"
    it = {
        "id": f"briquet_{no}",
        "name": f"Briquet watermark no. {no}",
        "svg_path": f"svg/briquet_{no}.svg",
        "meaning": None,
        "date": f"{ds}" + (f"-{de}" if de != ds else "") + f" (paper dated in archive documents, Briquet no. {no}, {page_txt})",
        "source": ia(k["vol"], k["plate_pdf_page"]),
        "citation": (f"{BOOK}, t. {k['vol']} ({VOLS[k['vol']]}), facsimile no. {no} (plate at archive.org pdf page "
                     f"{k['plate_pdf_page']}); dictionary entry no. {no}, t. {e['vol']}, {page_txt}"),
        "url": ia(k["vol"], k["plate_pdf_page"]),
        "date_start": ds,
        "date_end": de,
        "date_basis": (f"paper dated in archive documents (Briquet no. {no}): years of the main attestation and of the "
                       "'Var. ident.' list; 'Var. simil.' and literature references ('Voy.') not used"),
        "date_confidence": "high",
        "date_source": f"{BOOK}, t. {e['vol']}, {page_txt}: {ia(e['vol'], e['pdf_page'])}",
        "pre1450": "yes" if ds < 1450 else "no",
        "licence": (f"public domain (C.-M. Briquet, Les filigranes, Geneva 1907; author d. 1918); scan digitised by Google, "
                    f"archive.org item BriquetLesFiligranes{k['vol']}, Public Domain Mark 1.0"),
        "produced": ("traced by agent from scan: 600 dpi bitonal plate image, OpenCV contours + approxPolyDP, evenodd "
                     "path; free-standing chain lines, the laid-line scale and twin-wire dashes removed, chain lines that "
                     "touch or cross the mark kept as Briquet drew them"),
        "verified": no in checked,
        "verified_note": (("facsimile number and outline checked by eye on contact sheets (plate crop with the printed "
                           "number beside the SVG rasterised back); dates: main + 'Var. ident.' years agree between the "
                           "archive.org OCR text layer and an independent tesseract OCR of the page image")
                          if no in checked else "dates double-OCR checked; tracing not checked by eye"),
        "meaning_source": None,
        "tags": ["watermark", f"Briquet {no}", f"running head: {e['motif_norm']}"],
        "flags": ["entry_text_from_ocr"] + eye.get("flags", {}).get(str(no), []),
    }
    items.append(it)
    idx.append(dict(it, selection_class=e["motif_norm"], motif_running_head_ocr=e["motif"], subheading_ocr=e.get("subheading"),
                    entry_text_ia_ocr=e["text"], entry_text_tesseract=ocr2[no]["ocr2_text"],
                    years_main=e["years"]["main"], years_var_ident=e["years"]["ident"],
                    years_var_simil_not_used=e["years"]["simil"], years_voy_not_used=e["years"]["voy"],
                    text_vol=e["vol"], text_pdf_page=e["pdf_page"], printed_page=pp,
                    plate_vol=k["vol"], plate_pdf_page=k["plate_pdf_page"], plate_range_head_ocr=k["plate_range"],
                    mask_bbox_px=k["mask_bbox"], svg_bytes=k["svg_bytes"], trace_eps=k["trace_eps"]))
setobj = {"set_id": "watermarks_briquet_1350_1450",
          "name": "Paper watermarks dated 1350-1450 (Briquet 1907)",
          "description": (f"{len(items)} watermarks from C.-M. Briquet, Les filigranes (1907), every one with all its "
                          "dated attestations (main + 'Var. ident.') between 1350 and 1450, up to 8 per motif class "
                          f"across {len(set(i['tags'][2] for i in items))} running-head motif classes; traced from the plates of the "
                          "archive.org scan."),
          "items": items}
(d / "symbollab_set.json").write_text(json.dumps(setobj, ensure_ascii=False, indent=1) + "\n")
(d / "index.json").write_text(json.dumps(idx, ensure_ascii=False, indent=1) + "\n")
print(len(items), "verified", sum(i["verified"] for i in items), Counter(i["pre1450"] for i in items),
      min(i["date_start"] for i in items), max(i["date_end"] for i in items), "rejected", len(rejected))
print(Counter(i["tags"][2] for i in items))
