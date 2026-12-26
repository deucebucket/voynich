#!/usr/bin/env python3
"""Round 101: index the plate pages of Briquet, Les Filigranes (1907, IA BriquetLesFiligranes1..4).

Every pdf page that is not a dictionary text page (see 1010b) is extracted at its native 600 dpi bitonal
resolution (pdfimages), the top strip is OCR'd with tesseract, and the running head "2407 - 2417  Balance"
is parsed into the range of facsimile numbers on that plate.  Pages are cached as PNG under <cache>.
Usage: python3 -I 1010c_briquet_plate_index.py <dir with B{1..4}.pdf + pages_raw.json> <cache dir> <out.json>"""
import sys, re, json, subprocess, pathlib, tempfile, shutil
from concurrent.futures import ThreadPoolExecutor
import cv2
import numpy as np

src, cache, out = map(pathlib.Path, sys.argv[1:4])
cache.mkdir(parents=True, exist_ok=True)
pages = json.loads((src / "pages_raw.json").read_text())
ENTRY = re.compile(r"^(\d{1,2}\.\d{3}|\d{1,4})\s?\.\s")
RANGE = re.compile(r"(?<![\d.,])(\d{1,2}[.,]?\d{3}|\d{1,3})\s*[-–—~]?\s*(\d{1,2}[.,]?\d{3}|\d{1,3})(?![\d])")


def page_png(v, p):
    f = cache / f"v{v}_p{p:04d}.png"
    if not f.exists():
        tmp = pathlib.Path(tempfile.mkdtemp(dir=cache))
        subprocess.run(["pdfimages", "-png", "-f", str(p), "-l", str(p), str(src / f"B{v}.pdf"), str(tmp / "i")], check=True)
        imgs = sorted(tmp.glob("i-*.png"), key=lambda q: q.stat().st_size, reverse=True)
        shutil.move(str(imgs[0]), f)
        shutil.rmtree(tmp)
    return f


def head(v, p):
    f = page_png(v, p)
    g = cv2.imread(str(f), 0)
    if g is None:
        return None
    top = g[: int(g.shape[0] * 0.07)]
    if top.mean() < 128:          # inverted bitonal
        top = 255 - top
    small = cv2.resize(top, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    ok, buf = cv2.imencode(".png", small)
    r = subprocess.run(["tesseract", "stdin", "stdout", "--psm", "6", "-l", "fra"], input=buf.tobytes(),
                       capture_output=True)
    txt = r.stdout.decode("utf-8", "replace")
    rng = None
    for m in RANGE.finditer(txt.replace(" .", ".")):
        a, b = (int(re.sub(r"[.,]", "", x)) for x in m.groups())
        if 0 < b - a < 60:
            rng = [a, b]
            break
    motif = re.sub(r"[\d\-–—~.,]+", " ", txt).strip()
    return {"vol": int(v), "pdf_page": p, "range": rng, "head_ocr": " ".join(txt.split()), "motif_ocr": " ".join(motif.split())}


jobs = []
for v in "1234":
    for p0, txt in enumerate(pages[v]):
        lines = [l.strip() for l in txt.splitlines() if l.strip()]
        if sum(1 for l in lines if ENTRY.match(l)) < 2 and len(txt) < 1500:
            jobs.append((v, p0 + 1))
with ThreadPoolExecutor(8) as ex:
    res = [r for r in ex.map(lambda j: head(*j), jobs) if r]
out.write_text(json.dumps(res, ensure_ascii=False, indent=0))
print("plate-candidate pages", len(res), "with range", sum(1 for r in res if r["range"]))
