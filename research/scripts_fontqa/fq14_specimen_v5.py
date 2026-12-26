#!/usr/bin/env python3
"""Font v5 / v6 step 4b: specimens and before / after sheets (FQ_VERSION=6: v3 | v5 | v6, results_fontqa/v6/specimen/).

  results_fontqa/v5/specimen/<family>.png             glyph grid at display size (name under each glyph) + shaped
                                                       sample lines at display size (56 px) and text size (18 px)
  results_fontqa/v5/specimen/specimen_v5.pdf           all six families, one page each, plus the before / after pages
  results_fontqa/v5/specimen/before_after_<family>.png v3 | v4 | v5 for every glyph of the base set (grey, grey, black;
                                                       red name = v5 kept the v4 outline; '(prov.)' = provisional)
  results_fontqa/v5/specimen/before_after_<family>_dashboard.png  the same for the dashboard-only round-22 glyphs
"""
import json
import pathlib
import sys

import numpy as np
import cv2

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fq_common as K  # noqa: E402
import fq06_specimen as S6  # noqa: E402
import fq13_build_v5 as B5  # noqa: E402

V = B5.G5.VERSION
PREV = "v4" if V == "5" else "v5"
OUT = K.OUT / f"v{V}" / "specimen"
FAMILIES = B5.G5.FAMILIES
CELL, CELLH, SCALE, BASEY = 96, 150, 0.5, 100


def before_after(fam, names, rep, dash=False):
    stem = f"{fam}_dashboard" if dash else fam
    v3, _ = K.font_glyphs(K.BASE / "results95/font_v3/fonts" / fam / f"{stem}.ttf")
    v4, _ = K.font_glyphs(K.OUT / f"fonts_{PREV}" / fam / f"{stem}.ttf")
    v5, _ = K.font_glyphs(B5.DST / fam / f"{stem}.ttf")
    cols = 6
    w = 3 * CELL + 12
    rows = (len(names) + cols - 1) // cols or 1
    img = np.full((rows * (CELLH + 18) + 34 + 16, cols * w, 3), 255, np.uint8)
    for r in range(1, rows):
        cv2.line(img, (0, 34 + r * (CELLH + 18) - 1), (cols * w, 34 + r * (CELLH + 18) - 1), (215, 215, 215), 1)
    cv2.putText(img, f"{stem}: v3 (grey) | {PREV} (grey) | v{V} (black)   red name = v4 outline kept   (prov.) = provisional, awaiting "
                     "instance verification", (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
    s = K.PX * SCALE
    for i, n in enumerate(names):
        r, c = divmod(i, cols)
        y0, x0 = 34 + r * (CELLH + 18) + 16, c * w            # name above the glyphs
        for k, (P, col) in enumerate(((v3.get(n), (150, 150, 150)), (v4.get(n), (110, 110, 110)), (v5.get(n), (0, 0, 0)))):
            if not P:
                continue
            G = K.raster(P, scale=s, shape=(CELLH, CELL), base_row=BASEY)
            sub = img[y0:y0 + CELLH, x0 + k * CELL:x0 + (k + 1) * CELL]
            sub[G[:sub.shape[0]]] = col
        cv2.line(img, (x0, y0 + BASEY), (x0 + 3 * CELL, y0 + BASEY), (235, 215, 190), 1)
        g = rep.get(n, {})
        used = g.get("used")
        lab = n[:16] + (" (prov.)" if g.get("provisional") else "") + ("" if used else " v4")
        cv2.putText(img, lab, (x0 + 3, y0 - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.36,
                    (0, 110, 0) if used else (40, 40, 200), 1, cv2.LINE_AA)
    return img


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rep = json.loads((B5.DST / "build_report.json").read_text())
    pages = []
    for fam in FAMILIES:
        p = B5.DST / fam / f"{fam}.ttf"
        nib = rep["families"][fam]["nib"]
        grid = S6.glyph_grid(p, f"{fam} v{B5.VERSION} (OFL 1.1, Voynich Workshop contributors; pen {nib['w'] / 400:.3f} x-height, "
                                f"nib {nib['phi_deg']} deg, contrast {nib['contrast']})")
        big = [S6.shaped(p, t) for t in S6.SAMPLE]
        small = []
        for t in S6.SAMPLE:
            import subprocess
            import tempfile
            with tempfile.TemporaryDirectory() as td:
                o = pathlib.Path(td) / "s.png"
                subprocess.run(["hb-view", str(p), t, "--font-size=18", "--margin=6", "-o", str(o), "-O", "png"], check=True, capture_output=True)
                im = cv2.imread(str(o))
            small.append(im)
        img = S6.stack([grid] + big + small, grid.shape[1])
        f = OUT / f"{fam}.png"
        cv2.imwrite(str(f), img)
        pages.append(f)
        g = rep["families"][fam]["glyphs"]
        v4p, meta = K.font_glyphs(K.OUT / "fonts_v4" / fam / f"{fam}.ttf")
        base = [n for n in meta["advance"] if n not in S6.K.__dict__.get("SKIP", set()) and n not in
                (".notdef", "space", "nbspace", "narrow", "zero") and v4p.get(n)]
        ba = before_after(fam, base, g)
        cv2.imwrite(str(OUT / f"before_after_{fam}.png"), ba)
        pages.append(OUT / f"before_after_{fam}.png")
        _, dmeta = K.font_glyphs(K.OUT / "fonts_v4" / fam / f"{fam}_dashboard.ttf")
        dash = [n for n in dmeta["advance"] if n.startswith("r22_")]
        if dash:
            cv2.imwrite(str(OUT / f"before_after_{fam}_dashboard.png"), before_after(fam, dash, g, dash=True))
        print(fam, "ok", flush=True)
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.pdfgen import canvas
    pdf = canvas.Canvas(str(OUT / f"specimen_v{V}.pdf"), pagesize=landscape(A4))
    pdf.setTitle(f"Voynich Workshop font v{V} specimen")
    pdf.setAuthor("Voynich Workshop contributors")
    W, H = landscape(A4)
    for f in pages:
        im = cv2.imread(str(f))
        h, w = im.shape[:2]
        sc = min((W - 40) / w, (H - 40) / h)
        pdf.drawImage(str(f), 20, H - 20 - h * sc, w * sc, h * sc)
        pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    main()
