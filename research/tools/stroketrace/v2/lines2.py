"""v2.6: text-line geometry rebuilt from the traced ink, and origin attribution by stroke continuation.

rebuild(strokes, geo, n_lines):
  strokes : traced strokes (page px, 'dense' or 'pts'), geo : prior geometry {theta, ty, lines[{id, cy, pitch, x0, x1}]}
  (round-17/22 manifest or automatic), n_lines : number of transcribed lines on the page (None if unknown).
  1. Ink profile in the deskewed frame (y' = -x sin t + y cos t + ty) from text-sized strokes (length <= 2.5 pitch),
     weighted by length, over the x-range of the prior lines, smoothed (sigma = pitch / 8).
  2. Peaks >= 0.6 pitch apart with prominence >= 8 % of the maximum, inside the prior lines' y'-span +- 0.75 pitch.
  3. If there are more peaks than transcribed lines, the peaks farthest from any prior line (> 0.4 pitch; typically
     drawing ink between text blocks) are dropped, weakest first, until the counts agree.
  4. Accepted only for transcription-matched priors (manifest / verified boxes), when the row count equals the
     transcription's and in-block spacing is regular (sd / median < 0.25); rows are then numbered 1..n top to
     bottom (transcription order). Otherwise the prior geometry is kept unchanged.
  Strokes of x-height size weigh 1 in the profile, taller ones 0.25 (ascenders/descenders pull centres).
  x0/x1 of each row = 2nd/98th percentile x' of its strokes' points within +- 0.35 pitch. Local centre refinement
  (v1 lines.refine_lines) is applied afterwards by v1's assign().
attribute_continuation(stroke, strokes, lines, theta, ty):
  For a stroke that touches the x-height cores of two lines: look at each end. An end that continues (junction
  with good continuation, or lies on/inside other ink) into glyph ink of line L supports L; a free end (tip) in
  the other line supports the opposite line. Origin = the line whose glyph the stroke continues from. If both or
  neither end is attached the result is "uncertain". Proximity alone is never used.
"""
import math

import numpy as np
from scipy.signal import find_peaks


def _frame(xy, theta, ty):
    c, s = math.cos(theta), math.sin(theta)
    return np.stack([xy[:, 0] * c + xy[:, 1] * s, -xy[:, 0] * s + xy[:, 1] * c + ty], 1)


def _pts(st):
    return np.asarray(st.get("dense", st.get("pts")), float)


def rebuild(strokes, geo, n_lines=None):
    if not str(geo.get("source", "")).startswith(("manifest", "boxes")):
        return dict(geo, rebuild=dict(accepted=False, reason="prior is not transcription-matched; prior kept"))
    th, ty = float(geo.get("theta", 0.0)), float(geo.get("ty", 0.0))
    prior = geo.get("lines") or []
    if not prior:
        return geo
    pitch = float(np.median([l.get("pitch", 70.0) for l in prior]))
    xlo = min(l["x0"] for l in prior) - pitch; xhi = max(l["x1"] for l in prior) + pitch
    ylo = min(l["cy"] for l in prior) - 0.75 * pitch; yhi = max(l["cy"] for l in prior) + 0.75 * pitch
    P, Wt = [], []
    for st in strokes:
        p = _pts(st)
        if len(p) < 2:
            continue
        L = float(np.sum(np.hypot(*np.diff(p, axis=0).T)))
        if L > 2.5 * pitch:
            continue
        q = _frame(p, th, ty)
        k = (q[:, 0] >= xlo) & (q[:, 0] <= xhi)
        if k.any():
            # x-height strokes (vertical extent < 0.45 pitch) weigh 1, taller ones (ascenders, descenders) 0.25
            wt = 1.0 if np.ptp(q[:, 1]) < 0.45 * pitch else 0.25
            P.append(q[k]); Wt.append(np.full(int(k.sum()), wt))
    if not P:
        return geo
    Q = np.concatenate(P); w = np.concatenate(Wt)
    y0 = int(math.floor(min(Q[:, 1].min(), ylo))); y1 = int(math.ceil(max(Q[:, 1].max(), yhi))) + 1
    h, _ = np.histogram(Q[:, 1], bins=np.arange(y0, y1 + 1), weights=w)
    sig = max(2.0, pitch / 8)
    ker = np.exp(-0.5 * (np.arange(-3 * sig, 3 * sig + 1) / sig) ** 2)
    h = np.convolve(h, ker / ker.sum(), mode="same")
    pk, pr = find_peaks(h, distance=max(1, int(0.6 * pitch)), prominence=0.08 * h.max())
    cy = y0 + pk.astype(float) + 0.5
    prom = pr["prominences"]
    keep = (cy >= ylo) & (cy <= yhi)
    cy, prom = cy[keep], prom[keep]
    pc = np.array([l["cy"] for l in prior], float)
    dist = np.array([np.abs(pc - c).min() / pitch for c in cy]) if len(cy) else np.zeros(0)
    dropped = []
    if n_lines:
        while len(cy) > n_lines:
            far = np.nonzero(dist > 0.4)[0]
            if len(far) == 0:
                break
            i = far[np.argmin(prom[far])]
            dropped.append(float(cy[i]))
            cy, prom, dist = np.delete(cy, i), np.delete(prom, i), np.delete(dist, i)
    order = np.argsort(cy)
    cy, prom, dist = cy[order], prom[order], dist[order]
    by_order = bool(n_lines) and len(cy) == n_lines
    # regular spacing inside text blocks (gaps > 1.6 pitch separate blocks)
    gaps = np.diff(cy)
    inblock = gaps[gaps < 1.6 * pitch]
    regular = bool(len(inblock) == 0 or np.std(inblock) / max(np.median(inblock), 1e-6) < 0.25)
    if not (by_order and regular):
        return dict(geo, rebuild=dict(n_rows=len(cy), n_transcribed=n_lines, accepted=False, regular=regular,
                                      reason="row count differs from the transcription or irregular spacing; prior kept"))
    lines = []
    for k, c in enumerate(cy):
        sel = np.abs(Q[:, 1] - c) <= 0.35 * pitch
        xs = Q[sel, 0]
        x0, x1 = (float(np.percentile(xs, 2)), float(np.percentile(xs, 98))) if len(xs) > 10 else (xlo + pitch, xhi - pitch)
        if by_order:
            lid = str(k + 1)
        else:
            j = int(np.argmin(np.abs(pc - c)))
            lid = str(prior[j]["id"]) if abs(pc[j] - c) <= 0.4 * pitch else f"r{k + 1}"
        lines.append(dict(id=lid, cy=float(c), pitch=pitch, x0=x0, x1=x1))
    # pitch per line from neighbours (same block)
    for k, l in enumerate(lines):
        nb = [abs(lines[j]["cy"] - l["cy"]) for j in (k - 1, k + 1) if 0 <= j < len(lines)]
        nb = [d for d in nb if d < 1.6 * pitch]
        if nb:
            l["pitch"] = float(min(nb))
    return dict(geo, lines=lines, source=str(geo.get("source", "?")) + "+ink",
                rebuild=dict(n_rows=len(lines), n_transcribed=n_lines, accepted=True, regular=regular, dropped_rows=dropped))


