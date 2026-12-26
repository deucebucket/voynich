#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 95 / font v3, step 6: apply Owner's hand repairs from the workshop Rate glyphs screen.

Owner (verbatim, via the coordinator): [project hypothesis, see Research Questions in the ledger]

Repairs are workshop records (collection 'font_repair', keyed by candidate key + version), read from
GET REPAIRS_PATH.  Each holds added and erased vector paths in the candidate's glyph coordinates (the SVG frame of
results95/font_v3/glyphs/<family>/<glyph>.svg: x 0..1600 with the canvas centre at 800, y down with the baseline at
the frame's baseline_y), an optional raster PNG, a note and the author.
  apply   for every repair of the CURRENT version of a candidate: the glyph's final mask (results95/work/final_shapes.npz)
          UNION the added paths stroked at the font's pen width (an added path given as closed + filled is filled),
          MINUS the erased paths (stroked at their own width, or 1.5 x pen width; filled when closed + filled).
          Completeness check against the real crops (registered best crops of the glyph): a repair whose added ink has a
          mean exact crop support below 35% (most crops have no ink there) is flagged 'adds ink the crops do not show' in
          repairs.json and the build report, and is APPLIED anyway (his eye wins).  Erasing a stroke that at least 70%
          of the crops share is flagged the same way.  Repaired masks -> results95/work/repaired_shapes.npz, which
          scripts95/952_build_fonts.py uses in place of the glyph (then the same vectoriser and outline style).
          Raw pixel edits on the working raster (pixels_added / pixels_erased, data:image/png over the same SVG frame) are
          applied as pixels; the new ink is then closed (morphological close, disk of the pen width, only around the
          edit) so it blends into the stroke, and 952 re-traces the whole outline with the font's own smoothing (the UI's
          smoothed preview is not used).  Seam check: the re-traced outline's turning angles inside the edited zone vs the
          glyph's own (kink / notch flagged); before | after | diff image per repair (results95/font_v3/repairs/, and as a
          PNG in the re-published candidate's provenance for the re-rating card).
  publish after 952 build: the repaired candidates are re-published with version + 1 and provenance 'repaired by hand
          (Owner)', for re-rating.
