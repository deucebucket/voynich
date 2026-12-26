"""One line -> one record.  The same function measures real paragraph starts, ordinary
line starts (baseline) and the synthetic positive controls."""
import numpy as np
import cv2
from . import config as C, words as W, stroke as S, crossing as X


def recentre(dark, geo):
    """Move the line centre (by at most 0.3 p) to the densest x-height band of strong ink."""
    p, cy = geo["p"], geo["cy"]
    r0 = int(max(0, cy - 0.3 * p - C.BODY_HALF * p))
    r1 = int(min(dark.shape[0], cy + 0.3 * p + C.BODY_HALF * p))
    c0, c1 = int(max(0, geo["x0"])), int(min(dark.shape[1], geo["x1"]))
    if r1 - r0 < 10 or c1 - c0 < 10:
        return geo
    prof = (dark[r0:r1, c0:c1] > C.T_INK_MAX * 255).sum(1).astype(float)
    h = int(round(2 * C.BODY_HALF * p))
    if len(prof) <= h:
        return geo
    win = np.convolve(prof, np.ones(h), "valid")
    return dict(geo, cy=float(r0 + int(np.argmax(win)) + h / 2.0))


def crop_line(dark, geo):
    """Sub-image around one line and the geometry in crop coordinates."""
    geo = recentre(dark, geo)
    p = geo["p"]
    r0 = max(0, int(geo["cy"] - 2.2 * p))
    r1 = min(dark.shape[0], int(geo["cy"] + 0.9 * p))
    c0 = max(0, int(geo["x0"] - 1.2 * p))
    c1 = min(dark.shape[1], int(geo["x1"] + 1.2 * p))
    g = dict(geo, cy=geo["cy"] - r0, x0=geo["x0"] - c0, x1=geo["x1"] - c0, r0=r0, c0=c0, r1=r1, c1=c1)
    return dark[r0:r1, c0:c1], g


def ink_of(crop, g):
    """Binary ink of a line crop with a threshold set from the darkness of this line's own text."""
    p = g["p"]
    r0, r1 = int(max(0, g["cy"] - C.BODY_HALF * p)), int(g["cy"] + C.BODY_HALF * p)
    band = crop[r0:r1, int(max(0, g["x0"])):int(g["x1"])]
    top = np.percentile(band, 99.5) / 255.0 if band.size else 0.3
    thr = float(np.clip(C.T_INK_REL * top, C.T_INK_MIN, C.T_INK_MAX))
    sm = cv2.GaussianBlur(crop, (0, 0), 1.0)
    return W.hysteresis_ink(sm, thr * 255, C.T_WEAK * thr * 255), thr


def _f(v):
    return float(v) if isinstance(v, (np.floating, np.integer)) else v


GALLOWS1 = ("p", "t", "k", "f", "cth", "ckh", "cph", "cfh")


def gallows_forms(crop, ink, g, units, glyphs):
    """Construction measurements of EVERY gallows on the line (the per-page standard forms are
    built from these): [dict(w, i, type, length, height, ext_right, ext_left, n_bars, n_legs)]."""
    out = []
    p, cy = g["p"], g["cy"]
    for wi, (us, bd) in enumerate(zip(units, glyphs)):
        for gi, (u, (xa, xb)) in enumerate(zip(us, bd)):
            if u not in GALLOWS1:
                continue
            st = S.top_stroke(ink, cy, p, xa - 0.15 * p, xb + 0.05 * p, top_line=g.get("top", False), chain=False,
                              allow_floating=False)
            if st is None:
                continue
            out.append(dict(w=wi, i=gi, type=u, length=st["length"] / p, height=st["height"] / p,
                            ext_right=st["ext_right"] / p, ext_left=st["ext_left"] / p, n_bars=st["n_bars"],
                            n_legs=st["n_legs"], bar_h=[(cy - r) / p for r in st["bar_rows"]],
                            touches_zone_top=st["touches_zone_top"], leg=float(st["leg"]), xr=float(st["xr"]),
                            end_form=st["end_form"], **context(crop, ink, st, g)))
    return out


