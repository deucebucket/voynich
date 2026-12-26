#!/usr/bin/env python3
"""Round 101: per-page OCR text (pdftotext -raw) of Briquet, Les Filigranes (1907), from the archive.org *_text.pdf files.
Usage: python3 -I 1010a_briquet_pagetext.py <dir with B{1..4}_text.pdf> <out.json>
Writes {"1": ["page1 text", ...], ...} (index 0 = pdf page 1). Text is Google/IA OCR, used only to locate
entries; every quoted date is re-checked against the page image (see 1010b)."""
import sys, json, subprocess, pathlib
from concurrent.futures import ThreadPoolExecutor
src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
res = {}
for v in "1234":
    pdf = src / f"B{v}_text.pdf"
    n = int([l for l in subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout.splitlines() if l.startswith("Pages:")][0].split()[1])
    def one(p):
        return subprocess.run(["pdftotext", "-raw", "-f", str(p), "-l", str(p), str(pdf), "-"], capture_output=True, text=True).stdout
    with ThreadPoolExecutor(8) as ex:
        res[v] = list(ex.map(one, range(1, n + 1)))
    print(v, n, sum(1 for t in res[v] if t.strip()))
out.write_text(json.dumps(res, ensure_ascii=False))
