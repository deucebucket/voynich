#!/usr/bin/env python3
"""Font QA step 4b: stroke patch for glyphs whose full retrace was not used (v3 shape kept) but that still miss
strokes or keep a loop shut.

The kept glyph's own outline is drawn at 8x, registered to the instances' consensus exactly as in the QA, and
  - every missing consensus-skeleton segment (stroke present in >= 70% of instances, absent from the glyph,
    >= MIN_SEG px) is drawn onto it at the glyph's own stroke width, bridged to the glyph where it stops short
    (a plume stem that does not reach its bench, a crossbar end, a hook tip);
  - every instances' loop that the glyph keeps shut (hole of the instances' mean ink, < 40% open in the glyph)
    is cut open (the loop area eroded by 1 px is removed from the glyph).
Nothing else of the kept glyph changes.  The result is vectorised (potrace) and stored for fq05 like a retrace.
Same pools and frame as fq03; scored on all instances by the after-QA.
-> results_fontqa/patch/<font>.json
usage: fq04b_patch.py <qa tag of the font to patch> <v4 font ...>   (FQ_SKIP: glyphs never patched)
"""
import json
import os
import pathlib
import sys

import numpy as np
import cv2

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fq_common as K  # noqa: E402
import fq03_qa as Q  # noqa: E402
import fq04_retrace as R  # noqa: E402
from stroketrace import glyphtrace as GT  # noqa: E402

SS = R.SS
# pools that hold a neighbour or are mostly mislocated (see REPORT_FONTQA.md): a patch would add foreign ink
SKIP = set(os.environ.get("FQ_SKIP", "q,h,g").split(","))


def g_hi(polys, gprm, Gc):
    """the glyph at SS x, in the consensus frame (same registration as the 1x QA raster)."""
    big = K.raster(polys, scale=K.PX * SS, shape=(K.CH * SS, K.CW * SS), base_row=K.BASE_ROW * SS, ss=1)
    s, dx, dy = gprm
    cx, cy = Gc[0] * SS, Gc[1] * SS
    M = np.array([[s, 0, cx - s * cx + dx * SS], [0, s, cy - s * cy + dy * SS]], np.float32)
    return cv2.warpAffine(big.astype(np.uint8) * 255, M, (K.CW * SS, K.CH * SS), flags=cv2.INTER_LINEAR) >= 128


def patch_glyph(name, polys, polys_all, hand):
    unit, variant = K.glyph_unit(name)
    G = K.raster(polys)
    pool, note = Q.pool_for(name, unit, variant, hand, polys_all)
    al = Q.align_set(G, pool[:2 * Q.MAX_USE])
    if len(al) < Q.MIN_N:
        return dict(status="too few instances", n=len(al))
    aligned = [a["ink"] for a in al]
    S, mean = K.consensus(aligned)
    Ga, gsc, gprm = K.register(mean, G.astype(np.float32))
    Ga = Ga > 0.5
    Gc = K.center_of(G)
    pen_i = float(np.median([K.pen_width(a) for a in aligned[:25]]))
    before, diag = K.score_glyph(Ga, aligned, mean, S, pen_inst=pen_i)
    hi = g_hi(polys, gprm, Gc)
    pen = max(2.0, K.pen_width(Ga))
    r = max(1, int(round(pen * SS / 2)))
    added = 0
    miss = diag["miss"]
    n, lab, st, _ = cv2.connectedComponentsWithStats(miss.astype(np.uint8), connectivity=8)
    gy, gx = np.nonzero(Ga)
    canvas = hi.astype(np.uint8) * 255
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < K.MIN_SEG:
            continue
        seg = lab == i
        sk = GT.thin(seg) | seg
        paths, _, _ = GT.graph(GT.thin(cv2.dilate(sk.astype(np.uint8), GT._disk(1)) > 0))
        ys, xs = np.nonzero(seg)
        for p in paths:
            q = GT.smooth_path(p, 1.5)
            pts = np.round((q + 0.5) * SS).astype(np.int32)
            cv2.polylines(canvas, [pts], False, 255, thickness=2 * r, lineType=cv2.LINE_AA)
        # bridge: the segment's nearest point to the glyph, if within 2 pens
        if len(gx):
            d = (ys[:, None] - gy[None, :]) ** 2 + (xs[:, None] - gx[None, :]) ** 2
            k = np.unravel_index(np.argmin(d), d.shape)
            if np.sqrt(d[k]) <= 2 * pen:
                a = (int((xs[k[0]] + 0.5) * SS), int((ys[k[0]] + 0.5) * SS))
                b = (int((gx[k[1]] + 0.5) * SS), int((gy[k[1]] + 0.5) * SS))
                cv2.line(canvas, a, b, 255, thickness=2 * r, lineType=cv2.LINE_AA)
        added += 1
    opened = 0
    for h in diag["unclosed"]:
        hh = cv2.erode(h.astype(np.uint8), GT._disk(1))
        if not hh.any():
            continue
        hb = cv2.resize(hh, (K.CW * SS, K.CH * SS), interpolation=cv2.INTER_NEAREST)
        hb = cv2.GaussianBlur(hb.astype(np.float32), (0, 0), SS / 2.0) >= 0.5
        canvas[hb] = 0
        opened += 1
    if not added and not opened:
        return dict(status="nothing to patch", before=_slim(before))
    bm = canvas >= 128
    small = cv2.resize(bm.astype(np.float32), (K.CW, K.CH), interpolation=cv2.INTER_AREA) >= 0.5
    after, _ = K.score_glyph(small, aligned, mean, S, pen_inst=pen_i)
    cont = GT.vectorise(bm)
    fu = R.to_font_units(cont, polys, gprm, Gc)
    return dict(status="ok", kind="patch", unit=unit, variant=variant, hand=hand, note=note, n_used=len(al),
                segments_added=added, loops_opened=opened, pen_px=round(pen, 2),
                before=_slim(before), test_score=_slim(after), all_score=_slim(after), split=False,
                contours=fu, instances=[a["it"]["r"]["id"] for a in al])


def _slim(m):
    return {k: v for k, v in m.items() if k not in ("missing_segments", "spurious_segments")}


def main():
    tag = sys.argv[1]
    for f in sys.argv[2:]:
        path = K.BASE / f
        polys, meta = K.font_glyphs(path)
        hand = Q.font_hand(path)
        qa = json.loads((K.OUT / "qa" / tag / f"{path.stem}.json").read_text())["glyphs"]
        out = {}
        for name, g in qa.items():
            if g["grade"] != "FIX" or name in SKIP:
                continue
            if not g.get("missing_segments") and not g.get("unclosed_loops") and not g.get("broken_joins"):
                continue
            try:
                out[name] = patch_glyph(name, polys[name], polys, hand)
            except Exception as e:
                out[name] = dict(status=f"error: {type(e).__name__}: {e}")
            t = out[name].get("test_score") or {}
            print(path.stem, name, out[name]["status"], t.get("grade"), t.get("coverage"), flush=True)
        K.dump(K.OUT / "patch" / f"{path.stem}.json", dict(font=K.rel(path), qa=tag, glyphs=out))


if __name__ == "__main__":
    main()
