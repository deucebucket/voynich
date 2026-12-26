#!/usr/bin/env python3
"""Round 101: cut and trace notarial signs (signa notarii) from dated instruments, 1350-1450.

Each sign is cut from the source photograph with a hand-set box (SPECS, pixel coordinates of the downloaded
file), the crop is upscaled 2x, the parchment is flattened (division by a closing + median background), ink is thresholded, components
touching the box edge (neighbouring text; the largest component is always kept) and specks are dropped, and the rest is traced (plate101.trace_svg).
A check tile (photo crop | SVG rasterised back) per sign is written for checking by eye.
Usage: python3 -I 1013c_notarial_cut.py <var/sources/notarial> <out svg dir> <work dir>"""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cv2  # noqa: E402
import numpy as np  # noqa: E402
from plate101 import trace_svg, render_svg_mask  # noqa: E402

src, svg_dir, work = map(pathlib.Path, sys.argv[1:4])
svg_dir.mkdir(parents=True, exist_ok=True); work.mkdir(parents=True, exist_ok=True)
# id, file (relative to src), box x0, y0, x1, y1, threshold (fraction of local background brightness, or 'otsu')
SPECS = [
    ("notarial_heidelberg_barth25_1351", "heidelberg/barth25.jpg", (270, 1950, 520, 2182), 0.70),
    ("notarial_heidelberg_barth42_1395", "heidelberg/barth42.jpg", (200, 1890, 480, 2268), 0.72),
    ("notarial_heidelberg_barth56_1402", "heidelberg/barth56.jpg", (255, 925, 515, 1265), 0.72),
    ("notarial_heidelberg_barth58_1404_wild", "heidelberg/barth58.jpg", (200, 1525, 440, 1750), 0.70),
    ("notarial_heidelberg_barth84_1440", "heidelberg/barth84.jpg", (265, 1420, 440, 1570), 0.72),
    ("notarial_braunschweig_gerwin_hameln_1445", "commons/n04.jpg", (230, 1360, 820, 2010), "otsu"),
    ("notarial_speyer_selbach_1442", "commons/n10.jpg", (60, 290, 364, 775), 0.72),
    ("notarial_kritzelmor_1436", "commons/n05.jpg", (120, 255, 660, 905), 0.72),
]
qa = {}
tiles = []
for sid, f, (x0, y0, x1, y1), thr in SPECS:
    g = cv2.imread(str(src / f), cv2.IMREAD_COLOR)
    c = g[y0:y1, x0:x1]
    c = cv2.resize(c, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)      # 2x for smoother outlines
    gray = cv2.GaussianBlur(c.min(axis=2).astype(np.float32), (0, 0), 1.2)  # darkest channel: brown ink
    bg = cv2.morphologyEx(gray.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
    bg = cv2.medianBlur(bg, 31).astype(np.float32)                          # local parchment brightness
    if thr == "otsu":     # painted sign with a large dark ground: one global (Otsu) threshold
        t, _ = cv2.threshold(gray.astype(np.uint8), 0, 255, cv2.THRESH_OTSU)
        ink = (gray < t).astype(np.uint8)
    else:
        ink = ((gray / np.maximum(bg, 1)) < thr).astype(np.uint8)
    n, l, st, _ = cv2.connectedComponentsWithStats(ink, connectivity=8)
    keep = np.zeros(n, bool)
    H, W = ink.shape
    big = 1 + int(np.argmax(st[1:, 4])) if n > 1 else 0
    for k in range(1, n):
        x, y, w, h, a = st[k]
        if a < 60:
            continue
        if k != big and (x == 0 or y == 0 or x + w >= W or y + h >= H):
            continue
        keep[k] = True
    m = keep[l].astype(np.uint8)
    svg, png, eps = trace_svg(m, eps=1.2)
    (svg_dir / f"{sid}.svg").write_text(svg)
    back = (255 - render_svg_mask(svg) * 255).astype(np.uint8)
    Ht = 360
    a = cv2.resize(cv2.cvtColor(c, cv2.COLOR_BGR2GRAY), (int(W * Ht / H), Ht), interpolation=cv2.INTER_AREA)
    b = cv2.resize(back, (int(back.shape[1] * Ht / back.shape[0]), Ht), interpolation=cv2.INTER_AREA)
    t = np.hstack([a, np.full((Ht, 8), 128, np.uint8), b])
    t = cv2.copyMakeBorder(t, 36, 4, 4, 4, cv2.BORDER_CONSTANT, value=255)
    cv2.putText(t, sid, (4, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.7, 0, 2)
    tiles.append(t)
    qa[sid] = {"file": f, "box": [x0, y0, x1, y1], "threshold": thr, "svg_bytes": len(svg.encode()), "trace_eps": eps}
    print(sid, len(svg.encode()))
TW = max(t.shape[1] for t in tiles)
sheet = np.vstack([cv2.copyMakeBorder(t, 0, 4, 0, TW - t.shape[1], cv2.BORDER_CONSTANT, value=255) for t in tiles])
cv2.imwrite(str(work / "notarial_check.png"), sheet)
(work / "cut_qa.json").write_text(json.dumps(qa, indent=1))
