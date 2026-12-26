#!/usr/bin/env python3
"""Round 87 step 0: word-final glyph records with ink masks (prereg scripts87/PREREG87_INK_EXTENT.md).

Reuses round 81's line builder and many-to-many aligner unchanged (corpus 10b units aligned to the
round-22 glyph pieces) and the round-22 segmenter's ink mask (tools/glyphs/segment.line_ink).
For every word-final unit whose owner is exactly one image piece (1:1 operation) it stores the
piece box, the ink mask of that piece (cut from the line ink mask), x-height and stroke width.
Out: results87/final_glyphs.pkl (also copied to results87/final_glyphs_summary.json).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, pickle, pathlib, importlib.util, collections
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE / "tools"))
from glyphs import segment as SEG  # noqa: E402
import cv2  # noqa: E402

_spec = importlib.util.spec_from_file_location("m81", BASE / "scripts81" / "811_ink_gaps.py")
M81 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M81)
OUT = BASE / "results87"
OUT.mkdir(exist_ok=True)


def glyph_mask(pre, box, P):
    """Ink mask of one piece: components of the line ink whose x-extent lies inside the box
    (+-1 px), overlapping its rows, clipped to the box columns."""
    ink, r0, c0, xh = pre["ink"], pre["r0"], pre["c0"], pre["xh"]
    x0, y0, x1, y1 = box
    Hc = ink.shape[0]
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink.astype(np.uint8), 8)
    m = np.zeros(ink.shape, bool)
    pad = max(3, int(0.3 * xh))
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if h >= 0.97 * Hc:
            continue
        xa, xb = x + c0, x + w + c0
        ya, yb = y + r0, y + h + r0
        if xb < x0 or xa > x1:
            continue
        if min(yb, y1 + pad) - max(ya, y0 - pad) < 0.5 * min(h, y1 - y0):
            continue
        m |= lab == i
    ca, cb = max(0, x0 - c0), min(ink.shape[1], x1 - c0)
    sub = m[:, ca:cb]
    rows = np.where(sub.any(1))[0]
    if len(rows) == 0 or sub.shape[1] == 0:
        return None
    return sub[rows[0]:rows[-1] + 1].copy(), int(rows[0] + r0), int(ca + c0)


def main():
    man = json.load(open(BASE / "results22/work/voynich_manifest.json"))
    P = dict(SEG.DEFAULTS, **man["params"]["segment"])
    lines, st = M81.voynich_lines()
    print("lines", len(lines), st, flush=True)
    model = M81.train_m2m([([c for c, _ in l["pieces"]], l["units"]) for l in lines])
    print("aligner trained", flush=True)
    byline = {}
    for l in lines:
        byline[l["key"]] = l
    recs = []
    cnt = collections.Counter()
    for pg in man["pages"]:
        dark = np.load(pg["darkness_npz"])["d"]
        for ml in pg["lines"]:
            key = (pg["id"], ml["id"])
            l = byline.get(key)
            if l is None:
                cnt["no_line"] += 1
                continue
            pre = SEG.line_ink(dark, ml, P)
            if pre is None:
                cnt["no_ink"] += 1
                continue
            a = [c for c, _ in l["pieces"]]
            b = l["units"]
            if not a or not b:
                continue
            ops = model.align(a, b)
            opi = M81.op_index(ops, len(b))
            own = M81.owners(ops, len(b))
            boxes = [bx for _, bx in l["pieces"]]
            widths = [bx[2] - bx[0] for bx in boxes]
            ends = [j for j, lab in enumerate(l["jlab"]) if lab in ("S", "U", "D")] + [len(b) - 1]
            for wi, j in enumerate(ends):
                cnt["word_final_units"] += 1
                o = opi[j]
                if o is None or own[j] is None:
                    cnt["unaligned"] += 1
                    cnt["unaligned_" + b[j]] += 1
                    continue
                if not (o[2] == 1 and 1 <= o[1] <= 3):
                    cnt["not_isolated"] += 1
                    cnt["not_isolated_" + b[j]] += 1
                    continue
                pa, pb = own[j]
                bs = boxes[pa:pb + 1]
                box = [min(x[0] for x in bs), min(x[1] for x in bs), max(x[2] for x in bs), max(x[3] for x in bs)]
                pi = pb
                gm = glyph_mask(pre, box, P)
                if gm is None:
                    cnt["no_mask"] += 1
                    continue
                mask, row0, col0 = gm
                last_piece = pi == len(boxes) - 1
                recs.append(dict(page=pg["id"], ln=ml["id"], wi=wi, nwords=len(ends), unit=b[j], npieces=int(pb - pa + 1),
                                 line_final=(j == len(b) - 1), piece_is_last=last_piece,
                                 box=[int(v) for v in box], mask=mask, row0=row0, col0=col0,
                                 xh=float(pre["xh"]), sw=float(SEG._stroke_width(pre["ink"], pre["cy"], pre["xh"])),
                                 med_w=float(np.median(widths)), meta=l["meta"],
                                 man_x0=float(ml["x0"]), man_x1=float(ml["x1"])))
                cnt["kept"] += 1
    print(dict(cnt), flush=True)
    with open(OUT / "final_glyphs.pkl", "wb") as f:
        pickle.dump(recs, f)
    summ = dict(counts=dict(cnt), n_records=len(recs),
                line_final=sum(r["line_final"] for r in recs),
                by_unit_all=dict(collections.Counter(r["unit"] for r in recs).most_common(25)),
                by_unit_linefinal=dict(collections.Counter(r["unit"] for r in recs if r["line_final"]).most_common(25)))
    json.dump(summ, open(OUT / "final_glyphs_summary.json", "w"), indent=1)
    print(summ, flush=True)


if __name__ == "__main__":
    main()
