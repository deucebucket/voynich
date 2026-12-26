#!/usr/bin/env python3
"""Parse the numbered entries of Hudd's 'Bristol Merchant Marks' (Proc. Clifton Antiq. Club 7(2), 1911)
from the Google Books text layer (OCR, so noisy).  Usage: parse_hudd_text.py <vol7.pdf> <out.json>"""
import re, sys, json, subprocess
pdf, out = sys.argv[1], sys.argv[2]
MON = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
def page_text(p):
    return subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), "-layout", pdf, "-"], capture_output=True, text=True).stdout
paras = []   # (pdf_page, printed_page, line)
for p in range(134, 247):
    t = page_text(p)
    if len(t.split()) < 120: continue
    ls = t.splitlines()
    pr = None
    for l in ls[:3]:
        m = re.search(r"\b(\d{2,3})\b", l)
        if m and "Merchant" in l: pr = int(m.group(1))
    body, foot = [], False
    for l in ls:
        if "Merchant Marks" in l and len(l.strip()) < 60: continue
        body.append(l)
    # footnote block: trailing lines starting with a single digit reference
    cut = len(body)
    for i in range(len(body) - 1, max(len(body) - 14, 0), -1):
        if re.match(r"^\s{0,8}\d\s+[A-Z¹²³]", body[i]) or re.match(r"^\s{0,8}\d\s+(?:Seyer|Ashton|All Saints|St\. John|Braikenridge|Bristol|Barrett|Transactions)", body[i]): cut = i
    for l in body[:cut]: paras.append((p, pr, l))
ents = {}; groups = []; cur = None; expect = 1
hdr = re.compile(r"^\s{0,14}(\d{1,3})(?:\.\s{1,12}|\s{3,})(\S.*)$")
for p, pr, l in paras:
    m = hdr.match(l)
    if m and int(m.group(1)) in range(expect, expect + 26):
        n = int(m.group(1)); expect = n + 1
        cur = {"hudd_no": n, "text_pdf_page": p, "text_printed_page": pr, "text": m.group(2)}
        ents[n] = cur; continue
    g = re.match(r"^\s{0,9}(?:Nos?\.\s*)?(\d{3})\s*(?:to|and|-)\s*(\d{3})\b[.,]?\s*(.*)", l)
    if g and int(g.group(1)) < int(g.group(2)) <= 483 and int(g.group(2)) - int(g.group(1)) < 20:
        cur = {"group": [int(g.group(1)), int(g.group(2))], "text_pdf_page": p, "text_printed_page": pr, "text": g.group(3)}
        groups.append(cur); continue
    if cur is not None and l.strip(): cur["text"] += " " + l.strip()
for gp in groups:
    for n in range(gp["group"][0], gp["group"][1] + 1):
        if n not in ents:
            ents[n] = {"hudd_no": n, "text_pdf_page": gp["text_pdf_page"], "text_printed_page": gp["text_printed_page"],
                       "text": gp["text"], "group_entry": gp["group"]}
for n, e in ents.items():
    t = re.sub(r"\s+", " ", e["text"]).strip(); e["text"] = t
    t2 = t.replace("l375", "1375")
    m = re.search(r"[Ii]nscribed\s+(?:s\s*[.•]\s*|S\s*[.•]\s*|SIG\w*\s*[.•]?\s*)?(.+?)(?:,|\sis on|\son a|\sattached|\sfrom|\.\s)", t)
    e["inscription"] = m.group(1).strip() if m else None
    dm = re.search(rf"((?:{MON}\s+\d+(?:st|nd|rd|th)?,?\s+)?(?:\d+\s+(?:Edw(?:ard)?|Rich(?:ard)?|Hen(?:ry)?)\.?\s+[IVX]+\s*)?[(]?\b1[2-7]\d\d(?:[-–]\d{{1,2}})?\b)", t2)
    e["date_text"] = dm.group(1).strip() if dm else None
    y = (re.search(rf"(?:dated|[Dd]eed (?:of|dated)|[Ss]eal (?:of|on)[^.]{{0,40}}?(?:of|dated)|bond|lease|grant)[^.]{{0,40}}?\b(1[2-7]\d\d)\b", t2)
         or re.search(r"\b(1[2-7]\d\d)\b", t2))
    e["year"] = int(y.group(1)) if y else None
    e["year_basis"] = "first year near 'dated/deed' wording or first year in entry (heuristic)"
    own = re.search(r"(?:[Ss]eal of|mark of|[Mm]ark of|seal of)\s+((?:[A-Z][\w'.]+\s*){1,4}(?:(?:de|le|of|atte|la)\s+(?:[A-Z][\w']+\s*){1,2})?)", t)
    e["owner_guess"] = own.group(1).strip(" ,.") if own else None
    e["uncertain"] = [k for k in ("year", "inscription", "owner_guess") if e[k] is None]
res = [ents[k] for k in sorted(ents)]
json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)
nos = [e["hudd_no"] for e in res]
print(len(res), "max", max(nos), "missing", [i for i in range(1, max(nos) + 1) if i not in ents][:60])
