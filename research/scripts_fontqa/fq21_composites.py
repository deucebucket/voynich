#!/usr/bin/env python3
"""Font v6 step 2: gallows ligatures and alternates as composites of the good single glyphs, aligned to the instances;
retries for f, t, m and h (h on re-located instances).

Composites (strokes in font units, from the family's v5 picks, results_fontqa/v5/glyphs/<family>.json):
  lig_cth = bench (lig_ch) + t, lig_ckh = bench + k, lig_cph = bench + p, lig_cfh = bench + f:
      the bench is stretched to the v4 ligature's width (the frame the instances are registered to), the gallows scaled
      to the ligature's height and stood on the
      same ink bottom (its stems run down through the bench as on the page), centred;
  p_flatbar, p_hook, p_mixed, starter.p from p; f_flatbar from f; t_flatbar, t_hook from t (the base gallows placed
      in the alternate's box).
  Placement refined against the build half of the glyph's own instances (fq11 frame): gallows shift (x: +-12% of the
  width, y: +-6% of the height) and scale (0.85-1.08), bench stretch (0.80-1.08), coarse then fine, objective =
  fq11 value (coverage - spurious - 0.05 gaps + 0.5 centreline shape).  Then missing consensus strokes are added
  ('comp+miss').  Both are scored on the held-out half and join the glyph's candidates.
Retries:
  f, t, m: the instances' consensus centreline at support 0.5 ('mc5', '+miss') besides the 0.6 one;
  h: round 112's h boxes are mostly mislocated (pass 1: 3 clean standalone h).  Every located h crop is searched for
      the h shape (the family's v5 h strokes as a template, normalised correlation of blurred ink in the CLAHE 2.5
      view, +-1 box width / +-0.5 box height around the box); the best spot with correlation >= RELOC_MIN becomes
      the instance's box and own ink.  All h candidates are rescored on the re-located pool.
The candidates are written into the per-glyph checkpoints (var/fontqa_work/v5_glyphs); the choice is redone with the
fq11 rule; FQ_ASSEMBLE=1 fq11 then writes the family files (eye picks applied there).
-> results_fontqa/v6/composites.json (placement, scores per family and glyph)
usage: fq21_composites.py [family ...]   env FQ_ONLY=glyph,..  FQ_WORKERS (<= 4)  FQ_REDO=1 (redo done glyphs; restore
       the checkpoints first, fq21 adds to them)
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
import fq11_v5glyphs as G5  # noqa: E402
from fq04_retrace import page_half  # noqa: E402

PARTS = {"lig_cth": ("lig_ch", "t"), "lig_ckh": ("lig_ch", "k"), "lig_cph": ("lig_ch", "p"), "lig_cfh": ("lig_ch", "f"),
         "p_flatbar": ("p",), "p_hook": ("p",), "p_mixed": ("p",), "starter.p": ("p",), "f_flatbar": ("f",),
         "t_flatbar": ("t",), "t_hook": ("t",)}
RETRY = ("f", "t", "m", "h")
RELOC_MIN = 0.45
OUT = K.OUT / "v6"


def part_strokes(fam, name, pick):
    """the chosen (final) candidate's dense strokes from the part glyph's checkpoint (the family file keeps thinned
    points, which would read as curvature noise once rescaled)."""
    src = G5.ckpt(fam, name) if not pick.startswith("unified:") else G5.ckpt(G5.FAMILIES[0], name)
    c = json.loads(src.read_text())["candidates"][pick.split(":", 1)[-1]]
    return c["strokes"]


def bbox(st):
    P = np.concatenate([np.asarray(s["pts"], float) for s in st])
    return P.min(0), P.max(0)


def v4_box(fam, name):
    """the v4 glyph's ink box: the frame the instances are registered to (fq11 instance_frame uses the v4 shape)."""
    from fontTools.ttLib import TTFont
    g = TTFont(str(G5.V4 / fam / f"{fam}_dashboard.ttf"))["glyf"]
    gg = g[name]
    gg.recalcBounds(g)
    return np.array([gg.xMin, gg.yMin]), np.array([gg.xMax, gg.yMax])


