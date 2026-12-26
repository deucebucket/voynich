# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Book-wide check of two failure modes Owner reported ([project hypothesis, see Research Questions in the ledger]):
(1) dark, heavy glyphs left untraced; (2) thin faint hairlines missed.

python3 -m tools.stroketrace.v2.heavycheck --images DIR --traces NAME=DIR [NAME=DIR ...] --out OUT.json [--pages ...]

Per page (only pages present in every traces dir):
- only ink inside text rows (page geometry of the first traces dir; +- 0.6 pitch for glyphs, 1 pitch for hairlines);
- darkness d = 1 - grey / background (median blur, 1/4 resolution), the same for every trace version;
- ink components: d >= Otsu threshold; glyph-sized ones (both sides 0.15-1.3 line pitch, pitch from the page file);
- heavy glyphs: glyph-sized components whose mean darkness is in the page's top 20 % of components;
- hairlines: thin ink not in a heavy component: pixels with d in [0.08, Otsu) that a top-hat of d (radius 3 px)
  marks as a line (top-hat >= 0.05), grouped into connected runs >= 25 px long;
- coverage of a heavy glyph: share of its ink pixels within (its max half-width + 3 px) of a traced centreline, so a
  thick glyph whose pen path is traced counts as covered and an untraced one as ~0; strongly coloured components
  (median chroma > 10 vs vellum) are paint and excluded;
- coverage of a hairline run: share of its pixels within 3 px; runs on textured or coloured surroundings (gutter,
  stain, paint) are excluded.
Counts per page and per version: heavy glyphs with coverage < 0.5, hairline runs with coverage < 0.5.
The definitions are fixed before comparing versions; they are image measures, not ground truth.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import cv2
from PIL import Image

from .. import skeleton as SK


