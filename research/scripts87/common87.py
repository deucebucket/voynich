#!/usr/bin/env python3
"""Round 87 shared code (prereg scripts87/PREREG87_INK_EXTENT.md).

Final-glyph ink extent (body vs tail from the column profile of the ink mask), the line table for
the round-73 image room gradient re-measured on ink, tail planting for the controls.  Statistics
(thirds, within-page permutation null, page fixed-effect odds ratio, page bootstrap, Holm) are
round 73's, imported unchanged from scripts73/common73.py.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, pickle, pathlib, collections
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE / "scripts73"))
import common73 as M  # noqa: E402

RES = BASE / "results87"
RES.mkdir(exist_ok=True)
THETA = 1.5           # body = columns whose ink count is >= THETA * stroke width sw (preregistered)
THETAS = (1.25, 1.5, 2.0)
WMIN, WMAX = 0.4, 3.0  # quality filter: box width / x-height of the final glyph
G_UNITS = ("m", "g")


def jdump(obj, path):
    M.jdump(obj, path)


def load_records():
    with open(RES / "final_glyphs.pkl", "rb") as f:
        return pickle.load(f)


# ------------------------------------------------------------------ ink extent
def body_cols(mask, sw, theta=THETA):
    """Number of columns from the left box edge to the right edge of the last 'body' column
    (column ink count >= theta * sw, sw = the line's stroke width).  A mask with no such column
    counts as all body."""
    cs = mask.sum(0)
    idx = np.where(cs >= theta * sw)[0]
    return int(idx[-1] + 1) if len(idx) else int(mask.shape[1])


def extent(rec, mask=None, theta=THETA):
    mask = rec["mask"] if mask is None else mask
    wt = mask.shape[1]
    wb = body_cols(mask, rec["sw"], theta)
    return wt, wb, wt - wb


def plant_tail(mask, t_px, sw):
    """Append a horizontal stroke of t_px columns and ~sw rows to the right edge of the glyph
    at the mean row of its rightmost ink column (a synthetic exit stroke)."""
    t_px = int(round(t_px))
    if t_px <= 0:
        return mask
    rows = np.where(mask[:, -1])[0]
    if len(rows) == 0:
        rows = np.where(mask.any(1))[0]
    r = int(round(rows.mean()))
    th = max(1, int(round(sw)))
    h = mask.shape[0]
    pad_top = max(0, th // 2 - r)
    pad_bot = max(0, r + th - th // 2 - h)
    out = np.zeros((h + pad_top + pad_bot, mask.shape[1] + t_px), bool)
    out[pad_top:pad_top + h, :mask.shape[1]] = mask
    r += pad_top
    out[r - th // 2:r - th // 2 + th, mask.shape[1]:] = True
    return out


# ------------------------------------------------------------------ line table
def line_ends():
    """x1 of the last round-22 piece of every mapped line (page pixels), for the page edge E."""
    f = RES / "line_last_piece_x1.json"
    if f.exists():
        return json.load(open(f))
    import importlib.util
    sp = importlib.util.spec_from_file_location("m81", BASE / "scripts81" / "811_ink_gaps.py")
    m81 = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m81)
    lines, _ = m81.voynich_lines()
    out = {l["key"][1]: float(max(b[2] for _, b in l["pieces"])) for l in lines if l["pieces"]}
    json.dump(out, open(f, "w"))
    return out


def line_table():
    """Round-73 H1 population (boxed eligible lines, indent <= 3) joined to the line-final glyph
    record.  One dict per line that has an ink record; fields as round 47 `image_lines` plus
    the ink record `rec`."""
    recs73, _ = M.image_recs()
    recs = load_records()
    fin = {}
    for r in recs:
        if r["line_final"] and r["piece_is_last"]:
            fin[r["ln"]] = r
    out = []
    for x in recs73:
        r = fin.get(x["ln"])
        d = dict(x)
        d["rec"] = r
        out.append(d)
    return out, recs73


def gap_variants(lines, allrecs73, theta=THETA, masks=None):
    """Arrays over `lines` (all carry rec).  E = 90th percentile over the page's round-73 lines
    of the last piece's x1 (all boxed eligible lines, not only those with an ink record).
    raw = gap to last ink, body = gap to the right edge of the glyph body (tail excluded),
    left = gap to the left edge of the final glyph box, in glyph widths w of the line.
    masks: optional replacement masks (planted tails), same order as lines.
    E_S = same percentile over `lines` only (sensitivity)."""
    le = line_ends()
    byp = collections.defaultdict(list)
    for x in allrecs73:
        if x["ln"] in le:
            byp[x["pg"]].append(le[x["ln"]])
    Epg = {p: float(np.percentile(v, 90)) for p, v in byp.items()}
    pages = np.array([x["pg"] for x in lines])
    x0 = np.array([x["rec"]["box"][0] for x in lines], float)
    wt = np.zeros(len(lines))
    wb = np.zeros(len(lines))
    for i, x in enumerate(lines):
        m = x["rec"]["mask"] if masks is None else masks[i]
        a, b, _ = extent(x["rec"], m, theta)
        wt[i], wb[i] = a, b
    x1 = x0 + wt
    xb = x0 + wb
    w = np.array([x["w"] for x in lines], float)
    E = np.array([Epg.get(p, np.nan) for p in pages])
    ES = np.zeros(len(lines))
    for p in np.unique(pages):
        s_ = pages == p
        ES[s_] = np.percentile(x1[s_], 90)
    return dict(
        raw=np.maximum(0.0, E - x1) / w,
        body=np.maximum(0.0, E - xb) / w,
        left=np.maximum(0.0, E - x0) / w,
        raw_ES=np.maximum(0.0, ES - x1) / w,
        body_ES=np.maximum(0.0, ES - xb) / w,
        tail_w=(wt - wb) / w, x1=x1, xb=xb, E=E, x0=x0, w=w)