def place(parts, box, prm):
    """parts: list of stroke lists (bench first when two). -> strokes in the target box."""
    (tx0, ty0), (tx1, ty1) = box
    W, H = tx1 - tx0, ty1 - ty0
    out = []
    if len(parts) == 2:
        b = parts[0]
        (bx0, by0), (bx1, by1) = bbox(b)
        sx = W / max(bx1 - bx0, 1) * prm.get("sxb", 1.0)
        cxb = (bx0 + bx1) / 2
        for s in b:
            P = np.asarray(s["pts"], float)
            out.append(dict(pts=np.stack([(tx0 + tx1) / 2 + (P[:, 0] - cxb) * sx, P[:, 1]], 1), closed=s.get("closed", False)))
    g = parts[-1]
    (gx0, gy0), (gx1, gy1) = bbox(g)
    s0 = H / max(gy1 - gy0, 1) * prm.get("s", 1.0)
    cx = (tx0 + tx1) / 2 + prm.get("dx", 0.0) * W
    for s in g:
        P = np.asarray(s["pts"], float)
        x = cx + (P[:, 0] - (gx0 + gx1) / 2) * s0
        y = ty0 + prm.get("dy", 0.0) * H + (P[:, 1] - gy0) * s0
        out.append(dict(pts=np.stack([x, y], 1), closed=s.get("closed", False)))
    return out


def evaluate(st, nib, half):
    b, m, org = G5.beauty(st, nib, None)
    polys = G5.mask_polys(m, org)
    mt, diag, reg = G5.score(polys, half)
    return mt, diag, reg, b


def frame_from_pool(name, polys_all, pool):
    G = K.raster(polys_all[name])
    al = Q.align_set(G, pool[:2 * Q.MAX_USE])
    if len(al) < Q.MIN_N:
        return None
    aligned = [a["ink"] for a in al]
    halves = [page_half(a["it"]["r"]["page"]) for a in al]
    build = [a for a, h in zip(aligned, halves) if h == 0]
    test = [a for a, h in zip(aligned, halves) if h == 1]
    split = len(build) >= Q.MIN_N and len(test) >= Q.MIN_N
    if not split:
        build = test = aligned
    fr = dict(eye=False, n_used=len(al), split=split, ids=[a["it"]["r"]["id"] for a in al],
              lines=[a["it"]["r"]["line"] for a in al])
    for k, v in (("all", aligned), ("build", build), ("test", test)):
        S, mean = K.consensus(v)
        fr[k] = dict(ink=v, S=S, mean=mean)
    return fr


