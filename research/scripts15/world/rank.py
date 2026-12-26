"""Standardized weighted distance, positive control, rankings, sensitivity."""
import json

import numpy as np

from .criteria import FAMILIES, FEATURES, WEIGHTS
from .paths import RESULTS

W = np.array([WEIGHTS[f] for f in FEATURES])
LANGUAGE_OF = {"latin_bede": "latin", "latin_caesar": "latin", "italian_dante": "italian", "italian_prose": "italian",
               "greek_nt": "greek", "greek_herodotus": "greek", "greek_byzantine": "greek",
               "coptic_sahidic": "coptic", "coptic_bohairic": "coptic"}
SAME_LANGUAGE_PAIRS = [("latin_bede", "latin_caesar"), ("italian_dante", "italian_prose"), ("greek_nt", "greek_herodotus")]


def load_stage(stage):
    """{(corpus, transform, kind): record} from results15/battery_<stage>.jsonl."""
    out = {}
    p = RESULTS / f"battery_{stage}.jsonl"
    if p.exists():
        for line in open(p):
            r = json.loads(line)
            if "features" in r:
                out[tuple(r["job"])] = r
    return out


def vec(feats):
    return np.array([feats[f] for f in FEATURES], float)


def scale(vectors):
    s = np.std(np.array(vectors), axis=0, ddof=1)
    return np.where(s > 1e-12, s, 1.0)


def dist(a, b, s, w=W):
    return float(np.sqrt(np.sum(w * ((a - b) / s) ** 2) / np.sum(w)))


def family_weights(drop=None):
    w = W.copy()
    if drop:
        for f in FAMILIES[drop]:
            w[FEATURES.index(f)] = 0.0
    return w


def contributions(a, b, s):
    """Share of D^2 from each family."""
    z = W * ((a - b) / s) ** 2
    tot = z.sum()
    return {fam: float(sum(z[FEATURES.index(f)] for f in fs) / tot) for fam, fs in FAMILIES.items()}


def positive_control(half, base, a="halfA", b="halfB", w=W):
    """half: load_stage('half'); base: names in the base pool.  Returns per-corpus rank of
    its own first sample when the last sample is the query."""
    names = [n for n in base if (n, "none", a) in half and (n, "none", b) in half]
    A = {n: vec(half[(n, "none", a)]["features"]) for n in names + ["voynich"]}
    B = {n: vec(half[(n, "none", b)]["features"]) for n in names + ["voynich"]}
    s = scale([A[n] for n in names])
    rows = {}
    for q in names + ["voynich"]:
        d = sorted(((dist(B[q], A[m], s, w), m) for m in A))
        order = [m for _, m in d]
        lang = LANGUAGE_OF.get(q, q)
        rows[q] = {"rank_own": order.index(q) + 1, "nearest": order[:3], "d_own": dist(B[q], A[q], s, w),
                   "d_nearest_other": min(x for x, m in d if m != q),
                   "rank_same_language": min(i for i, m in enumerate(order, 1) if LANGUAGE_OF.get(m, m) == lang)}
    lang_rows = [r for q, r in rows.items() if q != "voynich"]
    n = len(lang_rows)
    return {"n_corpora": n, "top1": sum(r["rank_own"] == 1 for r in lang_rows) / n,
            "top3": sum(r["rank_own"] <= 3 for r in lang_rows) / n,
            "top1_same_language": sum(r["rank_same_language"] == 1 for r in lang_rows) / n,
            "voynich_rank_own": rows["voynich"]["rank_own"], "rows": rows,
            "d_own_all": [r["d_own"] for r in lang_rows]}


def ranking(target, items, s, w=W):
    """items: {label: vector}; sorted [(label, D)]."""
    return sorted(((k, dist(target, v, s, w)) for k, v in items.items()), key=lambda x: x[1])