Usage: python3 scripts95/956_repairs.py apply ; python3 scripts95/952_build_fonts.py build ; python3 scripts95/956_repairs.py publish
"""
import base64
import json
import os
import re
import sys
import urllib.parse
from pathlib import Path

import numpy as np
import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common95 as K  # noqa: E402
from common95 import XH, CH, CW  # noqa: E402

import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("vp955", Path(__file__).resolve().parent / "955_vote_pack.py")
VP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(VP)

REPAIRS_PATH = "/api/manuscripts/voynich/font-repairs"
OUT = K.OUT
SVG_W = 1600


def frame():
    br = json.loads((OUT / "build_report.json").read_text())
    return br["frame"]["base_row"] + 1.0, br["frame"]["units_per_px"], br["metrics"]["win_ascent"], br["pen_global_px"]


def svg_to_px(x, y, base, k, top):
    """glyph SVG frame -> canvas px (inverse of 952: x_svg = 800 + (x_px - CW/2) k ; y_svg = top - (base - y_px) k)."""
    return CW / 2.0 + (x - SVG_W / 2) / k, base - (top - y) / k


_TOK = re.compile(r"[MmLlHhVvCcSsQqTtZz]|-?\d*\.?\d+(?:[eE][-+]?\d+)?")


def path_points(d, n_curve=16):
    """minimal SVG path flattener (M L H V C S Q T Z, absolute and relative) -> list of polylines [(x, y), ...], closed flag."""
    toks = _TOK.findall(d or "")
    i, cmd = 0, None
    cur, start, out, poly, closed = (0.0, 0.0), (0.0, 0.0), [], [], []
    last_c = None

    def num():
        nonlocal i
        v = float(toks[i])
        i += 1
        return v
    while i < len(toks):
        if re.fullmatch(r"[A-Za-z]", toks[i]):
            cmd = toks[i]
            i += 1
            if cmd in "Zz":
                if poly:
                    poly.append(start)
                    out.append(poly)
                    closed.append(True)
                poly, cur = [], start
                continue
        rel = cmd.islower()
        c = cmd.upper()
        ox, oy = cur if rel else (0.0, 0.0)
        if c == "M":
            if poly:
                out.append(poly)
                closed.append(False)
            cur = (ox + num(), oy + num())
            start, poly = cur, [cur]
            cmd = "l" if rel else "L"
        elif c == "L":
            cur = (ox + num(), oy + num())
            poly.append(cur)
        elif c == "H":
            cur = ((ox if rel else 0) + num(), cur[1])
            poly.append(cur)
        elif c == "V":
            cur = (cur[0], (oy if rel else 0) + num())
            poly.append(cur)
        elif c in "CSQT":
            if c == "C":
                p1 = (ox + num(), oy + num())
                p2 = (ox + num(), oy + num())
            elif c == "S":
                p1 = (2 * cur[0] - last_c[0], 2 * cur[1] - last_c[1]) if last_c else cur
                p2 = (ox + num(), oy + num())
            elif c == "Q":
                q = (ox + num(), oy + num())
                p1 = (cur[0] + 2 / 3 * (q[0] - cur[0]), cur[1] + 2 / 3 * (q[1] - cur[1]))
                p2 = None
            else:
                q = (2 * cur[0] - last_c[0], 2 * cur[1] - last_c[1]) if last_c else cur
                p1, p2 = cur, None
            p3 = (ox + num(), oy + num())
            if c in "QT":
                p2 = (p3[0] + 2 / 3 * (q[0] - p3[0]), p3[1] + 2 / 3 * (q[1] - p3[1]))
            for t in np.linspace(0, 1, n_curve)[1:]:
                a = (1 - t) ** 3
                b, cc, dd = 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3
                poly.append((a * cur[0] + b * p1[0] + cc * p2[0] + dd * p3[0], a * cur[1] + b * p1[1] + cc * p2[1] + dd * p3[1]))
            last_c = p2 if c in "CS" else q
            cur = p3
            continue
        else:
            i += 1
        last_c = None
    if poly:
        out.append(poly)
        closed.append(False)
    return list(zip(out, closed))


def _items(rec_list, *names):
    for n in names:
        if rec_list.get(n):
            return rec_list[n]
    return []


def draw_paths(paths, base, k, top, width_px, shape=(CH, CW)):
    m = np.zeros(shape, np.uint8)
    for p in paths:
        d = p.get("d") if isinstance(p, dict) else p
        w = (p.get("width") or p.get("stroke_width")) if isinstance(p, dict) else None
        fill = bool(p.get("fill")) if isinstance(p, dict) else False
        wpx = max(1, int(round((float(w) / k) if w else width_px)))
        for poly, closed in path_points(d):
            pts = np.array([svg_to_px(x, y, base, k, top) for x, y in poly], np.float32)
            if len(pts) == 0:
                continue
            ip = np.round(pts).astype(np.int32).reshape(-1, 1, 2)
            if fill and closed and len(pts) >= 3:
                cv2.fillPoly(m, [ip], 1)
            if len(pts) == 1:
                cv2.circle(m, tuple(ip[0, 0]), wpx // 2, 1, -1)
            else:
                cv2.polylines(m, [ip], closed and fill, 1, thickness=wpx, lineType=cv2.LINE_8)
    return m > 0


def raster_px(url, top, bot, base, k):
    """a raw pixel edit (data:image/png, the glyph's working raster = the SVG frame 0..1600 x 0..(top-bot) scaled to the PNG
    size; ink = dark or opaque pixels) -> bool mask on the canvas."""
    if not url or not str(url).startswith("data:image/png;base64,"):
        return np.zeros((CH, CW), bool)
    buf = np.frombuffer(base64.b64decode(url.split(",", 1)[1]), np.uint8)
    im = cv2.imdecode(buf, cv2.IMREAD_UNCHANGED)
    if im is None:
        return np.zeros((CH, CW), bool)
    if im.ndim == 3 and im.shape[2] == 4:
        ink = im[:, :, 3] > 127
    else:
        g = im if im.ndim == 2 else cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        ink = g < 128
    H = top - bot
    sx, sy = SVG_W / ink.shape[1], H / ink.shape[0]
    # canvas px -> svg -> raster px, sampled for every canvas pixel
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    xs = ((xx - CW / 2.0) * k + SVG_W / 2) / sx
    ys = (top - (base - yy) * k) / sy
    return cv2.remap(ink.astype(np.uint8), xs, ys, cv2.INTER_NEAREST, borderValue=0) > 0


def close_local(m, edit, pen):
    """morphological close sized to the stroke width, only around the edit (the rest of the glyph is not touched)."""
    if not edit.any():
        return m
    r = max(1, int(round(pen / 2)))
    closed = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, K.disk(r)) > 0
    zone = K.dil(edit, pen)
    return np.where(zone, closed, m)


def seam_check(before, after, fr_args):
    """re-trace the repaired glyph exactly as 952 does and compare the turning angle at the polygon vertices of the
    outline inside the edited zone with the rest of the glyph: a notch or kink at the seam shows as an angle far above
    the glyph's own. Catmull-Rom joins are tangent-continuous by construction; this checks the shape the curve follows."""
    zone = K.dil(before ^ after, 3)
    angs_in, angs_out = [], []
    cs, _ = cv2.findContours(cv2.resize(cv2.GaussianBlur(after.astype(np.float32), (0, 0), 0.9), None, fx=4, fy=4) .__ge__(0.5).astype(np.uint8),
                             cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    for c in cs:
        if len(c) < 20:
            continue
        p = c[:, 0, :].astype(np.float32)
        simp = cv2.approxPolyDP(p.reshape(-1, 1, 2), 1.4, True)[:, 0, :].astype(np.float64)
        n = len(simp)
        for i in range(n):
            a, b, cc = simp[i - 1], simp[i], simp[(i + 1) % n]
            v1, v2 = b - a, cc - b
            den = np.linalg.norm(v1) * np.linalg.norm(v2)
            if den == 0:
                continue
            ang = float(np.degrees(np.arccos(np.clip(np.dot(v1, v2) / den, -1, 1))))
            x, y = int(b[0] / 4), int(b[1] / 4)
            (angs_in if 0 <= y < CH and 0 <= x < CW and zone[y, x] else angs_out).append(ang)
    if not angs_in:
        return dict(seam_vertices=0, ok=True)
    ref = float(np.percentile(angs_out, 95)) if angs_out else 45.0
    mx = float(max(angs_in))
    return dict(seam_vertices=len(angs_in), seam_max_turn_deg=round(mx, 1), glyph_p95_turn_deg=round(ref, 1),
                ok=bool(mx <= max(60.0, 1.5 * ref)))


def ba_image(before, after, path):
    """before | after | diff (green = added, red = erased) for the re-rating card and the build log."""
    def crop(m):
        return m
    both = before | after
    ys, xs = np.nonzero(both)
    y0, y1, x0, x1 = max(0, ys.min() - 8), ys.max() + 9, max(0, xs.min() - 8), xs.max() + 9
    b, a = before[y0:y1, x0:x1], after[y0:y1, x0:x1]
    g = lambda m: np.dstack([255 - m * 255] * 3).astype(np.uint8)  # noqa: E731
    diff = g(b & a)
    diff[a & ~b] = (40, 170, 40)
    diff[b & ~a] = (40, 40, 220)
    sep = np.full((b.shape[0], 4, 3), 180, np.uint8)
    im = np.hstack([g(b), sep, g(a), sep, diff])
    im = cv2.resize(im, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST)
    path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(path), im)
    ok, buf = cv2.imencode(".png", im)
    small = im[::3, ::3]                           # the workshop caps provenance at 16 KB: a 1:1 copy for the card
    ok, sb = cv2.imencode(".png", small, [cv2.IMWRITE_PNG_COMPRESSION, 9])
    s_url = "data:image/png;base64," + base64.b64encode(sb.tobytes()).decode()
    return ("data:image/png;base64," + base64.b64encode(buf.tobytes()).decode(), s_url if len(s_url) < 12000 else None)


