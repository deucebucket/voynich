#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 111 J1: Owner's named reference shape, measured with the same plume rules.

Owner: [project hypothesis, see Research Questions in the ledger]
Reference: a Symbol Lab symbol (source still being identified), photographed from screen, turned 180 deg with the
lower part removed (results111/reference/sig_top2.png). Structurally: a bar with both ends curled down like the two
c-curves of a bench, with a large '2'-shaped curl rising from its middle. Shape only; no meaning.

python3 scripts111/1118_reference.py  -> results111/reference/reference_plume.json, reference_trace.png
Bench band: the bar. T = top of the bar (median top of the bar's ink between the curled ends); xh = the depth of the
curled ends below the bar's top (the bench's x-height in this drawing). Box = the bar's x extent.
"""
import sys

import numpy as np
import cv2

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib111 as L  # noqa: E402

R = L.RES / "reference"


def main():
    img = cv2.imread(str(R / "sig_top2.png"))
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    ink = (g < 100).astype(np.uint8)
    ink[int(0.80 * ink.shape[0]):, int(0.40 * ink.shape[1]):int(0.50 * ink.shape[1])] = 0     # the cut-off stub
    rows = ink.sum(1)
    bar_row = int(np.argmax(rows))                                  # the long bar is the widest ink row
    xs = np.where(ink[bar_row] > 0)[0]
    x0, x1 = int(xs.min()), int(xs.max())
    top = bar_row
    while top > 0 and ink[top - 1, (x0 + x1) // 3] > 0:
        top -= 1
    T = float(top)
    bot = np.where(ink[:, x0:x0 + 40].any(1))[0].max()
    xh = float(bot - top)
    # mark = skeleton of the ink above the bar top (minus the curled ends' own tips near x0/x1)
    sk = cv2.ximgproc.thinning(ink * 255) if hasattr(cv2, "ximgproc") else None
    if sk is None:
        try:
            from skimage.morphology import skeletonize
            sk = skeletonize(ink > 0).astype(np.uint8) * 255
        except ImportError:
            from stroketrace.skeleton import thin
            sk = thin(ink > 0).astype(np.uint8) * 255
    ys, xs2 = np.where(sk[: int(T - 0.15 * xh)] > 0)
    keep = (xs2 > x0 + 0.6 * xh) & (xs2 < x1 - 0.6 * xh)
    pts = np.c_[xs2[keep], ys[keep]].astype(float)
    # order the skeleton points along the curve: greedy nearest-neighbour from the lowest point
    order = [int(np.argmax(pts[:, 1]))]
    left = set(range(len(pts))) - set(order)
    while left:
        last = pts[order[-1]]
        j = min(left, key=lambda k: (pts[k, 0] - last[0]) ** 2 + (pts[k, 1] - last[1]) ** 2)
        if np.hypot(*(pts[j] - last)) > 6:
            break
        order.append(j)
        left.discard(j)
    P = pts[order]
    W = np.full(len(P), 0.2 * xh)
    pieces = [dict(P=P, W=W, attached=True)]
    mk = dict(T=T, pieces=[dict(P=P, W=W, comp=0, closed=False, attached=True, L=L.plen(P))])
    box = [x0, T, x1, T + xh]
    f, disc, pos = L.mark_features(mk, box, xh)
    ps = L.plume_shape(pieces, T, xh)
    out = dict(source="Symbol Lab symbol, source still being identified (Owner's screen photo 2026-11-22), turned 180 deg, "
                      "lower part removed", owner_verbatim="[project hypothesis, see Research Questions in the ledger]",
               frame=dict(T=T, xh=xh, bar_x=[x0, x1], ordered_points=len(P), skeleton_points=len(pts)),
               features=f, discrete=disc, position=pos, plume=ps)
    L.dump(R / "reference_plume.json", out)
    vis = img.copy()
    cv2.polylines(vis, [P.astype(np.int32).reshape(-1, 1, 2)], False, (0, 0, 255), 3)
    cv2.line(vis, (0, int(T)), (vis.shape[1], int(T)), (0, 180, 0), 2)
    cv2.imwrite(str(R / "reference_trace.png"), vis)
    print(pos, ps)


if __name__ == "__main__":
    main()
