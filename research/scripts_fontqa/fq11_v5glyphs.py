#!/usr/bin/env python3
"""Font v5 step 2: every drawn glyph of a family as smooth centreline strokes + the hand's measured pen,
checked against its manuscript instances (completeness) and by aesthetic metrics (beauty).

Per family (unified + Hand 1-5) and glyph:
  sources   the v4 outline and the v3 outline (the same outline where v4 kept v3).  Each is reduced to centreline
            strokes (tools/stroketrace/penstroke.py: skeleton, junctions merged, strokes chained through joins by
            tangent continuity, smoothing cubic splines with few knots) and drawn again with the family's pen
            (results_fontqa/v5/pen.json: FWHM width per hand, broad-nib angle and contrast where the contrast beats
            its shuffled null, contrast corrected by the synthetic positive control's attenuation, capped at 1.6).
  instances the same pool, registration and page split as pass 1 (fq03 pool_for / align_set, fq04 page_half):
            build half / test half by page; q: the following o is removed from every instance first (the o
            template = the consensus of clean o instances, located in the right part of the qo consensus by
            correlation, its ink grown by the stroke tolerance and erased), so q is scored and completed alone.
  complete  missing strokes = consensus skeleton (build half) not reached by the candidate; every missing piece of
            at least MIN_SEG px becomes its own smoothed stroke (bridged to the nearest stroke end within 1.5 pens)
            and the glyph is drawn again ('+miss' candidates).  Strokes are only added, never invented elsewhere.
  score     held-out (test half) coverage / spurious / missing segments / gaps / shape (fq_common.score_glyph);
            the pass-1 weight check (glyph width vs thresholded instance masks, which carry the threshold halo) is
            replaced by the pen check below.
  beauty    on the drawn glyph: width ratio (median width / pen) 0.85-1.30, width CV <= 0.15 + the spread of the
            nib's own thick / thin contrast, blob area (ink deeper
            than 0.8 pen from the edge) <= 0.35 pen^2, curvature wiggles <= 1.0 per x-height of stroke, knots <= 8
            per x-height of stroke, every loop of the source kept >= 40% open.
  choice    candidates that pass beauty; among them the held-out PASS with the best shape, else the best
            compromise (coverage - spurious - 0.05 gaps + 0.5 shape IoU).  Glyphs with too few clean instances
            (EYE) are drawn from the v4 source and checked by beauty and by self-fidelity (the strokes reach >= 90%
            of the v4 outline's ink, else the v4 outline is kept); they stay 'provisional'.
  reuse     a glyph whose outline is identical in a hand family and the unified family (the hand fell back to the
            unified master) reuses the unified family's strokes and decision; its beauty gates are recomputed for the
            hand's pen.
-> results_fontqa/v5/glyphs/<family>.json  (strokes in font units, nib, scores, decision); per-glyph checkpoints in
   var/fontqa_work/v5_glyphs/ (restartable)
usage: fq11_v5glyphs.py [family ...]      env FQ_ONLY=glyph,glyph (recompute these)  FQ_WORKERS (<= 4)
       FQ_ASSEMBLE=1 fq11_v5glyphs.py      (checkpoints -> family JSON, with the final picks)
"""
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
from fq04_retrace import page_half  # noqa: E402
from stroketrace import penstroke as PS  # noqa: E402
from stroketrace.glyphtrace import graph, thin, loop_holes  # noqa: E402

FAMILIES = ["VoynichWorkshop"] + [f"VoynichWorkshop-Hand{i}" for i in range(1, 6)]
V3 = K.BASE / "results95" / "font_v3" / "fonts"
V4 = K.OUT / "fonts_v4"
OUT = K.OUT / "v5"
VERSION = os.environ.get("FQ_VERSION", "5")            # 6: the v6 pens (fq20 calibration) and results_fontqa/v6/glyphs
GLYPHS = (K.OUT / "v6" / "glyphs") if VERSION == "6" else (OUT / "glyphs")
WS = 0.3                       # working raster: px per font unit (x-height 120 px)
XH_U = 400.0
KEEP = {"at", "d0", "d1", "d2", "d3", "d4", "d5", "d6", "d7", "d8", "d9", "semicolon", "u", "w", "z",
        "at211", "at212", "at213", "at214"}          # not manuscript glyph traces / numbered placeholder boxes
BEAUTY = dict(width_ratio=(0.85, 1.30), width_cv=0.15, blob_area=0.35, wiggles=1.0, knots_per_xh=8.0, loop_keep=0.4)
MIN_PEN_N = 200                # clean instances a hand needs for its own pen (README rule 10: no pilot-size estimates)
COMPOSITE_FIRST = ("lig_cth", "lig_ckh", "lig_cph", "lig_cfh", "starter.p")
COMP_TOL = 0.05                # v6: a composite within this held-out coverage of the best candidate is preferred
SELF_FID = 0.90               # EYE glyphs: the strokes must reach 90% of the v4 outline's ink
SHAPE_C = 0.5                  # centreline shape agreement (see score)


