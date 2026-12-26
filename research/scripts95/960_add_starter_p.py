#!/usr/bin/env python3
"""Add `starter.p` (paragraph-starter p gallows with extended roof/flourish) to all six Voynich Font v3
families (.otf, .ttf, .woff2, _dashboard.ttf), Symbol Lab SVGs, mapping.json, and README.md.

Marks `starter.p` explicitly as a paragraph-starter variant:
  - Glyph name: `starter.p`
  - Code point: U+E50A (reserved paragraph-starter p slot)
  - OpenType features:
      * rlig/liga: `sub s t a r t e r space p by starter.p;` (typing `starter.p` renders `starter.p`)
      * ss04 ("paragraph (starter) gallows"): `sub p by starter.p;`
      * salt: `p -> [p_flatbar, p_hook, p_mixed, starter.p]`
  - Provenance: traced from crisp Beinecke MS 408 paragraph-opening p exemplars
    (f77r.p1 `poldarais` for Unified / Hands 2-5; f20r.p2 `pchocthy` for Hand 1).
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, scratch_dir  # noqa: E402  (portability: no hard-coded paths)
import json
import pathlib
import re
import sys

import cv2
import numpy as np
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
MAIN_REPO = main_root()
FONT_V3 = BASE / "results95" / "font_v3"
OUT_CHECK = scratch_dir() / "starter_p_check"

TARGET_HEIGHT = 1520.0   # matches VoynichWorkshop.ttf `p` height (1569 units, baseline y=0)
SIDEBEARING = 17
UP = 4
PUA_CP = 0xE50A


def extract_starter_p_mask(image_name, box, cx, cy, thr_val):
    im = cv2.imread(str(MAIN_REPO / "library/manuscripts/voynich/source" / image_name), cv2.IMREAD_COLOR)
    x0, y0, x1, y1 = box
    crop = im[y0:y1, x0:x1]
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    bg = cv2.medianBlur(gray, 41).astype(np.float32)
    diff = np.clip(bg - gray.astype(np.float32), 0, 255)
    bw = (diff >= thr_val).astype(np.uint8)
    bw = cv2.morphologyEx(bw, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(bw, 8)
    tx, ty = cx - x0, cy - y0
    best_k, best_d = None, 1e9
    for k in range(1, n):
        area = st[k, cv2.CC_STAT_AREA]
        if area < 300 or area > 8000:
            continue
        ys, xs = np.nonzero(lab == k)
        dmin = float(np.min(np.hypot(xs - tx, ys - ty)))
        if dmin < best_d:
            best_d = dmin
            best_k = k
    mask = (lab == best_k).astype(np.uint8)
    ys, xs = np.nonzero(mask)
    r0, r1 = max(0, ys.min() - 6), min(mask.shape[0], ys.max() + 7)
    c0, c1 = max(0, xs.min() - 6), min(mask.shape[1], xs.max() + 7)
    return mask[r0:r1, c0:c1] > 0


def smooth_closed(pts, sigma=2.0):
    n = len(pts)
    r = int(3 * sigma)
    if n < 2 * r + 3:
        return pts
    w = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    w /= w.sum()
    ext = np.concatenate([pts[-r:], pts, pts[:r]])
    return np.stack([np.convolve(ext[:, i], w, mode="valid") for i in (0, 1)], 1)


def signed_area(q):
    x, y = q[:, 0], q[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def mask_to_contours(mask, target_h=TARGET_HEIGHT):
    """Convert binary mask to Font v3 cubic Bezier contours (baseline y=0, xMin=SIDEBEARING)."""
    ys, xs = np.nonzero(mask)
    ymin, ymax = float(ys.min()), float(ys.max())
    xmin = float(xs.min())
    scale = target_h / max(ymax - ymin, 1.0)

    f = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 0.75)
    big = cv2.resize(f, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
    m = (big >= 0.5).astype(np.uint8)
    cs, hier = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = []
    if hier is None:
        return out, 0, 0
    for c, h in zip(cs, hier[0]):
        hole = h[3] >= 0
        if cv2.contourArea(c) < (12.0 if hole else 30.0):
            continue
        pts = smooth_closed(c[:, 0, :].astype(np.float64), 2.0)
        simp = cv2.approxPolyDP(pts.astype(np.float32).reshape(-1, 1, 2), 1.3, True)[:, 0, :].astype(np.float64)
        if len(simp) < 4:
            continue
        # Map mask coords (x right, y down) -> font coords (x right, y up, baseline=0)
        q = np.stack([
            (simp[:, 0] / UP - xmin) * scale + SIDEBEARING,
            (ymax - simp[:, 1] / UP) * scale,
        ], axis=1)
        ccw = signed_area(q) > 0
        if ccw == hole:
            q = q[::-1]
        n = len(q)
        segs = []
        for i in range(n):
            p0, p1, p2, p3 = q[i - 1], q[i], q[(i + 1) % n], q[(i + 2) % n]
            c1 = p1 + (p2 - p0) / 6.0
            c2 = p2 - (p3 - p1) / 6.0
            segs.append((tuple(c1), tuple(c2), tuple(p2)))
        out.append((tuple(q[0]), segs))

    all_pts = [p for s, segs in out for p in [s] + [x for seg in segs for x in seg]]
    arr = np.asarray(all_pts, float)
    x0, y0, x1, y1 = float(arr[:, 0].min()), float(arr[:, 1].min()), float(arr[:, 0].max()), float(arr[:, 1].max())
    # Shift so xMin = SIDEBEARING and yMin = 0
    dx = SIDEBEARING - x0
    dy = -y0
    shifted = []
    for s, segs in out:
        ns = (s[0] + dx, s[1] + dy)
        nsegs = [((c1[0] + dx, c1[1] + dy), (c2[0] + dx, c2[1] + dy), (p[0] + dx, p[1] + dy)) for c1, c2, p in segs]
        shifted.append((ns, nsegs))
    adv = int(round((x1 - x0) + 2 * SIDEBEARING))
    lsb = SIDEBEARING
    return shifted, adv, lsb


def draw_contours(cs, pen):
    for s, segs in cs:
        pen.moveTo((round(s[0]), round(s[1])))
        for c1, c2, p in segs:
            pen.curveTo((round(c1[0]), round(c1[1])), (round(c2[0]), round(c2[1])), (round(p[0]), round(p[1])))
        pen.closePath()


def contours_to_svg(cs, adv, title="starter.p (paragraph starter p)"):
    """Build a crisp, tightly framed SVG matching Font v3 glyph SVGs (y down, baseline at y=2500)."""
    all_pts = [p for s, segs in cs for p in [s] + [x for seg in segs for x in seg]]
    arr = np.asarray(all_pts, float)
    x0, y0, x1, y1 = float(arr[:, 0].min()), float(arr[:, 1].min()), float(arr[:, 0].max()), float(arr[:, 1].max())
    pad = 80.0
    vb_w = int(round((x1 - x0) + 2 * pad))
    vb_h = int(round((y1 - y0) + 2 * pad))
    ox = pad - x0
    oy = pad + y1  # y_svg = oy - y_font
    parts = []
    for s, segs in cs:
        d = f"M{ox + s[0]:.1f} {oy - s[1]:.1f}"
        for c1, c2, p in segs:
            d += f" C{ox + c1[0]:.1f} {oy - c1[1]:.1f} {ox + c2[0]:.1f} {oy - c2[1]:.1f} {ox + p[0]:.1f} {oy - p[1]:.1f}"
        parts.append(d + " Z")
    d_str = " ".join(parts)
    w_attr = max(120, int(round(vb_w / 10.0)))
    h_attr = max(120, int(round(vb_h / 10.0)))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vb_w} {vb_h}" width="{w_attr}" height="{h_attr}">'
        f'<title>{title}</title>'
        f'<path d="{d_str}" fill="#111" fill-rule="evenodd"/>'
        f'</svg>\n'
    )


def patch_features_fea(fea_text):
    """Add starter.p to EVA_LIGATURES (`starter.p` -> `starter.p`), ss04 (`p` -> `starter.p`), and salt."""
    # 1. Add ligature rule inside EVA_LIGATURES if not already present
    lig_rule = "    sub s t a r t e r space p by starter.p;\n"
    if "by starter.p;" not in fea_text:
        fea_text = fea_text.replace(
            "lookup EVA_LIGATURES {\n",
            "lookup EVA_LIGATURES {\n" + lig_rule,
            1,
        )
    # 2. Add ss04 before `feature salt`
    ss04_block = (
        'feature ss04 {\n'
        '    featureNames { name "paragraph (starter) gallows (starter.p)"; };\n'
        '    sub p by starter.p;\n'
        '} ss04;\n'
    )
    if "feature ss04" not in fea_text:
        fea_text = fea_text.replace("feature salt {", ss04_block + "feature salt {", 1)
    # 3. Add starter.p to `sub p from [...]` inside salt
    fea_text = re.sub(
        r"sub p from \[([^\]]+)\];",
        lambda m: m.group(0) if "starter.p" in m.group(1) else f"sub p from [{m.group(1)} starter.p];",
        fea_text,
    )
    return fea_text


def patch_font_file(path, cs, adv, lsb, fea_text, is_woff2=False):
    font = TTFont(str(path))
    # Force-decompile tables BEFORE modifying glyphOrder so hmtx/glyf/CFF read original numGlyphs!
    _hmtx = font["hmtx"]
    _cmap = font["cmap"]
    if "maxp" in font:
        _ = font["maxp"].numGlyphs
    if "glyf" in font:
        _ = font["glyf"].keys()
    if "CFF " in font:
        _ = len(font["CFF "].cff.topDictIndex[0].CharStrings.charStringsIndex)

    gname = "starter.p"
    order = list(font.getGlyphOrder())
    if gname not in order:
        order.append(gname)
        font.setGlyphOrder(order)

    if "CFF " in font:
        cff = font["CFF "].cff
        top = cff.topDictIndex[0]
        cs_pen = T2CharStringPen(adv, None)
        draw_contours(cs, cs_pen)
        charstr = cs_pen.getCharString(private=top.Private, globalSubrs=cff.GlobalSubrs)
        csi = top.CharStrings.charStringsIndex
        # Force full decompile of items so len(csi.items) is exact
        _ = len(csi)
        if gname in top.CharStrings.charStrings and top.CharStrings.charStrings[gname] < len(csi.items):
            csi.items[top.CharStrings.charStrings[gname]] = charstr
        else:
            idx_new = len(csi.items)
            csi.items.append(charstr)
            top.CharStrings.charStrings[gname] = idx_new
            if gname not in top.charset:
                top.charset.append(gname)
        if "maxp" in font:
            font["maxp"].numGlyphs = len(order)
    elif "glyf" in font:
        tt_pen = TTGlyphPen(None)
        draw_contours(cs, Cu2QuPen(tt_pen, max_err=1.0, reverse_direction=True))
        font["glyf"][gname] = tt_pen.glyph()
        if "maxp" in font:
            font["maxp"].numGlyphs = len(order)

    font["hmtx"][gname] = (adv, lsb)
    for sub in font["cmap"].tables:
        if sub.isUnicode():
            sub.cmap[PUA_CP] = gname

    # Rebuild GSUB/GPOS OpenType features cleanly (only on main fonts with features.fea, skip if _dashboard lacks features)
    if fea_text is not None and not path.name.endswith("_dashboard.ttf"):
        for tag in ("GSUB", "GPOS"):
            if tag in font:
                del font[tag]
        addOpenTypeFeaturesFromString(font, fea_text)

    if is_woff2:
        font.flavor = "woff2"
    font.save(str(path))


def main():
    # Exact verified crisp Beinecke MS 408 paragraph-starter p crops from Round 93 catalogue
    # Unified / Hands 2-5: f77r.p1 (`poldarais`), Hand 1: f20r.p2 (`pchocthy`)
    meta = json.load(open(OUT_CHECK / "starter_p_candidates.json"))
    e_uni = meta[8]  # f77r.p1
    e_h1 = meta[2]   # f20r.p2

    m_uni = extract_starter_p_mask(e_uni["image"], e_uni["box"], e_uni["cx"], e_uni["cy"], thr_val=24.0)
    m_h1 = extract_starter_p_mask(e_h1["image"], e_h1["box"], e_h1["cx"], e_h1["cy"], thr_val=20.0)

    cs_uni, adv_uni, lsb_uni = mask_to_contours(m_uni)
    cs_h1, adv_h1, lsb_h1 = mask_to_contours(m_h1)
    print(f"starter.p unified (f77r.p1): contours={len(cs_uni)}, adv={adv_uni}, lsb={lsb_uni}")
    print(f"starter.p Hand 1 (f20r.p2):  contours={len(cs_h1)}, adv={adv_h1}, lsb={lsb_h1}")

    families = [
        ("VoynichWorkshop", cs_uni, adv_uni, lsb_uni, "traced from MS 408 f77r.p1 (paragraph-starter p, marked starter.p)"),
        ("VoynichWorkshop-Hand1", cs_h1, adv_h1, lsb_h1, "traced from MS 408 f20r.p2 (Hand 1 paragraph-starter p, marked starter.p)"),
        ("VoynichWorkshop-Hand2", cs_uni, adv_uni, lsb_uni, "traced from MS 408 f77r.p1 (Hand 2 paragraph-starter p, marked starter.p)"),
        ("VoynichWorkshop-Hand3", cs_uni, adv_uni, lsb_uni, "FALLBACK: unified starter.p (MS 408 f77r.p1, marked starter.p)"),
        ("VoynichWorkshop-Hand4", cs_uni, adv_uni, lsb_uni, "FALLBACK: unified starter.p (MS 408 f77r.p1, marked starter.p)"),
        ("VoynichWorkshop-Hand5", cs_uni, adv_uni, lsb_uni, "FALLBACK: unified starter.p (MS 408 f77r.p1, marked starter.p)"),
    ]

    for slug, cs, adv, lsb, src_note in families:
        fdir = FONT_V3 / "fonts" / slug
        gdir = FONT_V3 / "glyphs" / slug
        # 1. Write starter.p.svg
        svg_p = gdir / "starter.p.svg"
        svg_p.write_text(contours_to_svg(cs, adv, title=f"starter.p — paragraph starter p ({slug})"))
        # 2. Patch features.fea
        fea_p = fdir / "features.fea"
        fea = patch_features_fea(fea_p.read_text())
        fea_p.write_text(fea)
        # 3. Patch OTF, TTF, WOFF2, and _dashboard.ttf
        for fname, is_w2 in [
            (f"{slug}.otf", False),
            (f"{slug}.ttf", False),
            (f"{slug}.woff2", True),
            (f"{slug}_dashboard.ttf", False),
        ]:
            fp = fdir / fname
            if fp.exists():
                patch_font_file(fp, cs, adv, lsb, fea, is_woff2=is_w2)
                print(f"  patched {fp.relative_to(FONT_V3)}")

    # 4. Update results95/font_v3/mapping.json
    mp_p = FONT_V3 / "mapping.json"
    mp = json.loads(mp_p.read_text())
    mp["glyphs"] = [g for g in mp["glyphs"] if g.get("name") != "starter.p"]
    mp["glyphs"].append(dict(
        name="starter.p",
        kind="variant",
        role="paragraph_starter",
        typed="starter.p",
        codepoints=["U+E50A"],
        stylistic_set="ss04",
        base="p",
        tags=["starter", "paragraph-opener", "variant", "gallows"],
        desc="Paragraph-starter p (opener gallows with extended roof/flourish, traced from MS 408 f77r.p1 / Hand 1 f20r.p2; marked as starter.p)",
        source="traced from MS 408 f77r.p1 (Hand 1: f20r.p2); marked as starter.p",
    ))
    mp_p.write_text(json.dumps(mp, indent=2))

    # 5. Update results95/font_v3/README.md
    rm_p = FONT_V3 / "README.md"
    rm = rm_p.read_text()
    rm = rm.replace("ss04: para_p", "ss04: starter.p")
    row_sp = "| starter.p | variant (paragraph starter) | `starter.p` (or `p` + `ss04`) | U+E50A |  | traced from MS 408 f77r.p1 (Hand 1: f20r.p2); marked as paragraph-starter `starter.p` |  |\n"
    if "| starter.p |" not in rm:
        rm = rm.replace("| f57v_l_over_d |", row_sp + "| f57v_l_over_d |")
    rm_p.write_text(rm)

    # 6. Visual proof render directly from the compiled VoynichWorkshop.ttf & Hand1.ttf
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (1100, 360), (252, 249, 240))
    dr = ImageDraw.Draw(img)
    f_uni = ImageFont.truetype(str(FONT_V3 / "fonts/VoynichWorkshop/VoynichWorkshop.ttf"), 110)
    f_h1 = ImageFont.truetype(str(FONT_V3 / "fonts/VoynichWorkshop-Hand1/VoynichWorkshop-Hand1.ttf"), 110)
    dr.text((30, 20), "VoynichWorkshop.ttf:  regular 'p' vs 'starter.p' (U+E50A) vs word 'starter.p oldarais'", fill=(80, 60, 40))
    dr.text((40, 140), "p   " + chr(PUA_CP) + "   " + chr(PUA_CP) + "oldarais", font=f_uni, fill=(20, 15, 10))
    dr.text((30, 210), "VoynichWorkshop-Hand1.ttf:  regular 'p' vs 'starter.p' (U+E50A) vs 'starter.p chocthy'", fill=(80, 60, 40))
    dr.text((40, 300), "p   " + chr(PUA_CP) + "   " + chr(PUA_CP) + "chocthy", font=f_h1, fill=(20, 15, 10))
    proof_p = OUT_CHECK / "starter_p_ttf_proof.png"
    img.save(proof_p)
    print("Saved compiled TTF proof:", proof_p)


if __name__ == "__main__":
    main()
