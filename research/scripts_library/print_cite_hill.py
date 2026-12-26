"""print group: extract dated-original citations from Hill 1915 (IA OCR, MS. tables I-XVI) -> rows."""
import re, sys, json, pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
SRC = BASE / "data_library/texts/ref/developmentofara00hill_djvu.txt"
lines = SRC.read_text(errors="replace").split("\n")
# region: Description of tables I..XVI  (begin at 'TasLe I. MSS.' end before Table XVII)
start = next(i for i, l in enumerate(lines) if l.startswith("TasLe I. MSS"))
end = next(i for i, l in enumerate(lines) if re.match(r"\s*TABLE XVI\. ", l)) 
# table XVI continues; find first 'XVII' description after
end2 = next((i for i, l in enumerate(lines[end:], end) if re.match(r"\s*TABLE XVII\.", l, re.I)), end + 140)
region = lines[start:end2]
hdr = re.compile(r"^\s*T[Aa][A-Za-z_]{1,5}\s+([IVXL1]+)\.\s*(.*)$")
tables = []   # (roman, title, [(page,text)])
cur = None; page = None
for l in region:
    m = re.match(r"^\s*(?:ARABIC NUMERALS IN EUROPE\s+(\d+)|(\d+)\s+THE DEVELOPMENT OF)\s*$", l)
    if m:
        page = int(m.group(1) or m.group(2)); continue
    m = hdr.match(l)
    if m and ("MSS" in l.upper() or "GREEK" in l.upper()):
        cur = [m.group(1), m.group(2).strip(), []]; tables.append(cur)
        cur.append(page); continue
    if cur is not None:
        cur[2].append((page, l))
rows = []
DATE = r"(?:(?:c\.|¢\.|Cc\.|ca\.)\s?)?(?:\d{3,4}(?:[-–]\d{2,4})?|M\d{3}|X[IV]+\s?c\.?|XVc|XIVc|X1V\s?c\.?|Betw\. \d+ and \d+|After \d+|Temp\. [A-Za-z. ]+|Late [^.]{0,30}|Early [^.]{0,30}|Beginning of [^.]{0,20}|End of [^.]{0,20}|Date not ascertained)"
SHELF = re.compile(r"(B\.M\., [A-Z][A-Za-z]+\.?(?: [A-Z]\.)?(?: ?\d+| [A-Z]\.? ?[ivxlIVXL0-9]+)(?:[^,.;]{0,12})|Paris,? (?:MS\. )?(?:anc\. fonds latin,? (?:no\. )?\d+|fonds [^,.]{3,30}|lat\. \d+|fonds grec \d+|supp\. grec \d+|\d{4})|Vat\. ?\d+|Reg\. Vat\. \d+|Cod\. [A-Z][a-z]+\.? [^,.]{1,25}|Munich, cod\. lat\. \d+|Berlin, (?:cod\. )?lat\. fol\. (?:No\. )?\d+|Plimpton Coll\.|Univ\. of Edinburgh|MS\. Cambridge University Library, [\d ]+\.?\s?\d?\.?\s?\d?|Trinity Coll\.,? Camb\.|Escorial[^.]{0,5}|Heidelberg[^.]{0,20}|Erlangen[^.]{0,15}|Bibl\. Ste Gen[^.]{0,20}|Guildhall Library [\d/]+|Edinburgh, Register House, Drummond MS\.|Zurich, Universi- ?tatsbibl\.|Siena \(Bibl\. Com\.\)|Salzburg MS\.[^.]{0,30}|Sigmaringen MS\.|Vienna, Bibl\. Palat\.|Bibl\. Alessandrina[^.]{0,20}|Louvain|Cod\. Marc\.[^.]{0,30})")
FOL = re.compile(r"\b(ff?\.\s?\d+\s?[ab]?(?:\s?(?:-|foll\.)\s?\d*\s?[ab]?)?)")
for rom, title, body in [(t[0], t[1], t[2]) for t in tables]:
    txt = " ".join(l for _, l in body)
    txt = re.sub(r"\s+", " ", txt)
    # cut off picture noise: keep from first '1.' like entry
    pg = next((p for p, _ in body if p), None)
    # sequential entry split
    pos = 0; n = 0; marks = []
    maxn = 30
    for n in range(1, maxn + 1):
        alts = sorted({str(n), str(n).replace("1", "l"), str(n).replace("3", "8"), "ll" if n == 11 else str(n)}, key=len, reverse=True)
        pat = re.compile(r"(?:(?<=\s)|^)(?:%s)(?:,\s?\d+)?\.\s?(?=\S)" % "|".join(alts))
        m = pat.search(txt, pos)
        if not m:
            continue
        marks.append((n, m.start(), m.end())); pos = m.end()
    for k, (n, s, e) in enumerate(marks):
        t = txt[e: marks[k + 1][1] if k + 1 < len(marks) else len(txt)].strip()
        md = re.match(r"(?:(?:c\.|¢\.|Cc\.|Late|Early|End of|Beginning of|Betw\.|After|Temp\.)\s?)?(?:\d{3,4}(?:[-–]\d{2,4})?(?:,\s?\d{4})*(?: and \d{4})?|M\d{3}|[XIVl1]+\s?c\.?)(?:\s?\([^)]{0,25}\))?(?:[-–]\s?(?:beg\. of )?[XIV]+\s?c\.?)?", t)
        date = md.group(0).strip() if md else t[:20]
        ms = SHELF.search(t)
        shelf = ms.group(0).strip(" ,.") if ms else ""
        mf = FOL.search(t)
        fol = mf.group(1).strip() if mf else ""
        rows.append({"work": "Hill 1915 The development of Arabic numerals in Europe", "table": rom, "table_title": title, "entry": n,
                     "page": pg, "date": date, "shelfmark": shelf, "folio": fol, "what": t[:300]})

# ---- anchor pass: shelfmark mentions not captured by the numbered split
DATE_BACK = re.compile(r"((?:c\.|¢\.|Cc\.|Late|Early|End of|Betw\.|After)?\s?(?:\d{4}(?:[-–]\d{2,4})?|M\d{3}|[XIVl1]+\s?c\.?(?:\s?\([^)]{0,25}\))?))")
for rom, title, body in [(t[0], t[1], t[2]) for t in tables]:
    txt = re.sub(r"\s+", " ", " ".join(l for _, l in body))
    have = {(r["table"], re.sub(r"\W", "", r["shelfmark"])) for r in rows if r["shelfmark"]}
    seen_here = set()
    for m in SHELF.finditer(txt):
        sm = m.group(0).strip(" ,.")
        key = (rom, re.sub(r"\W", "", sm))
        if key in have or key in seen_here:
            continue
        seen_here.add(key)
        back = txt[max(0, m.start() - 45): m.start()]
        dm = list(DATE_BACK.finditer(back))
        date = dm[-1].group(1).strip() if dm else ""
        fm = FOL.search(txt[m.end(): m.end() + 40])
        rows.append({"work": "Hill 1915 The development of Arabic numerals in Europe", "table": rom, "table_title": title, "entry": "anchor",
                     "page": next((p for p, _ in body if p), None), "date": date, "shelfmark": sm, "folio": fm.group(1) if fm else "",
                     "what": txt[max(0, m.start() - 45): m.end() + 150]})

json.dump(rows, open(sys.argv[1], "w"), indent=1)
print(len(rows), "entries from", len(tables), "tables:", [t[0] for t in tables])