def family_hand(fam):
    return Q.font_hand(fam + ".ttf")


def nib_for(fam):
    pen = json.loads((OUT / "pen.json").read_text())
    ctl = json.loads((OUT / "pen_controls.json").read_text())["positive_broad_nib"]
    gain = (ctl["true"]["contrast"] - 1) / max(1e-6, ctl["nib"]["contrast"] - 1)
    hk = family_hand(fam) or "all"
    if pen["hands"].get(hk, {}).get("n_instances", 0) < MIN_PEN_N:
        hk = "all"                                   # too few clean instances for the hand's own pen (pilot size)
    h = pen["hands"][hk]
    w = h["median"] * XH_U * float(os.environ.get("FQ_PEN_SCALE", "1"))   # 1 = the measured pen (see DEPLOYMENT_NOTE)
    if VERSION == "6":
        # v6: the pen scaled per family so a set line reads as heavy as the manuscript line (fq20_pen_calibrate.py)
        w *= json.loads((K.OUT / "v6" / "pen_calibration.json").read_text())["families"][fam]["scale_used"]
    c = 1.0
    if h["modulated"]:
        c = min(1.6, 1 + gain * (h["nib"]["contrast"] - 1))
    thin_ = 2 * w / (1 + c)
    return dict(w=w, w_thin=thin_, w_thick=thin_ * c, contrast=round(c, 3), phi=float(np.deg2rad(h["nib"]["phi_deg"])),
                phi_deg=h["nib"]["phi_deg"], hand=hk, n_pen_instances=h["n_instances"], gain=round(gain, 3))


# ------------------------------------------------------------------ font units <-> working raster
def raster_fu(polys, sc=WS, pad=120):
    allp = np.concatenate([np.asarray(p, float) for p in polys])
    x0, y0 = allp.min(0) - pad
    x1, y1 = allp.max(0) + pad
    W, H = int((x1 - x0) * sc) + 1, int((y1 - y0) * sc) + 1
    ss = 2
    acc = np.zeros((H * ss, W * ss), np.int16)
    for p in polys:
        q = np.asarray(p, float)
        c = np.round(np.stack([(q[:, 0] - x0) * sc * ss, (y1 - q[:, 1]) * sc * ss], 1)).astype(np.int32)
        m = np.zeros(acc.shape, np.uint8)
        cv2.fillPoly(m, [c], 1)
        acc += (1 if cv2.contourArea(c.astype(np.float32), oriented=True) >= 0 else -1) * m.astype(np.int16)
    img = cv2.resize((acc != 0).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA) >= 0.5
    return img, (x0, y1)


def px_to_fu(P, org, sc=WS):
    P = np.asarray(P, float)
    return np.stack([P[:, 0] / sc + org[0], org[1] - P[:, 1] / sc], 1)


def fu_to_px(P, org, sc=WS):
    P = np.asarray(P, float)
    return np.stack([(P[:, 0] - org[0]) * sc, (org[1] - P[:, 1]) * sc], 1)


def draw_fu(strokes_fu, nib, sc=WS, pad=None):
    """strokes in font units -> (bool mask, origin) at sc px / unit."""
    pad = pad if pad is not None else nib["w_thick"] + 40
    allp = np.concatenate([s["pts"] for s in strokes_fu])
    x0, y0 = allp.min(0) - pad
    x1, y1 = allp.max(0) + pad
    org = (x0, y1)
    W, H = int((x1 - x0) * sc) + 2, int((y1 - y0) * sc) + 2
    st = [dict(pts=fu_to_px(s["pts"], org, sc)) for s in strokes_fu]
    nb = dict(w_thin=nib["w_thin"] * sc, w_thick=nib["w_thick"] * sc, phi=nib["phi"])
    img = PS.render(st, nb, (H, W), ss=1)
    return img >= 128, org


def mask_polys(mask, org, sc=WS):
    """bool mask -> contour polygons in font units (outer / hole orientation opposite, as nonzero fill needs)."""
    cs, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    return [px_to_fu(c[:, 0, :].astype(float), org, sc) for c in cs if len(c) >= 3]


def src_pen(mask):
    dt = cv2.distanceTransform(mask.astype(np.uint8), cv2.DIST_L2, 5)
    v = dt[thin(mask)]
    return 2 * float(np.median(v)) if v.size else 10.0


def restroke(polys, nib, blob_loops=False):
    m, org = raster_fu(polys)
    sp = src_pen(m)
    c = PS.centrelines(m, sp, blob_loops=blob_loops)
    if blob_loops and not c["opened"]:
        return None
    strokes = [dict(pts=px_to_fu(s["pts"], org), closed=s["closed"], knots=s["knots"]) for s in c["strokes"] if len(s["pts"])]
    return dict(strokes=strokes, src_holes=hole_points(c["holes"], lambda P: px_to_fu(P, org)), src_pen_u=sp / WS)


