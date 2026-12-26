#!/usr/bin/env python3
"""Font QA step 6: specimens (PNG + PDF) of the v4 fonts and before / after sheets of every retraced glyph.

  results_fontqa/specimen/<family>.png       full glyph grid (name under each glyph) + shaped sample lines
                                              (hb-view, so ligatures and @-codes go through GSUB)
  results_fontqa/specimen/specimen_v4.pdf    all six families, one page each
  results_fontqa/specimen/before_after_<family>.png   v3 glyph | v4 glyph for every retraced glyph
"""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import cv2

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fq_common as K  # noqa: E402
import fq05_build as B  # noqa: E402

SAMPLE = ["fachys.ykal.ar.ataiin.shol.shory.cthres.y.kor.sholdy",
          "sory.ckhar.or.y.kair.chtaiin.shar.are.cthar.cthar.dan",
          "qokeedy.qokeey.shedy.qotedy.chckhy.cphoal.cfhy.pchedy",
          "daiin.okor.or.ol.ckhol.chor.cho@165;.dam.or.sho.chol.dom"]
OUT = K.OUT / "specimen"
CELL = 84
CELLH = 120
SCALE = 0.42
BASEY = 82


def glyph_grid(path, title):
    polys, meta = K.font_glyphs(path)
    names = [n for n in meta["advance"] if n not in (".notdef", "space", "nbspace", "narrow", "zero") and polys.get(n)]
    cols = 16
    rows = (len(names) + cols - 1) // cols
    img = np.full((rows * (CELLH + 16) + 40, cols * CELL, 3), 255, np.uint8)
    cv2.putText(img, title, (8, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 1, cv2.LINE_AA)
    s = K.PX * SCALE
    for i, n in enumerate(names):
        r, c = divmod(i, cols)
        G = K.raster(polys[n], scale=s, shape=(CELLH, CELL), base_row=BASEY)
        y0, x0 = 40 + r * (CELLH + 16), c * CELL
        img[y0:y0 + CELLH, x0:x0 + CELL][G] = (0, 0, 0)
        cv2.rectangle(img, (x0, y0), (x0 + CELL - 1, y0 + CELLH - 1), (225, 225, 225), 1)
        cv2.line(img, (x0, y0 + BASEY), (x0 + CELL - 1, y0 + BASEY), (235, 220, 200), 1)
        cv2.putText(img, n[:11], (x0 + 3, y0 + CELLH + 11), cv2.FONT_HERSHEY_SIMPLEX, 0.32, (90, 90, 90), 1, cv2.LINE_AA)
    return img


def shaped(path, text):
    if not shutil.which("hb-view"):
        return None
    with tempfile.TemporaryDirectory() as td:
        o = pathlib.Path(td) / "s.png"
        subprocess.run(["hb-view", str(path), text, "--font-size=56", "--margin=12", "-o", str(o), "-O", "png"],
                       check=True, capture_output=True)
        im = cv2.imread(str(o), cv2.IMREAD_UNCHANGED)
    if im is None:
        return None
    if im.ndim == 3 and im.shape[2] == 4:
        a = im[..., 3:4].astype(np.float32) / 255
        im = (im[..., :3] * a + 255 * (1 - a)).astype(np.uint8)
    elif im.ndim == 2:
        im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
    return im


def stack(parts, w):
    out = []
    for p in parts:
        if p is None:
            continue
        if p.shape[1] > w:
            p = cv2.resize(p, (w, int(p.shape[0] * w / p.shape[1])), interpolation=cv2.INTER_AREA)
        out.append(np.pad(p, ((0, 0), (0, w - p.shape[1]), (0, 0)), constant_values=255))
    return np.vstack(out)


def before_after(fam, changed):
    dec = json.loads((B.DST / "build_report.json").read_text())["families"][fam]["decisions"]
    old, _ = K.font_glyphs(B.SRC / fam / f"{fam}.ttf")
    new, _ = K.font_glyphs(B.DST / fam / f"{fam}.ttf")
    cols = 8
    w = 2 * CELL + 10
    rows = (len(changed) + cols - 1) // cols or 1
    img = np.full((rows * (CELLH + 18) + 34, cols * w, 3), 255, np.uint8)
    cv2.putText(img, f"{fam}: v3 (left, grey) vs v4 (right, black; red name = retrace not used, v3 kept)", (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1, cv2.LINE_AA)
    s = K.PX * SCALE
    for i, n in enumerate(changed):
        r, c = divmod(i, cols)
        y0, x0 = 34 + r * (CELLH + 18), c * w
        for k, (P, col) in enumerate(((old[n], (120, 120, 120)), (new[n], (0, 0, 0)))):
            G = K.raster(P, scale=s, shape=(CELLH, CELL), base_row=BASEY)
            img[y0:y0 + CELLH, x0 + k * CELL:x0 + (k + 1) * CELL][G] = col
        used = dec.get(n, {}).get("used") or dec.get("patch:" + n, {}).get("used")
        cv2.putText(img, n[:14] + ("" if used else " (kept v3)"), (x0 + 3, y0 + CELLH + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.34,
                    (0, 110, 0) if used else (40, 40, 200), 1, cv2.LINE_AA)
    return img


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rep = json.loads((B.DST / "build_report.json").read_text())
    pages = []
    for fam in B.FAMILIES:
        p = B.DST / fam / f"{fam}.ttf"
        grid = glyph_grid(p, f"{fam} v{B.VERSION} (OFL 1.1, Voynich Workshop contributors)")
        lines = [shaped(p, t) for t in SAMPLE]
        img = stack([grid] + lines, grid.shape[1])
        f = OUT / f"{fam}.png"
        cv2.imwrite(str(f), img)
        pages.append(f)
        ch = rep["families"][fam]["files"][fam]["retraced"]
        cv2.imwrite(str(OUT / f"before_after_{fam}.png"), before_after(fam, sorted({n.replace("patch:", "") for n in rep["families"][fam]["decisions"]})))
        print(fam, "ok")
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.pdfgen import canvas
    pdf = canvas.Canvas(str(OUT / "specimen_v4.pdf"), pagesize=landscape(A4))
    pdf.setTitle("Voynich Workshop font v4 specimen")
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
