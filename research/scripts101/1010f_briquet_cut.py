#!/usr/bin/env python3
"""Round 101: pick, cut and trace the Briquet facsimiles from the plate pages.

Candidates: eligible entries (1010d) whose main + "Var. ident." years agree between the IA OCR and the
tesseract re-OCR (1010e).  Per motif class the candidates are ranked: first PER_CLASS picks spread evenly over
the class's number order (numpy.linspace), then the remaining candidates by distance in rank to those picks
(used only as replacements when a pick cannot be cut).  The first PER_CLASS candidates per class that cut
cleanly are kept.

Cutting: the plate page is located from the running-head ranges (1010c; pages without a readable head are
searched between their neighbours), the page is segmented once (briquet_seg.py: label OCR, chain-line and
laid-line-scale removal, ink assigned to the label below it) and the mark whose label OCR equals the number is
traced to SVG (plate101.trace_svg).  For QA every kept mark gets a check tile (scan crop of mark + printed number
left, the SVG rasterised back right); tiles are assembled into sheets that were inspected by eye.
Usage: python3 -I 1010f_briquet_cut.py <pages_png dir> <plates.json> <eligible.json> <ocr2.json> <out svg dir> <work dir>"""
import sys, json, pathlib
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cv2  # noqa: E402
import numpy as np  # noqa: E402
from plate101 import load_ink, trace_svg, render_svg_mask  # noqa: E402
from briquet_seg import segment  # noqa: E402

PER_CLASS = 8
png_dir, plates_p, elig_p, ocr2_p, svg_dir, work = map(pathlib.Path, sys.argv[1:7])
svg_dir.mkdir(parents=True, exist_ok=True); work.mkdir(parents=True, exist_ok=True)
(work / "tiles").mkdir(exist_ok=True)
plates = json.loads(plates_p.read_text())
elig = json.loads(elig_p.read_text())
agree = {r["no"] for r in json.loads(ocr2_p.read_text()) if r["agree"]}


def plate_vol(no):
    # the plates of a letter range sit in the same volume as its text (1907 edition)
    for v, (a, b) in {1: (1, 3646), 2: (3647, 7877), 3: (7878, 12395), 4: (12396, 16112)}.items():
        if a <= no <= b:
            return v


def candidate_pages(no):
    vol = plate_vol(no)
    P = [p for p in plates if p["vol"] == vol]
    hit = [p for p in P if p["range"] and p["range"][0] <= no <= p["range"][1]]
    if hit:
        return [(vol, p["pdf_page"], (p["range"][0], p["range"][1])) for p in hit]
    lo = max([p["pdf_page"] for p in P if p["range"] and p["range"][1] < no], default=None)
    hi = min([p["pdf_page"] for p in P if p["range"] and p["range"][0] > no], default=None)
    if lo is None or hi is None or hi - lo > 6:
        return []
    return [(vol, p["pdf_page"], None) for p in P if lo < p["pdf_page"] < hi]


# ---- ranking per class
ranked = {}
for e in elig:
    if e["no"] in agree:
        ranked.setdefault(e["motif_norm"], []).append(e)
order = {}
for c, L in ranked.items():
    L.sort(key=lambda e: e["no"])
    picks = sorted(set(np.linspace(0, len(L) - 1, min(PER_CLASS, len(L))).round().astype(int).tolist()))
    rest = sorted(set(range(len(L))) - set(picks), key=lambda i: min(abs(i - p) for p in picks))
    order[c] = [L[i] for i in picks + rest]

# ---- segment pages lazily, each page once
_pages = {}


def page_seg(vol, page, rng):
    key = (vol, page)
    if key not in _pages:
        g, ink = load_ink(png_dir / f"v{vol}_p{page:04d}.png")
        valid = set(range(rng[0], rng[1] + 1)) if rng else None
        out, labels, orph, rem = segment(g, ink, valid)
        _pages[key] = (g, out, rem)
    return _pages[key]


def try_cut(e):
    no = e["no"]
    for vol, page, rng in candidate_pages(no):
        g, out, rem = page_seg(vol, page, rng)
        m = [o for o in out if o["no"] == no]
        if len(m) == 1:
            return vol, page, rng, g, m[0], rem
    return None


