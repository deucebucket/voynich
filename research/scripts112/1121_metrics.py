#!/usr/bin/env python3
"""Round 112 step 1: per-instance raw metrics (prereg sections 1-2).  Labels are set in 1122_classify.py.

For every aligned unit: its cell, its own ink (stroketrace strokes owned by its line, assigned to the cell that
holds most of their points), and the raw metrics behind every class: foreign ink in the window and its owner
line, shared tracer components with neighbours, own length / width / clusters, ink above the x-height, drawing
ink and paint share in the window, darkness at the own centreline, alignment posterior and line CER.

python3 scripts112/1121_metrics.py [--pages f54r,f43v] [--force]
Output: DATA_ROOT/var/round112/metrics/<page>.json (resumable; redone when the trace version changes).
"""
import argparse
import collections
import json
import sys
import time

import numpy as np
import cv2
from PIL import Image

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib112 as L  # noqa: E402

cv2.setNumThreads(2)
Image.MAX_IMAGE_PIXELS = None
OUT = L.VAR / "metrics"
STEP = 2.0                       # resampling step of centrelines (map-frame px)
CORE = (-0.22, 0.18)             # core band = measured x-height band, in pitches around cy (deviation D4)
WIN = (-1.3, 0.6)                # instance window
LONG = 3.0                       # drawing stroke: longer than 3 p
PAINT_DCHROMA = 12.0


def resample(P, step=STEP):
    if len(P) < 2:
        return P, np.full(len(P), step)
    d = np.hypot(*np.diff(P, axis=0).T)
    s = np.concatenate([[0], np.cumsum(d)])
    n = max(2, int(np.ceil(s[-1] / step)) + 1)
    t = np.linspace(0, s[-1], n)
    Q = np.stack([np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])], 1)
    w = np.full(n, s[-1] / max(n - 1, 1))
    return Q, w


def darkness(page, theta, ty, shape_hint=None):
    """Round-17 darkness map in the map frame (or round 108's regenerated one)."""
    for f in (L.DATA_ROOT / "results17" / "cache" / "dark" / f"{page}.npz", L.DATA_ROOT / "var" / "round108" / "dark" / f"{page}.npz"):
        if f.exists():
            z = np.load(f)
            if abs(float(z["ty"]) - ty) <= 1.0 and abs(float(z["theta"]) - theta) < 1e-3:
                return z["d"]
    return None


