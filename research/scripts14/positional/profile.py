"""Test 1: the positional profile.  `profile_stat` is the statistic handed to the
nulls: tokens -> flat {"subset|position|metric": value}.

Metrics per position: once (once-only share), rare (count <= 3 share), once_lenadj
(once-only share minus the share expected from the words' unit lengths), len (mean
units), pre / suf (share carrying one of the 10 commonest two-unit beginnings /
endings), js_first / js_last (Jensen-Shannon divergence, bits, between the position's
first / last unit distribution and the subset's), n (token count, fixed under shuffles).
With table=True the per-unit shares "all|position|g1:<unit>" and "gL:<unit>" are added
for the positions in TABLE_POS.
"""
import numpy as np

from .features import annotate, js_divergence
from .positions import ALL_POS, position_classes

MIN_N = 20
TABLE_POS = ["P_first", "PL1_rest", "P_last", "L_first_nonpi", "L_second", "L_middle",
             "L_penult", "L_last", "PLi_first", "PLi_middle", "PLi_last"]
TABLE_MIN = 30      # a unit enters the table with at least this many word-edge tokens
SPLIT_POS = ["P_first", "PL1_rest", "L_first_nonpi", "L_middle", "L_last"]
VOYNICH_SUBSETS = (
    [("cuA", "cu", "A"), ("cuB", "cu", "B")]
    + [(f"hd{h}", "hd", h) for h in "12345"]
    + [(f"se_{s}", "se", s) for s in ("herbal", "stars", "biological", "pharmaceutical",
                                      "text_only", "cosmological")]
)


def _mask(tokens, key, value):
    return np.fromiter((t.get(key) == value for t in tokens), dtype=bool, count=len(tokens))


def profile_stat(tokens, subsets=(), table=False):
    F = annotate(tokens)
    P = position_classes(tokens)
    nu = len(F["units"])
    out = {}
    subs = [("all", None)] + [(name, _mask(tokens, k, v)) for name, k, v in subsets]
    for sname, mask in subs:
        sel = np.arange(len(tokens)) if mask is None else np.flatnonzero(mask)
        base_first = np.bincount(F["first"][sel], minlength=nu)
        base_last = np.bincount(F["last"][sel], minlength=nu)
        for pos in (ALL_POS if mask is None else SPLIT_POS):
            idx = P[pos] if mask is None else P[pos][mask[P[pos]]]
            key = f"{sname}|{pos}|"
            out[key + "n"] = float(len(idx))
            if len(idx) < MIN_N:
                continue
            out[key + "once"] = float(F["once"][idx].mean())
            out[key + "rare"] = float(F["rare"][idx].mean())
            out[key + "once_lenadj"] = float(F["once"][idx].mean() - F["exp_once"][idx].mean())
            out[key + "len"] = float(F["length"][idx].mean())
            out[key + "pre"] = float(F["pre"][idx].mean())
            out[key + "suf"] = float(F["suf"][idx].mean())
            c1 = np.bincount(F["first"][idx], minlength=nu)
            cl = np.bincount(F["last"][idx], minlength=nu)
            out[key + "js_first"] = js_divergence(c1, base_first)
            out[key + "js_last"] = js_divergence(cl, base_last)
            if table and mask is None and pos in TABLE_POS:
                for u in np.flatnonzero(base_first >= TABLE_MIN):
                    out[f"{key}g1:{F['units'][u]}"] = float(c1[u] / len(idx))
                for u in np.flatnonzero(base_last >= TABLE_MIN):
                    out[f"{key}gL:{F['units'][u]}"] = float(cl[u] / len(idx))
        if mask is None:
            out["all|ALL|once"] = float(F["once"].mean())
            out["all|ALL|rare"] = float(F["rare"].mean())
            out["all|ALL|len"] = float(F["length"].mean())
    return out


def locus_stat(tokens):
    """Voynich only: once-only / rare share and mean length by locus type (P0 normal
    paragraph text, P1, Pb, Pc centred, Pr right-justified, Pt 'title' lines in the
    transcription's own coding)."""
    F = annotate(tokens)
    out = {}
    kinds = sorted({t["loc"][1:] for t in tokens})
    for k in kinds:
        idx = np.fromiter((t["loc"][1:] == k for t in tokens), dtype=bool, count=len(tokens))
        out[f"{k}|n"] = float(idx.sum())
        if idx.sum() >= MIN_N:
            out[f"{k}|once"] = float(F["once"][idx].mean())
            out[f"{k}|rare"] = float(F["rare"][idx].mean())
            out[f"{k}|len"] = float(F["length"][idx].mean())
    return out


def linetype_stat(tokens):
    """voynich_all: once-only / rare share and mean length by line type (paragraph,
    label, circle, radius), for the within-page null."""
    F = annotate(tokens)
    out = {}
    for k in ("paragraph", "label", "circle", "radius"):
        idx = np.fromiter((t["lt"] == k for t in tokens), dtype=bool, count=len(tokens))
        out[f"{k}|n"] = float(idx.sum())
        out[f"{k}|once"] = float(F["once"][idx].mean())
        out[f"{k}|rare"] = float(F["rare"][idx].mean())
        out[f"{k}|len"] = float(F["length"][idx].mean())
    return out
