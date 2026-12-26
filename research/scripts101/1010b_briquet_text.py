#!/usr/bin/env python3
"""Round 101: parse the dictionary entries of Briquet, Les Filigranes (Geneva 1907), from the IA OCR text layer.

Input: the four archive.org *_text.pdf files (BriquetLesFiligranes1..4, Google scan, Public Domain Mark).
Usage: python3 -I 1010b_briquet_text.py <dir with pages_raw.json from 1010a> <out_entries.json>

For every numbered entry ("2414. 30x43. Troyes, 1387. A. Aube ... Var. ident. : Paris, 1387.") it records
volume, pdf page (1-based, of the IA item), printed page (from the running head), motif (running head),
the nearest sub-heading above it, the raw entry text, and the years split into
  main   : years in the entry before "Var." / "Voy." (Briquet's own dated document),
  ident  : years after "Var. ident." (identical variants Briquet saw, dated documents),
  simil  : years after "Var. simil." (similar, not identical: NOT used for dating),
  voy    : years in "Voy." references to other repertories (NOT used for dating).
Years are 4-digit 1270-1600, with Briquet's abbreviated ranges expanded ("1409-37" -> 1409, 1437).
This is OCR; 1010e re-reads every selected entry with a second OCR (tesseract) from the page image."""
import sys, re, json, subprocess, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from briquet_text import YEAR, split_years  # noqa: E402

src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])   # src holds pages_raw.json
NUM = r"(\d{1,2}\.\d{3}|\d{1,4})"
ENTRY = re.compile(r"^" + NUM + r"\s?\.\s")
HEAD = re.compile(r"^(?:(?P<pp1>\d{1,3})\s+(?P<r1>" + NUM + r"\s?-\s?" + NUM + r")\s+(?P<m1>[A-ZÉÈ][^\d]{2,60}?)\.?\s*$"
                  r"|(?P<m2>[A-ZÉÈ][^\d]{2,60}?)\.?\s+(?P<r2>" + NUM + r"\s?-\s?" + NUM + r")\s+(?P<pp2>\d{1,3})\s*$)")


def n(s):
    return int(s.replace(".", ""))


def pdf_pages(pdf):
    info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
    return int(re.search(r"Pages:\s+(\d+)", info).group(1))


pages = json.loads((src / "pages_raw.json").read_text())   # from 1010a_briquet_pagetext.py
entries = {}
for v in "1234":
    # pass 1: candidate entry starts (vol, page, line index, number) and running heads
    cands, heads, plines = [], {}, {}
    for p0, txt in enumerate(pages[v]):
        p = p0 + 1
        lines = [l.strip() for l in txt.splitlines() if l.strip()]
        if sum(1 for l in lines if ENTRY.match(l)) < 2 and len(txt) < 1500:
            continue                       # plate page or blank
        plines[p] = lines
        for l in lines[:4]:
            h = HEAD.match(l)
            if h:
                heads[p] = (int(h.group("pp1") or h.group("pp2")), (h.group("m1") or h.group("m2")).strip(" ."))
                break
        for i, l in enumerate(lines):
            m = ENTRY.match(l)
            if m:
                cands.append((p, i, n(m.group(1))))
    # pass 2: longest chain of increasing numbers with gaps <= 200 (drops stray line-start numbers)
    L = len(cands); best = [1] * L; prv = [-1] * L
    for j in range(L):
        for i in range(max(0, j - 300), j):
            d = cands[j][2] - cands[i][2]
            if 0 < d <= 200 and best[i] + 1 > best[j]:
                best[j] = best[i] + 1; prv[j] = i
    j = max(range(L), key=lambda k: best[k]); chain = set()
    while j >= 0:
        chain.add(j); j = prv[j]
    starts = {(cands[k][0], cands[k][1]): cands[k][2] for k in chain}
    # pass 3: assemble entry texts
    cur = None; motif = None; pp = None; sub = None
    for p in sorted(plines):
        if p in heads:
            pp, motif = heads[p]
        else:
            pp = None
        for i, l in enumerate(plines[p]):
            if (p, i) in starts:
                if cur:
                    entries[cur["no"]] = cur
                cur = {"no": starts[(p, i)], "vol": int(v), "pdf_page": p, "printed_page": pp, "motif": motif,
                       "subheading": sub, "text": l}
                continue
            if cur is None or (i < 3 and HEAD.match(l)):
                continue
            if (len(l) < 90 and l[0].isupper() and l.endswith(".") and not YEAR.search(l)
                    and not re.match(r"^(A\.|Var|Voy|Ibid|Bruxelles|Stadt|Staats|Collect|Cptes|n°)", l)
                    and cur["text"].rstrip().endswith(".")):
                sub = l.rstrip(".")
                continue
            cur["text"] += " " + l
    if cur:
        entries[cur["no"]] = cur
    print("vol", v, "candidates", L, "chain", len(chain), "range", min(cands[k][2] for k in chain), max(cands[k][2] for k in chain), flush=True)

for e in entries.values():
    t = re.sub(r"(\w)- (\w)", r"\1\2", e["text"])
    e["text"] = t
    e["years"] = split_years(t)
out.write_text(json.dumps(sorted(entries.values(), key=lambda e: e["no"]), ensure_ascii=False, indent=0))
print("entries", len(entries))
