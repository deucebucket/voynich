"""Word-level features as arrays aligned with the token list.  All of them depend on
the word only, so a word shuffle carries them along with the word."""
from collections import Counter

import numpy as np

N_AFFIX = 10   # the N most frequent two-unit word beginnings / endings count as affixes


def word_counts(tokens):
    return Counter(t["w"] for t in tokens)


def annotate(tokens):
    """dict of arrays: cnt, once, rare, length, first, last (unit codes), pre, suf
    (bool: carries one of the N_AFFIX commonest two-unit beginnings / endings), exp_once
    (once-only share among all tokens of the same unit length), units (code -> unit)."""
    cnt_map = word_counts(tokens)
    n = len(tokens)
    cnt = np.fromiter((cnt_map[t["w"]] for t in tokens), dtype=np.int64, count=n)
    length = np.fromiter((len(t["u"]) for t in tokens), dtype=np.int64, count=n)
    units = sorted({t["u"][0] for t in tokens} | {t["u"][-1] for t in tokens})
    code = {u: i for i, u in enumerate(units)}
    first = np.fromiter((code[t["u"][0]] for t in tokens), dtype=np.int64, count=n)
    last = np.fromiter((code[t["u"][-1]] for t in tokens), dtype=np.int64, count=n)
    pre_c = Counter(tuple(t["u"][:2]) for t in tokens if len(t["u"]) >= 3)
    suf_c = Counter(tuple(t["u"][-2:]) for t in tokens if len(t["u"]) >= 3)
    top_pre = {k for k, _ in sorted(pre_c.items(), key=lambda kv: (-kv[1], kv[0]))[:N_AFFIX]}
    top_suf = {k for k, _ in sorted(suf_c.items(), key=lambda kv: (-kv[1], kv[0]))[:N_AFFIX]}
    pre = np.fromiter((len(t["u"]) >= 3 and tuple(t["u"][:2]) in top_pre for t in tokens),
                      dtype=bool, count=n)
    suf = np.fromiter((len(t["u"]) >= 3 and tuple(t["u"][-2:]) in top_suf for t in tokens),
                      dtype=bool, count=n)
    once = cnt == 1
    exp_len = {}
    for ln_ in np.unique(length):
        m = length == ln_
        exp_len[int(ln_)] = float(once[m].mean())
    exp_once = np.fromiter((exp_len[int(x)] for x in length), dtype=np.float64, count=n)
    return {"cnt": cnt, "once": once, "rare": cnt <= 3, "length": length, "first": first,
            "last": last, "pre": pre, "suf": suf, "exp_once": exp_once, "units": units,
            "top_pre": sorted("".join(k) for k in top_pre),
            "top_suf": sorted("".join(k) for k in top_suf)}


def js_divergence(a, b):
    """Jensen-Shannon divergence (bits) between two count vectors."""
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    if a.sum() == 0 or b.sum() == 0:
        return float("nan")
    p, q = a / a.sum(), b / b.sum()
    m = (p + q) / 2

    def kl(x):
        nz = x > 0
        return float((x[nz] * np.log2(x[nz] / m[nz])).sum())
    return (kl(p) + kl(q)) / 2
