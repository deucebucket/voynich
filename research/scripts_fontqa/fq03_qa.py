#!/usr/bin/env python3
"""Font QA step 3: score every glyph of a font against its clean manuscript instances and draw the QA sheets.

Per glyph (shape only):
  pool       clean round-112 instances of its EVA unit (fq02 crops); a hand font uses its own hand's instances,
             or all hands when the hand has fewer than MIN_HAND (the glyph is then a fallback in that font too);
             para_* / starter.p use paragraph-initial instances; the flat-bar / hook alternates use the base
             instances that match them better than the other forms of the same letter (nearest-template split).
  frame      every instance registered (scale 0.9-1.1, shift) to the glyph, then re-registered to the instances'
             own mean (2 rounds), so the consensus is the instances' shape, not the glyph's; the worst 20% by
             registration score are dropped (contaminated crops the clean flag missed: round 112's clean
             precision is 46%).
  consensus  support map S = share of instances with ink within TOL px; consensus skeleton = thin(S >= 0.70).
  score      coverage = share of the consensus skeleton within COV_TOL px of glyph ink; spurious = share of the
             glyph skeleton farther than COV_TOL from any ink with >= 40% support; missing / spurious segments
             (>= MIN_SEG px); unclosed loops (a consensus loop the glyph does not enclose); broken joins (glyph
             pieces the consensus joins).  PASS = coverage >= 0.98, no missing segment, no gap, spurious <= 5%.
  EYE        fewer than MIN_N clean instances: no statistical grade; the sheet shows every instance with its label.

-> results_fontqa/qa/<tag>/<font>.json, results_fontqa/qa/<tag>/sheets/<font>_NN.jpg
usage: fq03_qa.py <tag> [font path ...]     (default fonts: the six v3 families)
"""
import json
import os
import time
import multiprocessing as mp
import pathlib
import sys

import numpy as np
import cv2

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fq_common as K  # noqa: E402

MIN_N = 6
MIN_HAND = 12
THIN_POOL = 40
MAX_USE = 60
SHOW = 10
ROWS_PER_SHEET = 12
WORKERS = 4
DEFAULT = [f"results95/font_v3/fonts/{f}/{f}.ttf" for f in ["VoynichWorkshop"] + [f"VoynichWorkshop-Hand{i}" for i in range(1, 6)]]
SKIP = {".notdef", "space", "nbspace", "narrow", "zero"}

_inst_cache = {}


def instances(unit):
    if unit not in _inst_cache:
        _inst_cache.clear() if len(_inst_cache) > 6 else None
        items = K.load_instances(unit)
        out = []
        for r in items:
            ink, raw, cl = K.instance_canvas(r)
            if ink.sum() < 15:
                continue
            out.append(dict(r=r, ink=ink, raw=raw, cl=cl))
        _inst_cache[unit] = out
    return _inst_cache[unit]


def font_hand(path):
    s = pathlib.Path(path).stem
    for tag in ("-Hand", "Writer"):
        if tag in s:
            d = s.split(tag)[-1][:1]
            if d.isdigit():
                return d
    return None


def move_to(ink, gc):
    """shift an instance canvas so its ink-box centre sits on gc."""
    c = K.center_of(ink)
    M = np.array([[1, 0, gc[0] - c[0]], [0, 1, gc[1] - c[1]]], np.float32)
    return cv2.warpAffine(ink.astype(np.float32), M, (K.CW, K.CH)), M


