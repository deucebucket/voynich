#!/usr/bin/env python3
"""Round 101: cut and trace the Lübsche Sammlung marks (Homeyer 1870, Taf. XIII-XVI, nos. 1-364).

Source: archive.org diehausundhofma00homegoog (Google scan, Oxford copy), plates at pdf pages 482 (XIII),
483 (XIV), 486 (XV), 487 (XVI), extracted at native 600 dpi with pdfimages.  Each plate is segmented with
homeyer_seg.py (rows of printed numbers above rows of marks, numbered in reading order from the plate's first
number); the number of labels found must equal the plate's expected count, else the plate is rejected.
Outputs per mark an SVG (plate101.trace_svg), and per plate an overlay (scan | coloured masks with numbers) and
a sheet of check tiles (scan crop incl. printed number | SVG rasterised back) for checking by eye.
Usage: python3 -I 1012a_homeyer_cut.py <H.pdf> <work dir> <out svg dir>"""
import sys, json, pathlib, subprocess, tempfile, shutil
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cv2  # noqa: E402
import numpy as np  # noqa: E402
from plate101 import load_ink, trace_svg, render_svg_mask  # noqa: E402
from homeyer_seg import segment  # noqa: E402

PLATES = [("XIII", 482, 1, 89), ("XIV", 483, 90, 184), ("XV", 486, 185, 274), ("XVI", 487, 275, 364)]
pdf, work, svg_dir = map(pathlib.Path, sys.argv[1:4])
work.mkdir(parents=True, exist_ok=True); svg_dir.mkdir(parents=True, exist_ok=True)
qa = {}
for taf, page, first, last in PLATES:
    png = work / f"plate_{taf}_p{page}.png"
    if not png.exists():
        tmp = pathlib.Path(tempfile.mkdtemp(dir=work))
        subprocess.run(["pdfimages", "-png", "-f", str(page), "-l", str(page), str(pdf), str(tmp / "i")], check=True)
        shutil.move(str(max(tmp.glob("i-*.png"), key=lambda q: q.stat().st_size)), png)
        shutil.rmtree(tmp)
    g, ink = load_ink(png)
    marks, rows = segment(ink, first)
    n = len(marks); exp = last - first + 1
    empty = [m["no"] for m in marks if m.get("empty")]
    print(taf, "labels", n, "expected", exp, "rows", [len(r["labels"]) for r in rows], "empty", empty, flush=True)
    if n != exp or empty:
        qa[taf] = {"error": f"label count {n} != {exp} or empty {empty}"}
        continue
    vis = np.full(g.shape + (3,), 255, np.uint8)
    cols = [(220, 0, 0), (0, 150, 0), (0, 0, 220), (200, 0, 200), (0, 160, 160), (150, 100, 0)]
    tiles = []
    for i, o in enumerate(marks):
        no = o["no"]
        svg, pngm, eps = trace_svg(o["mask"])
        (svg_dir / f"homeyer_luebeck_{no}.svg").write_text(svg)
        x, y, w, h = o["mask_bbox"]; c = cols[i % 6]
        vis[y:y + h, x:x + w][o["mask"] > 0] = c
        lx, ly, lw, lh = o["label_bbox"]
        cv2.rectangle(vis, (lx, ly), (lx + lw, ly + lh), c, 3)
        cv2.putText(vis, str(no), (x, y + h + 60), cv2.FONT_HERSHEY_SIMPLEX, 2, c, 5)
        X0, Y0 = max(min(x, lx) - 20, 0), max(min(y, ly) - 20, 0)
        X1, Y1 = max(x + w, lx + lw) + 20, max(y + h, ly + lh) + 20
        scan = g[Y0:Y1, X0:X1]
        back = (255 - render_svg_mask(svg) * 255).astype(np.uint8)
        H = 260
        a = cv2.resize(scan, (max(1, int(scan.shape[1] * H / scan.shape[0])), H), interpolation=cv2.INTER_AREA)
        b = cv2.resize(back, (max(1, int(back.shape[1] * H / back.shape[0])), H), interpolation=cv2.INTER_AREA)
        t = np.hstack([a, np.full((H, 8), 160, np.uint8), b])
        t = cv2.copyMakeBorder(t, 40, 4, 4, 4, cv2.BORDER_CONSTANT, value=255)
        cv2.putText(t, f"id {no}", (6, 30), cv2.FONT_HERSHEY_SIMPLEX, 1.0, 0, 2)
        tiles.append(t)
        qa[str(no)] = {"plate": taf, "pdf_page": page, "row": o["row"], "mask_bbox": o["mask_bbox"],
                       "label_bbox": o["label_bbox"], "n_comps": o["n_comps"], "svg_bytes": len(svg.encode()), "trace_eps": eps}
    both = np.hstack([cv2.cvtColor(g, cv2.COLOR_GRAY2BGR), vis])
    cv2.imwrite(str(work / f"overlay_{taf}.png"), cv2.resize(both, None, fx=0.3, fy=0.3, interpolation=cv2.INTER_AREA))
    # tiles sheet: 6 per row
    TW = 330
    rr = []
    for k in range(0, len(tiles), 6):
        row = [cv2.resize(t, (TW, int(t.shape[0] * TW / t.shape[1]))) if t.shape[1] > TW else
               cv2.copyMakeBorder(t, 0, 0, 0, TW - t.shape[1], cv2.BORDER_CONSTANT, value=255) for t in tiles[k:k + 6]]
        hh = max(t.shape[0] for t in row)
        row = [cv2.copyMakeBorder(t, 0, hh - t.shape[0], 0, 3, cv2.BORDER_CONSTANT, value=120) for t in row]
        while len(row) < 6:
            row.append(np.full((hh, TW + 3), 255, np.uint8))
        rr.append(np.hstack(row))
    for s in range(0, len(rr), 8):
        cv2.imwrite(str(work / f"tiles_{taf}_{s // 8}.png"), np.vstack(rr[s:s + 8]))
(work / "cut_qa.json").write_text(json.dumps(qa, indent=0))
