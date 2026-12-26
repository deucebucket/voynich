#!/usr/bin/env python3
"""Round 75 shared code (prereg scripts75/PREREG75_AB_MAPPING.md): Currier A/B rewrite mapping.

A "pair corpus" is a token list in reading order where every token carries
    u (tuple of units), pg, ln, li, lf, brk, blk (bifolium block), side ("A"/"B"), fit (bool), se, hd.
Rules are learned on fit tokens, evaluated on held-out (fit=False) tokens.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, json, math, random, pathlib, collections
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts10"))
sys.path.insert(0, str(BASE / "scripts42"))
sys.path.insert(0, str(BASE / "scripts23"))
import lib10 as L  # noqa: E402

RES = BASE / "results75"
VERSION = "10b"
K = 8
MAXA, MAXB = 3, 3
TOPN = 300
NCAND = 400
MIN_GAIN = 0.0005
TOPEVAL = 200
MINC = 5
N_PARTNER = 1000
SPLIT_SEED = 75


# ------------------------------------------------------------------ data
def zl_headers():
    import common42 as C42
    return C42.zl_headers()


def voynich():
    zh = zl_headers()
    out = []
    for t in L.load_corpus("voynich_running", version=VERSION):
        if t["cu"] not in ("A", "B"):
            continue
        d = zh.get(t["pg"], {"Q": "Ros", "B": "0"})
        out.append({"u": tuple(t["u"]), "pg": t["pg"], "ln": t["ln"], "li": bool(t["li"]),
                    "lf": bool(t["lf"]), "brk": bool(t.get("brk")), "blk": f"{d['Q']}{d['B']}",
                    "side": t["cu"], "se": t["se"], "hd": t["hd"]})
    return out


def split_blocks(tokens, seed=SPLIT_SEED):
    """Prereg split: strata (language x herbal/other by token majority), half of each to FIT."""
    sec = collections.defaultdict(collections.Counter)
    lang = {}
    for t in tokens:
        sec[t["blk"]][t["se"]] += 1
        lang[t["blk"]] = t["side"]
    strata = collections.defaultdict(list)
    for b in sorted(sec):
        top = sec[b].most_common(1)[0][0]
        strata[(lang[b], "herbal" if top == "herbal" else "other")].append(b)
    rng = random.Random(seed)
    fit = set()
    for key in sorted(strata):
        bs = list(strata[key])
        rng.shuffle(bs)
        fit.update(bs[:math.ceil(len(bs) / 2)])
    return fit, {f"{k[0]}-{k[1]}": v for k, v in strata.items()}


def set_fit(tokens, fit_blocks):
    for t in tokens:
        t["fit"] = t["blk"] in fit_blocks
    return tokens


def relayer(tokens, words_A, words_B):
    """Replace u of A tokens by words_A in order and of B tokens by words_B (lists of unit tuples)."""
    ia = ib = 0
    out = []
    for t in tokens:
        t = dict(t)
        if t["side"] == "A":
            t["u"] = tuple(words_A[ia]); ia += 1
        else:
            t["u"] = tuple(words_B[ib]); ib += 1
        out.append(t)
    return out


def shuffle_within_page(tokens, seed):
    rng = random.Random(seed)
    out = [dict(t) for t in tokens]
    pages = collections.OrderedDict()
    for i, t in enumerate(tokens):
        pages.setdefault(t["pg"], []).append(i)
    for idxs in pages.values():
        perm = idxs[:]
        rng.shuffle(perm)
        for i, j in zip(idxs, perm):
            out[i]["u"] = tokens[j]["u"]
    return out


# ------------------------------------------------------------------ rules
def counts(tokens, side, fit):
    return collections.Counter(t["u"] for t in tokens if t["side"] == side and (fit is None or t["fit"] == fit))


def _shares(c):
    n = sum(c.values())
    return {w: k / n for w, k in c.items()}


def apply_rules(rules, w):
    """Longest-a rule per side (tie: earlier); suffix first, prefix only if a stem of >=1 unit remains."""
    bp = bs = None
    for r in rules:
        side, a, b = r
        la = len(a)
        if len(w) <= la:
            continue
        if side == "s" and w[-la:] == a:
            if bs is None or la > len(bs[1]):
                bs = r
        elif side == "p" and w[:la] == a:
            if bp is None or la > len(bp[1]):
                bp = r
    ls = len(bs[1]) if bs else 0
    lp = len(bp[1]) if bp else 0
    if bp and len(w) - ls - lp < 1:
        bp, lp = None, 0
    if not bp and not bs:
        return w
    core = w[lp:len(w) - ls]
    return (bp[2] if bp else ()) + core + (bs[2] if bs else ())


def candidates(cA, cB):
    pA, pB = _shares(cA), _shares(cB)
    topA = [w for w, _ in cA.most_common(TOPN)]
    topB = [w for w, _ in cB.most_common(TOPN)]
    sup = collections.defaultdict(float)
    for w in topA:
        for v in topB:
            if w == v:
                continue
            m = min(pA[w], pB[v])
            n = min(len(w), len(v))
            # shared stem at the start -> suffix rule
            i = 0
            while i < n and w[i] == v[i]:
                i += 1
                a, b = w[i:], v[i:]
                if 1 <= len(a) <= MAXA and len(b) <= MAXB and a != b:
                    sup[("s", a, b)] += m
            j = 0
            while j < n and w[-1 - j] == v[-1 - j]:
                j += 1
                a, b = w[:len(w) - j], v[:len(v) - j]
                if 1 <= len(a) <= MAXA and len(b) <= MAXB and a != b:
                    sup[("p", a, b)] += m
    ranked = sorted(sup.items(), key=lambda kv: (-kv[1], kv[0][0], "".join(kv[0][1]) + "|" + "".join(kv[0][2])))
    return [r for r, _ in ranked[:NCAND]], {r: s for r, s in ranked[:NCAND]}


def coverage(img_mass, pB):
    return sum(min(m, pB.get(v, 0.0)) for v, m in img_mass.items())


def learn(cA, cB, k=K):
    """Greedy rule learning on FIT counts.  Returns (rules, per-step log)."""
    pA, pB = _shares(cA), _shares(cB)
    cands, sup = candidates(cA, cB)
    words = list(pA)
    idx = collections.defaultdict(list)
    for w in words:
        for la in range(1, MAXA + 1):
            if len(w) > la:
                idx[("s", w[-la:])].append(w)
                idx[("p", w[:la])].append(w)
    rules = []
    img = {w: w for w in words}
    q = collections.defaultdict(float)
    for w in words:
        q[w] += pA[w]
    O = coverage(q, pB)
    log = [{"step": 0, "coverage_fit": O}]
    for step in range(1, k + 1):
        best = None
        for c in cands:
            if c in rules or any(r[0] == c[0] and r[1] == c[1] for r in rules):
                continue
            aff = idx.get((c[0], c[1]), ())
            if not aff:
                continue
            trial = rules + [c]
            delta_q = collections.defaultdict(float)
            for w in aff:
                nw = apply_rules(trial, w)
                if nw != img[w]:
                    delta_q[img[w]] -= pA[w]
                    delta_q[nw] += pA[w]
            if not delta_q:
                continue
            g = 0.0
            for v, d in delta_q.items():
                pb = pB.get(v, 0.0)
                g += min(q[v] + d, pb) - min(q[v], pb)
            if best is None or g > best[0] + 1e-15:
                best = (g, c)
        if best is None or best[0] < MIN_GAIN:
            break
        g, c = best
        rules.append(c)
        changed = 0
        for w in idx.get((c[0], c[1]), ()):
            nw = apply_rules(rules, w)
            if nw != img[w]:
                q[img[w]] -= pA[w]
                q[nw] += pA[w]
                img[w] = nw
                changed += 1
        O += g
        log.append({"step": step, "rule": rule_str(c), "gain_fit": g, "coverage_fit": O,
                    "support": sup[c], "types_changed_fit": changed})
    return rules, log


def rule_str(r):
    side, a, b = r
    fa = ".".join(a)
    fb = ".".join(b) if b else "0"
    return f"{'-' if side == 's' else ''}{fa}{'-' if side == 'p' else ''} -> {'-' if side == 's' else ''}{fb}{'-' if side == 'p' else ''}"


def recovered(learned, planted, ctx=2):
    """planted rule (side,a,b) recovered if a learned rule has same side and same change in <=ctx units of context."""
    out = []
    for (s, a, b) in planted:
        hit = None
        for (s2, a2, b2) in learned:
            if s2 != s:
                continue
            if s == "s":
                for c in range(0, ctx + 1):
                    if len(a2) == len(a) + c and len(b2) == len(b) + c and a2[c:] == a and b2[c:] == b and a2[:c] == b2[:c]:
                        hit = (s2, a2, b2)
            else:
                for c in range(0, ctx + 1):
                    if len(a2) == len(a) + c and len(b2) == len(b) + c and a2[:len(a)] == a and b2[:len(b)] == b \
                            and a2[len(a):] == b2[len(b):]:
                        hit = (s2, a2, b2)
        out.append({"planted": rule_str((s, a, b)), "recovered_by": rule_str(hit) if hit else None})
    return out


# ------------------------------------------------------------------ evaluation
def rankdata(x):
    x = np.asarray(x, float)
    o = np.argsort(x, kind="mergesort")
    r = np.empty(len(x))
    xs = x[o]
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and xs[j + 1] == xs[i]:
            j += 1
        r[o[i:j + 1]] = (i + j) / 2.0
        i = j + 1
    return r


def spearman(x, y):
    if len(x) < 3:
        return float("nan")
    rx, ry = rankdata(x), rankdata(y)
    if rx.std() == 0 or ry.std() == 0:
        return float("nan")
    return float(np.corrcoef(rx, ry)[0, 1])


def profiles(tokens, rules, cache):
    """HO neighbour (mapped on the A side) and position profiles per (side, type)."""
    def f(w):
        if w not in cache:
            cache[w] = apply_rules(rules, w)
        return cache[w]
    nb = collections.defaultdict(collections.Counter)
    pos = collections.defaultdict(lambda: np.zeros(4))   # li, lf, rel, n
    m = L.pair_mask(tokens, 1, "line")
    lines = collections.OrderedDict()
    for i, t in enumerate(tokens):
        lines.setdefault(t["ln"], []).append(i)
    for idxs in lines.values():
        n = len(idxs)
        for j, i in enumerate(idxs):
            t = tokens[i]
            if t["fit"]:
                continue
            key = (t["side"], t["u"])
            rel = j / (n - 1) if n > 1 else 0.5
            pos[key] += (1.0 if j == 0 else 0.0, 1.0 if j == n - 1 else 0.0, rel, 1.0)
    for i in range(len(tokens) - 1):
        if not m[i]:
            continue
        a, b = tokens[i], tokens[i + 1]
        if a["fit"] or b["fit"] or a["side"] != b["side"]:
            continue
        if a["side"] == "A":
            nb[("A", a["u"])][(">", f(b["u"]))] += 1
            nb[("A", b["u"])][("<", f(a["u"]))] += 1
        else:
            nb[("B", a["u"])][(">", b["u"])] += 1
            nb[("B", b["u"])][("<", a["u"])] += 1
    posv = {k: v[:3] / v[3] for k, v in pos.items()}
    return nb, posv


def cosine(c1, c2):
    if not c1 or not c2:
        return 0.0
    if len(c1) > len(c2):
        c1, c2 = c2, c1
    dot = sum(v * c2.get(k, 0) for k, v in c1.items())
    n1 = math.sqrt(sum(v * v for v in c1.values()))
    n2 = math.sqrt(sum(v * v for v in c2.values()))
    return dot / (n1 * n2) if n1 and n2 else 0.0


def partner_pool(v, cB, minc=MINC):
    c = cB[v]
    band = [x for x, k in cB.items() if k >= minc and x != v and c / 3 <= k <= 3 * c]
    t1 = [x for x in band if x[0] == v[0] and x[-1] == v[-1]]
    if len(t1) >= 3:
        return t1, 1
    t2 = [x for x in band if x[-1] == v[-1]]
    if len(t2) >= 3:
        return t2, 2
    return band, 3


def evaluate(tokens, rules, seed=7500, n_partner=N_PARTNER, context=True, cA_fit=None):
    """All held-out statistics for one pair corpus and one rule set."""
    cAf = cA_fit if cA_fit is not None else counts(tokens, "A", True)
    cAh, cBh = counts(tokens, "A", False), counts(tokens, "B", False)
    pAh, pBh = _shares(cAh), _shares(cBh)
    cache = {}

    def f(w):
        if w not in cache:
            cache[w] = apply_rules(rules, w)
        return cache[w]
    q = collections.defaultdict(float)
    for w, p in pAh.items():
        q[f(w)] += p
    O_f, O_id = coverage(q, pBh), coverage(pAh, pBh)
    G = O_f - O_id
    top = [w for w, _ in cAf.most_common(TOPEVAL)]
    x = [cAh[w] for w in top]
    rho_f = spearman(x, [cBh[f(w)] for w in top])
    rho_id = spearman(x, [cBh[w] for w in top])
    ch = [w for w in top if f(w) != w]
    rho_ch = spearman([cAh[w] for w in ch], [cBh[f(w)] for w in ch])
    # hit lift
    chh = [(w, k) for w, k in cAh.items() if k >= 2 and f(w) != w]
    tot = sum(k for _, k in chh)
    H = (sum(k for w, k in chh if cBh[f(w)] > 0) - sum(k for w, k in chh if cBh[w] > 0)) / tot if tot else float("nan")
    out = {"O_ho_identity": O_id, "O_ho_mapped": O_f, "G": G,
           "R_closed": G / (1 - O_id) if O_id < 1 else float("nan"),
           "rho_mapped": rho_f, "rho_identity": rho_id, "delta_rho": rho_f - rho_id,
           "rho_changed_pairs": rho_ch, "n_changed_top": len(ch), "hit_lift": H,
           "n_tokens": {"A_fit": sum(cAf.values()), "A_ho": sum(cAh.values()),
                        "B_fit": sum(counts(tokens, "B", True).values()), "B_ho": sum(cBh.values())}}
    if not context:
        return out
    nb, posv = profiles(tokens, rules, cache)
    pairs = [w for w in ch if cAh[w] >= MINC and cBh[f(w)] >= MINC]
    rng = np.random.default_rng(seed)
    obs_nb, obs_pos, null_nb, null_pos, plist = [], [], [], [], []
    tiers = collections.Counter()
    for w in pairs:
        v = f(w)
        pool, tier = partner_pool(v, cBh)
        if not pool:
            continue
        tiers[tier] += 1
        nA = nb[("A", w)]
        s_pool = np.array([cosine(nA, nb[("B", x)]) for x in pool])
        s_v = cosine(nA, nb[("B", v)])
        pw = posv[("A", w)]
        d_pool = np.array([np.abs(pw - posv[("B", x)]).sum() for x in pool])
        d_v = float(np.abs(pw - posv[("B", v)]).sum())
        obs_nb.append(s_v - s_pool.mean())
        obs_pos.append(d_pool.mean() - d_v)
        r = rng.integers(0, len(pool), n_partner)
        null_nb.append(s_pool[r] - s_pool.mean())
        null_pos.append(d_pool.mean() - d_pool[r])
        plist.append({"A": ".".join(w), "B": ".".join(v), "nA_ho": cAh[w], "nB_ho": cBh[v],
                      "nA_in_B_ho": cBh[w], "nB_in_A_ho": cAh[v], "tier": tier, "pool": len(pool),
                      "s_nb": s_v, "s_nb_pool": float(s_pool.mean()), "d_pos": d_v, "d_pos_pool": float(d_pool.mean())})
    out["n_pairs"] = len(obs_nb)
    out["pool_tiers"] = dict(tiers)
    out["pairs"] = plist
    for name, obs, null in (("C_nb", obs_nb, null_nb), ("C_pos", obs_pos, null_pos)):
        if not obs:
            out[name] = {"obs": float("nan"), "z": float("nan"), "p_emp": float("nan")}
            continue
        o = float(np.mean(obs))
        nd = np.mean(np.array(null), axis=0)
        sd = float(nd.std(ddof=1))
        out[name] = {"obs": o, "null_mean": float(nd.mean()), "null_sd": sd,
                     "z": (o - float(nd.mean())) / sd if sd > 0 else float("nan"),
                     "p_emp": float((1 + np.sum(nd >= o)) / (len(nd) + 1))}
    return out


def run_pair(tokens, k=K, context=True, seed=7500):
    cAf, cBf = counts(tokens, "A", True), counts(tokens, "B", True)
    rules, log = learn(cAf, cBf, k)
    ev = evaluate(tokens, rules, seed=seed, context=context, cA_fit=cAf)
    return {"rules": [rule_str(r) for r in rules], "rules_raw": [[r[0], list(r[1]), list(r[2])] for r in rules],
            "learn_log": log, **ev}


def zsumm(obs, vals):
    v = np.asarray([x for x in vals if x == x], float)
    if len(v) < 2:
        return {"obs": obs, "n": int(len(v))}
    m, s = float(v.mean()), float(v.std(ddof=1))
    return {"obs": obs, "null_mean": m, "null_sd": s, "z": (obs - m) / s if s > 0 else float("nan"),
            "ratio": obs / m if m else float("nan"), "null_max": float(v.max()), "n": int(len(v)),
            "p_emp": float((1 + np.sum(v >= obs)) / (len(v) + 1)), "above_all": bool(obs > v.max())}


def norm_p(z):
    if z != z:
        return 1.0
    return 0.5 * math.erfc(z / math.sqrt(2))


def holm(pvals, alpha=0.05):
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    out, ok = {}, True
    for i, (k, p) in enumerate(items):
        thr = alpha / (m - i)
        ok = ok and p <= thr
        out[k] = {"p": p, "threshold": thr, "reject": ok}
    return out


def jdump(obj, path):
    def conv(o):
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, tuple):
            return list(o)
        raise TypeError(type(o))
    path.parent.mkdir(exist_ok=True)
    with open(path, "w") as fh:
        json.dump(obj, fh, indent=1, default=conv, allow_nan=True)
