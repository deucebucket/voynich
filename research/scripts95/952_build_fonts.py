#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 95 / font v3, step 2: shapes -> smooth vector outlines -> six installable font families.

Families (same glyph set, encoding, vertical metrics, EVA input rules and kerning, so text can be switched):
  Voynich Workshop               unified masters (all hands)
  Voynich Workshop Hand 1 .. 5   per-scribe masters where the hand has >= 8 clean crops of a glyph, the unified
                                 master otherwise (every fallback listed in fallbacks.json and in the font's
                                 name table description)
Shapes: a v3 master (scripts95/951_masters.py) where the glyph was mastered, else the v2 canonical shape
(results30/canon/v2_shapes.npz over the v1 prototypes), else a numbered placeholder box.
Outlines: blur + 4x upsample of the mask -> contours -> light smoothing -> point reduction (Douglas-Peucker) ->
Catmull-Rom curve through the kept points as cubic Beziers (CFF/OTF); quadratic (cu2qu) for TTF/WOFF2.  A minimum
pen width (0.8 x the median master stroke width) is enforced on every shape (thin and broken strokes are
widened along their own centre line; nothing else is moved).  Metrics: x-height = ink height of the unified 'o'
(400 units), glyphs that sit on the line are snapped to the baseline, sidebearings and the word space from the
measured ink gaps of the aligned pages (round-22 boxes, as round 81), kerning for common pairs.
Usage: python3 scripts95/952_build_fonts.py [spacing] [build]
"""
import collections
import json
import pickle
import re
import sys
from pathlib import Path

import numpy as np
import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common95 as K  # noqa: E402
from common95 import E, XH, CH, CW, BASE_ROW  # noqa: E402

UPM, F_XH = 1000, 400
UP = 4
VERSION = "3.000"
FAMILY = "Voynich Workshop"
MAST = K.WORK / "masters"
OUT = K.OUT
KK_EVA = Path(__file__).resolve().parent / "kk_eva_codepoints.json"
VARIANT_PUA = {"p_flatbar": 0xE500, "p_hook": 0xE501, "f_flatbar": 0xE502, "f_hook": 0xE503, "t_flatbar": 0xE504,
               "t_hook": 0xE505, "p_mixed": 0xE506, "f57v_l_over_d": 0xE507,
               "para_k": 0xE508, "para_t": 0xE509, "para_p": 0xE50A, "para_f": 0xE50B}
ERODE = 1
MIN_MASTER_IOU = 0.45   # a master whose kept crops agree less than this (mean IoU) is not used: v2 shape kept / glyph left out
SOFT = {}
# Owner's 'best' picks (scripts95/955_vote_pack.py collect -> votes.json): the unified family draws the picked hand master
_vp = K.OUT / "votes.json"
_rb = K.OUT / "rebuilds.json"              # scripts95/955_vote_pack.py collect: {candidate key: [{from_version, use}]}
REBUILDS = json.loads(_rb.read_text()).get("rebuilds", {}) if _rb.exists() else {}
_rp = K.WORK / "repaired_shapes.npz"       # scripts95/956_repairs.py apply
REPAIRED = np.load(_rp) if _rp.exists() else None
OVERRIDES = json.loads(_vp.read_text()).get("unified_overrides", {}) if _vp.exists() else {}
GALLOWS_NAMES = {"k", "t", "p", "f", "lig_cth", "lig_ckh", "lig_cph", "lig_cfh"}
PARA_DESC = "paragraph-initial (roofed) gallows: median of the gallows that open a paragraph, taken whole with the roof"
SS = {  # stylistic sets: tag -> (description, {base: alternate})
    "ss01": ("flat-bar gallows (p f t with a flat bar on the left)", {"p": "p_flatbar", "f": "f_flatbar", "t": "t_flatbar"}),
    "ss02": ("hook gallows (p f t with an open hook on the left)", {"p": "p_hook", "f": "f_hook", "t": "t_hook"}),
    "ss03": ("mixed p (median of all p forms) instead of the two-loop p", {"p": "p_mixed"}),
    "ss04": ("paragraph (roofed) gallows", {"k": "para_k", "t": "para_t", "p": "para_p", "f": "para_f"}),
}


# ------------------------------------------------------------------ spacing (sidebearings, space, kerning)
def stage_spacing():
    recs = pickle.load(open(K.WORK / "recs.pkl", "rb"))
    ref = json.loads((E.R22 / "reference.json").read_text())["lines"]
    word_of = {}
    for key, words in ref.items():
        page, lid = key.split("|", 1)
        j = 0
        for wi, w in enumerate(words):
            for _ in w:
                word_of[(page, lid, j)] = wi
                j += 1
    by_line = collections.defaultdict(dict)
    for r in recs:
        if r["op"] == "1:1":
            by_line[(r["page"], r["line"])][r["uidx"]] = r
    inner, space = [], []
    pairs = collections.defaultdict(list)
    for (page, lid), d in by_line.items():
        for u, r in d.items():
            s = d.get(u + 1)
            if s is None:
                continue
            g = (s["box"][0] - r["box"][2]) / float(r["xh"])
            wa, wb = word_of.get((page, lid, u)), word_of.get((page, lid, u + 1))
            if wa is None or wb is None:
                continue
            if wa == wb:
                inner.append(g)
                pairs[(K.UNIT_NAME.get(r["unit"], r["unit"]), K.UNIT_NAME.get(s["unit"], s["unit"]))].append(g)
            else:
                space.append(g)
    gN, gS = float(np.median(inner)), float(np.median(space))
    kern = {}
    for (a, b), v in pairs.items():
        # gallows (plain and benched) are excluded: their round-22 box often holds only the stem while the font
        # draws the whole gallows, so a box gap says nothing about the outline gap
        if len(v) >= 40 and not ({a, b} & GALLOWS_NAMES):
            k = float(np.median(v)) - gN
            k = max(-0.2, min(0.2, k))
            if abs(k) * F_XH >= 12:
                kern[f"{a} {b}"] = dict(n=len(v), median_gap_xh=round(float(np.median(v)), 3), kern_units=int(round(k * F_XH)))
    res = dict(source="round-22 glyph boxes on the 90 aligned pages, 1:1-aligned neighbours (as round 81); gaps in x-heights",
               n_inner=len(inner), n_space=len(space), median_inner_gap_xh=round(gN, 3), median_word_gap_xh=round(gS, 3),
               sidebearing_units=int(round(max(gN, 0.02) / 2 * F_XH)), space_units=int(round((gS - gN) * F_XH)),
               kerning=kern, round81_check=dict(note="round 81 (anchored, piece widths): N median 0.083, S median 0.966; "
                                                     "piece width = 1.074 x-height on these pages"))
    K.dump(OUT / "spacing.json", res)
    print("spacing:", {k: v for k, v in res.items() if k != "kerning"}, len(kern), "kern pairs")


# ------------------------------------------------------------------ shapes
def v2_shapes():
    p = np.load(E.WORK / "protos.npz")
    shapes = {k: p[k] for k in p.files}
    z = np.load(E.OUT / "canon" / "v2_shapes.npz")
    for k in z.files:
        shapes["p_twoloop" if k == "p" else k] = z[k]
    out = {}
    for k, v in shapes.items():
        v = v.astype(np.float32)
        v = v / max(float(np.percentile(v[v > 0], 99.5)) if (v > 0).any() else 1.0, 1e-6)
        m = cv2.GaussianBlur(np.clip(v, 0, 1), (0, 0), 0.7) >= 0.5
        out[k] = K.v2_to_canvas(m.astype(np.float32)) > 0.5
    return out


def v3_masters():
    out = {}
    for p in MAST.glob("*.json"):
        d = json.loads(p.read_text())
        if d.get("status") != "mastered":
            continue
        if d["iou_mean"] < MIN_MASTER_IOU:          # soft master: its crops disagree, the median smears (checked on the sheets)
            SOFT[d["name"]] = d["iou_mean"]
            continue
        z = np.load(MAST / f"{d['name']}.npz")
        # vertical placement: a master sits where its registration reference crop sat; move it so its ink bottom is
        # the median ink bottom of its best crops as placed by their own line geometry (the hand masters were
        # registered to the unified master and move with it)
        bots = []
        for c in z["top"]:
            m = E.clean_patch(c.astype(np.float32) / 255, xh_canvas=XH) > 0.5
            if m.any():
                bots.append(np.nonzero(m.any(1))[0].max())
        M = z["M"]
        dy = int(round(np.median(bots) - np.nonzero(M.any(1))[0].max())) if bots and M.any() else 0
        mv = lambda a: np.roll(a, dy, axis=0)  # noqa: E731
        d["placement_dy_px"] = dy
        out[d["name"]] = dict(info=d, M=mv(M), hands={h: mv(z[f"M_h{h}"]) for h in K.HANDS if f"M_h{h}" in z.files})
    return out


def split_ch(m):
    cols = np.nonzero(m.any(0))[0]
    mid = int((cols.min() + cols.max()) / 2)
    c, h = m.copy(), m.copy()
    c[:, mid:] = False
    h[:, :mid] = False
    return c, h


def composite_f57v(d, ring_l):
    dr, dc = np.nonzero(d.any(1))[0], np.nonzero(d.any(0))[0]
    lr, lc = np.nonzero(ring_l.any(1))[0], np.nonzero(ring_l.any(0))[0]
    dy = int(dr.min() + 0.35 * (dr.max() - dr.min()) - lr.max())
    dx = int((dc.min() + dc.max()) / 2 - (lc.min() + lc.max()) / 2)
    M = np.array([[1, 0, dx], [0, 1, dy]], np.float32)
    return d | (cv2.warpAffine(ring_l.astype(np.uint8), M, (CW, CH), flags=cv2.INTER_NEAREST) > 0)


def plan_glyphs(v3_names=()):
    """rows of the v2 table + the paragraph gallows that have a usable v3 master; key = shape key."""
    v2 = json.loads((E.OUT / "v2" / "glyph_table.json").read_text())["glyphs"]
    occ = E.zl_codes()
    plan = []
    for g in v2:
        n, kind = g["name"], g["kind"]
        row = dict(name=n, kind=kind, v2_status=g["status"], code=g.get("code"), alias_of=g.get("alias_of"),
                   alias_group=g.get("alias_group"), desc=g.get("desc"), cps=[int(c[2:], 16) for c in g["codepoints"]])
        if kind == "base":
            row["typed"] = n
            row["v3"] = n if n not in ("c", "h") else None
            row["v2key"] = "p_twoloop" if n == "p" else n
        elif kind == "mark":
            row["typed"], row["v3"], row["v2key"] = "'", None, "plume"
        elif kind == "ligature":
            u = n[4:]
            row["typed"], row["seq"], row["v3"], row["v2key"] = u, list(u), n, u
        elif kind == "odd":
            num = int(g["code"][1:])
            row["typed"] = g["code"] + ";"
            row["seq"] = ["@"] + list(str(num)) + [";"]
            row["zl_occurrences"] = len(occ.get(num, []))
            row["set"] = "attested" if row["zl_occurrences"] >= 2 else "extended"
            tgt = g.get("alias_of") or g["code"]
            row["v3"] = {"ch": "lig_ch"}.get(tgt)
            row["v2key"] = tgt
        elif kind == "variant":
            row["v3"] = n if n in VARIANT_PUA and not n.startswith("f57v") and n != "p_mixed" else None
            row["v2key"] = {"p_mixed": "p"}.get(n, n)
        if g["status"] == "untraced":
            row["v2key"] = None
        plan.append(row)
    for u in "ktpf":
        if ("para_" + u) not in v3_names:
            continue
        plan.append(dict(name="para_" + u, kind="variant", v2_status=None, code=None, alias_of=None, alias_group=None,
                         desc=PARA_DESC + f" ({u})", cps=[VARIANT_PUA["para_" + u]], v3="para_" + u, v2key=None))
    return plan


def pen_floor(m, r):
    if not m.any():
        return m
    return m | K.dil(K.thin(m), r)


def snap_baseline(m, base_row, kind, name=""):
    """a glyph that sits on the line (ink bottom within 0.25 x-height of the baseline) is moved onto it; gallows (plain,
    benched, variant, paragraph) always stand on the baseline."""
    if not m.any() or kind == "mark":
        return m, 0
    bot = np.nonzero(m.any(1))[0].max()
    d = base_row - bot
    gallows = name in GALLOWS_NAMES or name in VARIANT_PUA and not name.startswith("f57v")
    if d != 0 and (gallows or abs(d) <= 0.25 * XH):
        return np.roll(m, int(d), axis=0), int(d)
    return m, 0


def resolve_shapes(plan, v3, v2s, hand=None):
    """name -> (mask, source label) for one family."""
    out = {}

    def v3shape(key):
        if key not in v3:
            return None, None
        if hand and hand in v3[key]["hands"]:
            return v3[key]["hands"][hand], f"v3 hand-{hand} master"
        ov = OVERRIDES.get(key)
        if not hand and ov and ov.get("hand") in v3[key]["hands"]:
            return v3[key]["hands"][ov["hand"]], f"v3 hand-{ov['hand']} master, picked by Owner as best ({ov['picked']})"
        return v3[key]["M"], ("v3 unified master" if not hand else "FALLBACK: v3 unified master")
    for g in plan:
        m, src = (None, None)
        if g.get("v3"):
            m, src = v3shape(g["v3"])
        if m is None and g["kind"] == "odd" and g.get("v2key") and g["v2key"] in ("ch",):
            m, src = v3shape("lig_ch")
        if m is None and g.get("v2key") and g["v2key"] in v2s:
            if str(g["v2key"]).startswith("traced:"):
                m, src = v2s[g["v2key"]], "traced from its occurrence(s) (round 95, unverified until rated)"
            else:
                m, src = v2s[g["v2key"]], ("v2 shape" if not hand else "FALLBACK: v2 shape")
        if g["name"] in ("c", "h"):
            chm, s0 = v3shape("lig_ch")
            if chm is not None:
                c, h = split_ch(chm)
                m, src = (c if g["name"] == "c" else h), f"derived: {'left' if g['name'] == 'c' else 'right'} half of the ch ({s0})"
        if g["name"] == "f57v_l_over_d":
            dm, s0 = v3shape("d")
            ov = OVERRIDES.get("f57v_l_over_d")
            if not hand and ov and "d" in v3 and ov.get("hand") in v3["d"]["hands"]:
                dm, s0 = v3["d"]["hands"][ov["hand"]], f"hand-{ov['hand']} d, picked by Owner as best ({ov['picked']})"
            if dm is not None and "ring_l" in v2s:
                m, src = composite_f57v(dm, v2s["ring_l"]), f"composite: f57v ring 'l' over d ({s0})"
        if g["v2_status"] == "alias" and m is not None:
            src = f"alias of {g['alias_of']}: " + src
        out[g["name"]] = (m, src)
    return out


# ------------------------------------------------------------------ vectorise
class Frame:
    def __init__(self, o_mask):
        rows = np.nonzero(o_mask.any(1))[0]
        self.base = float(rows.max() + 1)
        self.k = F_XH / float(rows.max() + 1 - rows.min())

    def pt(self, x, y):           # canvas px (float) -> font units, x relative to the canvas centre
        return ((x - CW / 2.0) * self.k, (self.base - y) * self.k)


def _smooth_closed(pts, sigma):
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


def vectorize(mask, fr):
    """bool canvas -> [contour]; contour = (start point, [(c1, c2, p) ...]) in font units, outer CCW / holes CW."""
    f = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 0.9)
    big = cv2.resize(f, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
    m = (big >= 0.5).astype(np.uint8)
    cs, hier = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = []
    if hier is None:
        return out
    for c, h in zip(cs, hier[0]):
        hole = h[3] >= 0
        if cv2.contourArea(c) < (0.05 * XH * UP) ** 2 * (0.5 if hole else 1):
            continue
        pts = _smooth_closed(c[:, 0, :].astype(np.float64), 2.0)
        simp = cv2.approxPolyDP(pts.astype(np.float32).reshape(-1, 1, 2), 1.4, True)[:, 0, :].astype(np.float64)
        if len(simp) < 4:
            continue
        q = np.array([fr.pt(x / UP, y / UP) for x, y in simp])
        ccw = signed_area(q) > 0
        if ccw == hole:              # outer CCW, hole CW (y up)
            q = q[::-1]
        n = len(q)
        segs = []
        for i in range(n):
            p0, p1, p2, p3 = q[i - 1], q[i], q[(i + 1) % n], q[(i + 2) % n]
            c1 = p1 + (p2 - p0) / 6.0
            c2 = p2 - (p3 - p1) / 6.0
            segs.append((tuple(c1), tuple(c2), tuple(p2)))
        out.append((tuple(q[0]), segs))
    return out


def poly_contours(polys):
    """straight-line contours (placeholders, digits): [(points, is_hole)] -> contour list (cubic = straight)."""
    out = []
    for q, hole in polys:
        q = np.asarray(q, float)
        if (signed_area(q) > 0) == hole:
            q = q[::-1]
        segs = []
        for i in range(len(q)):
            a, b = q[i], q[(i + 1) % len(q)]
            segs.append((tuple(a + (b - a) / 3), tuple(a + 2 * (b - a) / 3), tuple(b)))
        out.append((tuple(q[0]), segs))
    return out


def cbox(cs):
    pts = [p for s, segs in cs for p in [s] + [x for seg in segs for x in seg]]
    a = np.array(pts) if pts else np.zeros((1, 2))
    return a[:, 0].min(), a[:, 1].min(), a[:, 0].max(), a[:, 1].max()


def draw(cs, pen, dx):
    for s, segs in cs:
        pen.moveTo((round(s[0] + dx), round(s[1])))
        for c1, c2, p in segs:
            pen.curveTo((round(c1[0] + dx), round(c1[1])), (round(c2[0] + dx), round(c2[1])), (round(p[0] + dx), round(p[1])))
        pen.closePath()


def svg_d(cs, ox, oy):
    out = []
    for s, segs in cs:
        d = "M%.1f %.1f" % (ox + s[0], oy - s[1])
        for c1, c2, p in segs:
            d += " C%.1f %.1f %.1f %.1f %.1f %.1f" % (ox + c1[0], oy - c1[1], ox + c2[0], oy - c2[1], ox + p[0], oy - p[1])
        out.append(d + " Z")
    return " ".join(out)


# ------------------------------------------------------------------ fonts
OFL_NOTICE = ("Copyright 2026 The Voynich Workshop project contributors. Glyph outlines traced from the Beinecke Rare Book "
              "& Manuscript Library's open-access images of MS 408 (Yale open access policy for public-domain works). "
              "No outlines from any other font were used.")
LICENSE = "This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org"


def kk_codepoints():
    return json.loads(KK_EVA.read_text()) if KK_EVA.exists() else {}


def build_family(plan, shapes, fr, spacing, family, slug, metrics, fallbacks_note):
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.t2CharStringPen import T2CharStringPen
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.cu2quPen import Cu2QuPen
    from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
    SB = spacing["sidebearing_units"]
    contours, adv, lsb = {}, {}, {}
    for g in plan:
        m = shapes[g["name"]][0]
        if m is None:
            label = (g.get("code") or g["name"])
            contours[g["name"]] = poly_contours(E.placeholder_contours(label))
        else:
            contours[g["name"]] = vectorize(m, fr)
    # fixed glyphs
    contours[".notdef"] = poly_contours(E.placeholder_contours("?"))
    for ch in "0123456789@;":
        nm = {"@": "at", ";": "semicolon"}.get(ch, "d" + ch)
        rects, xe = E.seven_seg(ch, 0, 0, 300)
        contours[nm] = poly_contours([(r, False) for r in rects])
    names = [".notdef", "space", "nbspace", "narrow", "zero"] + [n for n in contours if n != ".notdef" and n not in [g["name"] for g in plan]] + [g["name"] for g in plan]
    cmap = {0x20: "space", 0xA0: "nbspace", ord("."): "space", ord(","): "narrow", ord("-"): "space", ord("="): "space",
            ord("!"): "zero", ord("%"): "zero", ord("{"): "zero", ord("}"): "zero"}
    for ch in "0123456789@;":
        cmap[ord(ch)] = {"@": "at", ";": "semicolon"}.get(ch, "d" + ch)
    kk = kk_codepoints()
    for g in plan:
        for cp in g["cps"]:
            cmap[cp] = g["name"]
        if g["kind"] == "base":
            cmap[0xE200 + ord(g["name"])] = g["name"]
            if g["name"] in kk.get("letters", {}):
                cmap[int(kk["letters"][g["name"]], 16)] = g["name"]
        if g["kind"] == "mark":
            cmap[0xE227] = g["name"]
            if "'" in kk.get("letters", {}):
                cmap[int(kk["letters"]["'"], 16)] = g["name"]
        if g["kind"] == "odd" and str(int(g["code"][1:])) in kk.get("at_codes", {}):
            cmap[int(kk["at_codes"][str(int(g["code"][1:]))], 16)] = g["name"]
    ch_adv = None
    widths, offsets = {}, {}
    for n in names:
        if n in ("space", "nbspace"):
            widths[n], offsets[n] = spacing["space_units"], 0
            continue
        if n == "narrow":
            widths[n], offsets[n] = spacing["space_units"] // 2, 0
            continue
        if n == "zero":
            widths[n], offsets[n] = 0, 0
            continue
        cs = contours[n]
        x0, _, x1, _ = cbox(cs)
        widths[n], offsets[n] = int(round(x1 - x0 + 2 * SB)), SB - x0
    # plume: zero-width mark over the preceding glyph (ZL writes c' for a c with the plume)
    pl = [g["name"] for g in plan if g["kind"] == "mark"][0]
    x0, _, x1, _ = cbox(contours[pl])
    widths[pl], offsets[pl] = 0, -widths.get("c", 300) / 2.0 - (x0 + x1) / 2.0
    # CFF (OTF)
    cs_dict, tt_glyphs = {}, {}
    for n in names:
        p = T2CharStringPen(widths[n], None)
        tp = TTGlyphPen(None)
        if n in contours:
            draw(contours[n], p, offsets[n])
            draw(contours[n], Cu2QuPen(tp, max_err=1.0, reverse_direction=True), offsets[n])
        cs_dict[n] = p.getCharString()
        tt_glyphs[n] = tp.glyph()
    hmtx = {}
    for n in names:
        if n in contours and contours[n]:
            x0, _, _, _ = cbox(contours[n])
            hmtx[n] = (widths[n], int(round(x0 + offsets[n])))
        else:
            hmtx[n] = (widths[n], 0)
    fea = features(plan, spacing)
    ps = family.replace(" ", "") + "-Regular"
    asc, desc, win_asc, win_desc = metrics
    names_tab = dict(familyName=family, styleName="Regular", uniqueFontIdentifier=f"{ps};{VERSION}", fullName=f"{family} Regular",
                     psName=ps, version=f"Version {VERSION}", copyright=OFL_NOTICE, licenseDescription=LICENSE,
                     licenseInfoURL="https://openfontlicense.org", designer="Voynich Workshop project (traced by script, scripts95/)",
                     description=("EVA input: type EVA (ch, sh, cth ... and @nnn; ligate). " + fallbacks_note)[:2000],
                     sampleText="daiin okor or ol ckhol chor cho@165; dam or sho chol dom")
    files = {}
    for kind in ("otf", "ttf"):
        fb = FontBuilder(UPM, isTTF=(kind == "ttf"))
        fb.setupGlyphOrder(names)
        fb.setupCharacterMap(cmap)
        if kind == "otf":
            fb.setupCFF(ps, dict(FullName=f"{family} Regular", FamilyName=family, Weight="Regular"), cs_dict, {})
        else:
            fb.setupGlyf(tt_glyphs)
        fb.setupHorizontalMetrics(hmtx)
        fb.setupHorizontalHeader(ascent=asc, descent=desc, lineGap=0)
        fb.setupNameTable(names_tab)
        fb.setupOS2(sTypoAscender=asc, sTypoDescender=desc, sTypoLineGap=0, usWinAscent=win_asc, usWinDescent=-win_desc,
                    sxHeight=F_XH, sCapHeight=metrics_cap(contours), achVendID="VNWS", fsType=0, fsSelection=0x40 | 0x80, version=4,
                    ulUnicodeRange1=0, ulUnicodeRange2=(1 << 28))   # bit 60: Private Use Area
        fb.setupPost()
        if kind == "ttf":
            fb.setupDummyDSIG = None
        addOpenTypeFeaturesFromString(fb.font, fea)
        d = OUT / "fonts" / slug
        d.mkdir(parents=True, exist_ok=True)
        p = d / f"{slug}.{kind}"
        fb.save(str(p))
        files[kind] = p
        if kind == "ttf":
            fb.font.flavor = "woff2"
            fb.font.save(str(d / f"{slug}.woff2"))
            files["woff2"] = d / f"{slug}.woff2"
    (OUT / "fonts" / slug / "features.fea").write_text(fea)
    return contours, files, widths


def metrics_cap(contours):
    return F_XH


def features(plan, spacing):
    gname = {ch: ch for ch in "abcdefghijklmnopqrstuvwxyz"}
    gname.update({"@": "at", ";": "semicolon", "'": "plume"})
    gname.update({str(i): f"d{i}" for i in range(10)})
    have = {g["name"] for g in plan}
    rules = ["    sub c plume h by lig_sh;"]
    for g in sorted([g for g in plan if g.get("seq")], key=lambda g: -len(g["seq"])):
        rules.append("    sub %s by %s;" % (" ".join(gname[c] for c in g["seq"]), g["name"]))
    lig = "lookup EVA_LIGATURES {\n" + "\n".join(rules) + "\n} EVA_LIGATURES;\n"
    fea = "languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n\n" + lig
    fea += "feature rlig {\n    lookup EVA_LIGATURES;\n} rlig;\nfeature liga {\n    lookup EVA_LIGATURES;\n} liga;\n"
    alts = collections.defaultdict(list)
    for tag, (desc, m) in SS.items():
        subs = [(a, b) for a, b in m.items() if a in have and b in have]
        if not subs:
            continue
        fea += f"feature {tag} {{\n    featureNames {{ name \"{desc}\"; }};\n" + "".join(f"    sub {a} by {b};\n" for a, b in subs) + f"}} {tag};\n"
        for a, b in subs:
            alts[a].append(b)
    fea += "feature salt {\n" + "".join(f"    sub {a} from [{' '.join(bs)}];\n" for a, bs in sorted(alts.items())) + "} salt;\n"
    kp = [(k.split()[0], k.split()[1], v["kern_units"]) for k, v in spacing["kerning"].items()]
    kp = [(a, b, v) for a, b, v in kp if a in have and b in have]
    if kp:
        fea += "feature kern {\n" + "".join(f"    pos {a} {b} {v};\n" for a, b, v in sorted(kp)) + "} kern;\n"
    return fea


FAMILIES = [("", "VoynichWorkshop", None)] + [(f" Hand {h}", f"VoynichWorkshop-Hand{h}", h) for h in K.HANDS]


def stage_build():
    spacing = json.loads((OUT / "spacing.json").read_text())
    v3 = v3_masters()
    plan = plan_glyphs(set(v3))
    # placeholders traced from their occurrences (scripts95/959_trace_rare.py), unverified until Owner rates them
    tr = K.WORK / "traced_rare.npz"
    traced = dict(np.load(tr)) if tr.exists() else {}
    for g in plan:
        if g.get("v2key") is None and g["name"] in traced and g["kind"] in ("odd", "base"):
            g["v2key"] = "traced:" + g["name"]
            g["traced"] = True
    v2s = v2_shapes()
    _tr = K.WORK / "traced_rare.npz"
    if _tr.exists():
        z = np.load(_tr)
        v2s.update({"traced:" + k: z[k].astype(bool) for k in z.files})
    pens = [v["info"]["completeness"]["pen_px"] for v in v3.values() if v["info"].get("completeness")]
    pen_global = float(np.median(pens))
    # the crops come from darkness maps at ~26 px x-height, upsampled: their blur widens every stroke by about a canvas
    # pixel each side.  Masks are eroded by ERODE px, then no stroke may be thinner than 0.6 x the median master stroke.
    floor_r = 0.3 * pen_global
    o = v3["o"]["M"] if "o" in v3 else v2s["o"]
    fr = Frame(o)
    base_row = int(fr.base) - 1
    report = dict(votes_applied=dict(unified_overrides=OVERRIDES, rebuilds=REBUILDS,
                                     outcomes=({k: v["outcome"] for k, v in json.loads(_vp.read_text())["outcomes"].items()
                                                if v["outcome"] != "unrated"} if _vp.exists() else {})),
                  soft_masters_not_used=SOFT, min_master_iou=MIN_MASTER_IOU, pen_global_px=round(pen_global, 2), pen_floor_radius_px=round(floor_r, 2), erode_px=ERODE, frame=dict(base_row=base_row, units_per_px=round(fr.k, 3)),
                  families={})
    all_contours = {}
    fam_shapes = {}
    raw = {slug: resolve_shapes(plan, v3, v2s, hand) for _, slug, hand in FAMILIES}
    prerepair = {}
    rb_applied = {}
    for key, hist in REBUILDS.items():            # Owner's -1 votes: the glyph is rebuilt (scripts95/955 collect)
        _, slug, gname = key.split(":", 2)
        last = hist[-1]
        use = last["use"]
        cur = raw.get(slug, {}).get(gname)
        if cur is None:
            continue
        new = None
        if use.startswith("alt:"):
            _, aslug, aname = use[4:].split(":", 2)
            new = raw.get(aslug, {}).get(aname, (None, None))
            new = (new[0], f"rebuilt after Owner's -1: alternate {use[4:]} ({new[1]})") if new[0] is not None else None
        elif use == "v2":
            g = next((g for g in plan if g["name"] == gname), None)
            if g and g.get("v2key") in v2s:
                new = (v2s[g["v2key"]], "rebuilt after Owner's -1: v2 shape")
        elif use == "recut":
            z = np.load(MAST / f"{gname}.npz") if (MAST / f"{gname}.npz").exists() else None
            if z is not None and "top_reg" in z.files and len(z["top_reg"]) > 1:
                dyp = (v3.get(gname) or {}).get("info", {}).get("placement_dy_px", 0)
                new = (np.roll(z["top_reg"][1].astype(bool), dyp, axis=0),
                       "rebuilt after Owner's -1: re-cut from the next-best registered crop")
        if new is not None:
            raw[slug][gname] = new
            rb_applied[key] = new[1]
    for suffix, slug, hand in FAMILIES:
        sh = raw[slug]
        fixed = {}
        snaps = {}
        for g in plan:
            m, src = sh[g["name"]]
            if m is not None:
                er = cv2.erode(m.astype(np.uint8), K.disk(ERODE)) > 0
                # the pen floor follows the centre line of the shape BEFORE the de-blur erosion: an erosion that cuts a
                # thin stroke or opens a loop is undone (the earlier order, floor on the eroded shape, kept such gaps)
                m = (er if er.sum() > 0.5 * m.sum() else m) | K.dil(K.thin(m), floor_r)
                m, dy = snap_baseline(m, base_row, g["kind"], g["name"])
                snaps[g["name"]] = dy
            prerepair[f"{slug}|{g['name']}"] = m          # what Owner's repairs are applied to (956 reads this)
            if f"{slug}|{g['name']}" in REPAIRED.files if REPAIRED is not None else False:
                m = REPAIRED[f"{slug}|{g['name']}"].astype(bool)     # Owner's hand repair, in the final frame
                src = (src or "") + "; repaired by hand (Owner)"
            fixed[g["name"]] = (m, src)
        fam_shapes[slug] = fixed
        fallbacks = sorted(g["name"] for g in plan if "FALLBACK: v3 unified" in (fixed[g["name"]][1] or ""))
        shared = sorted(g["name"] for g in plan if hand and "FALLBACK: v2" in (fixed[g["name"]][1] or ""))
        own = sorted(g["name"] for g in plan if f"hand-{hand}" in (fixed[g["name"]][1] or "")) if hand else []
        report["families"][slug] = dict(family=FAMILY + suffix, hand=hand, own_hand_glyphs=own, n_own=len(own),
                                        fallback_glyphs=fallbacks, n_fallback=len(fallbacks),
                                        shared_v2_glyphs=shared, n_shared_v2=len(shared),
                                        sources={g["name"]: fixed[g["name"]][1] or "placeholder (untraced)" for g in plan},
                                        baseline_snaps={k: v for k, v in snaps.items() if v})
    # common vertical metrics from the unified family
    tops, bots, regt, regb = [], [], [], []
    for slug, fixed in fam_shapes.items():
        for g in plan:
            m = fixed[g["name"]][0]
            if m is None or not m.any():
                continue
            rows = np.nonzero(m.any(1))[0]
            top, bot = (fr.base - rows.min()) * fr.k, (fr.base - rows.max() - 1) * fr.k
            tops.append(top)
            bots.append(bot)
            if g["kind"] in ("base", "ligature") and slug == "VoynichWorkshop":
                regt.append(top)
                regb.append(bot)
    asc = int(np.ceil(np.percentile(regt, 95) / 50) * 50 + 50)
    desc = int(np.floor(min(regb) / 50) * 50 - 50)
    win_asc, win_desc = int(np.ceil(max(tops) / 50) * 50 + 50), int(np.floor(min(bots) / 50) * 50 - 50)
    metrics = (asc, desc, win_asc, win_desc)
    gall = [(fr.base - np.nonzero(fam_shapes["VoynichWorkshop"][u][0].any(1))[0].min()) * fr.k for u in "ktpf"
            if fam_shapes["VoynichWorkshop"][u][0] is not None]
    report["metrics"] = dict(units_per_em=UPM, x_height=F_XH, ascender_gallows_median=int(np.median(gall)), hhea_ascent=asc,
                             hhea_descent=desc, win_ascent=win_asc, win_descent=win_desc,
                             sidebearing=spacing["sidebearing_units"], space=spacing["space_units"], n_kern_pairs=len(spacing["kerning"]))
    files = {}
    for suffix, slug, hand in FAMILIES:
        fam = FAMILY + suffix
        r = report["families"][slug]
        note = ("Unified masters (all hands)." if not hand else
                f"Hand {hand} masters for {r['n_own']} glyphs; {r['n_fallback']} mastered glyphs fall back to the unified master "
                f"(list: results95/font_v3/fallbacks.json).")
        cs, fl, widths = build_family(plan, fam_shapes[slug], fr, spacing, fam, slug, metrics, note)
        all_contours[slug] = cs
        files[slug] = {k: str(v.relative_to(K.BASE)) for k, v in fl.items()}
        workshop_variant(fl["ttf"], OUT / "fonts" / slug / f"{slug}_dashboard.ttf", fam)
        files[slug]["dashboard_ttf"] = str((OUT / "fonts" / slug / f"{slug}_dashboard.ttf").relative_to(K.BASE))
        export_svgs(plan, cs, fam_shapes[slug], slug, metrics, fr)
        report["families"][slug]["outline_gaps"] = outline_gaps(plan, cs, fam_shapes[slug], fr)
    report["files"] = files
    report["votes_applied"]["rebuilds_applied"] = rb_applied
    K.dump(OUT / "build_report.json", report)
    K.dump(OUT / "fallbacks.json", {slug: dict(family=v["family"], n_own=v["n_own"], own_hand_glyphs=v["own_hand_glyphs"],
                                               n_fallback=v["n_fallback"], fallback_glyphs=v["fallback_glyphs"],
                                               n_shared_v2=v["n_shared_v2"], shared_v2_glyphs=v["shared_v2_glyphs"],
                                               note="fallback = a v3-mastered glyph this hand has < 8 clean crops of (drawn with the "
                                                    "unified master); shared_v2 = rare / single-crop glyphs that have no per-hand "
                                                    "master in any family (v2 shape, the same in all six)")
                                    for slug, v in report["families"].items() if v["hand"]})
    mapping_table(plan, fam_shapes["VoynichWorkshop"], v3)
    np.savez_compressed(K.WORK / "final_shapes.npz", **{f"{slug}|{n}": m for slug, fx in fam_shapes.items() for n, (m, _) in fx.items() if m is not None})
    # the frame Owner's repairs refer to is the shape BEFORE any repair (repairs are re-applied cumulatively by 956)
    np.savez_compressed(K.WORK / "prerepair_shapes.npz", **{k: v for k, v in prerepair.items() if v is not None})
    print(json.dumps(report["metrics"]), {s: (v["n_own"], v["n_fallback"]) for s, v in report["families"].items()})


def workshop_variant(src, dst, fam):
    """the dashboard copy: also carries the round-22 cluster glyphs at U+E000..U+E077 (the automatic-transcription layer)."""
    from fontTools.ttLib import TTFont
    E.build_workshop_font(src, dst)
    f = TTFont(str(dst))
    for rec in list(f["name"].names):
        if rec.nameID in (1, 3, 4, 6, 16):
            f["name"].removeNames(nameID=rec.nameID)
    f["name"].setName(fam + " Dashboard", 1, 3, 1, 0x409)
    f["name"].setName(fam + " Dashboard Regular", 4, 3, 1, 0x409)
    f["name"].setName(fam.replace(" ", "") + "Dashboard-Regular", 6, 3, 1, 0x409)
    f["name"].setName(f"{fam.replace(' ', '')}Dashboard;{VERSION}", 3, 3, 1, 0x409)
    f.save(str(dst))


SVG_W = 1600


def raster_outline(cs, fr):
    """the vector outline drawn back onto the canvas (even-odd fill of the sampled Bezier contours)."""
    m = np.zeros((CH, CW), np.uint8)
    polys = []
    for st, segs in cs:
        pts, cur = [st], st
        for c1, c2, p in segs:
            for t in np.linspace(0, 1, 8)[1:]:
                a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3
                pts.append((a * cur[0] + b * c1[0] + c * c2[0] + d * p[0], a * cur[1] + b * c1[1] + c * c2[1] + d * p[1]))
            cur = p
        q = np.array([(x / fr.k + CW / 2.0, fr.base - y / fr.k) for x, y in pts])
        polys.append(np.round(q).astype(np.int32))
    for q in polys:
        t = np.zeros_like(m)
        cv2.fillPoly(t, [q], 1)
        m ^= t
    return m > 0


def outline_gaps(plan, cs, shapes, fr):
    """gap detector on the FINAL outline: centre line of the shape (before vectorising) not covered by the outline drawn
    back, and loops lost; glyphs with a gap are listed."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    out = {}
    for g in plan:
        m = shapes[g["name"]][0]
        if m is None:
            continue
        r = raster_outline(cs[g["name"]], fr)
        sk = K.thin(m)
        miss = sk & ~K.dil(r, 2)
        n, lab, st, _ = cv2.connectedComponentsWithStats(K.dil(miss, 1).astype(np.uint8), 8)
        gaps = int(sum(1 for i in range(1, n) if ((lab == i) & miss).sum() >= int(0.1 * XH)))
        hm, hr = _holes95(m), _holes95(r)
        if gaps or hr < hm:
            out[g["name"]] = dict(gaps=gaps, loops_shape=hm, loops_outline=hr)
    return out