def hole_points(hmask, to_fu, min_px=6):
    """loops of a shape (bool mask) -> list of their pixel positions in font units."""
    n, lab = cv2.connectedComponents(hmask.astype(np.uint8), connectivity=4)
    out = []
    for i in range(1, n):
        ys, xs = np.nonzero(lab == i)
        if len(xs) >= min_px:
            out.append(to_fu(np.stack([xs, ys], 1).astype(float)))
    return out


def beauty(strokes, nib, src_holes=None):
    m, org = draw_fu(strokes, nib)
    pen = nib["w"] * WS
    ws = PS.width_stats(m, pen)
    pts_px = [dict(pts=fu_to_px(s["pts"], org)) for s in strokes]
    cr = PS.curvature_roughness(pts_px, XH_U * WS)
    L = sum(float(np.hypot(*np.diff(s["pts"], axis=0).T).sum()) for s in strokes if len(s["pts"]) > 1)
    knots = sum(int(s.get("knots", 0)) for s in strokes)
    kept = []
    if src_holes:
        # every loop of the source must be a loop of the drawn glyph: the share of the source loop's area that lies
        # in an enclosed background region of the drawing (a loop drawn shut or left open both score low)
        enclosed = loop_holes(m, min_area=2.0)
        H, W = m.shape
        for P in src_holes:
            Q2 = np.round(fu_to_px(P, org)).astype(int)
            ok = (Q2[:, 0] >= 0) & (Q2[:, 0] < W) & (Q2[:, 1] >= 0) & (Q2[:, 1] < H)
            if ok.sum() < 4:
                continue
            kept.append(round(float(enclosed[Q2[ok, 1], Q2[ok, 0]].mean()), 3))
    b = dict(width_ratio=ws["width_ratio"], width_cv=ws["width_cv"], blob_area=ws["blob_area"],
             roughness=cr["roughness"], wiggles=float(cr["wiggles_per_xh"]), knots=knots,
             knots_per_xh=round(knots / max(L / XH_U, 0.05), 2), n_strokes=len(strokes), loops_kept=kept)
    G = BEAUTY
    fails = []
    if b["width_ratio"] is None or not (G["width_ratio"][0] <= b["width_ratio"] <= G["width_ratio"][1]):
        fails.append("width_ratio")
    # the nib's own width change (thin / thick strokes) is not a defect: allowed spread = the gate + the spread a
    # broad nib of this contrast gives over uniformly distributed stroke directions ((c - 1) / (c + 1) / sqrt 3)
    c = nib["w_thick"] / max(nib["w_thin"], 1e-6)
    b["width_cv_allowed"] = round(G["width_cv"] + (c - 1) / (c + 1) / np.sqrt(3), 3)
    if b["width_cv"] is None or b["width_cv"] > b["width_cv_allowed"]:
        fails.append("width_cv")
    if b["blob_area"] > G["blob_area"]:
        fails.append("blob")
    if b["wiggles"] > G["wiggles"]:
        fails.append("wiggles")
    if b["knots_per_xh"] > G["knots_per_xh"]:
        fails.append("knots")
    if any(k < G["loop_keep"] for k in kept):
        fails.append("loop_closed")
    b["fails"] = fails
    b["ok"] = not fails
    return b, m, org


def outline_beauty(polys, nib):
    """the same width / blob metrics for an existing outline (v3, v4) at the family pen."""
    m, org = raster_fu(polys)
    ws = PS.width_stats(m, nib["w"] * WS)
    return dict(width_ratio=ws["width_ratio"], width_cv=ws["width_cv"], blob_area=ws["blob_area"])


