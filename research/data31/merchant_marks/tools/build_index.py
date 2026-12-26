#!/usr/bin/env python3
"""Merge plate extraction (marks/), Hudd's text (parse_hudd_text.py output) and the Abbots Leigh key
(parse_key.py output) into index.json + symbollab_set.json.
Usage: build_index.py <hudd.json> <abbots.json> <qa.json> <outdir>"""
import json, re, sys, pathlib
hudd = {str(e["hudd_no"]): e for e in json.load(open(sys.argv[1]))}
abb = {str(e["hudd_no"]): e for e in json.load(open(sys.argv[2]))}
qa = json.load(open(sys.argv[3])); out = pathlib.Path(sys.argv[4])
PD = ("Public domain. Alfred E. Hudd died 7 Oct 1920; 'Bristol Merchant Marks' published 1911 (Proc. Clifton Antiquarian "
      "Club vol. 7 pt 2, 1910-11, pp. 97-194). Google Books full-view scan id kshBAQAAMAAJ.")
SRC = "Hudd, A.E., Bristol Merchant Marks, Proc. Clifton Antiquarian Club 7(2), 1911"
LOWER = re.compile(r"\b[a-z]{3,}\b")

CONN = {"de", "le", "la", "of", "ye", "atte", "ap", "ffrensshe", "and"}
STOP_OWNER = {"Bristol", "Council", "Church", "Seyer", "Braikenridge", "Mayor", "Charity", "Trustees", "Whitson", "Calendar", "Deed", "Seal", "Mark"}
def clean_inscription(t):
    m = re.search(r"[Ii]nscribed\s+(?:with\s+)?(.{0,140})", t)
    if not m: return None
    toks, out_ = m.group(1).split(), []
    for w in toks:
        core = re.sub(r"[^A-Za-z]", "", w)
        if core and not core.isupper() and core.lower() not in CONN and not re.fullmatch(r"[sS]", core): break
        out_.append(w)
        if w.endswith(",") or (w.endswith(".") and len(core) > 2 and len(out_) > 1 and False): break
        if len(out_) >= 9: break
    r = " ".join(out_).strip(" ,.;")
    r = re.sub(r"^(?:SIGILL\w*|SIG\w*|[sS]\b)\s*[.•]?\s*(?=[A-Z])", "", r).strip(" .•")
    r = re.sub(r"(?:\s+(?:and|de|le|la|of|ye))+$", "", r).strip(" .•,")
    return r if re.search(r"[A-Z]{3}", r) else None

def owner_from_text(t):
    m = re.search(r"(?:[Ss]eal (?:and mark )?of|[Mm]ark of|[Pp]rivate seal of)\s+((?:the\s+)?[A-Z][\w'’.]*(?:\s+(?:(?:de|le|la|of|atte|ap)\s+)?[A-Z][\w'’.]*){0,4})", t)
    if not m: return None
    w = []
    for x in m.group(1).strip(" ,;").split():
        if x == "the": continue
        w.append(x.rstrip("."))
        if x.endswith(".") and len(x) > 3: break

    while w and w[-1] in STOP_OWNER: w.pop()
    r = " ".join(w)
    return r if len(w) >= 2 and not (set(w) & STOP_OWNER) else None

def approx(t, y):
    i = t.find(str(y)); pre = t[max(0, i - 30):i].lower() if i > 0 else ""
    return bool(re.search(r"about|circa|c\.|probably|late|early|undated|not dated", pre))

items = []
order = list("abcde") + [str(i) for i in range(1, 484)]
for k in order:
    png = out / "marks" / f"{k}.png"
    if not png.exists(): continue
    h = hudd.get(k, {}); a = abb.get(k)
    text = h.get("text", "")
    insc = clean_inscription(text) if text else None
    year = h.get("year")
    # owner: explicit text > inscription-derived > none  (all low confidence, never certified)
    own = owner_from_text(text) if text else None
    basis = "hudd_text:'seal/mark of'" if own else None
    if not own and insc and re.search(r"[A-Z]{3}", insc):
        own = re.sub(r"\s+", " ", re.sub(r"\b(?:S|SIG\w*|SIGILL\w*)\b\s*[.•]?\s*", "", insc)).strip(" .•") or None
        basis = "seal_inscription" if own else None
    unc = []
    if not text: unc.append("no_text_entry")
    if year is None: unc.append("date_missing")
    elif approx(text, year): unc.append("date_approximate")
    if own is None: unc.append("owner_missing")
    else: unc.append("owner_machine_extracted_low_confidence")
    if insc is None: unc.append("inscription_missing_or_none")
    if not str(k).isalpha() and qa.get(k, {}).get("ring_removed") is False: unc.append("ring_not_confirmed_removed")
    rec = {
        "hudd_no": k if k.isalpha() else int(k),
        "owner": own, "owner_basis": basis,
        "inscription": insc,
        "date_text": h.get("date_text"), "year": year,
        "year_is_deed_or_seal_date_not_mark_origin": True,
        "pre1450": (year < 1450) if year else None,
        "group_entry": h.get("group_entry"),
        "source": {"work": SRC, "plate_pdf_page": qa[k]["plate_pdf_page"],
                   "text_pdf_page": h.get("text_pdf_page"), "text_printed_page": h.get("text_printed_page"),
                   "scan": "https://books.google.com/books/about/Proceedings_of_the_Clifton_Antiquarian_C.html?id=kshBAQAAMAAJ"},
        "text": text,
        "abbots_leigh_key": ({"panel": a["key_panel"], "text": a["text"]} if a else None),
        "uncertain": unc,
        "files": {"png": f"marks/{k}.png", "svg": f"marks/{k}.svg"},
        "licence": "public domain (see README)",
    }
    items.append(rec)
(out / "index.json").write_text(json.dumps({
    "work": SRC, "licence": PD, "count": len(items),
    "note": "Fields are machine-extracted from Google Books OCR; 'uncertain' lists what to check. No meanings assigned.",
    "marks": items}, indent=1, ensure_ascii=False))
def nm(r):
    return (r["owner"] or "unattributed") + (f", {r['year']}" if r["year"] else "")
(out / "symbollab_set.json").write_text(json.dumps([{
    "set_id": "bristol_merchant_marks_hudd1911",
    "name": "Bristol merchants' marks (A. E. Hudd, 1911; seals 13th c.-1653)",
    "items": [{"id": f"hudd.{r['hudd_no']}", "name": nm(r), "svg_path": r["files"]["svg"], "meaning": None,
               "date": (f"{r['year']} (deed/seal date per Hudd; pre-1450: {'yes' if r['pre1450'] else 'no'})" if r["year"] else "undated in Hudd's text [pre1450: unverified]"),
               "source": r["source"]["scan"]} for r in items]}], indent=1, ensure_ascii=False))
dated = sum(1 for r in items if r["year"]); pre = sum(1 for r in items if r["pre1450"])
print(len(items), "dated", dated, "pre1450", pre, "owners", sum(1 for r in items if r["owner"]), "no_text", sum(1 for r in items if "no_text_entry" in r["uncertain"]))
