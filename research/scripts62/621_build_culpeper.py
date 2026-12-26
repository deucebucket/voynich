#!/usr/bin/env python3
"""Round 62: tokenize the Culpeper positive control (prereg PREREG62_DENOMINATIONS.md).

Keeps only the catalogue of simples and the catalogue of compounds of EEBO-TCP A35381.
Drops margin notes, TCP gaps, end-of-line hyphen marks (words re-joined), abbreviation
strokes. Lowercase, tokens = [a-z]+ or digits. Unit words -> sign tokens:
  pound/pounds/lb -> U+2114, ounce/ounces -> U+2125, drachm(s)/dram(s) -> U+0292,
  scruple(s) -> U+2108, grain(s) -> 'gr'.
Output data62/culpeper_tokens.json: list of pages [{pg, n, se, words:[[w, div_id], ...]}].
"""
import re, json, pathlib, collections

BASE = pathlib.Path(__file__).resolve().parent.parent
SRC = BASE / "data62" / "raw" / "A35381.xml"
OUT = BASE / "data62" / "culpeper_tokens.json"
UNIT = {"pound": "℔", "pounds": "℔", "lb": "℔",
        "ounce": "℥", "ounces": "℥",
        "drachm": "ʒ", "drachms": "ʒ", "dram": "ʒ", "drams": "ʒ",
        "scruple": "℈", "scruples": "℈", "grain": "gr", "grains": "gr"}
REGIONS = {"catalogue_of_simples": "simples", "catalogue_of_compounds": "compounds"}

s = SRC.read_text(encoding="utf8")
s = re.sub(r'<g ref="char:EOLhyphen"/>\s*', "", s)
s = re.sub(r'<g ref="char:EOLunhyphen"/>', " ", s)
s = re.sub(r"<g [^>]*>[^<]*</g>", "", s)
s = re.sub(r"<note\b.*?</note>", " ", s, flags=re.S)
s = re.sub(r"<gap\b.*?</gap>", " ", s, flags=re.S)
s = re.sub(r"<gap\b[^>]*/>", " ", s)
s = s.replace("&amp;", " and ").replace("〈◊〉", " ")

pages, cur = [], None
stack = []            # (div_type, div_id)
div_counter = 0
region = None         # simples / compounds / None
region_depth = None
page_id, page_n = None, None
for m in re.finditer(r"<[^>]+>|[^<]+", s):
    x = m.group(0)
    if x.startswith("<"):
        if x.startswith("<div"):
            div_counter += 1
            t = re.search(r'type="([^"]+)"', x)
            t = t.group(1) if t else ""
            stack.append((t, div_counter))
            if region is None and t in REGIONS:
                region, region_depth = REGIONS[t], len(stack)
                cur = None
        elif x.startswith("</div"):
            if stack:
                stack.pop()
            if region is not None and len(stack) < region_depth:
                region, region_depth, cur = None, None, None
        elif x.startswith("<pb"):
            f = re.search(r'facs="([^"]+)"', x)
            n = re.search(r'\bn="([^"]+)"', x)
            page_n = n.group(1) if n else None
            page_id = (f.group(1) if f else "nofacs") + ":" + str(page_n)
            cur = None
        continue
    if region is None:
        continue
    words = re.findall(r"[a-z]+|\d+", x.lower())
    if not words:
        continue
    if cur is None:
        cur = {"pg": f"{page_id}|{region}", "n": page_n, "se": region, "words": []}
        if pages and pages[-1]["pg"] == cur["pg"]:
            cur = pages[-1]
        else:
            pages.append(cur)
    did = stack[-1][1]
    for w in words:
        cur["words"].append([UNIT.get(w, w), did])

json.dump({"source": "EEBO-TCP A35381 (Culpeper, Pharmacopoeia Londinensis, London 1653), CC0",
           "pages": pages}, open(OUT, "w"), ensure_ascii=False)
c = collections.Counter((p["se"], w) for p in pages for w, _ in p["words"] if w in set(UNIT.values()))
print("pages", collections.Counter(p["se"] for p in pages))
print("tokens", collections.Counter(p["se"] for p in pages for _ in p["words"]))
print(sorted(c.items()))
