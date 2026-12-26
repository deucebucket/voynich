"""v2.5 stroke-assembly stages: recover centreline the v2.3 pipeline drops AFTER the ink mask.

Diagnosis (tools/stroketrace/v2/loss.py, development snippets only, docs/stroketrace/V2_5_STROKE_ASSEMBLY.md):
the ink mask holds 99.5 % of the hand-traced centreline (3 px); the centre-ridge skeleton holds 90.9 %, the
pruned graph 88.8 %, the output 87.8 %. Most of the loss is the skeleton itself, at stroke ENDS (thinning
retracts an end by about half a stroke width; the centre head fades at tapering tails) and on parts of loops and
strokes where the U-Net centre head is weak but the ink mask is solid. Each stage here is switched by a cfg flag
(trace2.trace_image / build_strokes):

  ridge_fill   skeleton = centre ridge + the mask-skeleton branches the ridge does not reach (pieces longer
               than fill_len_w x stroke width), joined and re-thinned.
  leg_prune    spur pruning by PROTRUSION: how far the spur reaches past its junction's ink blob, counted to the
               mask edge (path length + end half-width - junction half-width). A real leg protrudes by about a
               stroke width or more; a thinning spur from a blob corner does not.
  end_extend   free stroke ends are continued along their tangent to the mask edge (undoes thinning retraction),
               at most end_ext_w x local half-width + 1 px, only through mask pixels.
All arrays (y, x) as in skeleton.py.
"""
import numpy as np
import cv2

from .. import skeleton as S
from . import graph2 as G


def ridge_fill(ridge_sk, mask, width, fill_len_w=1.5, reach=2.5):
    """Add the mask-skeleton pieces the centre-ridge skeleton misses.

    A mask-skeleton pixel counts as missed if it is > reach px from the ridge skeleton. Missed pieces (8-connected)
    are kept if their pixel count >= fill_len_w x the median stroke width along them (short pieces are blob-corner
    spurs). Kept pieces are grown back by `reach` px along the mask skeleton so they touch the ridge, the union is
    dilated by 1 px inside the mask and re-thinned (merges the two near-parallel centrelines where they meet)."""
    msk = S.thin(mask)
    if not ridge_sk.any():
        return msk
    d = cv2.distanceTransform((~ridge_sk).astype(np.uint8), cv2.DIST_L2, 5)
    miss = msk & (d > reach)
    n, lab, st, _ = cv2.connectedComponentsWithStats(miss.astype(np.uint8), connectivity=8)
    keep = np.zeros(n, bool)
    for i in range(1, n):
        x, y, bw, bh, _ = st[i]
        w = width[y:y + bh, x:x + bw][lab[y:y + bh, x:x + bw] == i]
        w = float(np.median(w[w > 0])) if (w > 0).any() else 1.0
        keep[i] = st[i, cv2.CC_STAT_AREA] >= fill_len_w * max(w, 2.0)
    add = keep[lab]
    if not add.any():
        return ridge_sk
    # grow the kept pieces back along the mask skeleton into the ridge's neighbourhood (the connection)
    grow = add.copy()
    band = msk & (d <= reach + 1.5)
    k3 = np.ones((3, 3), np.uint8)
    for _ in range(int(np.ceil(reach)) + 2):
        grow = grow | (cv2.dilate(grow.astype(np.uint8), k3) > 0) & band
    u = ridge_sk | grow
    u = (cv2.dilate(u.astype(np.uint8), k3) > 0) & mask
    return S.thin(u)


def prune_legs(nodes, edges, width, prob, factor=1.6, leg_w=1.0, leg_p=0.5, min_px=3.0, rounds=2):
    """Spur pruning by protrusion past the junction blob (see module doc). width = full stroke width map.

    A spur (one free end, other end at a junction) is kept if its protrusion >= leg_w x body width and its mean
    ink probability >= leg_p, or if its own length already passes v2's rule (>= factor x body width)."""
    for _ in range(rounds):
        deg = G.degree(nodes, edges)
        keep, removed = [], False
        for e in edges:
            a, b = e["a"], e["b"]
            free_a, free_b = deg[a] == 1, deg[b] == 1
            if (free_a ^ free_b) and a != b:
                p = e["path"] if free_b else e["path"][::-1]           # p[0] at the junction
                wj = float(width[p[0][0], p[0][1]])
                we = float(width[p[-1][0], p[-1][1]])
                wb = G._body_width(p, width, skip=0.5 * wj)
                L = S.path_len(p)
                if L - 0.5 * wj < max(4.0, factor * wb):              # v2 would prune; test the protrusion
                    prot = L + 0.5 * we - 0.5 * wj
                    q = p[int(min(len(p) - 1, 0.5 * wj)):]
                    mp = float(prob[q[:, 0], q[:, 1]].mean())
                    if not (prot >= max(min_px, leg_w * wb) and mp >= leg_p):
                        removed = True
                        continue
            keep.append(e)
        edges = keep
        if not removed:
            break
    return edges


def extend_ends(nodes, edges, mask, width, ext_w=1.0, k=8):
    """Continue each free end along its outward tangent through mask pixels, up to ext_w x half-width + 1 px.
    Returns (edges, number of ends extended)."""
    deg = G.degree(nodes, edges)
    H, W = mask.shape
    out = []
    n_ext = 0
    for e in edges:
        p = e["path"]
        if e["a"] == e["b"] or len(p) < 3:
            out.append(e); continue
        for at_start, ni in ((True, e["a"]), (False, e["b"])):
            if deg[ni] != 1:
                continue
            y0, x0 = (p[0] if at_start else p[-1])
            dv = G._end_dir(p, at_start, k=k)
            if not np.any(dv):
                continue
            lim = ext_w * 0.5 * max(float(width[y0, x0]), 1.0) + 1.0
            add, t = [], 0.5
            last = (int(y0), int(x0))
            while t <= lim:
                yy, xx = int(round(y0 + dv[0] * t)), int(round(x0 + dv[1] * t))
                if not (0 <= yy < H and 0 <= xx < W) or not mask[yy, xx]:
                    break
                if (yy, xx) != last:
                    add.append((yy, xx)); last = (yy, xx)
                t += 0.5
            if add:
                ext = np.array(add, np.int32)
                p = np.concatenate([ext[::-1], p]) if at_start else np.concatenate([p, ext])
                n_ext += 1
        out.append(dict(e, path=p) if p is not e["path"] else e)
    return out, n_ext
