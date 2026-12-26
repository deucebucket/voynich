"""STATUS: NOT VALIDATED, do not quote its rates. A by-eye check of 24 flagged closings (2026-11-22) found most of
them in gutters, binding edges, drawings or paint: the line x-extents of the line map can run over non-text ink.
Needed before use: limit tracking to the transcribed text extent (e.g. round-22 glyph boxes) and an eye-checked
precision >= 0.8.

Descriptive census: how often is a text line written low (or high) into the neighbouring line's band?

python3 -m tools.stroketrace.v2.drift --map data96v2/line_zl/line_zl_map.v1.json --traces results96/stroketrace
       --zl ledger/sources/voynich_nu_transliterations/ZL3b-n.txt --meta data/eva_lines.jsonl --out results96v2/drift

For every "ok" line of the line<->ZL map (rows from the traced ink, identified by OCR signature):
1. x-height ink only: centreline points of traced strokes whose vertical extent is < 0.45 pitch and length <= 2.5
   pitch, in the map's deskewed frame.
2. Tracking: windows 0.8 pitch wide every 0.4 pitch along [x0, x1]. Start at the window with most points within
   +-0.3 pitch of the row centre cy; walk left and right; in each window the centre is the median y' of the
   points within +-0.3 pitch of the previous centre (>= 6 points), else carried over (a gap). The step limit keeps
   the track on its own line: the neighbouring row is a full pitch away.
3. Neighbour-relative, so whole-line slant does not count: for each pair of adjacent lines (consecutive ZL numbers,
   rows < 1.6 pitch apart) the local spacing s(x) = centre_{n+1}(x) - centre_n(x) is taken on common windows (fixed
   grid, step 0.4 pitch). The pair "closes" where s(x) <= 0.6 x the pair's median spacing in >= 2 consecutive
   windows: the glyph bodies of the two lines come within 0.6 of a line pitch of each other.
4. Who moved: each line's track gets a straight-line fit (slant removed); in the closing windows, line n's residual
   (positive = down) and line n+1's residual (negative = up) are compared. Line n is "written low" if its downward
   residual is >= 0.2 pitch and larger than line n+1's upward one; otherwise line n+1 is "written high" if its upward
   residual is >= 0.2 pitch; otherwise the closing is "shared" (both lines converge, neither bends much).
5. Where: relative position along the moving line of the first closing window (end = last 25 % of its [x0, x1]).
Strata: paragraph-final line (ZL text carries <$>), hand (eva_lines), section, Currier language. Rates with
Wilson 95 % intervals. Descriptive only: no test, no claim about why.
Caveats: rows are found by the profile peak, so a line that runs low over most of its length has its cy there and
counts only the part that departs from it; the census sees glyph bodies, not ascenders/descenders.
"""
import argparse
import collections
import json
import math
import re
from pathlib import Path

import numpy as np

from .eval_synth import wilson


def frame(p, th, ty):
    c, s = math.cos(th), math.sin(th)
    return np.stack([p[:, 0] * c + p[:, 1] * s, -p[:, 0] * s + p[:, 1] * c + ty], 1)


def track(Q, cy, x0, x1, p):
    xs = np.arange(x0, x1 + 1e-6, 0.4 * p)
    if len(xs) < 3:
        return xs, np.full(len(xs), np.nan)
    hw = 0.4 * p
    def pts(x):
        return Q[np.abs(Q[:, 0] - x) <= hw]
    cnt = [int((np.abs(pts(x)[:, 1] - cy) <= 0.3 * p).sum()) for x in xs]
    k0 = int(np.argmax(cnt))
    cen = np.full(len(xs), np.nan)
    for direction in (1, -1):
        c = cy
        rng = range(k0, len(xs)) if direction == 1 else range(k0, -1, -1)
        for k in rng:
            P = pts(xs[k])
            P = P[np.abs(P[:, 1] - c) <= 0.3 * p]
            if len(P) >= 6:
                c = float(np.median(P[:, 1]))
                cen[k] = c
    return xs, (cen - cy) / p