def _end_attached(st, end, strokes, comp_pts, tol=3.0):
    """True if the stroke's end continues into other ink: it lies on another stroke's centreline (within tol)
    other than itself, i.e. the end is a junction or touches a glyph."""
    if st.get("free_ends") is not None:
        return not bool(st["free_ends"][end])
    p = _pts(st)[0 if end == 0 else -1]
    for o in comp_pts:
        if o is st:
            continue
        q = _pts(o)
        if np.min(np.hypot(q[:, 0] - p[0], q[:, 1] - p[1])) <= tol:
            return True
    return False


def attribute_continuation(st, lines, theta, ty):
    """-> (origin line id or 'uncertain', confidence, reasons). Uses only the stroke's own end states
    (free tip vs attached to ink) and which line each end lies in; never proximity of the body."""
    p = _pts(st)
    if len(p) < 2:
        return "uncertain", 0.0, ["too short"]
    q = _frame(p, theta, ty)

    def line_of(y, x):
        best, bd = None, 1e9
        for l in lines:
            if l["x0"] - l["pitch"] <= x <= l["x1"] + l["pitch"]:
                d = abs(y - l["cy"]) / l["pitch"]
                if d < bd:
                    best, bd = l, d
        return best if bd <= 0.5 else None
    la, lb = line_of(q[0, 1], q[0, 0]), line_of(q[-1, 1], q[-1, 0])
    if la is None or lb is None or la["id"] == lb["id"]:
        return "uncertain", 0.0, ["ends not in two different lines"]
    fa, fb = st.get("free_ends", [False, False])
    if fa and not fb:
        return lb["id"], 0.8, [f"end in line {la['id']} is a free tip, end in line {lb['id']} continues into ink"]
    if fb and not fa:
        return la["id"], 0.8, [f"end in line {lb['id']} is a free tip, end in line {la['id']} continues into ink"]
    # both attached or both free: taper as a weak tie-breaker
    w = np.asarray(st.get("dense_w", st.get("w", [])), float)
    if len(w) >= 12:
        k = max(3, len(w) // 7)
        body = float(np.median(w[k:-k])) if len(w) > 2 * k + 2 else float(np.median(w))
        a, b = float(np.mean(w[:k])) / max(body, 1e-6), float(np.mean(w[-k:])) / max(body, 1e-6)
        if abs(a - b) > 0.25:
            thin_end_line = la if a < b else lb
            other = lb if thin_end_line is la else la
            return other["id"], 0.4, [f"both ends {'attached' if not fa else 'free'}; thinner end in line {thin_end_line['id']}"]
    return "uncertain", 0.0, ["both ends attached or both free, no taper difference"]


def attribute_direction(st, lines, theta, ty):
    """Origin = the line where the pen STARTED the stroke (pen direction from direction.annotate, which must
    already be set: st['direction'] forward/backward). The stroke continues out of its origin glyph into the
    other line. 'uncertain' when the direction is not determinable or the ends are not in two lines."""
    d = st.get("direction")
    if d not in ("forward", "backward"):
        return "uncertain", 0.0, ["pen direction not determinable"]
    p = _pts(st)
    q = _frame(p, theta, ty)

    def line_of(y, x):
        best, bd = None, 1e9
        for l in lines:
            if l["x0"] - l["pitch"] <= x <= l["x1"] + l["pitch"]:
                dd = abs(y - l["cy"]) / l["pitch"]
                if dd < bd:
                    best, bd = l, dd
        return best if bd <= 0.6 else None
    la, lb = line_of(q[0, 1], q[0, 0]), line_of(q[-1, 1], q[-1, 0])
    if la is None or lb is None or la["id"] == lb["id"]:
        return "uncertain", 0.0, ["ends not in two different lines"]
    start, end = (la, lb) if d == "forward" else (lb, la)
    pconf = abs(float(st.get("dir_p", 0.5)) - 0.5) * 2
    return start["id"], round(pconf, 2), [f"pen starts in line {start['id']} and runs into line {end['id']} (dir_p {st.get('dir_p')})"]
