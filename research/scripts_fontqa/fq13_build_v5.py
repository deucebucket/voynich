#!/usr/bin/env python3
"""Font v5 step 3: build the six v5 families from the fq11 stroke glyphs (v4 files stay untouched).

For each family and each of its two files (<family>.ttf, <family>_dashboard.ttf), starting from the v4 file:
  - vertical metrics of every glyph follow v3: the centrelines are scaled (uniformly, 0.85-1.30) and shifted so the
    drawn ink spans the v3 glyph's ink bottom to top (fit_to_v4 with the v3 box; the pen is not scaled), so baseline,
    x-height, ascenders and descenders stay where the v3 build measured them on the page (pass-1 retraces had moved
    a few v4 glyphs off the line);
  - every glyph with fq11 strokes (status ok, not rejected by eye: results_fontqa/v5/eye_v5.json 'reject') gets a new
    outline: the strokes drawn with the family nib at 0.5 px per font unit (x-height 200 px), traced with potrace (alphamax 1.1, curve
    optimisation), converted to quadratic TrueType curves (cu2qu, max error 1 unit).  The strokes keep their
    horizontal centre, so the advance width is kept and letter rhythm (centre-to-centre spacing) does not change;
    the left sidebearing follows the new ink.
  - glyphs left as they are: placeholders (u, w, z, @211-@214), digits and the semicolon, glyphs fq11 could not
    stroke, glyphs rejected by eye (v4 outline kept, reason recorded);
  - cmap, GSUB / GPOS (ligatures, stylistic sets, kerning), vertical metrics unchanged;
  - name table: version 5.000, designer / manufacturer 'Voynich Workshop contributors', description; licence SIL
    OFL 1.1 unchanged.
-> results_fontqa/fonts_v5/<family>/<family>{,_dashboard}.ttf + .woff2, build_report.json
   (FQ_VERSION=6: results_fontqa/fonts_v6/, version 6.000, the calibrated v6 pens and results_fontqa/v6/glyphs)
"""
import json
import pathlib
import shutil
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fq_common as K  # noqa: E402
import fq05_build as B  # noqa: E402
import fq11_v5glyphs as G5  # noqa: E402
from stroketrace import glyphtrace as GT  # noqa: E402

VERSION = f"{G5.VERSION}.000"
DST = K.OUT / f"fonts_v{G5.VERSION}"
SC = 0.5                      # outline raster: px per font unit (x-height 200 px)
WORKERS = 4


def fit_to_v4(st, nib, box4):
    """the drawn glyph keeps the v4 glyph's vertical ink extent (baseline / x-height / ascender / descender, as the
    v3 build measured them on the page): the centrelines are scaled uniformly (factor from the heights, 0.85-1.30)
    about their own centre and shifted so the ink bottom sits where the v4 ink bottom was.  The pen is not scaled
    (centrelines move, stroke width stays the measured pen).  -> strokes, dict(scale, dy)."""
    if box4 is None:
        return st, None
    P = np.concatenate([s["pts"] for s in st])
    (x0, y0), (x1, y1) = P.min(0), P.max(0)
    pen = 0.5 * (nib["w_thin"] + nib["w_thick"])
    Hc = max(y1 - y0, 1.0)
    target = (box4[1] - box4[0]) - pen
    sc = float(np.clip(target / Hc, 0.85, 1.30)) if target > 0 else 1.0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    out = [dict(s, pts=np.stack([cx + sc * (s["pts"][:, 0] - cx), cy + sc * (s["pts"][:, 1] - cy)], 1)) for s in st]
    Q = np.concatenate([s["pts"] for s in out])
    dy = float(box4[0] + pen / 2 - Q[:, 1].min())
    out = [dict(s, pts=s["pts"] + np.array([0.0, dy])) for s in out]
    return out, dict(scale=round(sc, 3), dy=round(dy, 1))


def outline(strokes, nib, box4=None):
    st = [dict(pts=np.asarray(s["pts"], float)) for s in strokes]
    st, _ = fit_to_v4(st, nib, box4)
    m, org = G5.draw_fu(st, nib, sc=SC)
    cont = GT.vectorise(m, alphamax=1.1, opttolerance=0.4, turdsize=20)
    dy = 0.0
    if box4 is not None and cont:
        # exact: the drawn ink bottom on the reference ink bottom (the nib's height differs a little from its mean width)
        ys = [org[1] - p[1] / SC for start, segs in cont for sg in segs for p in sg] + [org[1] - start[1] / SC for start, _ in cont]
        dy = box4[0] - min(ys)

    def f(p):
        return (p[0] / SC + org[0], org[1] - p[1] / SC + dy)
    return [dict(start=f(start), segs=[(f(a), f(b), f(c)) for a, b, c in segs]) for start, segs in cont]


def n_nodes(contours):
    return sum(len(c["segs"]) for c in contours)