def runs(mask, n=2):
    best, cur, first = 0, 0, None
    for i, m in enumerate(mask):
        cur = cur + 1 if m else 0
        if cur >= n and first is None:
            first = i - n + 1
        best = max(best, cur)
    return best >= n, first


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--map", required=True); ap.add_argument("--traces", required=True); ap.add_argument("--zl", required=True)
    ap.add_argument("--meta", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    mp = json.loads(Path(a.map).read_text())["pages"]
    zl = {}
    for line in open(a.zl, encoding="latin-1"):
        m = re.match(r"<(f[0-9]+[rv][0-9]*)\.(\d+),([^>]*)>\s*(.*)", line.rstrip("\r\n"))
        if m:
            zl[f"{m.group(1)}.{m.group(2)}"] = m.group(4)
    meta = {}
    for l in open(a.meta):
        d = json.loads(l)
        meta[d["line_id"].replace(":", ".")] = (d.get("hand"), d.get("section"), d.get("currier_language"))
    rows = []
    for page, pg in sorted(mp.items()):
        if pg.get("status") != "mapped":
            continue
        tf = Path(a.traces) / "pages" / f"{page}.json"
        if not tf.exists():
            continue
        th, ty = pg["frame"]["theta"], pg["frame"]["ty"]
        lines = sorted(((k, v) for k, v in pg["lines"].items() if v["status"] == "ok"), key=lambda kv: kv[1]["cy"])
        if len(lines) < 2:
            continue
        pitch = float(np.median([v["pitch"] for _, v in lines]))
        P = []
        for st in json.loads(tf.read_text())["strokes"]:
            q = np.asarray(st["pts"], float)
            if len(q) < 2:
                continue
            f = frame(q, th, ty)
            if np.ptp(f[:, 1]) < 0.45 * pitch and st["length"] <= 2.5 * pitch:
                P.append(f)
        if not P:
            continue
        Q = np.concatenate(P)
        gx0 = min(v["x0"] for _, v in lines); gx1 = max(v["x1"] for _, v in lines)
        grid = np.arange(gx0, gx1 + 1e-6, 0.4 * pitch)
        T = {}
        for lid, v in lines:
            xs, d = track(Q, v["cy"], v["x0"], v["x1"], v["pitch"])
            c = np.full(len(grid), np.nan)
            for x, dv in zip(xs, d):
                k = int(round((x - gx0) / (0.4 * pitch)))
                if 0 <= k < len(grid) and np.isfinite(dv):
                    c[k] = v["cy"] + dv * v["pitch"]
            ok = np.isfinite(c)
            res = np.full(len(grid), np.nan)
            if ok.sum() >= 4:
                A = np.polyfit(grid[ok], c[ok], 1)
                res = (c - np.polyval(A, grid)) / v["pitch"]
            T[lid] = (c, res, v)
        flags = {lid: dict(low=False, high=False, low_pos=None, high_pos=None, shared=0) for lid, _ in lines}
        for (la, va), (lb, vb) in zip(lines[:-1], lines[1:]):
            if va["zl_line"] + 1 != vb["zl_line"] or vb["cy"] - va["cy"] > 1.6 * pitch:
                continue
            ca, ra, _ = T[la]; cb, rb, _ = T[lb]
            sp = cb - ca
            both = np.isfinite(sp)
            if both.sum() < 4:
                continue
            med = float(np.median(sp[both]))
            close = both & (sp <= 0.6 * med)
            hit, first = runs(close, 2)
            if not hit:
                continue
            idx = np.nonzero(close)[0]
            down_a = float(np.nanmax(ra[idx])) if np.isfinite(ra[idx]).any() else 0.0
            up_b = float(-np.nanmin(rb[idx])) if np.isfinite(rb[idx]).any() else 0.0
            pos = lambda v: round(float((grid[first] - v["x0"]) / max(v["x1"] - v["x0"], 1)), 3)
            if down_a >= 0.2 and down_a >= up_b:
                flags[la].update(low=True, low_pos=pos(va))
            elif up_b >= 0.2:
                flags[lb].update(high=True, high_pos=pos(vb))
            else:
                flags[la]["shared"] += 1
        for lid, v in lines:
            hand, sec, cur = meta.get(lid, (None, None, None))
            rows.append(dict(line=lid, page=page, hand=hand, section=sec, currier=cur, par_final="<$>" in zl.get(lid, ""),
                             cy=v["cy"], x0=v["x0"], x1=v["x1"], pitch=v["pitch"], theta=th, ty=ty, **flags[lid]))
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / "drift_lines.json").write_text(json.dumps(rows, indent=1))

    def rate(sel, key):
        n = len(sel); k = sum(r[key] for r in sel)
        return dict(n=n, k=k, rate=round(k / n, 4) if n else None, wilson95=wilson(k, n))
    summ = dict(n_lines=len(rows), n_pages=len({r["page"] for r in rows}), shared_closings=sum(r["shared"] for r in rows))
    for key in ("low", "high"):
        s = dict(all=rate(rows, key),
                 paragraph_final=rate([r for r in rows if r["par_final"]], key),
                 not_paragraph_final=rate([r for r in rows if not r["par_final"]], key))
        s["by_hand"] = {h: rate([r for r in rows if str(r["hand"]) == h], key) for h in sorted({str(r["hand"]) for r in rows})}
        s["by_section"] = {h: rate([r for r in rows if r["section"] == h], key) for h in sorted({str(r["section"]) for r in rows if r["section"]})}
        pos = [r[key + "_pos"] for r in rows if r[key]]
        s["where_first_window"] = dict(n=len(pos), start_0_25=sum(p < 0.25 for p in pos), middle=sum(0.25 <= p < 0.75 for p in pos),
                                       end_75_100=sum(p >= 0.75 for p in pos))
        summ[key] = s
    (out / "drift_summary.json").write_text(json.dumps(summ, indent=1, default=float))
    print(json.dumps(summ, indent=1, default=float))


if __name__ == "__main__":
    main()