def dark_map(g):
    small = cv2.resize(g, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
    bg = cv2.resize(cv2.medianBlur(np.clip(small, 0, 255).astype(np.uint8), 31).astype(np.float32), (g.shape[1], g.shape[0]))
    return np.clip(1 - g / np.maximum(bg, 1), 0, 1)


def trace_dist(strokes, shape):
    m = np.zeros(shape, np.uint8)
    for s in strokes:
        p = np.round(np.asarray(s["pts"], float)).astype(np.int32)
        if len(p) >= 2:
            cv2.polylines(m, [p.reshape(-1, 1, 2)], False, 1, 1)
    return cv2.distanceTransform((1 - m).astype(np.uint8), cv2.DIST_L2, 3)


def in_rows(x, y, geo, pitch, margin=0.6):
    """True if page point (x, y) lies in a text row of the page geometry (deskewed frame), +- margin pitch."""
    import math
    th, ty = geo.get("theta", 0.0), geo.get("ty", 0.0)
    c, s_ = math.cos(th), math.sin(th)
    xp, yp = x * c + y * s_, -x * s_ + y * c + ty
    return any(abs(yp - l["cy"]) <= margin * l.get("pitch", pitch) and l["x0"] - 0.3 * pitch <= xp <= l["x1"] + 0.3 * pitch
               for l in geo["lines"])


def page_items(rgb, pitch, geo):
    g = rgb.astype(np.float32).mean(2)
    d = dark_map(g)
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    ab = lab[..., 1:] - np.median(lab[::4, ::4, 1:].reshape(-1, 2), 0)
    chroma = np.hypot(ab[..., 0], ab[..., 1])
    t, _ = cv2.threshold((d * 255).astype(np.uint8), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    t = max(t / 255.0, 0.2)
    ink = (d >= t).astype(np.uint8)
    n, labc, st, _ = cv2.connectedComponentsWithStats(ink, connectivity=8)
    comps = []
    for i in range(1, n):
        w, h, a = st[i, cv2.CC_STAT_WIDTH], st[i, cv2.CC_STAT_HEIGHT], st[i, cv2.CC_STAT_AREA]
        if 0.15 * pitch <= w <= 1.3 * pitch and 0.15 * pitch <= h <= 1.3 * pitch and a >= 30:
            x, y = st[i, cv2.CC_STAT_LEFT], st[i, cv2.CC_STAT_TOP]
            if not in_rows(x + w / 2, y + h / 2, geo, pitch):
                continue
            sub = labc[y:y + h, x:x + w] == i
            comps.append((i, x, y, w, h, float(d[y:y + h, x:x + w][sub].mean())))
    if not comps:
        return [], []
    cut = np.percentile([c[5] for c in comps], 80)
    heavy = []
    for i, x, y, w, h, md in comps:
        if md < cut:
            continue
        sub = (labc[y:y + h, x:x + w] == i)
        if float(np.median(chroma[y:y + h, x:x + w][sub])) > 10:
            continue                                   # strongly coloured: paint, not ink
        dt = cv2.distanceTransform(sub.astype(np.uint8), cv2.DIST_L2, 3)
        ys, xs = np.nonzero(sub)
        heavy.append(dict(box=[int(x), int(y), int(x + w), int(y + h)], dark=round(md, 3), pts=np.stack([xs + x, ys + y], 1),
                          tol=float(dt.max()) + 3.0))
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    th = cv2.morphologyEx(d, cv2.MORPH_TOPHAT, k)     # white top-hat of the darkness map = thin dark lines on the page
    faint = ((d >= 0.08) & (d < t) & (th >= 0.05)).astype(np.uint8)
    faint[cv2.dilate(ink, np.ones((5, 5), np.uint8)) > 0] = 0
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(faint, connectivity=8)
    hair = []
    for i in range(1, n2):
        w, h = st2[i, cv2.CC_STAT_WIDTH], st2[i, cv2.CC_STAT_HEIGHT]
        if max(w, h) >= 25 and st2[i, cv2.CC_STAT_AREA] <= 4 * max(w, h):        # long and thin
            x, y = st2[i, cv2.CC_STAT_LEFT], st2[i, cv2.CC_STAT_TOP]
            if not in_rows(x + w / 2, y + h / 2, geo, pitch, margin=1.0):
                continue
            y0_, y1_, x0_, x1_ = max(0, y - 10), y + h + 10, max(0, x - 10), x + w + 10
            nb = d[y0_:y1_, x0_:x1_]
            if float(np.median(nb)) > 0.06 or float(np.median(chroma[y0_:y1_, x0_:x1_])) > 12:
                continue                                   # textured gutter / stain / paint, not clean vellum
            ys, xs = np.nonzero(lab2[y:y + h, x:x + w] == i)
            hair.append(dict(box=[int(x), int(y), int(x + w), int(y + h)], pts=np.stack([xs + x, ys + y], 1)))
    return heavy, hair


def coverage(items, dist):
    """Share of an item's pixels within tol px of a traced centreline (heavy glyphs: their max half-width + 3,
    so a correctly traced thick glyph is covered; hairlines: 3 px)."""
    out = []
    for it in items:
        p = it["pts"]
        out.append(float((dist[p[:, 1], p[:, 0]] <= it.get("tol", 3.0)).mean()) if len(p) else 1.0)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", required=True); ap.add_argument("--traces", nargs="+", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--pages", nargs="*")
    a = ap.parse_args(argv)
    tr = dict(t.split("=", 1) for t in a.traces)
    files = {p.stem.split("-", 1)[1]: p for p in Path(a.images).iterdir() if p.suffix == ".jpg"}
    pages = a.pages or sorted(set.intersection(*[{f.stem for f in (Path(d) / "pages").glob("*.json")} for d in tr.values()]))
    res = {}
    for pg in pages:
        docs = {k: json.loads((Path(d) / "pages" / f"{pg}.json").read_text()) for k, d in tr.items()}
        lines = next(iter(docs.values()))["geometry"]["lines"]
        pitch = float(np.median([l["pitch"] for l in lines])) if lines else 70.0
        rgb = np.asarray(Image.open(files[pg]).convert("RGB"))
        geo = next(iter(docs.values()))["geometry"]
        if not geo["lines"]:
            continue
        heavy, hair = page_items(rgb, pitch, geo)
        r = dict(n_heavy=len(heavy), n_hair=len(hair))
        for k, doc in docs.items():
            dist = trace_dist(doc["strokes"], rgb.shape[:2])
            ch, cr = coverage(heavy, dist), coverage(hair, dist)
            r[k] = dict(heavy_lt50=sum(c < 0.5 for c in ch), hair_lt50=sum(c < 0.5 for c in cr),
                        heavy_missed=[h["box"] for h, c in zip(heavy, ch) if c < 0.5][:50],
                        hair_missed=[h["box"] for h, c in zip(hair, cr) if c < 0.5][:50])
        res[pg] = r
        print(pg, r["n_heavy"], r["n_hair"], {k: (v["heavy_lt50"], v["hair_lt50"]) for k, v in r.items() if isinstance(v, dict)}, flush=True)
    tot = {k: dict(heavy=sum(r["n_heavy"] for r in res.values()), heavy_lt50=sum(r[k]["heavy_lt50"] for r in res.values()),
                   hair=sum(r["n_hair"] for r in res.values()), hair_lt50=sum(r[k]["hair_lt50"] for r in res.values())) for k in tr}
    Path(a.out).write_text(json.dumps(dict(totals=tot, pages=res), indent=1))
    print(json.dumps(tot, indent=1))


if __name__ == "__main__":
    main()
