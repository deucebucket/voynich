#!/usr/bin/env python3
"""Round 99 contact sheet results99/nearest.png: each primary query (28 masters, one crop per ring-3 position (repeat 1),
f1r red marks, split openers) with its nearest sign from U, Dpre, Dlater (the QUERY shown turned by the matched transform)
and its nearest null letter.  D under each tile.  Shapes only."""
import json, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib99 as L

Z = np.load(L.OUT / "dist.npz"); M = np.load(L.OUT / "masks.npz")
Q = json.load(open(L.OUT / "queries.json")); refs = json.load(open(L.OUT / "refs.json"))["refs"]
setof = np.array([r["set"] for r in refs]); Dm = Z["free_clean"]; A = Z["arg_clean"]
CELL = 84
font = ImageFont.truetype(L.S.font_for("NotoSans-Regular.ttf"), 11)


def tile(mask, t=None):
    if mask is None: return np.full((CELL, CELL), 255, np.uint8)
    m = mask.astype(np.uint8) * 255
    if t is not None:
        src = L.L92.prep(mask); m = (L.L92.transform(src, t)).astype(np.uint8) * 255
    ys, xs = np.nonzero(m)
    if not len(ys): return np.full((CELL, CELL), 255, np.uint8)
    m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; h, w = m.shape; s = (CELL - 12) / max(h, w)
    m = cv2.resize(m, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_AREA)
    out = np.full((CELL, CELL), 255, np.uint8); y0, x0 = (CELL - m.shape[0]) // 2, (CELL - m.shape[1]) // 2
    out[y0:y0 + m.shape[0], x0:x0 + m.shape[1]] = 255 - m; return out


def main():
    pick = [i for i, q in enumerate(Q) if q["group"] in ("masters", "f1r_red", "split") or (q["group"] == "ring" and q.get("repeat") == 1)]
    sets = ["U", "Dpre", "Dlater", "N"]; cols = {s: np.flatnonzero(setof == s) for s in sets}
    sets = [s for s in sets if len(cols[s])]
    per_row = 2; W = per_row * (CELL * (1 + 2 * len(sets)) + 20); H = ((len(pick) + per_row - 1) // per_row) * (CELL + 30) + 40
    img = Image.new("L", (W, H), 255); d = ImageDraw.Draw(img)
    d.text((8, 6), "Round 99: query (turned as matched) | nearest sign per set: " + ", ".join(sets) + " (N = null-script letter). D = round-45 distance, clean, 144 transforms.", fill=0, font=font)
    for n, i in enumerate(pick):
        x0 = (n % per_row) * (CELL * (1 + 2 * len(sets)) + 20); y0 = 30 + (n // per_row) * (CELL + 30)
        qm = M["q%d" % i] if ("q%d" % i) in M else None
        img.paste(Image.fromarray(tile(qm)), (x0, y0)); d.text((x0 + 2, y0 + CELL + 2), Q[i]["name"][:22], fill=0, font=font)
        for k, s in enumerate(sets):
            j = cols[s][np.argmin(Dm[i, cols[s]])]
            img.paste(Image.fromarray(tile(qm, int(A[i, j]))), (x0 + CELL * (1 + 2 * k), y0))
            img.paste(Image.fromarray(tile(M["r%d" % j])), (x0 + CELL * (2 + 2 * k), y0))
            d.text((x0 + CELL * (1 + 2 * k) + 2, y0 + CELL + 2), "%s %s D%.2f" % (s, str(refs[j].get("sign"))[:14], Dm[i, j]), fill=0, font=font)
    img.save(L.OUT / "nearest.png"); print("ok", img.size)


if __name__ == "__main__":
    main()