def _holes95(m):
    inv = (~m).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(inv, 4)
    H, W = m.shape
    return int(sum(1 for i in range(1, n) if st[i, 4] >= (0.12 * XH) ** 2 and st[i, 0] > 0 and st[i, 1] > 0
                   and st[i, 0] + st[i, 2] < W and st[i, 1] + st[i, 3] < H))


def export_svgs(plan, cs, shapes, slug, metrics, fr):
    asc, desc, win_asc, win_desc = metrics
    top, bot = win_asc, win_desc
    H = top - bot
    d = OUT / "glyphs" / slug
    d.mkdir(parents=True, exist_ok=True)
    items = []
    for g in plan:
        c = cs[g["name"]]
        if shapes[g["name"]][0] is None:          # placeholder: centre it
            x0, _, x1, _ = cbox(c)
            c = [((s[0] - (x0 + x1) / 2, s[1]), [tuple((p[0] - (x0 + x1) / 2, p[1]) for p in seg) for seg in segs]) for s, segs in c]
        path = svg_d(c, SVG_W / 2, top)
        fn = f"{g['name']}.svg"
        (d / fn).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SVG_W} {H}" width="{SVG_W // 10}" height="{H // 10}">'
                            f'<title>{g.get("code") or g["name"]}</title><path d="{path}" fill="#000" fill-rule="nonzero"/></svg>')
        src = shapes[g["name"]][1] or "placeholder (untraced)"
        items.append(dict(id=g["name"], name=g.get("code") or g["name"], file=fn, kind=g["kind"],
                          eva=g.get("typed"), codepoint="U+%04X" % g["cps"][0],
                          tags=[g["kind"], ("fallback" if "FALLBACK" in src else "own"), src.split(":")[0][:40]] +
                               ([f"group:{g['alias_group']}"] if g.get("alias_group") else []) + ([g["set"]] if g.get("set") else []),
                          anchors=[dict(name="baseline_centre", x=SVG_W / 2, y=top)], provenance=src,
                          source=f"results95/font_v3/glyphs/{slug}/{fn}"))
    meta = dict(note=f"font v3 glyph SVGs ({slug}). Common frame: viewBox 0 0 {SVG_W} {H}, baseline at y={top}, x-height {F_XH} "
                     f"units, canvas centre at x={SVG_W // 2}; layered SVGs line up.", viewBox=[0, 0, SVG_W, H], baseline_y=top,
                x_height=F_XH, items=items)
    K.dump(d / "index.json", meta)
    K.dump(d / "manifest.json", meta)


