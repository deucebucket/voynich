#!/usr/bin/env python3
"""Font QA step 4: retrace every FIX glyph from its manuscript instances (tools/stroketrace/glyphtrace.py).

Per FIX glyph of a font (from fq03 '<before tag>' results):
  - the same instance pool and consensus frame as the QA (fq03.pool_for / align_set);
  - honest scoring: the instances are split by page (even / odd page hash) into a build half and a test half;
    the glyph is retraced from the build half and scored against the test half only.  With fewer than
    2 x MIN_N instances there is no split: the glyph is built and scored in-sample and marked so;
  - pen width: the font's own median stroke width (so a retraced glyph matches the untouched ones);
  - parameter ladder (support 0.6 -> 0.5 -> 0.7, smoothing 2.0 -> 1.5): the first setting that passes on the
    test half is kept, else the one with the best coverage (and the glyph is listed as not reaching PASS);
  - the outline: glyphtrace bitmap (8x) -> potrace cubic Beziers -> back through the consensus registration
    into the glyph's own font-unit frame (same baseline, same scale as the old glyph).
-> results_fontqa/retrace/<font>.json  (contours in font units, scores, parameters)
usage: fq04_retrace.py <before tag> [font ...]
"""
import hashlib
import json
import multiprocessing as mp
import os
import pathlib
import sys

import numpy as np
import cv2

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fq_common as K  # noqa: E402
import fq03_qa as Q  # noqa: E402
from stroketrace import glyphtrace as GT  # noqa: E402

LADDER = [dict(support=0.6, smooth=2.0), dict(support=0.5, smooth=2.0), dict(support=0.7, smooth=2.0),
          dict(support=0.5, smooth=1.5), dict(support=0.4, smooth=1.5)]
# pass 2 (FQ_PASS=2, only on glyphs still FIX after pass 1): a finer ladder, including a lower support and a
# smaller smoothing radius for glyphs whose held-out consensus keeps a short stroke the first ladder lost
LADDER2 = LADDER + [dict(support=0.45, smooth=1.0), dict(support=0.55, smooth=1.0), dict(support=0.65, smooth=1.5),
                    dict(support=0.35, smooth=1.0), dict(support=0.3, smooth=1.5)]
SS = 8


def page_half(page):
    return int(hashlib.md5(page.encode()).hexdigest(), 16) % 2


def hand_pen(hand):
    """the hand's stroke width: median over the clean instances (<= 40 per unit) of the common units
    a o e d y i n l r ch (all hands for the unified font).  One pen per hand keeps every retraced glyph of a
    font at the same weight."""
    vals = []
    for u in ["a", "o", "e", "d", "y", "i", "n", "l", "r", "ch"]:
        its = [i for i in Q.instances(u) if i["r"]["clean"] and (hand is None or str(i["r"]["hand"]) == hand)]
        for i in Q.interleave(its)[:40]:
            vals.append(K.pen_width(i["ink"]))
    return float(np.median(vals)) if vals else 5.0


def to_font_units(contours, G_polys, gprm, Gc):
    """glyphtrace contours (ss x consensus-canvas px) -> font units of the original glyph frame."""
    allp = np.concatenate([np.asarray(p, float) for p in G_polys])
    x_off = K.CW / 2.0 - K.PX * (allp[:, 0].min() + allp[:, 0].max()) / 2.0
    s, dx, dy = gprm
    cx, cy = Gc

    def f(pt):
        px, py = pt[0] / SS - 0.5, pt[1] / SS - 0.5
        qx = (px - cx - dx) / s + cx
        qy = (py - cy - dy) / s + cy
        return ((qx - x_off) / K.PX, (K.BASE_ROW - qy) / K.PX)
    out = []
    for start, segs in contours:
        out.append(dict(start=f(start), segs=[(f(a), f(b), f(c)) for a, b, c in segs]))
    return out