# ------------------------------------------------------------------ instances
def remove_following_o(aligned, mean):
    """q: erase the o that follows q in every instance box (see the docstring). -> aligned, located o box."""
    o_items = [i for i in Q.instances("o") if i["r"]["clean"]][:80]
    if len(o_items) < 6:
        return aligned, None
    al = Q.align_set(o_items[0]["ink"].astype(bool), o_items[:60])
    T = np.mean([a["ink"] for a in al], 0)
    ys, xs = np.nonzero(T >= 0.5)
    if not len(xs):
        return aligned, None
    t = T[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float32)
    best = None
    M = cv2.GaussianBlur(mean.astype(np.float32), (0, 0), 1.0)
    for s in (0.85, 0.92, 1.0, 1.08, 1.16):
        tt = cv2.resize(t, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
        tb = cv2.GaussianBlur(tt, (0, 0), 1.0)
        if tb.shape[0] >= M.shape[0] or tb.shape[1] >= M.shape[1]:
            continue
        res = cv2.matchTemplate(M, tb, cv2.TM_CCORR_NORMED)
        # only the right part of the qo consensus: the o follows the q
        ys0, xs0 = np.nonzero(mean >= 0.3)
        if not len(xs0):
            continue
        xmid = (xs0.min() + xs0.max()) / 2
        res[:, :max(0, int(xmid - tb.shape[1] * 0.3))] = -1
        _, mx, _, loc = cv2.minMaxLoc(res)
        if best is None or mx > best[0]:
            best = (mx, s, loc, tt)
    if best is None:
        return aligned, None
    mx, s, (lx, ly), tt = best
    O = np.zeros(mean.shape, bool)
    O[ly:ly + tt.shape[0], lx:lx + tt.shape[1]] = tt >= 0.3
    O = K.dil(O, K.TOL)
    out = []
    for a in aligned:
        b = a & ~O
        # drop q-ink fragments the cut leaves stranded inside the o box
        out.append(b)
    return out, dict(score=round(float(mx), 3), scale=s, box=[int(lx), int(ly), int(lx + tt.shape[1]), int(ly + tt.shape[0])])


def instance_frame(name, polys_all, hand):
    """-> dict(aligned build / test / all, consensus maps) or None (EYE)."""
    unit, variant = K.glyph_unit(name)
    if unit is None:
        return None
    G = K.raster(polys_all[name])
    pool, note = Q.pool_for(name, unit, variant, hand, polys_all)
    if len(pool) < Q.MIN_N:
        return dict(eye=True, n_clean=len(pool), note=note)
    al = Q.align_set(G, pool[:2 * Q.MAX_USE])
    if len(al) < Q.MIN_N:
        return dict(eye=True, n_clean=len(pool), note=note)
    aligned = [a["ink"] for a in al]
    o_cut = None
    if unit == "q":
        S0, mean0 = K.consensus(aligned)
        aligned, o_cut = remove_following_o(aligned, mean0)
        note = note + [f"q: following o located (corr {o_cut['score'] if o_cut else None}) and erased from every instance"]
    halves = [page_half(a["it"]["r"]["page"]) for a in al]
    build = [a for a, h in zip(aligned, halves) if h == 0]
    test = [a for a, h in zip(aligned, halves) if h == 1]
    split = len(build) >= Q.MIN_N and len(test) >= Q.MIN_N
    if not split:
        build = test = aligned
    fr = dict(eye=False, n_clean=len(pool), n_used=len(al), note=note, split=split, o_cut=o_cut,
              ids=[a["it"]["r"]["id"] for a in al], lines=[a["it"]["r"]["line"] for a in al])
    for k, v in (("all", aligned), ("build", build), ("test", test)):
        S, mean = K.consensus(v)
        fr[k] = dict(ink=v, S=S, mean=mean, pen=float(np.median([K.pen_width(a) for a in v[:25]])))
    return fr


def score(cand_polys, half):
    G = K.raster(cand_polys)
    Ga, gsc, prm = K.register(half["mean"], G.astype(np.float32))
    m, diag = K.score_glyph(Ga > 0.5, half["ink"], half["mean"], half["S"], pen_inst=None)
    # centreline shape: the pass-1 shape check compares filled masks, so a glyph drawn with the true (lighter) pen
    # loses IoU and extent against the instances' thresholded mean, whose strokes carry the threshold halo.  The
    # v5 check compares centrelines instead: IoU of the glyph skeleton and the consensus skeleton, both grown by
    # TOL px, and the extent of the two skeletons.  Stroke weight is checked separately (beauty: pen).
    gsk, csk = diag["gsk"], diag["csk"]
    m["shape_c_iou"] = round(K.iou(K.dil(gsk, K.TOL), K.dil(csk, K.TOL)), 3)

    def ext(a):
        ys, xs = np.nonzero(a)
        return (xs.max() - xs.min() + 1, ys.max() - ys.min() + 1) if len(xs) else (1, 1)
    (gw, gh), (cw, chh) = ext(gsk), ext(csk)
    m["extent_c"] = [round(gw / cw, 3), round(gh / chh, 3)]
    m["shape_c_ok"] = bool(m["shape_c_iou"] >= SHAPE_C and all(K.EXTENT[0] <= e <= K.EXTENT[1] for e in m["extent_c"]))
    # pass-1 PASS rule with the centreline shape check, without the halo-based weight check (the pen is in beauty)
    m["grade"] = "PASS" if (m["coverage"] >= K.PASS_COV and m["gaps"] == 0 and m["spurious"] <= K.PASS_SPUR
                            and not m["missing_segments"] and m["shape_c_ok"]) else "FIX"
    return m, diag, dict(G=G, prm=prm, Gc=K.center_of(G), polys=cand_polys)


def canvas_to_fu(P_canvas, reg):
    """aligned-consensus canvas px (x, y) -> font units of the candidate (inverse of K.raster + K.register)."""
    s, dx, dy = reg["prm"]
    cx, cy = reg["Gc"]
    allp = np.concatenate([np.asarray(p, float) for p in reg["polys"]])
    x_off = K.CW / 2.0 - K.PX * (allp[:, 0].min() + allp[:, 0].max()) / 2.0
    P = np.asarray(P_canvas, float)
    qx = (P[:, 0] - cx - dx) / s + cx
    qy = (P[:, 1] - cy - dy) / s + cy
    return np.stack([(qx - x_off) / K.PX, (K.BASE_ROW - qy) / K.PX], 1)


def add_missing(strokes, diag, reg, nib, sigma_u=8.0):
    """missing consensus strokes -> extra smoothed strokes in font units."""
    miss = diag["miss"]
    n, lab, st, _ = cv2.connectedComponentsWithStats(miss.astype(np.uint8), connectivity=8)
    allpts = np.concatenate([s["pts"] for s in strokes]) if strokes else np.zeros((0, 2))
    ends = [s["pts"][0] for s in strokes if not s.get("closed")] + [s["pts"][-1] for s in strokes if not s.get("closed")]
    added = []
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < K.MIN_SEG:
            continue
        comp = lab == i
        paths, _, _ = graph(comp)
        if not paths:
            continue
        p = max(paths, key=len)
        P = canvas_to_fu(np.array([(x, y) for y, x in p], float), reg)
        # bridge each end to the nearest drawn stroke point within 1.5 pens (the instances join it there)
        for side in (0, -1):
            e = P[side]
            if len(allpts):
                d = np.hypot(*(allpts - e).T)
                j = int(np.argmin(d))
                if d[j] <= 1.5 * nib["w"]:
                    P = np.vstack([allpts[j], P]) if side == 0 else np.vstack([P, allpts[j]])
        f = PS.fit_stroke(P, False, (True, True), sigma_u)
        if f is None:
            continue
        added.append(dict(pts=f["pts"], closed=False, knots=f["knots"], added=True))
    return added


# ------------------------------------------------------------------ per glyph
def candidates(name, v3p, v4p, nib):
    out = {}
    srcs = [("v4", v4p)]
    if not same_outline(v3p, v4p):
        srcs.append(("v3", v3p))
    for tag, P in srcs:
        if not P:
            continue
        for suffix, bl in (("", False), ("o", True)):
            r = restroke(P, nib, blob_loops=bl)
            if r is None or not r["strokes"]:
                continue
            out[tag + suffix] = r
    return out


def consensus_strokes(half, reg, nib, support=0.6):
    """the instances' own centreline (build half): support region S >= support with the loops of the instances' mean
    ink carved out, upsampled to the working scale, traced like a glyph shape, mapped to the glyph's font units."""
    from stroketrace.glyphtrace import loop_holes
    u = WS / K.PX
    S = cv2.resize(half["S"].astype(np.float32), None, fx=u, fy=u, interpolation=cv2.INTER_CUBIC)
    mean = cv2.resize(half["mean"].astype(np.float32), None, fx=u, fy=u, interpolation=cv2.INTER_CUBIC)
    hole = loop_holes(mean >= 0.5, min_area=4.0 * u * u)
    reg_m = (S >= support) & ~(cv2.dilate(hole.astype(np.uint8), PS._disk(u)) > 0)
    if not reg_m.any():
        return None
    sp = src_pen(reg_m)
    c = PS.centrelines(reg_m, sp)
    strokes = []
    for st in c["strokes"]:
        if len(st["pts"]) < 2:
            continue
        P = canvas_to_fu(np.asarray(st["pts"]) / u, reg)
        strokes.append(dict(pts=P, closed=st["closed"], knots=st["knots"]))
    holes = hole_points(hole, lambda P: canvas_to_fu(P / u, reg))
    return dict(strokes=strokes, src_holes=holes, src_pen_u=sp / u / K.PX) if strokes else None


def same_outline(a, b):
    if len(a) != len(b):
        return False
    try:
        return all(np.allclose(np.asarray(x), np.asarray(y)) for x, y in zip(a, b))
    except ValueError:
        return False


def value(m):
    return (m["grade"] == "PASS") * 10 + m["coverage"] - m["spurious"] - 0.05 * m["gaps"] + 0.5 * m["shape_c_iou"]


def do_glyph(name, v3p, v4p, v4all, hand, nib, eye_pick=None):
    eye_pick = eye_pick or {}
    cands = candidates(name, v3p, v4p, nib)
    if not cands:
        return dict(status="no strokes")
    fr = instance_frame(name, v4all, hand) if K.glyph_unit(name)[0] else None
    if fr and not fr["eye"]:
        _, _, reg_b = score(v4p, fr["build"])
        cs = consensus_strokes(fr["build"], reg_b, nib)
        if cs:
            cands["mc"] = cs
    res = {}
    for tag, r in list(cands.items()):
        b, m, org = beauty(r["strokes"], nib, r["src_holes"])
        polys = mask_polys(m, org)
        ent = dict(strokes=r["strokes"], beauty=b, src_pen_u=round(r["src_pen_u"], 1))
        if fr and not fr["eye"]:
            mt, dt, reg = score(polys, fr["test"])
            ent["test"] = strip(mt)
            mb, db, regb = score(polys, fr["build"])
            ent["build"] = strip(mb)
            add = add_missing(r["strokes"], db, regb, nib) if mb["missing_segments"] or mb["unclosed_loops"] else []
            res[tag] = ent
            if add:
                st2 = r["strokes"] + add
                b2, m2, org2 = beauty(st2, nib, r["src_holes"])
                polys2 = mask_polys(m2, org2)
                mt2, _, _ = score(polys2, fr["test"])
                res[tag + "+miss"] = dict(strokes=st2, beauty=b2, test=strip(mt2), added=len(add), src_pen_u=ent["src_pen_u"])
        else:
            res[tag] = ent
    ref = {}
    if fr and not fr["eye"]:
        for tag, P in (("v3", v3p), ("v4", v4p)):
            if P:
                ref[tag] = strip(score(P, fr["test"])[0])
    # choice
    keys = list(res)
    nice = [k for k in keys if res[k]["beauty"]["ok"]] or keys
    if fr and not fr["eye"]:
        passing = [k for k in nice if res[k]["test"]["grade"] == "PASS"]
        if passing:
            pick = max(passing, key=lambda k: (res[k]["test"]["shape_c_iou"], k.startswith("v3")))
        else:
            pick = max(nice, key=lambda k: value(res[k]["test"]))
    else:
        pick = eye_pick.get(name) if eye_pick.get(name) in res else ("v4" if "v4" in nice else nice[0])
    out = dict(status="ok", pick=pick, candidates={k: dict({kk: vv for kk, vv in v.items() if kk != "strokes"},
                                 strokes=[dict(pts=np.round(s["pts"], 1).tolist(), closed=bool(s.get("closed"))) for s in v["strokes"]])
                           for k, v in res.items()},
               strokes=[dict(pts=np.round(s["pts"], 2).tolist(), closed=bool(s.get("closed")), added=bool(s.get("added")))
                        for s in res[pick]["strokes"]],
               beauty=res[pick]["beauty"], test=res[pick].get("test"), eye=bool(not fr or fr["eye"]),
               provisional=bool(not fr or fr["eye"]),
               v3_beauty=outline_beauty(v3p, nib) if v3p else None, v4_beauty=outline_beauty(v4p, nib), outline_scores=ref)
    if fr:
        out.update(n_clean=fr.get("n_clean"), note=fr.get("note"))
        if not fr["eye"]:
            out.update(split=fr["split"], n_used=fr["n_used"], instances=fr["ids"], lines=fr["lines"], o_cut=fr.get("o_cut"))
    return out


def strip(m):
    return {k: v for k, v in m.items() if k not in ("spurious_segments",)}


def eye_pick(fam):
    """results_fontqa/v5/eye_v5.json 'pick' section: {family or '*': {glyph: candidate tag}} - the candidate chosen by
    eye for a glyph the instances cannot decide (EYE glyphs)."""
    out = {}
    for f in eye_files():
        p = json.loads(f.read_text()).get("pick", {})
        out.update(p.get("*", {}))
        out.update(p.get(fam, {}))
    return out


def eye_files():
    """eye_v5.json, and for v6 also results_fontqa/v6/eye_v6.json (its entries win)."""
    fs = [OUT / "eye_v5.json"] + ([K.OUT / "v6" / "eye_v6.json"] if VERSION == "6" else [])
    return [f for f in fs if f.exists()]


CKPT = K.WORK / "v5_glyphs"          # one JSON per (family, glyph): restartable, not in git


def _fonts(fam):
    v3, _ = K.font_glyphs(V3 / fam / f"{fam}_dashboard.ttf")
    v4, meta = K.font_glyphs(V4 / fam / f"{fam}_dashboard.ttf")
    return v3, v4, meta


_FONT_CACHE = {}


def fonts(fam):
    if fam not in _FONT_CACHE:
        _FONT_CACHE[fam] = _fonts(fam)
    return _FONT_CACHE[fam]


def ckpt(fam, name):
    return CKPT / fam / f"{name}.json"


def glyph_job(args):
    """one (family, glyph): full processing, or (reuse=True) the unified family's strokes for an outline that is
    identical in both families, with the beauty gates recomputed for this family's pen."""
    fam, name, reuse = args
    cv2.setNumThreads(1)
    dst = ckpt(fam, name)
    if dst.exists():
        return fam, name, "cached"
    nib = nib_for(fam)
    v3, v4, _ = fonts(fam)
    try:
        if reuse:
            src = json.loads(ckpt(FAMILIES[0], name).read_text())
            g = dict(src)
            if src.get("status") == "ok":
                cands = {}
                for k, c in src["candidates"].items():
                    st = [dict(pts=np.asarray(x["pts"], float), closed=x["closed"]) for x in c["strokes"]]
                    b, _, _ = beauty(st, nib, None)
                    cands[k] = dict(c, beauty=dict(b, note="recomputed for this family's pen; loops checked in the unified family"))
                g["candidates"] = cands
                g["beauty"] = cands[g["pick"]]["beauty"]
                g["v3_beauty"] = outline_beauty(v3[name], nib) if v3.get(name) else None
                g["v4_beauty"] = outline_beauty(v4[name], nib)
                g["reused_from"] = FAMILIES[0]
        else:
            g = do_glyph(name, v3.get(name), v4[name], v4, family_hand(fam), nib, eye_pick(fam))
    except Exception as e:  # recorded, never silently dropped
        import traceback
        g = dict(status=f"error: {type(e).__name__}: {e}", tb=traceback.format_exc()[-800:])
    K.dump(dst, g)
    return fam, name, f"{g.get('pick')} {(g.get('test') or {}).get('grade')} {(g.get('beauty') or {}).get('fails')} {g.get('status')}"


def glyph_names(fam):
    _, v4, meta = fonts(fam)
    return [n for n in meta["advance"] if n not in Q.SKIP and n not in KEEP and v4.get(n)]


def same_as_unified(fam, name):
    _, a, _ = fonts(FAMILIES[0])
    _, b, _ = fonts(fam)
    return bool(a.get(name)) and same_outline(a[name], b[name])


def repick(g, tag, why):
    c = g["candidates"][tag]
    g = dict(g, pick=tag, pick_reason=why, beauty=c["beauty"], test=c.get("test"),
             strokes=[dict(pts=s["pts"], closed=s["closed"], added=False) for s in c["strokes"]])
    return g


def scaled_nib(nib, f):
    return dict(nib, w=nib["w"] * f, w_thin=nib["w_thin"] * f, w_thick=nib["w_thick"] * f)


def loop_safe_factor(strokes, fam):
    """v6: the family pen, or for a glyph whose loops the family pen fills in, the largest lighter pen (down to the v5
    pen) that keeps them open (an enclosed-background count, as fq20 loop_cap)."""
    nib = nib_for(fam)
    st = [dict(pts=np.asarray(x["pts"], float)) for x in strokes]

    def n_holes(f):
        m, _ = draw_fu(st, scaled_nib(nib, f))
        n, _ = cv2.connectedComponents(loop_holes(m, min_area=4.0).astype(np.uint8), connectivity=4)
        return n - 1
    cal = json.loads((K.OUT / "v6" / "pen_calibration.json").read_text())["families"][fam]["scale_used"]
    want = n_holes(1.0 / cal)                     # the loops at the v5 pen
    f = 1.0
    while f > 1.0 / cal + 1e-6 and n_holes(f) < want:
        f = max(1.0 / cal, f - 0.05)
    return round(f, 3)


def final_pick(fam, name, g):
    """after the automatic choice: (1) a '+miss' candidate whose held-out score is no better than its base candidate
    gives way to the base (added strokes must earn their place); (2) the eye picks of eye_v5.json."""
    if g.get("status") != "ok":
        return g
    p = g["pick"]
    if p.endswith("+miss"):
        base = p[:-5]
        b, m = g["candidates"].get(base, {}).get("test"), g["candidates"][p].get("test")
        if b and m and b["grade"] == m["grade"] and m["coverage"] <= b["coverage"] + 0.005 and g["candidates"][base]["beauty"]["ok"]:
            g = repick(g, base, "added strokes did not improve the held-out score")
    if VERSION == "6" and name in COMPOSITE_FIRST:
        # v6: the gallows ligatures drawn as composites of the family's own single gallows and bench (fq21) win when they
        # are within COMP_TOL of the best held-out coverage, clean (spurious <= 0.03) and pass the beauty gates
        cs = {k: c for k, c in g["candidates"].items() if k.startswith("comp") and c.get("test") and c["beauty"]["ok"]
              and c["test"]["spurious"] <= 0.03}
        best_cov = max((c["test"]["coverage"] for c in g["candidates"].values() if c.get("test")), default=0)
        ok = [k for k, c in cs.items() if c["test"]["coverage"] >= best_cov - COMP_TOL]
        if ok and not g["pick"].startswith("comp"):
            k = max(ok, key=lambda k: value(cs[k]["test"]))
            g = repick(g, k, f"composite of the family's own gallows and bench, held-out coverage within {COMP_TOL} of the best")
    ep = eye_pick(fam).get(name)
    if ep and ep.startswith("unified:") and fam != FAMILIES[0]:
        # a hand whose own instances lose a stroke the unified instances keep (a small loop filled with ink by a
        # heavy pen): the unified family's candidate strokes, drawn with this hand's pen, marked as borrowed
        u = json.loads(ckpt(FAMILIES[0], name).read_text())["candidates"][ep.split(":", 1)[1]]
        g = dict(g, candidates=dict(g["candidates"], **{ep: u}))
        g = repick(g, ep, "eye: " + (eye_reason(f"{name}@{fam.split('-')[-1]}") or eye_reason(name)))
        g["borrowed_from"] = FAMILIES[0]
        g["test_unified"], g["test"] = g["test"], None      # its score is against the unified instances, not this hand's
        ep = None
    if ep and ep in g["candidates"] and ep != g["pick"]:
        g = repick(g, ep, "eye: " + (eye_reason(f"{name}@{fam.split('-')[-1]}") or eye_reason(name)))
    # the beauty gates of the final strokes, measured the same way for every glyph of every family (stored
    # coordinates, this family's pen); the loop check is carried over from the source tracing
    old = g["beauty"]
    st = [dict(pts=np.asarray(x["pts"], float), closed=x.get("closed", False), knots=old.get("knots", 0) / max(1, len(g["strokes"])))
          for x in g["strokes"]]
    pf = loop_safe_factor(g["strokes"], fam) if VERSION == "6" else 1.0
    b, _, _ = beauty(st, scaled_nib(nib_for(fam), pf), None)
    b["knots"], b["knots_per_xh"], b["loops_kept"] = old["knots"], old["knots_per_xh"], old["loops_kept"]
    b["fails"] = [f for f in b["fails"] if f != "knots"] + (["knots"] if "knots" in old["fails"] else []) + \
        (["loop_closed"] if any(k < BEAUTY["loop_keep"] for k in old["loops_kept"]) else [])
    b["ok"] = not b["fails"]
    g = dict(g, beauty=b, pen_factor=pf)
    if g.get("eye"):
        # no instances can check an EYE glyph, so its strokes must not drift from the v4 shape they come from
        fid = self_fidelity(g["strokes"], fonts(fam)[1][name], nib_for(fam), v4_weight(fam))
        g = dict(g, self_fidelity=fid)
        if fid < SELF_FID:
            g["keep_v4"] = f"the restroke drifts from the v4 shape (self-fidelity {fid:.2f} < {SELF_FID}); v4 outline kept"
    return g


def v4_weight(fam):
    """the v4 family's typical stroke width (font units; pen.json 'fonts', measured on its x-height glyphs)."""
    return json.loads((OUT / "pen.json").read_text())["fonts"][fam]["v4"] * XH_U


def self_fidelity(strokes, polys, nib, weight_u):
    """share of the source outline's ink that the drawn strokes reach: within half the v4 family's typical stroke
    width + 2 px (working scale) of the drawn ink.  A stroke of the source is reached whole; a filled blob (a loop
    drawn shut, a clot) drawn as one thin line is not."""
    m, org = raster_fu(polys)
    if not m.any():
        return 1.0
    sp = weight_u * WS
    st = [dict(pts=fu_to_px(np.asarray(x["pts"], float), org)) for x in strokes]
    nb = dict(w_thin=nib["w_thin"] * WS, w_thick=nib["w_thick"] * WS, phi=nib["phi"])
    d = PS.render(st, nb, m.shape) >= 128
    reach = K.dil(d, int(round(0.5 * sp)) + 2)
    return round(float((m & reach).sum() / m.sum()), 3)


def eye_reason(name):
    r = {}
    for f in eye_files():
        r.update(json.loads(f.read_text()).get("_reasons", {}))
    return r.get(name, "")


def thin_pts(P, step=2.0):
    """a dense spline sample -> points about `step` font units apart (ends kept), 0.1 unit precision: the drawn
    stroke is unchanged at the outline raster (0.5 px per unit) and the committed file stays small."""
    P = np.asarray(P, float)
    if len(P) < 3:
        return np.round(P, 1).tolist()
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    keep = [0]
    for i in range(1, len(P) - 1):
        if s[i] - s[keep[-1]] >= step:
            keep.append(i)
    keep.append(len(P) - 1)
    return np.round(P[keep], 1).tolist()


def assemble(fam):
    out = {}
    for name in glyph_names(fam):
        f = ckpt(fam, name)
        if f.exists():
            g = final_pick(fam, name, json.loads(f.read_text()))
            # the family file keeps the chosen strokes and every candidate's scores; the candidates' own strokes stay
            # in the per-glyph checkpoints (var/, not in git) to keep the committed file small
            g["candidates"] = {k: {kk: vv for kk, vv in c.items() if kk != "strokes"} for k, c in g.get("candidates", {}).items()}
            if g.get("strokes"):
                g["strokes"] = [dict(x, pts=thin_pts(x["pts"])) for x in g["strokes"]]
            out[name] = g
    dst = GLYPHS / f"{fam}.json"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(dict(family=fam, nib=nib_for(fam), ws=WS, beauty_gates=BEAUTY, glyphs=out), default=float,
                              separators=(",", ":")))
    return len(out)