def context(crop, ink, st, g):
    """Tone and free space of one traced ascender.
    tone         mean darkness of the ascender ink / mean darkness of the line's x-height ink
                 (well below 1 = fainter than its line, well above 1 = darker)
    space_above  share of the columns over the gallows (leg -0.3 p .. leg +0.6 p) that hold no
                 other ink between 0.75 p and 1.3 p above the line centre (1 = free, 0 = text above)"""
    p, cy = g["p"], g["cy"]
    r0, r1 = int(max(0, cy - C.BODY_HALF * p)), int(cy + C.BODY_HALF * p)
    body = ink[r0:r1]
    ref = float(crop[r0:r1][body].mean()) if body.any() else None
    own = float(crop[st["mask"]].mean()) if st["mask"].any() else None
    a0, a1 = int(max(0, cy - 1.3 * p)), int(max(0, cy - 0.75 * p))
    c0, c1 = int(max(0, st["leg"] - 0.3 * p)), int(min(ink.shape[1], st["leg"] + 0.6 * p))
    other = (ink & ~st["mask"])[a0:a1, c0:c1]
    space = float(1.0 - other.any(0).mean()) if other.size else 1.0
    return dict(tone=(own / ref) if (own and ref) else None, space_above=space)


def first_gallows_index(us):
    for i, u in enumerate(us):
        if u in GALLOWS1:
            return i
    return None


def measure(crop, g, units, want_masks=False, window=None):
    """units: [[written symbols] per word] of the transcription line.
    Returns (record, extras).  x coordinates are crop pixels (add g['c0'] for the page)."""
    p, cy = g["p"], g["cy"]
    ink, thr = ink_of(crop, g)
    blobs0 = W.word_blobs(ink, cy, p, g["x0"], g["x1"])        # default gap: used for the page mapping score
    tries = []
    for gap in (C.WORD_GAP,) + tuple(C.WORD_GAPS_ALT):         # each gap width is checked the same way
        b2 = W.word_blobs(ink, cy, p, g["x0"], g["x1"], gap=gap)
        tries.append((b2, dict(W.validate_prefix(b2, units), gap=gap)))
    blobs, info = next((t for t in tries if t[1]["tier"] == "count"),
                       next((t for t in tries if t[1]["tier"] == "prefix"), tries[0]))
    rec = dict(p=p, thr=thr, n_words=len(units), n_blobs=len(blobs0), count_ok=bool(len(blobs) == len(units)),
               seg_ok=bool(info["ok"]), tier=info["tier"], n_valid=info["n_valid"], seg=info, blobs=[list(b) for b in blobs], stroke=None)
    first = blobs[0] if blobs else None
    st = None
    gi = first_gallows_index(units[0]) if units else None
    rec["gallows"], rec["gallows_i"] = (units[0][gi], gi) if gi is not None else (None, None)
    if window is not None and first is not None:              # positive control: the stem position is given
        rec["window"] = [float(window[0]), float(window[1])]
        st = S.top_stroke(ink, cy, p, window[0], window[1], top_line=g.get("top", False))
    elif first is not None and gi is not None:
        # x-window in which the first gallows of word 1 is expected
        nomw = [W.NOMINAL_W[u] for u in units[0]]
        k = (first[1] - first[0]) / sum(nomw) if rec["seg_ok"] else C.PX_PER_UNIT * p
        xg = first[0] + k * sum(nomw[:gi])
        rec["window"] = [float(xg - 0.4 * p), float(xg + k * nomw[gi] + 0.3 * p)]
        st = S.top_stroke(ink, cy, p, rec["window"][0], rec["window"][1], top_line=g.get("top", False))
    if st is not None:
        rec["stroke"] = {k: _f(v) for k, v in st.items() if k not in ("mask", "hmask")}
        rec["stroke"].update(context(crop, ink, st, g))
        if st["clipped"]:                                      # sensitivity value: the same trace without clipping
            full = S.top_stroke(ink, cy, p, rec["window"][0], rec["window"][1], top_line=False, clip=False)
            rec["stroke"]["xr_unclipped"] = float(full["xr"]) if full else None
    if rec["seg_ok"]:
        gl, how = [], []
        nv = rec["n_valid"]
        for (a, b), u in zip(blobs[:nv], units[:nv]):
            bd, h = W.glyph_bounds(ink, cy, p, a, b, u)
            gl.append([list(e) for e in bd])
            how.append(h)
        rec["glyphs"], rec["glyph_how"] = gl, how
        if nv >= 2:
            ext, h2 = W.first_glyph_extent(ink, cy, p, blobs[1][0], blobs[1][1], units[1])
            rec["g2"], rec["g2_how"] = [float(ext[0]), float(ext[1])], h2
        rec["forms"] = gallows_forms(crop, ink, g, units[:nv], gl)
        if st is not None:
            rec["cross"] = [[dict(X.classify(ink, st["hmask"], cy, p, xa, xb)) for xa, xb in wd] for wd in gl]
    return rec, (dict(ink=ink, stroke=st) if want_masks else None)