def support(glyph, mask_shape):
    """share of the glyph's registered best crops with ink within 3 px, placed on the final mask by best shift."""
    p = K.WORK / "masters" / f"{glyph}.npz"
    if not p.exists():
        return None
    z = np.load(p)
    if "top_reg" not in z.files or not len(z["top_reg"]):
        return None
    return np.mean([K.dil(m, 3) for m in z["top_reg"]], 0), z["M"], np.mean([m for m in z["top_reg"]], 0)


def stage_apply():
    try:
        recs = VP._req("GET", REPAIRS_PATH) or []
    except Exception as ex:
        print("apply: repairs not readable:", ex)
        recs = []
    pack = {c["key"]: c for c in json.loads((OUT / "vote_pack.json").read_text())["candidates"]}
    fp = K.WORK / "prerepair_shapes.npz"
    fs = np.load(fp if fp.exists() else K.WORK / "final_shapes.npz")
    base, k, top, pen = frame()
    bot = json.loads((OUT / "build_report.json").read_text())["metrics"]["win_descent"]
    shapes, log = {}, []
    prev = OUT / "repairs.json"
    # every repair is re-applied on each run, oldest version first, on top of the freshly built shape: a glyph repaired
    # at version 1 and again at version 2 carries both repairs
    def _order(r):
        d = r.get("data") or r
        v = str(d.get("version") or "0")
        return (d.get("target") or "", int(v) if v.isdigit() else 0, r.get("ts_ms") or 0)
    for r in sorted(recs, key=_order):
        d = r.get("data") or r
        target = d.get("target") or d.get("candidate") or (r.get("key") or "").rsplit("@", 1)[0]
        ver = str(d.get("version") or "")
        c = pack.get(target)
        if c is None or (ver and ver.isdigit() and int(ver) > int(c["version"])):
            log.append(dict(target=target, version=ver, applied=False, why="not a published version of a candidate"))
            continue
        rb = [h for h in VP.rebuilds().get(target, [])]
        if rb and ver.isdigit() and int(ver) <= max(int(h["from_version"]) for h in rb):
            log.append(dict(target=target, version=ver, applied=False, why="the glyph was rebuilt after this repair (a -1 vote)"))
            continue
        c = dict(c, version=ver or c["version"])
        key = f"{c['family']}|{c['glyph']}"
        if key not in fs.files:
            log.append(dict(target=target, applied=False, why="glyph has no traced shape"))
            continue
        m0 = shapes.get(key, fs[key]).astype(bool)
        add = draw_paths(_items(d, "added", "add", "paths_added"), base, k, top, pen)
        era = draw_paths(_items(d, "erased", "erase", "paths_erased"), base, k, top, 1.5 * pen)
        # raw pixel edits on the working raster (the UI's smoothed preview is not used: the font's own smoothing is)
        add |= raster_px(d.get("pixels_added") or d.get("raster_added") or d.get("png_added"), top, bot, base, k)
        era |= raster_px(d.get("pixels_erased") or d.get("raster_erased") or d.get("png_erased"), top, bot, base, k)
        m = (m0 | add) & ~era
        m = close_local(m, add, pen) & ~era          # blend the new ink into the stroke at the glyph's pen width
        flags = []
        crop_support_added = None
        sup = support(c["glyph"], m.shape)
        new_ink = add & ~m0
        if sup is not None:
            D, M, D0 = sup
            dx, dy, _ = K.best_shift(cv2.GaussianBlur(m0.astype(np.float32), (0, 0), 2), cv2.GaussianBlur(M.astype(np.float32), (0, 0), 2), sh=40)
            Ds = K.shift_img(D, dx, dy)
            D0s = K.shift_img(D0, dx, dy)            # exact (undilated) ink share: a filled counter is not 'near' ink
            new_ink = (m & ~m0)
            if new_ink.any():
                sup_added = float(D0s[new_ink].mean())
                crop_support_added = round(sup_added, 3)
                if sup_added < 0.35:
                    flags.append(f"adds ink the crops do not show (mean crop support of the added ink {sup_added:.0%}; "
                                 f"most of the best crops have no ink there)")
            gone = m0 & era
            if gone.any():
                req = K.thin(Ds >= 0.7)
                lost = int((req & gone).sum())
                if lost >= 0.15 * XH:
                    flags.append(f"erases a stroke >= 70% of the crops share ({lost} skeleton px)")
        else:
            flags.append("no crop set for this glyph (v2 / single-crop shape): completeness not checkable")
        seam = seam_check(m0, m, None)
        if not seam["ok"]:
            flags.append(f"outline kink at the seam ({seam['seam_max_turn_deg']} deg vs the glyph's own {seam['glyph_p95_turn_deg']})")
        img, img_small = ba_image(m0, m, OUT / "repairs" / f"{c['family']}__{c['glyph']}_v{c['version']}.png")
        shapes[key] = m
        log.append(dict(target=target, family=c["family"], glyph=c["glyph"], version=c["version"], applied=True, seam=seam,
                        before_after_diff=f"results95/font_v3/repairs/{c['family']}__{c['glyph']}_v{c['version']}.png",
                        before_after_diff_png=img, before_after_diff_small=img_small,
                        added_px=int(new_ink.sum()), crop_support_added=crop_support_added, erased_px=int((m0 & era).sum()), flags=flags, note=d.get("note"),
                        author=r.get("author") or d.get("author"), repaired_by="repaired by hand (Owner)"))
    if shapes:
        np.savez_compressed(K.WORK / "repaired_shapes.npz", **shapes)
    elif (K.WORK / "repaired_shapes.npz").exists() and not recs:
        pass                                       # keep earlier repairs when the API is unreachable
    K.dump(prev, dict(note="Owner's hand repairs from the workshop Rate glyphs screen, applied by scripts95/956_repairs.py; "
                           "a flag means the repair adds or removes ink against the real crops (applied anyway: his eye wins)",
                      route=REPAIRS_PATH, repairs=log))
    print("apply:", sum(1 for x in log if x["applied"]), "applied,", sum(1 for x in log if x.get("flags")), "flagged,",
          sum(1 for x in log if not x["applied"]), "skipped")


def stage_publish():
    """repaired candidates go out with the rest of the pack: 955 pack reads repairs.json (version + 1, provenance
    'repaired by hand (Owner)', flags, a small before/after/diff image) and publishes every candidate."""
    VP.stage_pack()
    VP.stage_publish()


if __name__ == "__main__":
    for s in sys.argv[1:] or ["apply"]:
        globals()["stage_" + s]()