def relocate_h(fam, hand, h_strokes, nib):
    """-> pool of re-located h instances (fq03 item format) and a log."""
    m, org = G5.draw_fu([dict(pts=np.asarray(s["pts"], float)) for s in h_strokes], nib, sc=K.PX)
    ys, xs = np.nonzero(m)
    T = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float32)
    pool, log = [], []
    for r in K.load_instances("h"):
        if hand is not None and str(r["hand"]) != hand:
            continue
        s = K.XH / float(r["xh"])
        flat = K.flat_view(r["raw"])
        ink = K.ink_mask(flat, r["clahe"])
        I = cv2.resize(ink.astype(np.float32), None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        Ib = cv2.GaussianBlur(I, (0, 0), 1.0)
        Tb = cv2.GaussianBlur(T, (0, 0), 1.0)
        if Ib.shape[0] <= Tb.shape[0] or Ib.shape[1] <= Tb.shape[1]:
            continue
        res = cv2.matchTemplate(Ib, Tb, cv2.TM_CCORR_NORMED)
        x0, y0, x1, y1 = [v * s for v in r["box_crop"]]
        bw, bh = x1 - x0, y1 - y0
        cx, cy = (x0 + x1) / 2 - Tb.shape[1] / 2, (y0 + y1) / 2 - Tb.shape[0] / 2
        win = np.zeros(res.shape, bool)
        win[int(max(0, cy - 0.5 * bh)):int(max(0, cy + 0.5 * bh)) + 1, int(max(0, cx - bw)):int(max(0, cx + bw)) + 1] = True
        res = np.where(win, res, -1)
        _, mx, _, loc = cv2.minMaxLoc(res)
        log.append(dict(id=r["id"], line=r["line"], label=r["label"], corr=round(float(mx), 3),
                        shift_xh=[round((loc[0] - cx) / K.XH, 2), round((loc[1] - cy) / K.XH, 2)]))
        if mx < RELOC_MIN:
            continue
        nb = (loc[0] / s, loc[1] / s, (loc[0] + Tb.shape[1]) / s, (loc[1] + Tb.shape[0]) / s)
        own, foreign, joined = K.own_ink(ink, nb, grow=max(2, int(0.08 * (nb[3] - nb[1]))))
        rr = dict(r, ink=own, box_crop=nb, relocated=True, reloc_corr=float(mx))
        inkc, raw, cl = K.instance_canvas(rr)
        if inkc.sum() < 15:
            continue
        pool.append(dict(r=rr, ink=inkc, raw=raw, cl=cl))
    return pool, log


def choose(cands, scored):
    nice = [k for k in cands if cands[k]["beauty"]["ok"]] or list(cands)
    if scored:
        passing = [k for k in nice if (cands[k].get("test") or {}).get("grade") == "PASS"]
        if passing:
            return max(passing, key=lambda k: (cands[k]["test"]["shape_c_iou"], k.startswith("v3")))
        return max(nice, key=lambda k: G5.value(cands[k]["test"]) if cands[k].get("test") else -9)
    return "v4" if "v4" in nice else nice[0]


def pack(st):
    return [dict(pts=np.round(np.asarray(s["pts"], float), 1).tolist(), closed=bool(s.get("closed")), added=bool(s.get("added")))
            for s in st]


def job(args):
    fam, name = args
    cv2.setNumThreads(1)
    nib = G5.nib_for(fam)
    v3, v4, _ = G5.fonts(fam)
    hand = G5.family_hand(fam)
    fam_json = json.loads((G5.OUT / "glyphs" / f"{fam}.json").read_text())["glyphs"]
    ck = G5.ckpt(fam, name)
    g = json.loads(ck.read_text())
    log = dict(family=fam, glyph=name)
    if name == "h":
        pool, rl = relocate_h(fam, hand, fam_json["h"]["strokes"], nib)
        if hand is not None and len(pool) < Q.MIN_HAND:
            pool, rl = relocate_h(fam, None, fam_json["h"]["strokes"], nib)
            log["pool"] = "all hands (hand has too few re-located h)"
        log.update(relocated=len(pool), relocation=rl)
        fr = frame_from_pool("h", v4, pool) if len(pool) >= Q.MIN_N else None
        if fr is None:
            log["status"] = "too few re-located instances"
            return log
        g["note"] = (g.get("note") or []) + [f"h: scored on {len(pool)} re-located instances (fq21)"]
        g.update(n_used=fr["n_used"], instances=fr["ids"], lines=fr["lines"], eye=False, provisional=False, split=fr["split"])
    else:
        fr = G5.instance_frame(name, v4, hand)
        if not fr or fr["eye"]:
            log["status"] = "EYE: no instance frame"
            return log
    cands = g["candidates"]
    new = {}
    if name in PARTS:
        parts = [part_strokes(fam, p, fam_json[p]["pick"]) for p in PARTS[name]]
        box = v4_box(fam, name)
        grid1 = [dict(dx=dx, s=s) for dx in (-0.12, -0.06, 0, 0.06, 0.12) for s in (0.85, 0.92, 1.0, 1.08)]
        best = max(grid1, key=lambda p: G5.value(evaluate(place(parts, box, p), nib, fr["build"])[0]))
        grid2 = [dict(best, dy=dy, sxb=sxb) for dy in (-0.06, 0, 0.06) for sxb in ((0.8, 0.9, 1.0, 1.08) if len(parts) == 2 else (1.0,))]
        best = max(grid2, key=lambda p: G5.value(evaluate(place(parts, box, p), nib, fr["build"])[0]))
        st = place(parts, box, best)
        log["placement"] = best
        new["comp"] = st
    if name in ("f", "t", "m"):
        _, _, reg_b = G5.score(v4[name], fr["build"])
        cs = G5.consensus_strokes(fr["build"], reg_b, nib, support=0.5)
        if cs:
            new["mc5"] = cs["strokes"]
    if name == "h":
        _, _, reg_b = G5.score(v4[name], fr["build"])
        cs = G5.consensus_strokes(fr["build"], reg_b, nib)
        if cs:
            new["mc"] = cs["strokes"]
        # every existing candidate rescored on the re-located pool
        for k, c in cands.items():
            st = [dict(pts=np.asarray(s["pts"], float), closed=s.get("closed", False)) for s in c["strokes"]]
            mt, _, _, b = evaluate(st, nib, fr["test"])
            c["test"] = G5.strip(mt)
    for tag, st in new.items():
        mt, _, _, b = evaluate(st, nib, fr["test"])
        mb, db, regb, _ = evaluate(st, nib, fr["build"])
        cands[tag] = dict(strokes=pack(st), beauty=b, test=G5.strip(mt), build=G5.strip(mb), source="fq21")
        add = G5.add_missing(st, db, regb, nib) if (mb["missing_segments"] or mb["unclosed_loops"]) else []
        if add:
            st2 = st + add
            mt2, _, _, b2 = evaluate(st2, nib, fr["test"])
            cands[tag + "+miss"] = dict(strokes=pack(st2), beauty=b2, test=G5.strip(mt2), added=len(add), source="fq21")
    # every candidate's beauty measured now, the same way (the stored ones predate the curvature smoothing)
    for k, c in cands.items():
        st = [dict(pts=np.asarray(x["pts"], float), closed=x.get("closed", False), knots=0) for x in c["strokes"]]
        b, _, _ = G5.beauty(st, nib, None)
        old = c["beauty"]
        b["knots"], b["knots_per_xh"], b["loops_kept"] = old.get("knots", 0), old.get("knots_per_xh", 0), old.get("loops_kept", [])
        b["fails"] = [f for f in b["fails"] if f != "knots"] + (["knots"] if "knots" in old.get("fails", []) else []) + \
            (["loop_closed"] if any(v < G5.BEAUTY["loop_keep"] for v in old.get("loops_kept", [])) else [])
        b["ok"] = not b["fails"]
        c["beauty"] = b
    pick = choose(cands, True)
    c = cands[pick]
    g.update(pick=pick, candidates=cands, beauty=c["beauty"], test=c.get("test"),
             strokes=[dict(pts=s["pts"], closed=s["closed"], added=bool(s.get("added"))) for s in c["strokes"]])
    g["fq21"] = {k: v for k, v in log.items() if k != "relocation"}
    ck.write_text(json.dumps(g, default=float))
    log.update(pick=pick, scores={k: dict(grade=(v.get("test") or {}).get("grade"), coverage=(v.get("test") or {}).get("coverage"),
                                          spurious=(v.get("test") or {}).get("spurious"), shape_c=(v.get("test") or {}).get("shape_c_iou"),
                                          beauty=v["beauty"]["fails"]) for k, v in cands.items()})
    print(fam, name, pick, log["scores"][pick], flush=True)
    return log


def main():
    fams = sys.argv[1:] or G5.FAMILIES
    only = set(filter(None, os.environ.get("FQ_ONLY", "").split(",")))
    names = [n for n in list(PARTS) + list(RETRY) if not only or n in only]
    redo = os.environ.get("FQ_REDO") == "1"
    jobs = [(f, n) for f in fams for n in names if G5.ckpt(f, n).exists()
            and (redo or "fq21" not in json.loads(G5.ckpt(f, n).read_text()))]       # restartable: done glyphs skipped
    OUT.mkdir(parents=True, exist_ok=True)
    dst = OUT / "composites.json"
    res = json.loads(dst.read_text()) if dst.exists() else {}
    with mp.Pool(min(4, int(os.environ.get("FQ_WORKERS", 4)))) as pool:
        for log in pool.imap_unordered(job, jobs):
            res.setdefault(log["family"], {})[log["glyph"]] = log
            K.dump(dst, res)


if __name__ == "__main__":
    main()
