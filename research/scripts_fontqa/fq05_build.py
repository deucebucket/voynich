#!/usr/bin/env python3
"""Font QA step 5: build font v4 from v3 by replacing the retraced glyphs (v3 files stay untouched).

For each family (unified + Hand 1-5) and each of its two files (<family>.ttf and <family>_dashboard.ttf):
  - every glyph whose retrace (fq04) is accepted gets the new outline: accepted = PASS on the held-out half,
    or, when no ladder setting passes, a retrace that beats the v3 glyph on coverage without more gaps
    (listed in build_report.json as 'improved, not PASS');
  - the new outline keeps the v3 glyph's left sidebearing and right sidebearing (advance adjusted);
  - cmap, GSUB/GPOS (ligatures, stylistic sets, kerning), vertical metrics are unchanged;
  - name table: version 4.000, designer/manufacturer 'Voynich Workshop contributors', description notes the
    QA retrace; licence stays SIL OFL 1.1.
-> results_fontqa/fonts_v4/<family>/<family>{,_dashboard}.ttf + .woff2, build_report.json
usage: fq05_build.py [accept-file]   (accept-file: optional JSON {family: {glyph: true/false}} of eye overrides)
"""
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fq_common as K  # noqa: E402

FAMILIES = ["VoynichWorkshop"] + [f"VoynichWorkshop-Hand{i}" for i in range(1, 6)]
SRC = K.BASE / "results95" / "font_v3" / "fonts"
DST = K.OUT / "fonts_v4"
VERSION = "4.000"
DESIGNER = "Voynich Workshop contributors"


def signed_area(pts):
    p = np.asarray(pts, float)
    return 0.5 * float(np.sum(p[:-1, 0] * p[1:, 1] - p[1:, 0] * p[:-1, 1]) + p[-1, 0] * p[0, 1] - p[0, 0] * p[-1, 1])


def sample(c):
    pts = [c["start"]]
    for a, b, e in c["segs"]:
        pts.append(e)
    return pts


def draw(contours, pen, dx):
    from fontTools.pens.cu2quPen import Cu2QuPen
    qp = Cu2QuPen(pen, max_err=1.0, reverse_direction=False)
    # TrueType: outer contours clockwise (negative signed area in y-up units).  Orientation is set per contour by
    # nesting depth (even depth = outer), which is independent of potrace's own convention.
    polys = [np.asarray(sample(c)) for c in contours]
    depth = []
    import matplotlib.path as mpath
    for i, p in enumerate(polys):
        d = 0
        for j, q in enumerate(polys):
            if i != j and len(q) >= 3 and mpath.Path(q).contains_point(p[0]):
                d += 1
        depth.append(d)
    for c, p, d in zip(contours, polys, depth):
        want_cw = (d % 2 == 0)
        is_cw = signed_area(p) < 0
        segs = c["segs"]
        start = c["start"]
        if want_cw != is_cw:
            # reverse the cubic chain
            pts = [start] + [s[2] for s in segs]
            rev = []
            for k in range(len(segs) - 1, -1, -1):
                a, b, _ = segs[k]
                rev.append((b, a, pts[k]))
            start, segs = pts[-1], rev
        qp.moveTo((start[0] + dx, start[1]))
        for a, b, e in segs:
            qp.curveTo((a[0] + dx, a[1]), (b[0] + dx, b[1]), (e[0] + dx, e[1]))
        qp.closePath()


def accepted(g, before, override):
    if override is not None:
        return bool(override), "eye override"
    if g.get("status") != "ok":
        return False, g.get("status")
    t = g["test_score"]
    if t["grade"] == "PASS":
        return True, "PASS (held-out)" if g["split"] else "PASS (in-sample: too few instances to split)"
    b = before or {}
    if t["coverage"] > b.get("coverage", 0) + 0.01 and t["gaps"] <= b.get("gaps", 99):
        return True, "improved, not PASS"
    return False, "retrace not better than v3"


