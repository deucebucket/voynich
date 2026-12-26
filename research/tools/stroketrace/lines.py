"""Stroke grouping: text lines, glyphs, strokes crossing between lines, and where they come from.

Line geometry is given in a deskewed frame:  x' = x cos t + y sin t,  y' = -x sin t + y cos t + ty
(t = theta, the page tilt; t = 0, ty = 0 for an unrotated frame). A line is
dict(id, cy, pitch, x0, x1): band centre, line spacing, horizontal extent, all in that frame.

Zones relative to a line: core |y' - cy| <= CORE x pitch (the x-height band); band |y' - cy| <= BAND x pitch.

- line of a stroke:   the line holding most of its length (within BAND);
- class:              'text' when >= 60 % of the length lies in some band and the stroke is not
                      longer than LONG x pitch; else 'other' (drawing outline, rule, stain edge...);
- cross:              a text stroke with at least MIN_CORE_PX of its length in the core of two
                      different lines, or a text stroke that crosses the mid-line between two
                      adjacent lines inside an interline-join component (tails that land on an
                      ascender or start at a junction never reach both cores);
- origin (cross):     scored per candidate line L:  share of the stroke's core length that lies in L's
                      core (strokes are chained through junctions by good continuation, so a tail
                      usually carries part of its parent glyph's stroke)
                      + 1 if the stroke end lying in the other line is a free end (a tail tip) and the
                        end in L is not, + 0.5 if the end in the other line is thinner (taper);
                      the higher score wins; confidence from the margin; 'uncertain' below MIN_MARGIN.
- local line centre:  each band's centre is refined from the traced ink (refine_lines): rows curve and
                      drift, and a straight band puts tall letters into the neighbour's core;
- interline join:     a connected ink component (strokes sharing nodes) made only of text strokes
                      (no drawing ink attached) with core length in two adjacent lines; counted once
                      per component per line pair.
"""
import math

import numpy as np

CORE = 0.22
BAND = 0.60
LONG = 9.0
MIN_CORE_PX = 4.0
MIN_MARGIN = 0.35


def to_frame(xy, theta, ty):
    c, s = math.cos(theta), math.sin(theta)
    x, y = xy[:, 0], xy[:, 1]
    return np.stack([x * c + y * s, -x * s + y * c + ty], 1)


def _cy_at(line, x):
    """Line centre at x' (local refinement when present, else the constant cy)."""
    if "rx" in line:
        return np.interp(x, line["rx"], line["ry"])
    return np.full(np.shape(x), line["cy"], float)


def _nearest_line(pts, lines):
    """For each point: (index of nearest line by |y'-cy(x')| among lines whose x-range covers x' +- pitch, distance/pitch)."""
    if not lines:
        return np.full(len(pts), -1), np.full(len(pts), np.inf)
    cy = np.stack([_cy_at(l, pts[:, 0]) for l in lines], 1)
    pi = np.array([l["pitch"] for l in lines])
    x0 = np.array([l["x0"] for l in lines]) - pi
    x1 = np.array([l["x1"] for l in lines]) + pi
    d = np.abs(pts[:, 1:2] - cy) / pi[None, :]
    cover = (pts[:, 0:1] >= x0[None, :]) & (pts[:, 0:1] <= x1[None, :])
    d = np.where(cover, d, np.inf)
    k = np.argmin(d, 1)
    return np.where(np.isfinite(d[np.arange(len(pts)), k]), k, -1), d[np.arange(len(pts)), k]


def _core_len(pts, line):
    return float((np.abs(pts[:, 1] - _cy_at(line, pts[:, 0])) <= CORE * line["pitch"]).sum() *
                 ((pts[:, 0] >= line["x0"] - line["pitch"]) & (pts[:, 0] <= line["x1"] + line["pitch"])).mean())


REFINE_WIN = 150.0      # px: window for the local line centre
REFINE_REACH = 0.4      # pitches: ink within this distance of the given centre is used


