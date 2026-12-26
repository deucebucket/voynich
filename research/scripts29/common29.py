"""Round 29 shared helpers: page streams, window JSD, stratified label-permutation test."""
import sys, pathlib, math, random, collections
import numpy as np
BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts10"))
import lib10 as L

W = 60
PF_UNITS = {"p", "f", "cph", "cfh", "pch", "fch"}   # p/f gallows units (incl. p/f + ch)
MINSIDE = 10

def jsd(a, b):
    ca, cb = collections.Counter(a), collections.Counter(b)
    V = set(ca) | set(cb)
    na, nb = len(a) + 0.5 * len(V), len(b) + 0.5 * len(V)
    s = 0.0
    for w in V:
        p = (ca[w] + 0.5) / na; q = (cb[w] + 0.5) / nb; m = 0.5 * (p + q)
        s += 0.5 * p * math.log2(p / m) + 0.5 * q * math.log2(q / m)
    return s

def make_pages(tokens, key_pg="pg"):
    """tokens with pg, w, li, pi (and optional u, cu, se). Returns list of page dicts with per-position
    kind: 'P' paragraph start, 'L' other line start, 'M' mid-line; lpos = position in line (0-based)."""
    pages, cur, last = [], None, object()
    for t in tokens:
        if t[key_pg] != last:
            cur = {"pg": t[key_pg], "cu": t.get("cu"), "se": t.get("se"), "w": [], "kind": [], "lpos": [], "gi": [], "pf": [], "sent": []}
            pages.append(cur); last = t[key_pg]
            lp = 0
        if t["pi"]: kind = "P"; lp = 0
        elif t["li"]: kind = "L"; lp = 0
        else: kind = "M"; lp += 1
        cur["w"].append(t["w"]); cur["kind"].append(kind); cur["lpos"].append(lp)
        u = t.get("u") or []
        cur["gi"].append(bool(u) and u[0] in PF_UNITS)
        cur["pf"].append(any(x in PF_UNITS for x in u))
        cur["sent"].append(bool(t.get("nli", False)))
        lp += 1 if kind != "M" else 0
    return pages

def pos_jsd(page, j, minside=MINSIDE):
    w = page["w"]
    a, b = w[max(0, j - W):j], w[j:j + W]
    if len(a) < minside or len(b) < minside: return None
    return jsd(a, b)

def perm_test(strata, nperm=5000, seed=1):
    """strata: list of (vals ndarray, labels bool ndarray). Stat = mean(labelled) - mean(unlabelled)
    pooled over strata. Labels permuted within stratum (vectorised: random keys, rank within stratum).
    One-sided p (>= observed) and two-sided."""
    strata = [(v, l) for v, l in strata if len(v)]
    if not strata: return None
    vals = np.concatenate([v for v, _ in strata]); lab = np.concatenate([l for _, l in strata])
    ids = np.concatenate([np.full(len(v), i) for i, (v, _) in enumerate(strata)])
    k = np.array([int(l.sum()) for _, l in strata])
    nl, nu = int(lab.sum()), int((~lab).sum())
    if nl == 0 or nu == 0: return None
    tot = vals.sum()
    stat = lambda s_l: s_l / nl - (tot - s_l) / nu
    obs = stat(vals[lab].sum())
    start = np.concatenate([[0], np.cumsum([len(v) for v, _ in strata])[:-1]])
    rng = np.random.default_rng(seed)
    N = len(vals); null = np.empty(nperm)
    for i in range(nperm):
        order = np.lexsort((rng.random(N), ids))
        rank = np.arange(N) - start[ids[order]]
        chosen = order[rank < k[ids[order]]]
        null[i] = stat(vals[chosen].sum())
    nm, sd = null.mean(), null.std()
    return {"n_labelled": nl, "n_other": nu, "mean_labelled": float(vals[lab].mean()),
            "mean_other": float(vals[~lab].mean()), "diff": float(obs), "null_mean": float(nm), "null_sd": float(sd),
            "z": float((obs - nm) / sd) if sd > 0 else None,
            "p_one_sided": float((1 + (null >= obs).sum()) / (nperm + 1)),
            "p_two_sided": float((1 + (np.abs(null - nm) >= abs(obs - nm)).sum()) / (nperm + 1)), "nperm": nperm}

def trunc_class(page, j):
    """Window-truncation class: min(words before, words after, W) in bins of 10 (JSD is biased upward for short windows)."""
    return min(j, len(page["w"]) - j, W) // 10

def full_text_tokens(name):
    out = []
    for ln in L.load_full_text(name):
        for i, w in enumerate(ln["w"]):
            out.append({"w": w, "u": list(w), "npg": ln["pg"], "npi": bool(ln["pi"]) and i == 0, "nli": i == 0})
    return out

def reflow(tokens_natural, voy_line_lengths, seed):
    """Language control: keep natural paragraph/page breaks, re-flow lines to Voynich line lengths.
    Returns tokens with pg, w, li, pi, nli (sentence start) fields."""
    rng = random.Random(seed)
    out, left = [], 0
    last_pg = None
    for t in tokens_natural:
        new_para = t["npi"] or t["npg"] != last_pg
        last_pg = t["npg"]
        d = {"pg": t["npg"], "w": t["w"], "u": t["u"], "cu": None, "se": None, "nli": bool(t["nli"])}
        if new_para:
            d["pi"] = True; d["li"] = True; left = rng.choice(voy_line_lengths) - 1
        elif left <= 0:
            d["pi"] = False; d["li"] = True; left = rng.choice(voy_line_lengths) - 1
        else:
            d["pi"] = False; d["li"] = False; left -= 1
        out.append(d)
    return out