def align_set(G, items, keep_frac=0.5):
    """-> list of dict(it, ink, raw, cl, score) in one consensus frame.
    1. every instance registered to the glyph (placement only);
    2. medoid: the instance most similar (dilated IoU) to the others; the keep_frac most similar to the medoid
       are kept (boxes that hold a neighbour, a fragment or two glyphs differ from each other and drop out);
    3. two rounds of re-registration to the kept instances' own mean (the consensus is theirs, not the glyph's);
    4. the last 10% by registration score are dropped."""
    gc = K.center_of(G)
    first = []
    for it in items:
        m0, M0 = move_to(it["ink"], gc)
        a, sc, prm = K.register(G, m0)
        first.append([it, m0, M0, a, sc])
    if not first:
        return []
    n = len(first)
    if n >= 6:
        D = [K.dil(f[3] > 0.5, K.TOL) for f in first]
        sim = np.zeros((n, n))
        for i in range(n):
            for j in range(i + 1, n):
                u = (D[i] | D[j]).sum()
                sim[i, j] = sim[j, i] = (D[i] & D[j]).sum() / u if u else 0
        top = np.sort(sim, 1)[:, -max(2, n // 2):].mean(1)
        med = int(np.argmax(top))
        k = max(6, int(round(keep_frac * n)))
        order = np.argsort(-sim[med])
        keep_idx = sorted(set([med] + [int(i) for i in order[:k]]))
        first = [first[i] for i in keep_idx]
    cur = [f[3] for f in first]
    for _ in range(2):
        ref = np.mean([c > 0.5 for c in cur], 0)
        nxt = [K.register(ref, f[1], scales=(0.94, 1.0, 1.06)) for f in first]
        cur = [x[0] for x in nxt]
    scores = np.array([x[1] for x in nxt])
    keep = scores >= np.quantile(scores, 0.1) if len(scores) >= 10 else np.ones(len(scores), bool)
    out = []
    for f, x, kk in zip(first, nxt, keep):
        if not kk:
            continue
        it, m0, M0 = f[0], f[1], f[2]
        s, dx, dy = x[2]
        c = K.center_of(m0)
        def wp(img, fill):
            a1 = cv2.warpAffine(img.astype(np.float32), M0, (K.CW, K.CH), borderValue=fill)
            M = np.array([[s, 0, c[0] - s * c[0] + dx], [0, s, c[1] - s * c[1] + dy]], np.float32)
            return cv2.warpAffine(a1, M, (K.CW, K.CH), borderValue=fill)
        out.append(dict(it=it, ink=x[0] > 0.5, raw=wp(it["raw"], 255), cl=wp(it["cl"], 255), score=float(x[1])))
    out.sort(key=lambda d: -d["score"])
    return out


def interleave(items):
    """round-robin over hands so a cut of the list is hand-balanced."""
    by = {}
    for i in items:
        by.setdefault(str(i["r"]["hand"]), []).append(i)
    out, k = [], 0
    while any(k < len(v) for v in by.values()):
        for h in sorted(by):
            if k < len(by[h]):
                out.append(by[h][k])
        k += 1
    return out


def pool_for(name, unit, variant, hand, font_polys):
    allc = [i for i in instances(unit) if i["r"]["clean"]]
    note = []
    if len(allc) < THIN_POOL:
        joined = [i for i in instances(unit) if i["r"].get("label") == "MERGED"]
        if joined:
            note.append(f"only {len(allc)} clean instances: {len(joined)} MERGED (joined to a neighbour; own ink cut at "
                        "the box) added, then filtered by the medoid step")
            allc = allc + joined
    if hand is not None:
        own = [i for i in allc if str(i["r"]["hand"]) == hand]
        if len(own) >= MIN_HAND:
            allc = own
        else:
            note.append(f"hand {hand} has {len(own)} clean instances; pool = all hands")
    else:
        allc = interleave(allc)
    if variant == "para":
        allc = [i for i in allc if i["r"].get("para")]
    elif variant in ("flatbar", "hook"):
        sibs = [n for n in (unit, f"{unit}_flatbar", f"{unit}_hook") if n in font_polys and font_polys[n]]
        Gs = {n: K.raster(font_polys[n]) for n in sibs}
        pick = []
        for i in allc:
            if i["r"].get("para"):
                continue
            best = max(sibs, key=lambda n: K.register(Gs[n], move_to(i["ink"], K.center_of(Gs[n]))[0])[1])
            if best == name:
                pick.append(i)
        note.append(f"nearest-form split of {len(allc)} base instances: {len(pick)} match this form")
        allc = pick
    elif unit in "kptf" and variant is None:
        allc = [i for i in allc if not i["r"].get("para")]
    return allc, note


def qa_font(path, tag):
    path = pathlib.Path(path)
    polys, meta = K.font_glyphs(path)
    hand = font_hand(path)
    res = {}
    rows = []
    only = set(filter(None, os.environ.get("FQ_ONLY", "").split(",")))
    for name in meta["advance"]:
        if name in SKIP or name not in polys or (only and name not in only):
            continue
        unit, variant = K.glyph_unit(name)
        if unit is None:
            continue
        pl = polys[name]
        if not pl:
            res[name] = dict(grade="EMPTY", unit=unit)
            continue
        G = K.raster(pl)
        pool, note = pool_for(name, unit, variant, hand, polys)
        clean_n = len(pool)
        others = [i for i in instances(unit) if not i["r"]["clean"]][:SHOW]
        if clean_n < MIN_N:
            al = align_set(G, pool + others) if (pool or others) else []
            res[name] = dict(grade="EYE", unit=unit, n_clean=clean_n, n_shown=len(al), note=note +
                             [f"only {clean_n} clean instance(s): graded by eye, not by the metric"],
                             instances=[dict(id=a["it"]["r"]["id"], line=a["it"]["r"]["line"], label=a["it"]["r"]["label"]) for a in al])
            rows.append((name, G, al, None, None, res[name]))
            continue
        al = align_set(G, pool[:2 * MAX_USE])
        aligned = [a["ink"] for a in al]
        S, mean = K.consensus(aligned)
        # glyph onto the consensus (shift + scale), so a misplaced glyph is not scored as missing
        Ga, gsc, gprm = K.register(mean, G.astype(np.float32))
        Ga = Ga > 0.5
        pen_i = float(np.median([K.pen_width(a) for a in aligned[:25]]))
        m, diag = K.score_glyph(Ga, aligned, mean, S, pen_inst=pen_i)
        m.update(unit=unit, variant=variant, n_clean=clean_n, n_used=len(al), note=note, glyph_fit=round(gsc, 3),
                 instances=[dict(id=a["it"]["r"]["id"], line=a["it"]["r"]["line"], hand=a["it"]["r"]["hand"],
                                 score=round(a["score"], 3)) for a in al])
        res[name] = m
        rows.append((name, Ga, al, diag, m, m))
    out = K.OUT / "qa" / tag
    prev_f = out / f"{path.stem}.json"
    if only and prev_f.exists():
        # partial rerun (FQ_ONLY): merge into the font's existing record, sheets for the rerun glyphs as a patch file
        prev = json.loads(prev_f.read_text())
        prev["glyphs"].update(res)
        res = prev["glyphs"]
        sheets = [K.BASE / s for s in prev.get("sheets", []) if "_patch" not in s]
        sheets += draw_sheets(rows, out / "sheets", path.stem + "_patch")
    else:
        sheets = draw_sheets(rows, out / "sheets", path.stem)
    summ = summary(res)
    K.dump(out / f"{path.stem}.json", dict(font=K.rel(path), version=meta["version"], hand=hand, summary=summ,
                                           sheets=[K.rel(s) for s in sheets], glyphs=res))
    return path.stem, summ


def summary(res):
    c = {}
    for v in res.values():
        c[v["grade"]] = c.get(v["grade"], 0) + 1
    return c


# ---------------------------------------------------------------- sheets
CELL = 112


def view(img, box):
    x0, y0, x1, y1 = box
    a = img[y0:y1, x0:x1]
    return cv2.resize(a, (CELL, int(CELL * (y1 - y0) / (x1 - x0))), interpolation=cv2.INTER_AREA)


def glyph_box(*masks):
    m = np.zeros((K.CH, K.CW), bool)
    for x in masks:
        m |= x > 0.5
    ys, xs = np.nonzero(m)
    if not len(xs):
        return (60, 60, 260, 260)
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    half = max(xs.max() - xs.min(), ys.max() - ys.min()) / 2 + 10
    half = max(half, 40)
    x0, y0 = int(max(0, cx - half)), int(max(0, cy - half))
    x1, y1 = int(min(K.CW, cx + half)), int(min(K.CH, cy + half))
    return (x0, y0, x1, y1)


def overlay(G, al, diag):
    H, W = G.shape
    img = np.full((H, W, 3), 255, np.uint8)
    if al:
        med = max(al, key=lambda a: a["score"])["ink"]
        img[med] = (205, 205, 205)
    if diag is not None:
        img[K.dil(diag["csk"], 0)] = (200, 120, 40)          # consensus skeleton: blue (BGR)
    cs, _ = cv2.findContours(G.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(img, cs, -1, (30, 30, 220), 1)            # glyph outline: red
    if diag is not None:
        img[K.dil(diag["miss"], 1)] = (220, 0, 220)            # missing: magenta
        img[K.dil(diag["spur"], 1)] = (0, 150, 255)            # spurious: orange
        for h in diag["unclosed"]:
            cs2, _ = cv2.findContours(h.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            cv2.drawContours(img, cs2, -1, (0, 170, 0), 2)     # unclosed loop: green
    return img


def text(img, s, org, scale=0.4, color=(0, 0, 0)):
    cv2.putText(img, s, org, cv2.FONT_HERSHEY_SIMPLEX, scale, color, 1, cv2.LINE_AA)


def draw_sheets(rows, outdir, stem):
    outdir.mkdir(parents=True, exist_ok=True)
    for old in list(outdir.glob(f"{stem}_*.png")) + list(outdir.glob(f"{stem}_*.jpg")):
        old.unlink()
    files = []
    ncol = 2 + SHOW
    for si in range(0, len(rows), ROWS_PER_SHEET):
        chunk = rows[si:si + ROWS_PER_SHEET]
        bands = []
        for name, G, al, diag, m, info in chunk:
            box = glyph_box(G, *([diag["mean"] >= 0.3] if diag is not None else []))
            gimg = np.full((K.CH, K.CW, 3), 255, np.uint8)
            gimg[G] = (0, 0, 0)
            top = [view(gimg, box), view(overlay(G, al, diag), box)]
            bot_lbl = np.full_like(top[0], 255)
            show = al[:SHOW]
            for a in show:
                top.append(cv2.cvtColor(view(np.clip(a["cl"], 0, 255).astype(np.uint8), box), cv2.COLOR_GRAY2BGR))
            while len(top) < ncol:
                top.append(np.full_like(top[0], 245))
            bot = [bot_lbl, np.full_like(top[0], 255)]
            for a in show:
                bot.append(cv2.cvtColor(view(np.clip(a["raw"], 0, 255).astype(np.uint8), box), cv2.COLOR_GRAY2BGR))
            while len(bot) < ncol:
                bot.append(np.full_like(top[0], 245))
            r1, r2 = np.hstack(top), np.hstack(bot)
            head = np.full((30, r1.shape[1], 3), 255, np.uint8)
            g = info["grade"]
            col = (0, 140, 0) if g == "PASS" else ((0, 0, 200) if g == "FIX" else (160, 90, 0))
            if m is not None:
                s = (f"{name}  {g}  coverage {m['coverage']:.3f}  spurious {m['spurious']:.3f}  missing segs {len(m['missing_segments'])}  "
                     f"unclosed loops {m['unclosed_loops']}  broken joins {m['broken_joins']}  weight {m['weight_ratio']}  n={m['n_used']}/{m['n_clean']}")
            else:
                s = f"{name}  {g}  clean instances {info.get('n_clean', 0)}  (shown with labels; eye check)"
            text(head, s, (6, 20), 0.5, col)
            for j, a in enumerate(show):
                lab = f"{a['it']['r']['line']} {a['it']['r'].get('label', '')[:4]}"
                text(r2, lab, (2 * CELL + j * CELL + 3, r2.shape[0] - 4), 0.3, (90, 90, 90))
            text(r1, "font", (4, 12), 0.35, (90, 90, 90))
            text(r1, "overlay", (CELL + 4, 12), 0.35, (90, 90, 90))
            text(r2, "CLAHE 2.5 above", (4, 14), 0.3, (90, 90, 90))
            text(r2, "raw below", (4, 28), 0.3, (90, 90, 90))
            bands.append(np.vstack([head, r1, r2, np.full((6, r1.shape[1], 3), 210, np.uint8)]))
        w = max(b.shape[1] for b in bands)
        bands = [np.pad(b, ((0, 0), (0, w - b.shape[1]), (0, 0)), constant_values=255) for b in bands]
        legend = np.full((26, w, 3), 255, np.uint8)
        text(legend, f"{stem}   overlay: red = font outline, blue = consensus skeleton (>=70% of instances), grey = best instance, "
                     "magenta = missing stroke, orange = spurious, green = unclosed loop", (6, 18), 0.42)
        sheet = np.vstack([legend] + bands)
        f = outdir / f"{stem}_{si // ROWS_PER_SHEET + 1:02d}.jpg"
        cv2.imwrite(str(f), sheet, [cv2.IMWRITE_JPEG_QUALITY, 80])     # photographs: JPEG keeps the sheets small
        files.append(f)
    return files


def _job(a):
    cv2.setNumThreads(1)
    return qa_font(*a)


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "before"
    fonts = sys.argv[2:] or DEFAULT
    fonts = [str((K.BASE / f) if (K.BASE / f).exists() else (K.voyconfig.main_root() / f)) for f in fonts]
    with mp.Pool(min(WORKERS, len(fonts))) as pool:
        for stem, summ in pool.imap_unordered(_job, [(f, tag) for f in fonts]):
            print(stem, summ, flush=True)


if __name__ == "__main__":
    main()