def mapping_table(plan, shapes, v3):
    kk = kk_codepoints()
    rows = []
    for g in plan:
        r = dict(glyph=g["name"], kind=g["kind"], eva_input=g.get("typed"), pua=["U+%04X" % c for c in g["cps"]],
                 set=g.get("set") or ("basic" if g["kind"] in ("base", "ligature", "mark") else "alternate" if g["kind"] == "variant" else None),
                 status_v2=g["v2_status"], source_v3=shapes[g["name"]][1] or "placeholder (untraced)",
                 alias_of=g.get("alias_of"), alias_group=g.get("alias_group"), zl_occurrences=g.get("zl_occurrences"), desc=g.get("desc"))
        if g["kind"] == "base":
            r["pua"].append("U+%04X" % (0xE200 + ord(g["name"])))
            if g["name"] in kk.get("letters", {}):
                r["kreativekorp_pua"] = "U+" + kk["letters"][g["name"]][2:].upper()
        if g["kind"] == "mark":
            r["pua"].append("U+E227")
            if "'" in kk.get("letters", {}):
                r["kreativekorp_pua"] = "U+" + kk["letters"]["'"][2:].upper()
        if g["kind"] == "odd" and str(int(g["code"][1:])) in kk.get("at_codes", {}):
            r["kreativekorp_pua"] = "U+" + kk["at_codes"][str(int(g["code"][1:]))][2:].upper()
        alts = [(tag, b) for tag, (_, m) in SS.items() for a, b in m.items() if a == g["name"]]
        if alts:
            r["alternates"] = {tag: b for tag, b in alts}
        rows.append(r)
    K.dump(OUT / "mapping.json", dict(
        note="Every glyph of font v3: EVA input (typed; ligatures form automatically through rlig/liga), Private Use Area code points "
             "(base letters U+E200+ASCII, ligatures U+E301-E306, ZL odd glyph @nnn at U+E400+nnn, variants U+E500-E50B), and the "
             "Kreative Korp 'Voynich Unicode' plane-15 code point where one exists (secondary cmap entry, for interoperability; "
             "numbers from github.com/kreativekorp/voynich-unicode Mappings/EVA.TXT, 2019-06-20; no outlines used).",
        glyphs=rows))


if __name__ == "__main__":
    for s in sys.argv[1:] or ["spacing", "build"]:
        globals()["stage_" + s]()
