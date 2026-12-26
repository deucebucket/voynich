"""Baselines that use no placement information."""
import numpy as np
from .slots import K
from . import metrics


def frequency_bands(w, V, k=K):
    """Cluster id per token from the type's frequency alone: types are ranked by count and
    cut into k bands of (as near as possible) equal token mass."""
    cnt = np.bincount(w, minlength=V)
    order = np.argsort(-cnt, kind="stable")
    cum = np.cumsum(cnt[order]) / cnt.sum()
    band = np.minimum((cum - 1e-12) * k, k - 1).astype(np.int64)
    out = np.zeros(V, dtype=np.int64)
    out[order] = band
    return out[w]


def all_baselines(c, struct=None, n_random=30):
    gold = c["slot"].astype(np.int64)
    ok = gold >= 0
    g = gold[ok]
    fb = frequency_bands(c["w"], c["V"])
    out = {"majority": float(np.bincount(g, minlength=K).max() / len(g)),
           "freq_m1": metrics.many_to_one(fb[ok], g), "freq_v": metrics.v_measure(fb[ok], g)}
    if struct is not None:
        sfb = frequency_bands(struct["w"], struct["V"])
        sok = struct["slot"] >= 0
        cmap = metrics.confusion(sfb[sok], struct["slot"][sok].astype(np.int64)).argmax(1)
        out["freq_named_acc"] = float((cmap[fb[ok]] == g).mean())
    rt, rty = [], []
    for s in range(n_random):
        rng = np.random.default_rng(s)
        tok = rng.integers(K, size=len(gold))
        typ = rng.integers(K, size=c["V"])[c["w"]]
        rt.append((metrics.many_to_one(tok[ok], g), metrics.v_measure(tok[ok], g), float((tok[ok] == g).mean())))
        rty.append((metrics.many_to_one(typ[ok], g), metrics.v_measure(typ[ok], g)))
    out["random_token_m1"] = metrics.summarize([x[0] for x in rt])
    out["random_token_v"] = metrics.summarize([x[1] for x in rt])
    out["random_token_named_acc"] = metrics.summarize([x[2] for x in rt])
    out["random_type_m1"] = metrics.summarize([x[0] for x in rty])
    out["random_type_v"] = metrics.summarize([x[1] for x in rty])
    return out
