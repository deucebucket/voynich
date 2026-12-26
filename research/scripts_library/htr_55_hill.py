"""Hill (1915) 'The Development of the Arabic Numerals in Europe' (archive.org OCR djvu text, public domain
original): extract the dated manuscript entries of Tables VI-XIII (14th-15th c. MSS) by anchor regex.
OCR is noisy: every row is flagged 'OCR-derived, verify against page image'. Output finding_aids/hill1915_rows.csv"""
import re, csv, pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
T = (BASE / "data_library/texts/finding_aids/hill1915_djvu.txt").read_text(encoding="utf-8").splitlines()
txt = " ".join(l.strip() for l in T[2540:3680])
txt = re.sub(r"\s+", " ", txt)
ANCH = re.compile(r"(B\.M\., [A-Z][A-Za-z.]* ?(?:[A-Z]\.? ?)?[A-Za-z0-9]{0,6}\.? ?[ivxlcIVXLC0-9]{0,6}|Paris, [^,.]{3,40}|Berlin, [^,.]{3,30}|Florence, [^,.]{3,40}|Munich, [^,.]{3,30}|Vienna, [^,.]{3,30}|Bodl\., [^,.]{3,30}|Oxford, [^,.]{3,40}|Cambridge, [^,.]{3,40}|Rome, [^,.]{3,30}|Venice, [^,.]{3,30}|Trin\. Coll\.[^,.]{0,30}|Vat\. [^,.]{3,30}|Cod\. [^,.]{3,30})")
DATE = re.compile(r"((?:c\. ?|after |After |aft\. ?|before )?1[34]\d\d(?: ?\(\?\))?(?: ?[-,] ?(?:1[34])?\d\d)*|XIV ?c\.?(?: \([a-z0-9. ]+\))?|XV ?c\.?(?: \([a-z0-9. ]+\))?|Late XIV or early XV)")
rows = []; last = 0
for m in ANCH.finditer(txt):
    pre = txt[max(last, m.start() - 70):m.start()]
    dm = list(DATE.finditer(pre))
    if not dm: last = m.end(); continue
    d = dm[-1].group(1).strip()
    after = txt[m.end():m.end() + 140]
    after = re.split(r"\s\d{1,2} ?[.,] ?(?:c\. |XV|XIV|1[34]\d\d)", after)[0]
    yrs = [int(y) for y in re.findall(r"1[34]\d\d", d)]
    if yrs: ds, de = min(yrs), max(yrs)
    elif d.startswith("XIV"): ds, de = 1301, 1400
    elif d.startswith("XV"): ds, de = 1401, 1500
    else: ds, de = 1350, 1425
    if "(early" in d or "(beg" in d:
        de = ds + 40 if yrs else de
    tail = re.split(r",\s*ff?\b|\.\s+(?=[A-Z][a-z])|,\s*(?=[A-Z][a-z]{3})|\s\(", after)[0]
    full = m.group(1).strip(" ,.") + (" " + tail.strip(" ,.") if len(tail) < 18 else "")
    rows.append(dict(shelfmark=full, date_text=d, date_start=ds, date_end=de, context=after.strip(" ,.")))
    last = m.end()
with open(BASE / "data_library/finding_aids/hill1915_rows.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows)); [print(r) for r in rows[:12]]
