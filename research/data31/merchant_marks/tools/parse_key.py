#!/usr/bin/env python3
"""Parse the Abbots Leigh 'Hudd's Identifications of the Marks' PDF text (pdftotext -layout) into entries.
Usage: parse_key.py key.txt out.json"""
import re, sys, json
lines = open(sys.argv[1], encoding="utf-8").read().replace("\f", "\n").splitlines()
panel = None; ents = []; cur = None
head = re.compile(r"^(Top|Center|Bottom)\s+(Left|Right)\s+Panel,\s+(Top|Middle|Bottom)\s+Line:")
item = re.compile(r"^\s*(\d)\s*\((\d+)\)\.?\s*(.*)$")
for ln in lines:
    m = head.match(ln.strip())
    if m: panel = ln.strip().rstrip(":"); cur = None; continue
    m = item.match(ln)
    if m:
        cur = {"hudd_no": int(m.group(2)), "key_panel": panel, "key_pos": int(m.group(1)), "text": m.group(3).strip()}
        ents.append(cur); continue
    if cur and ln.strip() and not ln.strip().startswith("HUDD"):
        cur["text"] += " " + ln.strip()
MON = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
for e in ents:
    t = re.sub(r"\s+", " ", e["text"]); e["text"] = t
    m = re.search(r"inscribed\s+(.+?)(?:,|\.\s| is on| on a| attached| are on)", t)
    e["inscription"] = m.group(1).strip() if m else None
    d = re.search(rf"(?:dated\s+|of\s+)?((?:{MON}\s+\d+(?:st|nd|rd|th)?,?\s*)?(?:\d+(?:st|nd|rd|th)\s+{MON},?\s*)?[l1]?\d{{3}}[0-9l]|\d+\s+(?:Edward|Richard)\s+I+I*\s*\([^)]*\)|about\s+\d{{4}})", t)
    # first explicit year 1200-1699 (OCR 'l' for '1' normalised)
    t2 = t.replace("l375", "1375").replace("l280", "1280").replace("l1th", "11th")
    y = re.search(r"\b(1[2-6]\d\d)\b", t2)
    e["year"] = int(y.group(1)) if y else None
    dt = re.search(rf"((?:dated\s+)?(?:{MON}\s+\d+(?:st|nd|rd|th)?,?\s+)?\b1[2-6]\d\d\b)", t2)
    e["date_text"] = dt.group(1) if dt else None
    c = re.search(r"((?:late|early|end of the|middle)?\s*(?:the\s+)?(\w+) century)", t, re.I)
    e["century_text"] = c.group(0).strip() if (c and e["year"] is None) else None
    ins = e["inscription"]
    if ins and re.search(r"[A-Z]{3}", ins) and "illegible" not in t[:200]:
        own = re.sub(r"\b(S|SIG|SIGIL|SIGILL|SIGILLVM|SIGILLUM)\b\s*•?", "", ins).replace("•", " ")
        e["owner_from_inscription"] = " ".join(own.split()).title() or None
    else:
        e["owner_from_inscription"] = None
    e["uncertain"] = [k for k in ("year", "inscription", "owner_from_inscription") if e[k] is None]
    e["uncertain"].append("owner_name_not_machine_extracted; see text")
ents.sort(key=lambda e: e["hudd_no"])
json.dump(ents, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
nos = [e["hudd_no"] for e in ents]
print(len(ents), "missing:", sorted(set(range(34, 124)) - set(nos)), "dups:", len(nos) - len(set(nos)))
