#!/usr/bin/env python3
"""Round 101: second, independent OCR of the eligible Briquet text entries (1010d).

The text page (and the page after it, for entries that run over) is extracted at 600 dpi from the IA scan
(B{v}.pdf, pdfimages), OCR'd with tesseract (fra, automatic page segmentation, so the two columns are read
separately), the entry is cut out the same way as in 1010b, and its years are extracted with the same
briquet_text.split_years.  An entry's dates count as text-verified when the set of main + "Var. ident." years
from this OCR equals the set from the IA OCR text layer.  Disagreements are listed for checking by eye.
Usage: python3 -I 1010e_briquet_text_ocr2.py <dir with B{1..4}.pdf> <cache dir> <eligible.json> <out.json>"""
import sys, re, json, subprocess, pathlib, tempfile, shutil
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from briquet_text import split_years  # noqa: E402

src, cache, selp, out = map(pathlib.Path, sys.argv[1:5])
cache.mkdir(parents=True, exist_ok=True)
sel = json.loads(selp.read_text())


def page_text(v, p):
    t = cache / f"v{v}_p{p:04d}.txt"
    if t.exists():
        return t.read_text()
    tmp = pathlib.Path(tempfile.mkdtemp(dir=cache))
    subprocess.run(["pdfimages", "-png", "-f", str(p), "-l", str(p), str(src / f"B{v}.pdf"), str(tmp / "i")], check=True)
    img = max(tmp.glob("i-*.png"), key=lambda q: q.stat().st_size)
    r = subprocess.run(["tesseract", str(img), "stdout", "-l", "fra", "--psm", "3"], capture_output=True)
    shutil.rmtree(tmp)
    txt = r.stdout.decode("utf-8", "replace")
    t.write_text(txt)
    return txt


def fmt(no):
    return f"{no // 1000}.{no % 1000:03d}" if no >= 10000 else str(no)


def cut(txt, no):
    lines = [l.strip() for l in txt.splitlines()]
    pat = re.compile(r"^" + re.escape(fmt(no)) + r"\s?[.,]\s")
    nxt = re.compile(r"^(\d{1,2}\.\d{3}|\d{1,5})\s?[.,]\s")
    for i, l in enumerate(lines):
        if pat.match(l):
            buf = [l]
            for l2 in lines[i + 1:]:
                m = nxt.match(l2)
                if m and no < int(m.group(1).replace(".", "")) <= no + 6:
                    break
                if l2:
                    buf.append(l2)
            return re.sub(r"(\w)- (\w)", r"\1\2", " ".join(buf))
    return None


pages = sorted({(e["vol"], e["pdf_page"]) for e in sel} | {(e["vol"], e["pdf_page"] + 1) for e in sel})
with ThreadPoolExecutor(8) as ex:
    texts = dict(zip(pages, ex.map(lambda vp: page_text(*vp), pages)))
res = []
for e in sel:
    t1 = texts[(e["vol"], e["pdf_page"])]
    t = cut(t1, e["no"])
    if t and len(t) < 120 and not re.search(r"\.\s*$", t):      # entry continues on the next page
        t = t + " " + (texts[(e["vol"], e["pdf_page"] + 1)].split("\n\n", 1)[0])
    y2 = split_years(t) if t else None
    s1 = set(e["years"]["main"] + e["years"]["ident"])
    s2 = set(y2["main"] + y2["ident"]) if y2 else None
    res.append({"no": e["no"], "ia_text": e["text"], "ocr2_text": t, "ia_years": sorted(s1),
                "ocr2_years": sorted(s2) if s2 is not None else None, "agree": s1 == s2})
out.write_text(json.dumps(res, ensure_ascii=False, indent=0))
print("checked", len(res), "agree", sum(r["agree"] for r in res), "not found", sum(r["ocr2_text"] is None for r in res))