def build_family(fam, eye):
    from fontTools.ttLib import TTFont
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    gj = json.loads((G5.GLYPHS / f"{fam}.json").read_text())
    nib = gj["nib"]
    outs = {}
    report = {}
    todo = {}
    for name, g in gj["glyphs"].items():
        if g.get("status") != "ok":
            report[name] = dict(used=False, decision=g.get("status"))
            continue
        if g.get("keep_v4"):
            report[name] = dict(used=False, decision=g["keep_v4"], provisional=bool(g.get("provisional")))
            continue
        rj = eye.get("reject", {})
        rej = rj.get(fam, {}).get(name, rj.get("*", {}).get(name))
        if rej:
            report[name] = dict(used=False, decision=f"eye: v4 kept ({rej})")
            continue
        todo[name] = g
    import multiprocessing as mp
    from fontTools.ttLib import TTFont as _T
    # vertical reference: the v3 glyph (its baseline / x-height snap was measured on the page by the v3 build; some
    # pass-1 retraces moved v4 glyphs off the line, e.g. Hand 1 c by 78 units)
    g4 = _T(str(G5.V3 / fam / f"{fam}_dashboard.ttf"))["glyf"]

    def box4(n):
        if n not in g4.glyphs or not g4[n].numberOfContours:
            return None
        gg = g4[n]
        gg.recalcBounds(g4)
        return (gg.yMin, gg.yMax)
    with mp.Pool(WORKERS) as pool:
        res = pool.starmap(outline, [(g["strokes"], G5.scaled_nib(nib, g.get("pen_factor", 1.0)), box4(n)) for n, g in todo.items()])
    for (name, g), cont in zip(todo.items(), res):
        outs[name] = cont
        t = g.get("test") or {}
        report[name] = dict(used=True, source=g["pick"], provisional=bool(g.get("provisional")),
                            held_out=t.get("grade"), coverage=t.get("coverage"), beauty_ok=g["beauty"]["ok"],
                            beauty_fails=g["beauty"]["fails"], nodes=n_nodes(outs[name]),
                            added_strokes=sum(1 for s in g["strokes"] if s.get("added")), pen_factor=g.get("pen_factor", 1.0))
    files = {}
    for stem in (fam, f"{fam}_dashboard"):
        src = G5.V4 / fam / f"{stem}.ttf"
        dst = DST / fam / f"{stem}.ttf"
        f = TTFont(str(src))
        gs = f.getGlyphSet()
        glyf, hmtx = f["glyf"], f["hmtx"]
        changed = []
        for name, cont in outs.items():
            if name not in glyf.glyphs:
                continue
            adv, _ = hmtx[name]
            pen = TTGlyphPen(gs)
            B.draw(cont, pen, 0)
            ng = pen.glyph()
            ng.recalcBounds(glyf)
            glyf[name] = ng
            hmtx[name] = (adv, int(ng.xMin))
            changed.append(name)
        nt = f["name"]
        for rec in list(nt.names):
            if rec.nameID == 5:
                rec.string = f"Version {VERSION}"
            elif rec.nameID == 3:
                rec.string = str(rec).rsplit(";", 1)[0] + f";{VERSION}"
            elif rec.nameID in (8, 9):
                rec.string = B.DESIGNER
            elif rec.nameID == 10:
                rec.string = (str(rec).split(" v4:")[0] + f" v{G5.VERSION}: every traced glyph drawn as smooth centreline strokes with the "
                              f"scribe's pen measured from the manuscript (width {nib['w'] / 400:.3f} x-height, hand {nib['hand']}"
                              f"{'; calibrated so a set line reads as heavy as the page' if G5.VERSION == '6' else ''}); "
                              f"{len(changed)} glyphs restroked, missing strokes added from the manuscript instances (scripts_fontqa/fq1x).")
        f["head"].fontRevision = float(VERSION)
        dst.parent.mkdir(parents=True, exist_ok=True)
        f.save(str(dst))
        f2 = TTFont(str(dst))
        f2.flavor = "woff2"
        f2.save(str(dst.with_suffix(".woff2")))
        files[stem] = dict(src=K.rel(src), ttf=K.rel(dst), woff2=K.rel(dst.with_suffix(".woff2")), restroked=len(changed))
    return dict(nib=nib, files=files, glyphs=report)


def main():
    eye = {"reject": {}}
    for ef in G5.eye_files():
        for k, v in json.loads(ef.read_text()).get("reject", {}).items():
            eye["reject"].setdefault(k, {}).update(v)
    fams = sys.argv[1:] or G5.FAMILIES
    rp = DST / "build_report.json"
    rep = json.loads(rp.read_text()) if (rp.exists() and sys.argv[1:]) else dict(version=VERSION, designer=B.DESIGNER,
                                                                                  license="SIL OFL 1.1", families={})
    for fam in fams:
        rep["families"][fam] = build_family(fam, eye)
        print(fam, {k: v["restroked"] for k, v in rep["families"][fam]["files"].items()}, flush=True)
    K.dump(rp, rep)
    shutil.copy(K.BASE / "results95" / "font_v3" / "OFL.txt", DST / "OFL.txt")


if __name__ == "__main__":
    main()
