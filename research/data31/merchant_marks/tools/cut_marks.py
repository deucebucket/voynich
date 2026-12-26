#!/usr/bin/env python3
"""Cut Hudd marks 34-78 from the Abbots Leigh gate chart (circles numbered, 5 per row).
Usage: cut_marks.py <chart.png> <outdir>. Strips the circle outline, keeps the mark.
Outputs <no>.png (black on transparent) and <no>.svg (contour trace, evenodd)."""
import sys, pathlib, cv2, numpy as np
src, out = sys.argv[1], pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
rgba = cv2.imread(src, cv2.IMREAD_UNCHANGED)
if rgba.shape[2] == 4:
    a = rgba[:, :, 3:4] / 255.0
    g = (rgba[:, :, :3] * a + 255 * (1 - a)).astype(np.uint8)
    g = cv2.cvtColor(g, cv2.COLOR_BGR2GRAY)
else:
    g = cv2.cvtColor(rgba, cv2.COLOR_BGR2GRAY)
# Fixed 5x9 grid, fitted to the circle outlines of the chart (spacing ~107.8 px, radius ~52)
ordered = np.array([(139 + 107.8 * col, 110 + 107.9 * row, 52) for row in range(9) for col in range(5)])
binimg = (g < 140).astype(np.uint8) * 255
S = 4
for i, (x, y, r) in enumerate(ordered):
    no = 34 + i
    R = int(r) + 4
    x0, y0 = int(x) - R, int(y) - R
    crop = binimg[max(y0,0):y0+2*R, max(x0,0):x0+2*R]
    crop = cv2.copyMakeBorder(crop, max(-y0,0), 0, max(-x0,0), 0, cv2.BORDER_CONSTANT, value=0)
    h, w = crop.shape
    yy, xx = np.mgrid[:h, :w]
    d = np.hypot(xx - R, yy - R)
    # remove ring: the outline is the outermost dark band; drop everything beyond r-4
    inner = crop.copy(); inner[d > r - 4.5] = 0
    # drop leftover ring fragments: components touching the annulus and elongated along it
    n, lab, st, _ = cv2.connectedComponentsWithStats(inner, connectivity=8)
    for k in range(1, n):
        m = lab == k
        if st[k, cv2.CC_STAT_AREA] < 4 or d[m].min() > r - 20: inner[m] = 0  # specks and ring-arc fragments
    ys, xs = np.nonzero(inner)
    pad = 3
    ym, yM, xm, xM = ys.min()-pad, ys.max()+pad+1, xs.min()-pad, xs.max()+pad+1
    m = inner[max(ym,0):yM, max(xm,0):xM]
    big = cv2.resize(m, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
    big = cv2.GaussianBlur(big, (0, 0), 1.2); big = (big > 127).astype(np.uint8) * 255
    png = np.zeros(big.shape + (4,), np.uint8); png[:, :, 3] = big
    cv2.imwrite(str(out / f"{no}.png"), png)
    cs, hier = cv2.findContours(big, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    H, W = big.shape; paths = []
    for cnt in cs:
        if len(cnt) < 8: continue
        ap = cv2.approxPolyDP(cnt, 1.2, True)[:, 0, :]
        paths.append("M" + " L".join(f"{p[0]/S:.1f},{p[1]/S:.1f}" for p in ap) + "Z")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W/S:.1f} {H/S:.1f}" width="{W//S}" height="{H//S}">'
           f'<path fill="#000" fill-rule="evenodd" d="{" ".join(paths)}"/></svg>\n')
    (out / f"{no}.svg").write_text(svg)
print("cut", len(ordered))