def refine_lines(lines, P_list, max_len=None):
    """Local centre of each line from the traced ink: median y' of short-stroke points within
    REFINE_REACH pitch of the given centre, per REFINE_WIN window along x', smoothed; windows with
    too little ink keep the given centre. Shift is capped at 0.35 pitch. Adds rx, ry to each line."""
    if not lines or not P_list:
        return lines
    pts = np.concatenate([P for P in P_list if len(P)], 0) if any(len(P) for P in P_list) else np.zeros((0, 2))
    for l in lines:
        pit = l["pitch"]
        m = (np.abs(pts[:, 1] - l["cy"]) <= REFINE_REACH * pit) & (pts[:, 0] >= l["x0"] - pit) & (pts[:, 0] <= l["x1"] + pit)
        q = pts[m]
        edges = np.arange(l["x0"] - pit, l["x1"] + pit + REFINE_WIN, REFINE_WIN)
        rx, ry = [], []
        for a, b in zip(edges[:-1], edges[1:]):
            w = q[(q[:, 0] >= a) & (q[:, 0] < b)]
            rx.append(0.5 * (a + b))
            ry.append(float(np.median(w[:, 1])) if len(w) >= 40 else np.nan)
        ry = np.array(ry)
        if np.isfinite(ry).sum() == 0:
            continue
        ok = np.isfinite(ry)
        ry = np.interp(rx, np.array(rx)[ok], ry[ok])
        if len(ry) >= 3:
            ry = np.convolve(np.pad(ry, 1, mode="edge"), np.ones(3) / 3, "valid")
        ry = np.clip(ry, l["cy"] - 0.35 * pit, l["cy"] + 0.35 * pit)
        l["rx"], l["ry"] = [float(v) for v in rx], [float(v) for v in ry]
    return lines


def assign(strokes, lines, theta=0.0, ty=0.0, glyphs=None, refine=True):
    """Annotate strokes in place with line / cls / cross / origin / glyph. Returns join list.

    strokes: dicts with 'dense' (N,2 xy, 1 px steps), 'dense_w', 'free_ends', 'comp'.
    glyphs: optional list of dict(id, line, box=(x0, y0, x1, y1)) in the deskewed frame."""
    by_id = {l["id"]: i for i, l in enumerate(lines)}
    gl_by_line = {}
    for g in glyphs or []:
        gl_by_line.setdefault(g["line"], []).append(g)
    for st in strokes:
        st["_P"] = to_frame(np.asarray(st["dense"], np.float64), theta, ty)
    if refine and lines:
        pitch0 = float(np.median([l["pitch"] for l in lines]))
        lines = refine_lines([dict(l) for l in lines], [st["_P"] for st in strokes if st.get("length", 0) <= 3 * pitch0])
    for st in strokes:
        P = st["_P"]
        k, d = _nearest_line(P, lines)
        inb = (k >= 0) & (d <= BAND)
        n = max(len(P), 1)
        share = {}
        for i in np.unique(k[inb]):
            share[int(i)] = float((k[inb] == i).sum()) / n
        main = max(share, key=share.get) if share else None
        pitch = lines[main]["pitch"] if main is not None else (np.median([l["pitch"] for l in lines]) if lines else 70.0)
        is_text = (sum(share.values()) >= 0.6) and (st.get("length", len(P)) <= LONG * pitch)
        st["line"] = lines[main]["id"] if main is not None else None
        st["cls"] = "text" if is_text else "other"
        st["cross"] = False
        st["origin"] = None
        st["origin_conf"] = None
        st["lines_touched"] = []
        if is_text:
            cores = [i for i, l in enumerate(lines) if _core_len(P, l) >= MIN_CORE_PX]
            st["lines_touched"] = [lines[i]["id"] for i in cores]
            if len(cores) >= 2:
                st["cross"] = True
                o, conf, why = attribute(st, P, [lines[i] for i in cores])
                st["origin"], st["origin_conf"], st["origin_why"] = o, conf, why
        # glyph: the glyph box (same line) containing most points
        st["glyph"] = None
        if glyphs and st["line"] is not None:
            best, bn = None, 0
            for g in gl_by_line.get(st["line"], []):
                x0, y0, x1, y1 = g["box"]
                m = int(((P[:, 0] >= x0 - 2) & (P[:, 0] <= x1 + 2) & (P[:, 1] >= y0 - 2) & (P[:, 1] <= y1 + 2)).sum())
                if m > bn:
                    best, bn = g, m
            if best is not None and bn >= 0.3 * len(P):
                st["glyph"] = best["id"]
    joins = interline_joins(strokes, lines)
    for st in strokes:
        st.pop("_P", None)
    return joins