def chroma_page(page):
    """CIELAB chroma (C*ab) at half resolution, and the gray image (half res)."""
    p = L.image_path(page)
    if p is None:
        return None, None
    im = Image.open(p).convert("RGB")
    im = im.resize((im.width // 2, im.height // 2), Image.BILINEAR)
    a = np.asarray(im)
    lab = cv2.cvtColor(a, cv2.COLOR_RGB2LAB).astype(np.float32)
    C = np.hypot(lab[..., 1] - 128, lab[..., 2] - 128)
    return C, lab[..., 0]


def otsu(v):
    h = np.bincount(np.clip(v, 0, 255).astype(int).ravel(), minlength=256).astype(float)
    w = np.cumsum(h); mu = np.cumsum(h * np.arange(256)); tot, mt = w[-1], mu[-1]
    w1 = tot - w
    with np.errstate(divide="ignore", invalid="ignore"):
        sb = (mt * w / tot - mu) ** 2 / (w * w1 / tot)
    sb[~np.isfinite(sb)] = 0
    return int(np.argmax(sb))


_ADV = None


def advance(u):
    """Font v3 advance width of a unit (units of 1000/em): the width prior inside a word (deviation D5)."""
    global _ADV
    if _ADV is None:
        from fontTools.ttLib import TTFont
        f = TTFont(str(L.BASE / "results95" / "font_v3" / "fonts" / "VoynichWorkshop" / "VoynichWorkshop.ttf"))
        cm, hm = f.getBestCmap(), f["hmtx"]
        _ADV = {chr(c): hm[g][0] for c, g in cm.items() if c < 128}
        for k, n in {"C": "lig_ch", "S": "lig_sh", "T": "lig_cth", "K": "lig_ckh", "P": "lig_cph", "F": "lig_cfh"}.items():
            _ADV[k] = hm[n][0]
    return _ADV.get(u, 550)


def ink_anchored_cells(U, xs, st, li, cy, p):
    """Cells of the units of one line (deviation D2): word boundaries at the longest ink-free run near each
    aligned space; inside a word the CTC centres are mapped affinely onto the word's ink span; cell edges are
    midpoints between mapped centres; word ends 0.1 p outside the word's ink."""
    pts = [st[j]["Q"] for j in range(len(st)) if st[j]["owner"] == li and not st[j]["drawing"]]
    X0 = int(min(xs) - 3 * p)
    X1 = int(max(xs) + 3 * p)
    occ = np.zeros(max(1, X1 - X0 + 1), bool)
    if pts:
        Q = np.concatenate(pts)
        Q = Q[(Q[:, 1] >= cy - 0.75 * p) & (Q[:, 1] <= cy + 0.45 * p)]
        xi = np.clip(np.round(Q[:, 0]).astype(int) - X0, 0, len(occ) - 1)
        cnt = np.bincount(xi, minlength=len(occ)).astype(float)
        occ = cnt > 0
        r = max(1, int(0.05 * p))
        occ = np.convolve(occ.astype(int), np.ones(2 * r + 1, int), "same") > 0
    else:
        cnt = np.zeros(len(occ))
    sm = np.convolve(cnt, np.ones(max(1, int(0.06 * p))) , "same")
    words, cur = [], []
    bounds = [X0 + 0.0]
    for i, u in enumerate(U):
        if u["u"] == " ":
            words.append(cur); cur = []
            a_, b_ = int(xs[i] - 0.8 * p) - X0, int(xs[i] + 0.8 * p) - X0
            a_, b_ = max(a_, 0), min(b_, len(occ) - 1)
            best, bl, run = None, 0, None
            for q in range(a_, b_ + 1):
                if not occ[q]:
                    run = q if run is None else run
                    if q - run + 1 > bl:
                        bl, best = q - run + 1, (run + q) / 2
                else:
                    run = None
            bounds.append(X0 + best if best is not None else xs[i])
        else:
            cur.append(i)
    words.append(cur)
    bounds.append(X1 + 0.0)
    xs2 = list(xs)
    cells, info = {}, []
    for wi, idx in enumerate(words):
        if not idx:
            continue
        bL, bR = bounds[wi], bounds[wi + 1]
        if wi == 0:
            bL = max(bL, xs[idx[0]] - 1.5 * p)
        if wi == len(words) - 1:
            bR = min(bR, xs[idx[-1]] + 1.5 * p)
        a_, b_ = max(0, int(bL) - X0), min(len(occ) - 1, int(bR) - X0)
        cols = np.flatnonzero(occ[a_:b_ + 1]) if b_ >= a_ else np.zeros(0, int)
        c = np.array([xs[i] for i in idx], float)
        if len(cols) >= 2:
            wa, wb = X0 + a_ + cols[0], X0 + a_ + cols[-1]
            sp = (c[-1] - c[0]) / (len(c) - 1) if len(c) > 1 else (wb - wa)
            ca, cb = c[0] - sp / 2, c[-1] + sp / 2
            m = (c - ca) / max(cb - ca, 1e-6) * (wb - wa) + wa
            anchored = True
        else:
            m = c
            wa, wb = c[0] - 0.4 * p, c[-1] + 0.4 * p
            anchored = False
        # internal boundaries: mean of the CTC midpoint and the width-prior boundary, snapped to the column of
        # least ink within +-0.15 p (deviation D5)
        adv = np.array([advance(U[i]["u"]) for i in idx], float)
        cum = np.concatenate([[0], np.cumsum(adv)]) / adv.sum()
        bnd = [wa - 0.1 * p]
        for q in range(1, len(idx)):
            b_ctc = (m[q - 1] + m[q]) / 2
            b_w = wa + cum[q] * (wb - wa)
            b = (b_ctc + b_w) / 2 if anchored else b_ctc
            lo, hi = int(b - 0.15 * p) - X0, int(b + 0.15 * p) - X0
            lo, hi = max(lo, 0), min(hi, len(sm) - 1)
            if anchored and hi > lo:
                seg = sm[lo:hi + 1]
                cand = np.flatnonzero(seg == seg.min())
                b = X0 + lo + cand[np.argmin(np.abs(cand + lo + X0 - b))]
            bnd.append(float(max(b, bnd[-1] + 1)))
        bnd.append(float(max(wb + 0.1 * p, bnd[-1] + 1)))
        for q, i in enumerate(idx):
            xs2[i] = (bnd[q] + bnd[q + 1]) / 2
            cells[i] = (bnd[q], bnd[q + 1])
        info.append(dict(w=wi, wa=float(wa), wb=float(wb), anchored=anchored))
    return xs2, cells, info


def page_metrics(page, A, margins):
    sf, trace = L.stroke_file(page)
    if sf is None:
        return dict(page=page, error="no strokes")
    S = json.loads(sf.read_text())
    lines = [a for a in A if "units" in a]
    if not lines:
        return dict(page=page, error="no aligned lines")
    theta, ty = lines[0]["theta"], lines[0]["ty"]
    lid = lambda a: a["line"].split(".", 1)[1]
    LN = [(lid(a), a["cy"], a["p"]) for a in lines]
    cys = np.array([c for _, c, _ in LN]); ps = np.array([p for _, _, p in LN])
    pmed = float(np.median(ps))
    # ---- strokes in the map frame, resampled
    st = []
    for s in S["strokes"]:
        P = L.to_frame(np.asarray(s["pts"], float), theta, ty)
        Q, w = resample(P)
        rel = (Q[:, 1][:, None] - cys[None, :]) / ps[None, :]
        incore = (rel >= CORE[0]) & (rel <= CORE[1])
        share = incore.sum(0) / max(len(Q), 1)
        length = float(w.sum())
        inwin = ((rel >= WIN[0]) & (rel <= WIN[1])).any(1).mean()
        drawing = length > LONG * pmed or inwin < 0.4
        floating = not share.max() > 0
        owner = int(share.argmax()) if not floating else None
        corelen = (incore * w[:, None]).sum(0)
        touched = np.flatnonzero(corelen >= 0.1 * ps)
        crossing = len(touched) >= 2
        how = "core"
        if crossing:
            ids = [x for x, _, _ in LN]
            fe = s.get("free_ends") or [False, False]
            if trace == "v2" and s.get("origin") is not None and (s.get("origin_conf") or 0) >= 0.5 and str(s["origin"]) in ids:
                owner, how = ids.index(str(s["origin"])), "v2 pen-start origin"
            elif fe[0] != fe[1]:
                # one free end: the stroke belongs to the line whose core band is nearest to its ATTACHED end
                att = Q[-1] if fe[0] else Q[0]
                dd = np.minimum(np.abs(att[1] - (cys[touched] + CORE[0] * ps[touched])), np.abs(att[1] - (cys[touched] + CORE[1] * ps[touched])))
                inside = [(cys[t] + CORE[0] * ps[t] <= att[1] <= cys[t] + CORE[1] * ps[t]) for t in touched]
                owner = int(touched[int(np.argmax(inside))]) if any(inside) else int(touched[int(dd.argmin())])
                how = "attached end"
            else:
                owner, how = int(touched[int(corelen[touched].argmax())]), "larger core length"
        st.append(dict(id=s["id"], Q=Q, w=w, owner=owner, drawing=bool(drawing), floating=floating, comp=s.get("comp"),
                       length=length, crossing=bool(crossing) if not floating else False, how=how if not floating else None, bb=(Q[:, 0].min(), Q[:, 1].min(), Q[:, 0].max(), Q[:, 1].max())))
    BB = np.array([x["bb"] for x in st]) if st else np.zeros((0, 4))
    # floating strokes (no core contact): owner = the line whose core ink shares their tracer component; if the
    # component holds core ink of several lines, the nearest of those; if none, the nearest core band (<= 1.2 p)
    comp_lines = collections.defaultdict(collections.Counter)
    comp_pts = collections.defaultdict(lambda: collections.defaultdict(list))
    for x in st:
        if x["owner"] is not None and not x["drawing"] and x["comp"] is not None:
            comp_lines[x["comp"]][x["owner"]] += x["length"]
            comp_pts[x["comp"]][x["owner"]].append(x["Q"])
    for x in st:
        if x["owner"] is not None:
            continue
        cyc = float(x["Q"][:, 1].mean())
        dist = np.minimum(np.abs(cyc - (cys + CORE[0] * ps)), np.abs(cyc - (cys + CORE[1] * ps)))
        cand = list(comp_lines.get(x["comp"], {}).keys()) if x["comp"] is not None else []
        if len(cand) == 1:
            x["owner"] = int(cand[0])
            x["owner_by"] = "component"
        elif cand:
            # several lines' core ink in the component: the line whose core strokes are nearest to an end
            ends = x["Q"][[0, -1]]

            def dmin(q):
                Pq = np.concatenate(comp_pts[x["comp"]][q])
                return float(np.min(np.hypot(Pq[:, None, 0] - ends[None, :, 0], Pq[:, None, 1] - ends[None, :, 1])))
            x["owner"] = int(min(cand, key=dmin))
            x["owner_by"] = "component-nearest"
        else:
            k = int(dist.argmin())
            x["owner"] = k if dist[k] <= 1.2 * ps[k] else -1
            x["owner_by"] = "nearest"
    # ---- darkness and paint
    d = darkness(page, theta, ty)
    C, G = chroma_page(page)
    ink_thr = otsu(G[G < 250]) if G is not None else None
    allQ = [x for x in st if not x["drawing"] and x["owner"] >= 0]
    dark_med = None
    if d is not None and allQ:
        pts = np.concatenate([x["Q"] for x in allQ]).astype(int)
        ok = (pts[:, 0] >= 0) & (pts[:, 1] >= 0) & (pts[:, 0] < d.shape[1]) & (pts[:, 1] < d.shape[0])
        dark_med = float(np.median(d[pts[ok, 1], pts[ok, 0]])) if ok.any() else None

    def dark_at(Q):
        if d is None or len(Q) == 0:
            return None
        q = Q.astype(int)
        ok = (q[:, 0] >= 0) & (q[:, 1] >= 0) & (q[:, 0] < d.shape[1]) & (q[:, 1] < d.shape[0])
        return float(d[q[ok, 1], q[ok, 0]].mean()) if ok.any() else None

    def page_box(x0, y0, x1, y1):
        P = L.to_page(np.array([[x0, y0], [x1, y0], [x0, y1], [x1, y1]], float), theta, ty)
        return [float(P[:, 0].min()), float(P[:, 1].min()), float(P[:, 0].max()), float(P[:, 1].max())]

    def chroma_box(pb):
        if C is None:
            return None
        x0, y0, x1, y1 = [int(round(v / 2)) for v in pb]
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(C.shape[1], x1), min(C.shape[0], y1)
        if x1 <= x0 or y1 <= y0:
            return None
        c, g = C[y0:y1, x0:x1], G[y0:y1, x0:x1]
        m = g > ink_thr
        return c[m] if m.any() else None

    # ---- cells per line
    out_lines, inst = [], []
    vellum = []
    for li, a in enumerate(lines):
        cy, p = a["cy"], a["p"]
        U = a["units"]
        glyphs = [u for u in U if u["u"] != " "]
        # fill missing x by interpolation between aligned neighbours
        xs = [u.get("x") for u in U]
        known = [(i, x) for i, x in enumerate(xs) if x is not None]
        if len(known) < 2:
            continue
        ki, kx = zip(*known)
        xs = list(np.interp(range(len(U)), ki, kx))
        xs, cells, wb_info = ink_anchored_cells(U, xs, st, li, cy, p)
        words_txt = [''.join(L.eva(c) for c in w) for w in a["zl"].split(" ")]
        y0, y1 = cy + WIN[0] * p, cy + WIN[1] * p
        # own-line ink at point level (deviation D3): every centreline point of a stroke owned by this line
        order = sorted(cells)
        Js = [j for j in range(len(st)) if st[j]["owner"] == li and not st[j]["drawing"]]
        if Js:
            PQ = np.concatenate([st[j]["Q"] for j in Js]); PW = np.concatenate([st[j]["w"] for j in Js])
            PS = np.concatenate([np.full(len(st[j]["Q"]), j) for j in Js])
            PC = np.concatenate([np.full(len(st[j]["Q"]), -1 if st[j]["comp"] is None else st[j]["comp"]) for j in Js])
        else:
            PQ, PW, PS, PC = np.zeros((0, 2)), np.zeros(0), np.zeros(0, int), np.zeros(0, int)
        yband = (PQ[:, 1] >= cy - 1.3 * p) & (PQ[:, 1] <= cy + 0.6 * p)

        def cell_mask(i):
            xl_, xr_ = cells[i]
            return yband & (PQ[:, 0] >= xl_) & (PQ[:, 0] < xr_)

        masks = {i: cell_mask(i) for i in order}

        def comp_len(mk):
            c = collections.Counter()
            for cc, w_ in zip(PC[mk], PW[mk]):
                c[int(cc)] += w_ / p
            return c

        comp_lens = {i: comp_len(masks[i]) for i in order}
        line_rec = dict(line=a["line"], cy=cy, p=p, status=a["status"], cer=a["cer"], margin=margins.get(a["line"]),
                        src=a.get("src"), words=wb_info, zl=a["zl"], zl_kinds=a.get("zl_kinds"))
        out_lines.append(line_rec)
        for i in order:
            u = U[i]
            xl, xr = cells[i]
            mk = masks[i]
            ownQ, ownW = PQ[mk], PW[mk]
            sl = collections.Counter()
            for sj, w_ in zip(PS[mk], ownW):
                sl[int(sj)] += w_
            J = [j for j, v in sl.items() if v >= 0.05 * p]
            own_len = float(ownW.sum()) / p
            # glyph window (deviation D1): the cell, from the class band top to bottom, fitted to own ink
            tall = L.eva(u["u"]) in L.TALL
            top_lim = cy - (1.3 if tall else 1.0) * p
            if len(ownQ):
                gy0 = float(np.clip(ownQ[:, 1].min() - 0.1 * p, top_lim, cy - 0.3 * p))
                gy1 = float(np.clip(ownQ[:, 1].max() + 0.1 * p, cy + 0.25 * p, cy + 0.6 * p))
            else:
                gy0, gy1 = (cy - 0.7 * p if tall else cy - 0.3 * p), cy + 0.25 * p
            y0, y1 = gy0, gy1
            # all ink in the window
            fl, fby, dl, tl = 0.0, collections.Counter(), 0.0, 0.0
            unowned = 0.0
            near = np.flatnonzero((BB[:, 0] <= xr) & (BB[:, 2] >= xl) & (BB[:, 1] <= y1) & (BB[:, 3] >= y0))
            for j in near:
                x = st[j]
                Q = x["Q"]
                m = (Q[:, 0] >= xl) & (Q[:, 0] <= xr) & (Q[:, 1] >= y0) & (Q[:, 1] <= y1)
                if not m.any():
                    continue
                ln = float(x["w"][m].sum()) / p
                if x["drawing"]:
                    dl += ln
                    continue
                tl += ln
                if x["owner"] == -1:
                    unowned += ln
                elif x["owner"] != li:
                    fl += ln
                    fby[LN[x["owner"]][0]] += ln
            # merged: a tracer ink component with own ink in this cell and in a neighbouring cell (both >= 0.15 p);
            # m = the larger of the two lengths (prereg)
            merged = 0.0
            merged_min = 0.0
            merged_with = None
            comps = comp_lens[i]
            pos_i = order.index(i)
            for nb in [order[q] for q in (pos_i - 1, pos_i + 1) if 0 <= q < len(order)]:
                nbc = comp_lens[nb]
                for c, v in comps.items():
                    if c >= 0 and c in nbc and min(v, nbc[c]) > merged_min:
                        merged_min = min(v, nbc[c])
                    if c >= 0 and c in nbc and v >= 0.15 and nbc[c] >= 0.15 and max(v, nbc[c]) > merged:
                        merged, merged_with = max(v, nbc[c]), U[nb]["k"]
            # clusters along x (split a) and width
            width = 0.0
            gap_max, clusters = 0.0, []
            if len(ownQ):
                xsorted = np.argsort(ownQ[:, 0])
                xq, wq = ownQ[xsorted, 0], ownW[xsorted]
                width = float(xq[-1] - xq[0]) / p
                g = np.diff(xq)
                cuts = np.flatnonzero(g >= 0.25 * p)
                bounds = [0] + list(cuts + 1) + [len(xq)]
                clusters = [float(wq[bounds[b]:bounds[b + 1]].sum()) / p for b in range(len(bounds) - 1)]
                gap_max = float(g.max()) / p if len(g) else 0.0
            above = float(ownW[ownQ[:, 1] < cy - 0.4 * p].sum()) / p if len(ownQ) else 0.0   # above the x-height band (D4)
            pb = page_box(xl, y0, xr, y1)
            y0, y1 = cy + WIN[0] * p, cy + WIN[1] * p
            ch = chroma_box(pb)
            if ch is not None and len(ch):
                vellum.append(float(np.median(ch)))
            own_comps = sorted(int(c) for c, v in comps.items() if c >= 0 and v >= 0.05)
            hull = None
            if len(ownQ) >= 3:
                Hh = cv2.convexHull(L.to_page(ownQ, theta, ty).astype(np.float32)).reshape(-1, 2)
                if len(Hh) > 24:
                    Hh = Hh[np.linspace(0, len(Hh) - 1, 24).astype(int)]
                hull = [[round(float(v[0]), 1), round(float(v[1]), 1)] for v in Hh]
            own_x = [float(ownQ[:, 0].min()), float(ownQ[:, 0].max())] if len(ownQ) else None
            inst.append(dict(
                id=f"{a['line']}.{u['k']}", line=a["line"], k=u["k"], u=u["u"], eva=L.eva(u["u"]), w=u["w"], pos=u["pos"],
                post=u.get("post", 0.0), inalpha=u.get("inalpha", False), aligned=u.get("x") is not None,
                cell=[round(xl, 1), round(gy0, 1), round(xr, 1), round(gy1, 1)], x=round(xs[i], 1), word=words_txt[u['w']], box_page=[round(v, 1) for v in pb],
                strokes=[st[j]["id"] for j in J], stroke_len={st[j]["id"]: round(sl[j] / p, 4) for j in J},
                stroke_comp={st[j]["id"]: st[j]["comp"] for j in J}, own_len=round(own_len, 4), own_x=own_x, width=round(width, 4),
                clusters=[round(c, 4) for c in clusters], gap_max=round(gap_max, 4), above=round(above, 4),
                own_top=(round(float((ownQ[:, 1].min() - cy) / p), 4) if len(ownQ) else None),
                own_bot=(round(float((ownQ[:, 1].max() - cy) / p), 4) if len(ownQ) else None),
                foreign=round(fl, 4), foreign_by=dict(fby), total=round(tl, 4), unowned=round(unowned, 4),
                drawing_len=round(dl, 4), merged=round(merged, 4), merged_min=round(merged_min, 4), merged_with=merged_with, comps=own_comps,
                dark=dark_at(ownQ), paint_ch=(None if ch is None or not len(ch) else [float(np.percentile(ch, 50)),
                                                                                      float(len(ch))]),
                ch_vals=None if ch is None else ch, hull=hull))
    # paint share with the page vellum reference
    vref = float(np.median(vellum)) if vellum else None
    for r in inst:
        ch = r.pop("ch_vals")
        r["paint"] = None if ch is None or vref is None or not len(ch) else round(float((ch > vref + PAINT_DCHROMA).mean()), 4)
    return dict(page=page, trace=trace, theta=theta, ty=ty, width=S["summary"]["width"], height=S["summary"]["height"],
                dark_med=dark_med, vellum_chroma=vref, lines=out_lines, instances=inst)


def margins_map():
    m = json.loads(L.LINEMAP.read_text())
    out = {}
    for pg, v in m["pages"].items():
        for key, ln in (v.get("lines") or {}).items():
            out[key] = ln.get("margin")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", default="")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    pages = a.pages.split(",") if a.pages else sorted(p.stem for p in (L.VAR / "align").glob("*.json"))
    margins = margins_map()
    t0 = time.time()
    for n, page in enumerate(pages):
        f = OUT / f"{page}.json"
        sf, trace = L.stroke_file(page)
        if f.exists() and not a.force:
            try:
                if json.loads(f.read_text()).get("trace") == trace:
                    continue
            except Exception:  # noqa: BLE001 - redo a broken file
                pass
        A = json.loads((L.VAR / "align" / f"{page}.json").read_text())
        r = page_metrics(page, A, margins)
        L.dump(f, r, indent=None)
        L.log("1121_metrics", f"{page} {trace} {len(r.get('instances', []))} instances {r.get('error', '')} "
                              f"({n + 1}/{len(pages)}, {time.time() - t0:.0f}s)")
    L.log("1121_metrics", "DONE")


if __name__ == "__main__":
    main()
