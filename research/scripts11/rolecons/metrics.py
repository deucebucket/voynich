"""Clustering/accuracy metrics.  All take a boolean mask of the tokens to score."""
import numpy as np
from .slots import K


def confusion(pred, gold, kp=K, kg=K):
    return np.bincount(pred * kg + gold, minlength=kp * kg).reshape(kp, kg).astype(float)


def many_to_one(pred, gold, kg=K):
    """Each predicted cluster is mapped to its majority gold label."""
    c = confusion(pred, gold, kg=kg)
    return float(c.max(1).sum() / c.sum()) if c.sum() else float("nan")


def _H(p):
    p = p[p > 0]
    return float(-(p * np.log(p)).sum())


def v_measure(pred, gold, kg=K):
    c = confusion(pred, gold, kg=kg)
    n = c.sum()
    if n == 0:
        return float("nan")
    hg, hp, hj = _H(c.sum(0) / n), _H(c.sum(1) / n), _H(c.ravel() / n)
    hom = 1.0 if hg == 0 else 1 - (hj - hp) / hg
    com = 1.0 if hp == 0 else 1 - (hj - hg) / hp
    return float(2 * hom * com / (hom + com)) if hom + com > 0 else 0.0


def named_accuracy(pred, gold):
    return float((pred == gold).mean()) if len(gold) else float("nan")


def entropy_bits(marg):
    p = np.clip(marg, 1e-12, 1)
    return -(marg * np.log2(p)).sum(1)


def evaluate(fit, c, masks, named):
    """Metrics for one chain on corpus c.  `named`: slots carry their names (clamped
    structure), so plain accuracy is defined."""
    pred = fit["marg"].argmax(1).astype(np.int64)
    gold = c["slot"].astype(np.int64)
    ok = gold >= 0
    ent = entropy_bits(fit["marg"])
    out = {}
    subsets = {"all": ok, **{k: ok & m for k, m in masks.items()}}
    for nm, m in subsets.items():
        r = {"m1": many_to_one(pred[m], gold[m]), "v": v_measure(pred[m], gold[m]),
             "ent": float(ent[m].mean()) if m.any() else float("nan"),
             "cent": float(fit["cent"][m].mean() / np.log(2)) if m.any() else float("nan"), "n": int(m.sum())}
        if named:
            r["acc"] = named_accuracy(pred[m], gold[m])
        out[nm] = r
    # the subsets are scored with the mapping learned on ALL tokens too (m1 on a subset
    # alone re-fits the cluster->label map on that subset)
    cmap = confusion(pred[ok], gold[ok]).argmax(1)
    for nm, m in subsets.items():
        out[nm]["m1_global"] = float((cmap[pred[m]] == gold[m]).mean()) if m.any() else float("nan")
    return out


def summarize(values):
    v = np.asarray([x for x in values if x == x], dtype=float)
    return {"mean": float(v.mean()), "sd": float(v.std(ddof=1)) if len(v) > 1 else 0.0, "n": int(len(v))}


def cross_window_kappa(pred, w, window, k=K):
    """Gold-free agreement: take two tokens of the same word type that sit in DIFFERENT
    windows (e.g. paragraphs); how often do they receive the same slot, beyond chance?
    kappa = (agree - chance) / (1 - chance), chance = sum_k q_k^2 with q the slot
    distribution of the tokens that enter such pairs.  At sentence/paragraph context the
    windows are separate puzzles, so agreement can only come from the placements."""
    V = int(w.max()) + 1
    nt = np.zeros((V, k))
    np.add.at(nt, (w, pred), 1)
    key = window.astype(np.int64) * V + w
    _, inv = np.unique(key, return_inverse=True)
    m = np.zeros((inv.max() + 1, k))
    np.add.at(m, (inv, pred), 1)
    gtype = np.zeros(inv.max() + 1, dtype=np.int64)
    gtype[inv] = w
    c2 = lambda x: x * (x - 1) / 2
    same = c2(nt).sum(1) - np.bincount(gtype, weights=c2(m).sum(1), minlength=V)
    tot = c2(nt.sum(1)) - np.bincount(gtype, weights=c2(m.sum(1)), minlength=V)
    if tot.sum() == 0:
        return float("nan")
    agree = same.sum() / tot.sum()
    q = (nt * (tot > 0)[:, None]).sum(0)
    q = q / q.sum()
    chance = float((q ** 2).sum())
    return float((agree - chance) / (1 - chance)) if chance < 1 else 0.0