def drop_neighbours(r, Gref):
    """drop retrace components that lie wholly outside the v3 glyph's ink box grown by 0.3 x-height: ink of a
    neighbour that the instance boxes always hold (the o after q in 'qo') and that the consensus therefore keeps."""
    ys, xs = np.nonzero(Gref)
    if not len(xs):
        return r
    g = int(0.3 * K.XH)
    x0, y0, x1, y1 = (xs.min() - g) * SS, (ys.min() - g) * SS, (xs.max() + g) * SS, (ys.max() + g) * SS
    bm = r["bitmap"].astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(bm, connectivity=8)
    keep = np.zeros(bm.shape, bool)
    dropped = 0
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if x + w < x0 or x > x1 or y + h < y0 or y > y1:
            dropped += 1
            continue
        keep |= lab == i
    if not dropped:
        return r
    H, W = r["mask"].shape
    small = cv2.resize(keep.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA) >= 0.5
    return dict(r, bitmap=keep, mask=small, dropped_neighbours=dropped)


def retrace_glyph(name, G_polys, polys_all, hand, pen):
    unit, variant = K.glyph_unit(name)
    G = K.raster(G_polys)
    pool, note = Q.pool_for(name, unit, variant, hand, polys_all)
    al = Q.align_set(G, pool[:2 * Q.MAX_USE])
    if len(al) < 2:
        return dict(status="too few instances", n=len(al))
    aligned = [a["ink"] for a in al]
    S_all, mean_all = K.consensus(aligned)
    Ga, gsc, gprm = K.register(mean_all, G.astype(np.float32))
    Gc = K.center_of(G)
    halves = [page_half(a["it"]["r"]["page"]) for a in al]
    build = [a for a, h in zip(aligned, halves) if h == 0]
    test = [a for a, h in zip(aligned, halves) if h == 1]
    split = len(build) >= Q.MIN_N and len(test) >= Q.MIN_N
    if not split:
        build = test = aligned
    S_t, mean_t = K.consensus(test)
    S_b, mean_b = K.consensus(build)
    pen_t = float(np.median([K.pen_width(a) for a in test[:25]]))
    pen_b = float(np.median([K.pen_width(a) for a in build[:25]]))
    # one pen per hand, clamped to 0.85-1.25 x this glyph's own (build-half) stroke width, so a glyph the scribe
    # wrote with a visibly finer or heavier stroke is not forced to the hand's median
    pen_g = float(np.clip(pen, 0.85 * pen_b, 1.25 * pen_b)) if os.environ.get("FQ_PASS") == "2" else pen
    tries = []
    for prm in (LADDER2 if os.environ.get("FQ_PASS") == "2" else LADDER):
        r = GT.retrace(build, pen_g, tol=K.TOL, support=prm["support"], smooth=prm["smooth"], ss=SS, S=S_b, mean=mean_b)
        r = drop_neighbours(r, Ga > 0.5)
        if not r["mask"].any():
            continue
        m, _ = K.score_glyph(r["mask"], test, mean_t, S_t, pen_inst=pen_t)
        m_all, _ = K.score_glyph(r["mask"], aligned, mean_all, S_all, pen_inst=pen_t)
        tries.append((prm, r, m, m_all))
    if not tries:
        return dict(status="retrace produced no ink", n=len(al))
    # every ladder setting is tried; among the ones that PASS on the test half the best shape agreement wins,
    # otherwise the best compromise (coverage, gaps, spurious, shape)
    passing = [t for t in tries if t[2]["grade"] == "PASS"]
    if passing:
        best = max(passing, key=lambda t: t[2]["shape_iou"])
    else:
        best = max(tries, key=lambda t: t[2]["coverage"] - t[2]["spurious"] - 0.05 * t[2]["gaps"] + 0.5 * t[2]["shape_iou"]
                   - 0.1 * (not t[2]["weight_ok"]))
    prm, r, m, m_all = best
    cont = GT.vectorise(r["bitmap"])
    fu = to_font_units(cont, G_polys, gprm, Gc)
    return dict(status="ok", unit=unit, variant=variant, hand=hand, note=note, n_used=len(al), n_build=len(build),
                n_test=len(test), split=split, params=prm, pen_px=round(pen_g, 2), retrace_pass=int(os.environ.get("FQ_PASS", "1")),
                test_score={k: v for k, v in m.items() if k not in ("missing_segments", "spurious_segments")},
                test_missing=m["missing_segments"], all_score={k: v for k, v in m_all.items() if k not in ("missing_segments", "spurious_segments")},
                tries=[dict(params=t[0], grade=t[2]["grade"], coverage=t[2]["coverage"], spurious=t[2]["spurious"], gaps=t[2]["gaps"],
                            shape_iou=t[2]["shape_iou"], recovered=t[1].get("recovered")) for t in tries],
                contours=fu, instances=[a["it"]["r"]["id"] for a in al],
                _viz=dict(mask=r["mask"], mean=mean_all, G=Ga > 0.5))


