#!/usr/bin/env python3
"""Round 111 dev view (PREREG C1 'dev adjustment'): bench records on the dev pages with the extracted mark drawn.

python3 scripts111/1110_dev_sheet.py OUT.png [n] [page,page]   (dev pages only; nothing is measured or kept)
Red = mark pieces, blue = other traced strokes, green line = band top T, box = aligned box.
"""
import sys

import numpy as np
import cv2

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib111 as L  # noqa: E402


def tile(D, S, r, mk, scale=3):
    x0, y0, x1, y1 = r["box"]
    xh, cy = r["xh"], r["cy"]
    T = mk["T"]
    X0, X1 = int(x0 - 1.2 * xh), int(x1 + 1.2 * xh)
    Y0, Y1 = int(T - 2.4 * xh), int(T + 1.6 * xh)
    sub = 255 - D[max(0, Y0):Y1, max(0, X0):X1]
    t = cv2.cvtColor(sub, cv2.COLOR_GRAY2BGR)
    t = cv2.resize(t, None, fx=scale, fy=scale, interpolation=cv2.INTER_NEAREST)
    f = lambda p: (int((p[0] - X0) * scale), int((p[1] - Y0) * scale))
    for s in L.near_strokes(S, X0, Y0, X1, Y1):
        pts = np.array([f(p) for p in s["P"]], np.int32)
        cv2.polylines(t, [pts], False, (255, 160, 0), 1)
    for p in mk["pieces"]:
        pts = np.array([f(q) for q in p["P"]], np.int32)
        cv2.polylines(t, [pts], False, (0, 0, 255) if p["attached"] else (0, 140, 255), 2)
    cv2.rectangle(t, f((x0, y0)), f((x1, y1)), (0, 0, 0), 1)
    cv2.line(t, f((X0, T)), f((X1, T)), (0, 180, 0), 1)
    lab = f"{r['unit']} {r['line'].split(':')[1]} {'M' if mk['present'] else '-'} {mk['total']:.2f}"
    cv2.putText(t, lab, (3, 14), 0, 0.45, (200, 0, 0), 1)
    return t


def main(out, n=40, pages=("f3v", "f4r")):
    recs, ref = L.records()
    zm = L.linemap()
    rng = np.random.default_rng(L.SEED + 1)
    sel = [r for r in recs if r["page"] in pages and r["unit"] in L.BENCH and L.line_check(r["page"], r["line"], r["cy"], zm) == "ok"]
    sel = [sel[i] for i in sorted(rng.choice(len(sel), min(n, len(sel)), replace=False))]
    import collections
    byline = collections.defaultdict(list)
    for q in recs:
        byline[(q["page"], q["line"])].append(q)
    tiles = []
    cache = {}
    for r in sel:
        if r["page"] not in cache:
            D = np.load(L.MAIN / "results17" / "cache" / "dark" / f"{r['page']}.npz")["d"]
            cache[r["page"]] = (D, L.load_strokes(r["page"]))
        D, S = cache[r["page"]]
        T = L.local_top(byline[(r["page"], r["line"])], r["box"], r["xh"], r["cy"])
        mk = L.extract(S, r["box"], r["cy"], r["xh"], T=T)
        tiles.append(tile(D, S, r, mk))
    h = max(t.shape[0] for t in tiles)
    w = max(t.shape[1] for t in tiles)
    tiles = [cv2.copyMakeBorder(t, 0, h - t.shape[0] + 4, 0, w - t.shape[1] + 4, cv2.BORDER_CONSTANT, value=(255, 255, 255)) for t in tiles]
    cols = 5
    rows = [np.hstack(tiles[i:i + cols] + [np.full_like(tiles[0], 255)] * (cols - len(tiles[i:i + cols]))) for i in range(0, len(tiles), cols)]
    cv2.imwrite(out, np.vstack(rows))
    print(out, len(tiles), sum(1 for r in sel if r["unit"] == "sh"))


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], int(a[1]) if len(a) > 1 else 40, tuple(a[2].split(",")) if len(a) > 2 else ("f3v", "f4r"))
