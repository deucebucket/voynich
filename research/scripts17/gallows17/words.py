"""Gap-based word blobs and glyph-ish pieces on one deskewed line crop."""
import numpy as np
import cv2
from . import config as C
from .transcript import NOMINAL_W  # noqa: re-exported


def clean_ink(ink):
    """Drop specks smaller than MIN_SPECK px."""
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink.astype(np.uint8), 8)
    ok = st[:, cv2.CC_STAT_AREA] >= C.MIN_SPECK
    ok[0] = False
    return ok[lab]


def hysteresis_ink(crop, hi, lo):
    """Ink = pixels darker than `lo` that belong to a component containing a pixel darker than
    `hi` (keeps faint stems attached to dark strokes); specks under MIN_SPECK px are dropped."""
    weak = (crop > lo).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(weak, 8)
    strong = np.zeros(n, bool)
    strong[np.unique(lab[crop > hi])] = True
    strong &= st[:, cv2.CC_STAT_AREA] >= C.MIN_SPECK
    strong[0] = False
    return strong[lab]


def runs(mask1d):
    """[(start, end_exclusive)] of True runs."""
    d = np.diff(np.concatenate([[0], mask1d.astype(np.int8), [0]]))
    return list(zip(np.nonzero(d == 1)[0].tolist(), np.nonzero(d == -1)[0].tolist()))


def band_runs(ink, cy, p, x0, x1):
    """Ink runs of the column projection of the x-height band between x0 and x1 (runs < 3 px dropped)."""
    r0, r1 = int(round(cy - C.BODY_HALF * p)), int(round(cy + C.BODY_HALF * p)) + 1
    col = ink[max(0, r0):r1].sum(0) >= 2
    lo, hi = max(0, int(x0 - 0.6 * p)), min(ink.shape[1], int(x1 + 0.6 * p))
    col[:lo] = False
    col[hi:] = False
    return [(a, b) for a, b in runs(col) if b - a >= 3]


def _merge(rs, cut):
    out = [list(rs[0])]
    for k, (a, b) in enumerate(rs[1:]):
        if cut[k]:
            out.append([a, b])
        else:
            out[-1][1] = b
    return [(int(a), int(b)) for a, b in out]


def word_blobs(ink, cy, p, x0, x1, gap=C.WORD_GAP):
    """FIXED rule: empty stretches >= gap * p split words.  Returns [(a, b)] (b exclusive)."""
    rs = band_runs(ink, cy, p, x0, x1)
    if not rs:
        return []
    g = max(2, int(round(gap * p)))
    out = _merge(rs, [rs[k + 1][0] - rs[k][1] >= g for k in range(len(rs) - 1)])
    return [(a, b) for a, b in out if b - a >= 0.08 * p]       # isolated dots are not words


def validate_prefix(blobs, units):
    """Is the word order of the transcription mapped consistently onto the blobs?
    tier 'count'   the blob count equals the word count and each of the first PREFIX_K blobs is
                   within a factor PREFIX_FIT of the width its glyph count predicts (px-per-glyph
                   scale fitted on those blobs).  All words of the line may be used.
    tier 'prefix'  the counts differ, but the first PREFIX_K_LOOSE blobs fit.  Only those words
                   may be used.  (Sensitivity analyses only.)
    A merged or split word shifts every later blob and breaks the fit."""
    N = len(units)
    info = dict(ok=False, n_valid=0, why=None, tier=None)
    for tier, K in (("count", C.PREFIX_K), ("prefix", C.PREFIX_K_LOOSE)):
        if tier == "count" and len(blobs) != N:
            continue
        K = min(K, N)
        if N < 2 or len(blobs) < K or (tier == "prefix" and N <= K):
            info["why"] = "too few blobs"
            continue
        nom = np.array([sum(NOMINAL_W[u] for u in us) for us in units[:K]], float)
        wid = np.array([b - a for a, b in blobs[:K]], float)
        ratio = wid / (wid.sum() / nom.sum() * nom)
        info["ratio"] = [float(x) for x in ratio]
        if ((ratio > C.PREFIX_FIT) | (ratio < 1.0 / C.PREFIX_FIT)).any():
            info["why"] = "word width does not fit glyph count"
            continue
        return dict(ok=True, n_valid=N if tier == "count" else K, why=None, tier=tier, ratio=info["ratio"])
    return info


def glyph_pieces(ink, cy, p, a, b):
    """Glyph-ish pieces of one word blob: column runs of the word's ink (x-height band plus the
    ascender and descender zones of this line)."""
    r0, r1 = int(round(cy - 0.45 * p)), int(round(cy + 0.40 * p)) + 1
    col = ink[max(0, r0):r1, a:b].sum(0) > 0
    return [(a + s, a + e) for s, e in runs(col)]


def nominal_bounds(a, b, units):
    """Glyph boundaries of a word blob [a, b) split in proportion to nominal glyph widths.
    Returns [(xa, xb)] per written symbol."""
    w = np.array([NOMINAL_W[u] for u in units], float)
    edges = a + (b - a) * np.concatenate([[0.0], np.cumsum(w) / w.sum()])
    return [(float(edges[i]), float(edges[i + 1])) for i in range(len(units))]


def first_glyph_extent(ink, cy, p, a, b, units):
    """Ink extent of the first written symbol of a word.  The leftmost glyph-ish piece is used
    when its width is plausible (0.4x to 1.75x the nominal share); otherwise the nominal split."""
    nom = nominal_bounds(a, b, units)[0]
    pcs = glyph_pieces(ink, cy, p, a, b)
    if len(units) == 1:
        return (float(a), float(b)), "whole"
    if pcs:
        w, wn = pcs[0][1] - pcs[0][0], nom[1] - nom[0]
        if 0.4 * wn <= w <= 1.75 * wn:
            return (float(pcs[0][0]), float(pcs[0][1])), "piece"
    return nom, "nominal"


def glyph_bounds(ink, cy, p, a, b, units):
    """Bounds of every written symbol of a word: the glyph-ish pieces when their number equals
    the glyph count, otherwise the nominal split.  Returns ([(xa, xb)], method)."""
    pcs = glyph_pieces(ink, cy, p, a, b)
    if len(pcs) == len(units):
        return [(float(x), float(y)) for x, y in pcs], "pieces"
    return nominal_bounds(a, b, units), "nominal"