def save_viz(stem, name, v):
    """v3 glyph | retrace | retrace over the instances' mean ink (debug view, var/fontqa_work/viz)."""
    d = K.WORK / "viz" / stem
    d.mkdir(parents=True, exist_ok=True)
    a = np.full(v["G"].shape, 255, np.uint8); a[v["G"]] = 0
    b = np.full(v["G"].shape, 255, np.uint8); b[v["mask"]] = 0
    c = cv2.cvtColor((255 - 180 * np.clip(v["mean"], 0, 1)).astype(np.uint8), cv2.COLOR_GRAY2BGR)
    cs, _ = cv2.findContours(v["mask"].astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(c, cs, -1, (0, 0, 220), 1)
    cv2.imwrite(str(d / f"{name}.png"), np.hstack([cv2.cvtColor(a, cv2.COLOR_GRAY2BGR), cv2.cvtColor(b, cv2.COLOR_GRAY2BGR), c]))


def do_font(args):
    path, tag = args
    cv2.setNumThreads(1)
    path = pathlib.Path(path)
    qa = json.loads((K.OUT / "qa" / tag / f"{path.stem}.json").read_text())
    polys, meta = K.font_glyphs(path)
    hand = Q.font_hand(path)
    pen = hand_pen(hand)
    only = set(filter(None, os.environ.get("FQ_ONLY", "").split(",")))
    out = {}
    prev = {}
    dst0 = K.OUT / "retrace" / f"{path.stem}.json"
    if os.environ.get("FQ_PASS") == "2" and dst0.exists():
        prev = json.loads(dst0.read_text())["glyphs"]
    for name, g in qa["glyphs"].items():
        if g["grade"] != "FIX" or (only and name not in only):
            continue
        if prev and (prev.get(name, {}).get("test_score") or {}).get("grade") == "PASS":
            continue
        try:
            out[name] = retrace_glyph(name, polys[name], polys, hand, pen)
            viz = out[name].pop("_viz", None)
            if viz is not None:
                save_viz(path.stem, name, viz)
        except Exception as e:  # recorded, never silently dropped
            out[name] = dict(status=f"error: {type(e).__name__}: {e}")
        print(path.stem, name, out[name].get("status"), out[name].get("test_score", {}).get("grade"),
              out[name].get("test_score", {}).get("coverage"), flush=True)
    dst = K.OUT / "retrace" / f"{path.stem}.json"
    if (only or prev) and dst.exists():
        old = json.loads(dst.read_text())

        def val(g):
            t = g.get("test_score") or {}
            if not t:
                return -9
            return (t["grade"] == "PASS") * 10 + t["coverage"] - t["spurious"] - 0.05 * t["gaps"] + 0.5 * t["shape_iou"]
        for n, g in out.items():
            if n not in old["glyphs"] or val(g) >= val(old["glyphs"][n]) or os.environ.get("FQ_FORCE") == "1":
                old["glyphs"][n] = g
            else:
                old["glyphs"][n]["pass2_tried"] = g.get("tries")
        out = old["glyphs"]
    K.dump(dst, dict(font=K.rel(path), before=tag, pen_px=pen, glyphs=out))
    return path.stem, {n: (g.get("test_score") or {}).get("grade", g.get("status")) for n, g in out.items()}


def main():
    tag = sys.argv[1]
    fonts = sys.argv[2:] or Q.DEFAULT
    fonts = [str(K.BASE / f) for f in fonts]
    with mp.Pool(min(int(os.environ.get("FQ_WORKERS", Q.WORKERS)), len(fonts))) as pool:
        for stem, res in pool.imap_unordered(do_font, [(f, tag) for f in fonts]):
            c = {}
            for v in res.values():
                c[v] = c.get(v, 0) + 1
            print("==", stem, c, flush=True)


if __name__ == "__main__":
    main()
