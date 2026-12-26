#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""v2 single-crop glyphs: ink from the adjacent lines (issue #181, 'foreign strokes' audit, Owner's report on @165 and f4r).
A tail / descender of the glyph on the line above (or a stem from below) can run into a glyph's box and be traced as part of it.
Method: all 41 image-box single-crop glyphs are put on one contact sheet (page crop +-40 px, box red, own strict ink outlined green;
`sheet`, results30/canon/foreign_strokes_audit.png) and judged by eye.  An automatic Hough screen was tried and dropped: on every
glyph it fired on neighbouring letters (32 of 41 flagged, then 18 of 41 with the far end required to land on another line's glyph;
checked on the sheet, mostly false).  The reference cases are measured (stroke width / darkness along the stroke, continuity at
several thresholds).
Usage: python3 tools/glyphs/v2_foreign.py sheet|audit|ba
Writes results30/canon/foreign_strokes_audit.{json,png}, foreign_strokes_before_after.png.
"""
import json, sys, io, subprocess
from pathlib import Path
import numpy as np, cv2
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from glyphs import eva_font as E, v2_clipfix as F, imageprep  # noqa: E402
CANON = F.CANON
SUSPECT_BY_EYE = {"at137", "at145", "at162", "at180"}          # own ink reaches into the next / previous line: ambiguous, not fixed
NEIGHBOUR_INK = {"at131", "at161", "at162", "at176", "at200"}   # same-line neighbour letters kept in the box (not an interline stroke)


def stage_sheet():
    its = {i["id"]: i for i in F.single_items()}
    tiles = []
    for k, it in sorted(its.items()):
        ds = F.descriptor(it)
        if ds["kind"] != "image":
            continue
        x0, y0, x1, y1 = ds["box"]; B = 40
        g, d, ink, thr = F.ink_big(ds, B)
        rel = (B, B, B + x1 - x0, B + y1 - y0)
        own = F.own_components(ink, rel, B)
        im = cv2.resize(cv2.cvtColor(np.clip(g, 0, 255).astype(np.uint8), cv2.COLOR_GRAY2BGR), None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
        cs, _ = cv2.findContours(cv2.resize(own.astype(np.uint8), None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(im, cs, -1, (0, 170, 0), 1)
        cv2.rectangle(im, (rel[0] * 3, rel[1] * 3), (rel[2] * 3, rel[3] * 3), (0, 0, 255), 1)
        cv2.putText(im, k, (4, 18), cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 0, 200), 2)
        if k in SUSPECT_BY_EYE or k == "at165":
            cv2.rectangle(im, (0, 0), (im.shape[1] - 1, im.shape[0] - 1), (255, 0, 255), 4)
        elif k in NEIGHBOUR_INK:
            cv2.rectangle(im, (0, 0), (im.shape[1] - 1, im.shape[0] - 1), (0, 160, 255), 4)
        tiles.append(im)
    H = max(t.shape[0] for t in tiles); W = max(t.shape[1] for t in tiles); cols = 7
    pad = lambda t: np.pad(t, ((0, H - t.shape[0]), (0, W - t.shape[1]), (0, 0)), constant_values=255)
    rows = [np.hstack([pad(t) for t in tiles[i:i + cols]] + [np.full((H, W, 3), 255, np.uint8)] * (cols - len(tiles[i:i + cols]))) for i in range(0, len(tiles), cols)]
    cv2.imwrite(str(CANON / "foreign_strokes_audit.png"), np.vstack(rows)); print("sheet", len(tiles))


def stage_audit():
    out = dict(
        method="contact sheet of all 41 image-box single-crop v2 glyphs judged by eye (foreign_strokes_audit.png: magenta frame = foreign-stroke case / "
               "suspect, orange = same-line neighbour ink in the box); the Hough screen was dropped as unreliable",
        n_scanned=41,
        reference_cases=[
            dict(name="f54r.11 cho@165", glyph="@165", status="foreign stroke, FIXED",
                 above="ZL line 10 `...okol.oky<->ytchor...`: last glyph before the drawing gap, the y of 'oky'",
                 evidence=dict(continuity="one connected component with the y above at threshold 12 (strict 20: a ~4 px faint gap near y 2695); straight, collinear with the y's right stroke",
                               geometry="~75 px, 44 deg from vertical, from the y loop (~1346,2680) to a pen-landing blob (apex ~1308,2727), then a down-right flick (the lower arm of the '<')",
                               width_darkness="diagonal 4.6 px / 61; glyph's own strokes 3.8 px / 36-44; line-10 y 5.5 px / 51 (7.4 px / 62 on its loop)",
                               verdict="the diagonal and the '<' (both arms) belong to the glyph above; the glyph's own small left curl and base bar are kept"),
                 action="erased along the stroke (v2_clipfix.AT165_FOREIGN); v2 svg / font / index regenerated"),
            dict(name="f4r.11 word 1 `qotchoiin`, the two-legged gallows (EVA t), under f4r.10 `odal`", glyph="t (v2 master)", status="foreign stroke, no glyph change",
                 above="ZL f4r:10 `odal.shor...`: the last glyph of `odal` (the 'e'-like l); Owner's screenshot, page crop 0009-f4r.jpg x 600-640, y 1330-1380",
                 evidence=dict(continuity="at threshold 20 the 'e' glyph and its tail form one component down to y ~1376 and stop at the gallows' right loop (the gallows is a separate component); joined at 15",
                               width_darkness="tail 3.8 px / 28; gallows leg 5.7 px / 28; e loop 4.6 px / 39"),
                 transcriptions="every transcription reads that gallows as an ordinary t / bench-less gallows: ZL `qotchoiin`, RF1b `qotchoiin`, FG `4OHTOM`, CD `4OPSOM`, GC/v101 `4ok1om`/`4ok1om` (k = GC's t); none treats it as a variant",
                 glyph_crops="v2 `t` is a registered median of the best 50 of 294 crops (exemplar f22v), v2 `k` the same of 291; one crop with an extra stroke cannot enter a median; per-crop ids are not stored, so f4r.11 membership cannot be listed; no v2 glyph uses an f4r.11 crop as its single exemplar (@163 is f4r.2)"),
        ],
        suspects_by_eye=dict(
            note="own ink reaches into the next / previous line, but the stroke is probably the glyph's own (q-type or tall staff); ambiguous, left unchanged",
            glyphs=sorted(SUSPECT_BY_EYE)),
        same_line_neighbour_ink=dict(note="the box holds same-line neighbour letters (already noted in recrop_log for most); not an interline stroke, left unchanged",
                                     glyphs=sorted(NEIGHBOUR_INK)),
        clear_foreign_fixed=["at165"], clear_foreign_not_found_elsewhere=True)
    (CANON / "foreign_strokes_audit.json").write_text(json.dumps(out, indent=1)); print("audit written")


def stage_ba():
    its = {i["id"]: i for i in F.single_items()}; it = its["at165"]; ds = F.descriptor(it)
    old = np.load(io.BytesIO(subprocess.check_output(["git", "-C", str(E.BASE), "show", "origin/main:results30/canon/v2_shapes.npz"])))["@165"]
    new = np.load(CANON / "v2_shapes.npz")["@165"]
    foot = dict(F.OVR["at165"], erase=[[1216, 2830, 1500, 2960], [1216, 2750, 1316, 2960], [1352, 2760, 1500, 2960], [1216, 2608, 1500, 2697]], margin=(16, 16, 16, 60))
    cf, _, _ = F.recrop(it, ds, foot)
    def crop(img, x0, y0, x1, y1, sc, marks=()):
        g = imageprep.load_gray(E.SRC / img, crop=(x0, y0, x1, y1)).astype(np.uint8)
        im = cv2.resize(cv2.cvtColor(g, cv2.COLOR_GRAY2BGR), None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC)
        for (xa, ya, xb, yb, w) in marks:
            cv2.line(im, (int((xa - x0) * sc), int((ya - y0) * sc)), (int((xb - x0) * sc), int((yb - y0) * sc)), (255, 0, 255), 1)
        return im
    def shp(m):
        return cv2.resize(cv2.cvtColor(255 - (np.clip(m, 0, 1) * 255).astype(np.uint8)[40:230, 60:220], cv2.COLOR_GRAY2BGR), (170, 200))
    a = crop("0107-f54r.jpg", 1270, 2640, 1400, 2830, 3.2, [(*s,) for s in F.AT165_FOREIGN])
    b = crop("0107-f54r.jpg", 1270, 2640, 1400, 2830, 3.2)
    H = a.shape[0]
    row1 = np.full((H + 30, a.shape[1] * 2 + 170 * 3 + 40, 3), 255, np.uint8)
    row1[:H, :a.shape[1]] = b; row1[:H, a.shape[1]:2 * a.shape[1]] = a
    x = 2 * a.shape[1] + 10
    for m in (old, new, cf):
        row1[:200, x:x + 170] = shp(m); x += 180
    cv2.putText(row1, "@165 f54r.11: page | foreign stroke marked | old v2 | new v2 (head+stem) | foot candidate (exploratory)", (4, H + 22), cv2.FONT_HERSHEY_SIMPLEX, .5, (0, 0, 200), 1)
    c4 = crop("0009-f4r.jpg", 540, 1290, 700, 1440, 4.0, [(630, 1334, 604, 1378, 1)])
    row2 = np.full((c4.shape[0] + 30, row1.shape[1], 3), 255, np.uint8); row2[:c4.shape[0], :c4.shape[1]] = c4
    cv2.putText(row2, "f4r.11 two-legged gallows (EVA t), tail (magenta) from the last glyph of f4r.10 `odal`; no glyph change", (4, c4.shape[0] + 22), cv2.FONT_HERSHEY_SIMPLEX, .5, (0, 0, 200), 1)
    cv2.imwrite(str(CANON / "foreign_strokes_before_after.png"), np.vstack([row1, row2])); print("ba written")


if __name__ == "__main__":
    globals()["stage_" + sys.argv[1]]()