def main():
    fams = sys.argv[1:] or FAMILIES
    if os.environ.get("FQ_ASSEMBLE") == "1":       # checkpoints -> family JSON only (after eye picks change)
        with mp.Pool(min(4, len(fams))) as pool:
            for fam, n in zip(fams, pool.map(assemble, fams)):
                print("==", fam, n, "glyphs", flush=True)
        return
    only = set(filter(None, os.environ.get("FQ_ONLY", "").split(",")))
    if only:                                   # rerun these glyphs: drop their checkpoints first
        for fam in fams:
            for n in only:
                ckpt(fam, n).unlink(missing_ok=True)
    n = min(int(os.environ.get("FQ_WORKERS", 4)), 4)
    first, second = [], []
    for fam in fams:
        for name in glyph_names(fam):
            if only and name not in only:
                continue
            if fam != FAMILIES[0] and same_as_unified(fam, name):
                second.append((fam, name, True))
            else:
                first.append((fam, name, False))
    for jobs in (first, second):
        if not jobs:
            continue
        with mp.Pool(n) as pool:
            for fam, name, msg in pool.imap_unordered(glyph_job, jobs):
                print(fam, name, msg, flush=True)
    for fam in fams:
        print("==", fam, assemble(fam), "glyphs", flush=True)


if __name__ == "__main__":
    main()