def tile(no, vol, page, g, o, svg):
    x, y, w, h = o["mask_bbox"]; lx, ly, lw, lh = o["label_bbox"]
    X0, Y0 = max(min(x, lx) - 30, 0), max(y - 30, 0)
    X1, Y1 = max(x + w, lx + lw) + 30, max(y + h, ly + lh) + 30
    scan = g[Y0:Y1, X0:X1]
    back = (255 - render_svg_mask(svg) * 255).astype(np.uint8)
    H = 420
    a = cv2.resize(scan, (max(1, int(scan.shape[1] * H / scan.shape[0])), H), interpolation=cv2.INTER_AREA)
    b = cv2.resize(back, (max(1, int(back.shape[1] * H / back.shape[0])), H), interpolation=cv2.INTER_AREA)
    t = np.hstack([a, np.full((H, 12), 160, np.uint8), b])
    t = cv2.copyMakeBorder(t, 50, 6, 6, 6, cv2.BORDER_CONSTANT, value=255)
    cv2.putText(t, f"id {no}  v{vol} p{page}", (8, 38), cv2.FONT_HERSHEY_SIMPLEX, 1.1, 0, 2)
    cv2.imwrite(str(work / "tiles" / f"{no}.png"), t)


def do_class(c):
    kept, failed = [], []
    for e in order[c]:
        if len(kept) >= PER_CLASS:
            break
        r = try_cut(e)
        if r is None:
            failed.append(e["no"]); continue
        vol, page, rng, g, o, rem = r
        svg, png, eps = trace_svg(o["mask"])
        (svg_dir / f"briquet_{e['no']}.svg").write_text(svg)
        tile(e["no"], vol, page, g, o, svg)
        kept.append({"no": e["no"], "motif": c, "vol": vol, "plate_pdf_page": page, "plate_range": rng,
                     "mask_bbox": o["mask_bbox"], "label_bbox": o["label_bbox"], "n_blobs": o["n_blobs"],
                     "svg_bytes": len(svg.encode()), "trace_eps": eps, "removed_on_page": rem})
    return c, kept, failed


with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(do_class, sorted(order)))
qa = {"kept": [k for _, ks, _ in res for k in ks], "failed": {c: f for c, _, f in res}}
(work / "cut_qa.json").write_text(json.dumps(qa, indent=0, ensure_ascii=False))
for c, ks, f in res:
    print(f"{c:32s} kept {len(ks)} failed {len(f)}")
print("kept", len(qa["kept"]))

# contact sheets: 3 tiles per row, 6 rows per sheet, in id order
tiles = [(k["no"], cv2.imread(str(work / "tiles" / f"{k['no']}.png"), 0)) for k in sorted(qa["kept"], key=lambda k: k["no"])]
TW = 640
rows = []
for k in range(0, len(tiles), 3):
    row = []
    for no, t in tiles[k:k + 3]:
        if t.shape[1] > TW:
            t = cv2.resize(t, (TW, int(t.shape[0] * TW / t.shape[1])), interpolation=cv2.INTER_AREA)
        else:
            t = cv2.copyMakeBorder(t, 0, 0, 0, TW - t.shape[1], cv2.BORDER_CONSTANT, value=255)
        row.append(t)
    hh = max(t.shape[0] for t in row)
    row = [cv2.copyMakeBorder(t, 0, hh - t.shape[0], 0, 4, cv2.BORDER_CONSTANT, value=255) for t in row]
    while len(row) < 3:
        row.append(np.full((hh, TW + 4), 255, np.uint8))
    rows.append(np.hstack(row))
for old in work.glob("sheet_*.png"):
    old.unlink()
for s in range(0, len(rows), 6):
    sheet = np.vstack([cv2.copyMakeBorder(r, 0, 4, 0, 0, cv2.BORDER_CONSTANT, value=120) for r in rows[s:s + 6]])
    cv2.imwrite(str(work / f"sheet_{s // 6:02d}.png"), sheet)