def attribute(st, P, cand_lines):
    """-> (origin line id or 'uncertain', confidence 0..1, reasons)."""
    w = np.asarray(st.get("dense_w", np.ones(len(P))), float)
    free = st.get("free_ends", [False, False])
    k = max(3, len(P) // 8)
    ends = [(0, P[:k], w[1:k + 1] if len(w) > k + 1 else w[:k], free[0]),
            (1, P[-k:], w[-k - 1:-1] if len(w) > k + 1 else w[-k:], free[1])]
    end_line = []
    for _, pts, _, _ in ends:
        cy = pts[:, 1].mean()
        end_line.append(min(range(len(cand_lines)), key=lambda i: abs(cand_lines[i]["cy"] - cy)))
    body = float(np.median(w)) if len(w) else 1.0
    cl = [_core_len(P, L) for L in cand_lines]
    tot = max(sum(cl), 1e-6)
    scores, why = {}, {}
    for i, L in enumerate(cand_lines):
        s = cl[i] / tot
        r = [f"core length share {s:.2f}"]
        others = [e for e, li in zip(ends, end_line) if li != i]
        mine = [e for e, li in zip(ends, end_line) if li == i]
        if others and mine:
            o_free = any(e[3] for e in others)
            m_free = any(e[3] for e in mine)
            if o_free and not m_free:
                s += 1.0; r.append("free tip in other line")
            ow = np.mean([np.mean(e[2]) for e in others]) / max(body, 1e-6)
            mw = np.mean([np.mean(e[2]) for e in mine]) / max(body, 1e-6)
            if ow < mw - 0.12:
                s += 0.5; r.append("thinner end in other line")
        scores[L["id"]] = s
        why[L["id"]] = ", ".join(r)
    best = sorted(scores, key=scores.get, reverse=True)
    if len(best) < 2:
        return best[0], 1.0, why.get(best[0], "")
    margin = scores[best[0]] - scores[best[1]]
    conf = round(1 - math.exp(-2.0 * margin), 2)
    if margin < MIN_MARGIN:
        return "uncertain", conf, f"{best[0]}: {why[best[0]]} | {best[1]}: {why[best[1]]}"
    return best[0], conf, why[best[0]]


def interline_joins(strokes, lines):
    """Connected components (over text strokes) with core length in two adjacent lines."""
    order = sorted(range(len(lines)), key=lambda i: lines[i]["cy"])
    rank = {lines[i]["id"]: r for r, i in enumerate(order)}
    comps = {}
    drawn = {st.get("comp") for st in strokes if st.get("cls") != "text"}
    for st in strokes:
        if st.get("cls") != "text" or st.get("comp") in drawn:
            continue                  # components that include drawing ink are not text-to-text joins
        comps.setdefault(st.get("comp"), []).append(st)
    joins = []
    for cid, sts in comps.items():
        touched = sorted({lid for st in sts for lid in st.get("lines_touched", [])}, key=lambda l: rank[l])
        for a, b in zip(touched, touched[1:]):
            if rank[b] - rank[a] == 1:
                la, lb = lines[order[rank[a]]], lines[order[rank[b]]]
                for st in sts:            # strokes bridging the mid-line between the two lines
                    P = st.get("_P")
                    if P is None:
                        continue
                    mid = 0.5 * (_cy_at(la, P[:, 0]) + _cy_at(lb, P[:, 0]))
                    if not ((P[:, 1] < mid).any() and (P[:, 1] > mid).any()):
                        continue
                    if not st.get("cross"):
                        st["cross"] = True
                        st["lines_touched"] = sorted(set(st.get("lines_touched", [])) | {a, b}, key=lambda l: rank[l])
                        o, conf, why = attribute(st, P, [la, lb])
                        st["origin"], st["origin_conf"], st["origin_why"] = o, conf, why
                xs = np.concatenate([np.asarray(st["dense"])[:, 0] for st in sts])
                ys = np.concatenate([np.asarray(st["dense"])[:, 1] for st in sts])
                crossers = [st for st in sts if st.get("cross")]
                joins.append(dict(upper=a, lower=b, comp=cid, x=float(np.median(xs)), y=float(np.median(ys)),
                                  strokes=[st.get("id") for st in crossers],
                                  origin=[st.get("origin") for st in crossers]))
    return joins