def build_one(src, dst, family, retr, before, overrides, report, patches=None):
    patched = []
    from fontTools.ttLib import TTFont
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    f = TTFont(str(src))
    gs = f.getGlyphSet()
    glyf, hmtx = f["glyf"], f["hmtx"]
    changed = []
    for name, g in retr.items():
        if name not in glyf.glyphs:
            continue
        ok, why = accepted(g, before.get(name), overrides.get(name))
        report.setdefault(name, dict(decision=why, used=ok))
        if not ok:
            continue
        old = glyf[name]
        old.recalcBounds(glyf) if hasattr(old, "recalcBounds") else None
        adv, lsb = hmtx[name]
        oxmin = getattr(old, "xMin", lsb)
        oxmax = getattr(old, "xMax", adv - lsb)
        rsb = adv - oxmax
        allx = [c["start"][0] for c in g["contours"]] + [p[0] for c in g["contours"] for s in c["segs"] for p in s]
        nxmin, nxmax = min(allx), max(allx)
        dx = oxmin - nxmin
        pen = TTGlyphPen(gs)
        draw(g["contours"], pen, dx)
        ng = pen.glyph()
        ng.recalcBounds(glyf)
        glyf[name] = ng
        hmtx[name] = (int(round(ng.xMax + rsb)), int(ng.xMin))
        changed.append(name)
    # stroke patches (fq04b): drawn on the v4 glyph itself, in its own frame (no sidebearing shift)
    for name, g in (patches or {}).items():
        if name not in glyf.glyphs or g.get("status") != "ok":
            continue
        ok = g["test_score"]["grade"] == "PASS" or (
            g["test_score"]["coverage"] >= g["before"]["coverage"] and g["test_score"]["gaps"] <= g["before"]["gaps"]
            and (g["test_score"]["coverage"] > g["before"]["coverage"] or g["test_score"]["gaps"] < g["before"]["gaps"]))
        if overrides.get("patch:" + name) is not None:
            ok = bool(overrides["patch:" + name])
        report.setdefault("patch:" + name, dict(decision=("patch " + g["test_score"]["grade"]) if ok else "patch not better", used=ok))
        if not ok:
            continue
        adv, lsb = hmtx[name]
        old = glyf[name]
        oxmax = getattr(old, "xMax", adv - lsb)
        rsb = adv - oxmax
        pen = TTGlyphPen(gs)
        draw(g["contours"], pen, 0)
        ng = pen.glyph()
        ng.recalcBounds(glyf)
        glyf[name] = ng
        hmtx[name] = (int(round(ng.xMax + rsb)), int(ng.xMin))
        if name not in changed:
            changed.append(name)
        patched.append(name)
    # names
    nt = f["name"]
    fam = str(nt.getName(1, 3, 1, 0x409))
    for rec in list(nt.names):
        if rec.nameID == 5:
            rec.string = f"Version {VERSION}"
        elif rec.nameID == 3:
            rec.string = str(rec).rsplit(";", 1)[0] + f";{VERSION}"
        elif rec.nameID in (8, 9):
            rec.string = DESIGNER
        elif rec.nameID == 10:
            rec.string = (str(rec).split(" v4:")[0] + f" v4: complete-stroke QA and retrace ({len(changed)} glyphs retraced "
                          "from their manuscript instances, scripts_fontqa/).")
    nt.setName(DESIGNER, 9, 3, 1, 0x409)
    nt.setName(DESIGNER, 8, 3, 1, 0x409)
    f["head"].fontRevision = float(VERSION)
    dst.parent.mkdir(parents=True, exist_ok=True)
    f.save(str(dst))
    f2 = TTFont(str(dst))
    f2.flavor = "woff2"
    f2.save(str(dst.with_suffix(".woff2")))
    return fam, changed, patched


def main():
    overrides = json.loads(pathlib.Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else {}
    overrides = {k: v for k, v in overrides.items() if not k.startswith("_")}
    rep = {}
    for fam in FAMILIES:
        rf = K.OUT / "retrace" / f"{fam}.json"
        retr = json.loads(rf.read_text())["glyphs"] if rf.exists() else {}
        qf = json.loads((K.OUT / "qa" / "before" / f"{fam}.json").read_text())["glyphs"]
        decisions = {}
        out = {}
        pf = K.OUT / "patch" / f"{fam}.json"
        patches = json.loads(pf.read_text())["glyphs"] if pf.exists() else {}
        for stem in (fam, f"{fam}_dashboard"):
            src = SRC / fam / f"{stem}.ttf"
            dst = DST / fam / f"{stem}.ttf"
            famname, changed, patched = build_one(src, dst, fam, retr, qf, overrides.get(fam, {}), decisions, patches)
            out[stem] = dict(src=K.rel(src), ttf=K.rel(dst), woff2=K.rel(dst.with_suffix(".woff2")), family=famname,
                             retraced=[n for n in changed if n not in patched or n in
                                       [m for m, d in decisions.items() if d.get("used") and not m.startswith("patch:")]],
                             patched=patched)
        rep[fam] = dict(files=out, decisions=decisions)
        print(fam, len(out[fam]["retraced"]), "glyphs retraced,", len(out[fam]["patched"]), "patched")
    K.dump(DST / "build_report.json", dict(version=VERSION, designer=DESIGNER, license="SIL OFL 1.1", families=rep))
    import shutil
    shutil.copy(K.BASE / "results95" / "font_v3" / "OFL.txt", DST / "OFL.txt")


if __name__ == "__main__":
    main()
