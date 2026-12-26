#!/usr/bin/env python3
"""Round 62 shared code (prereg scripts62/PREREG62_DENOMINATIONS.md).

Word tiers (d = 1, one-loop gallows = 2, two-loop gallows = 3), corpora (Voynich 10b, Culpeper
positive control, simulated recipe text, standard controls) and the tests:
  p1b  concentration of unit-class tokens on recipe-like pages (page-label permutation)
  p2   larger-before-smaller order of unit tokens within a line (within-line shuffle)
  p3   quantity-slot closedness of the neighbour distribution (shuffle + comparator classes)
  p4   descriptive: tiers at paragraph / recipe starts
Every test takes a lib10-format token list plus a tier function, so Voynich, controls and the
simulation run through identical code.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, json, math, random, pathlib, collections
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts10"))
sys.path.insert(0, str(BASE / "scripts23"))
sys.path.insert(0, str(BASE / "scripts38"))
import lib10 as L  # noqa: E402

RES = BASE / "results62"
RES.mkdir(exist_ok=True)
VERSION = "10b"
SEED = 62
N_PERM_P1 = 10000
N_PERM_P2 = 10000
N_PERM_P3 = 1000
N_COMP = 1000
N_SHUF_COMP = 20
ALPHA = 0.01
RECIPE_SECTIONS = ("pharmaceutical", "stars")
TIER_V = {"d": 1, "k": 2, "f": 2, "ckh": 2, "cfh": 2, "t": 3, "p": 3, "cth": 3, "cph": 3}
TIER_V_PLAIN = {"d": 1, "k": 2, "f": 2, "t": 3, "p": 3}
FAM = {1: {"d"}, 2: {"k", "f", "ckh", "cfh"}, 3: {"t", "p", "cth", "cph"}}
SIGN_TIER = {"ʒ": 1, "℥": 2, "℔": 3, "℈": 0.5, "gr": 0.25}
SIGN_NAME = {"ʒ": "dram", "℥": "ounce", "℔": "pound", "℈": "scruple", "gr": "grain"}


def dump(name, obj):
    json.dump(obj, open(RES / name, "w"), indent=1, ensure_ascii=False, default=float)


# ------------------------------------------------------------------ tiers
def tier_voynich(t, table=TIER_V):
    return max([table.get(g, 0) for g in t["u"]] + [0])


def tier_voynich_plain(t):
    return tier_voynich(t, TIER_V_PLAIN)


def tier_voynich_exclusive(t):
    fams = {k for k, s in FAM.items() if any(g in s for g in t["u"])}
    if len(fams) > 1:
        return None
    return next(iter(fams)) if fams else 0


def tier_sign(t):
    return SIGN_TIER.get(t["w"], 0)


def letter_tier_fn(letters):
    """letters = (tier1_letter, tier2_letter, tier3_letter) for the language controls."""
    a, b, c = letters

    def f(t):
        u = t["u"]
        return 3 if c in u else (2 if b in u else (1 if a in u else 0))
    return f


# ------------------------------------------------------------------ corpora
_C = {}


def voynich():
    if "v" not in _C:
        _C["v"] = L.load_corpus("voynich_running", version=VERSION)
    return _C["v"]


def recipe_line_len():
    v = voynich()
    sizes = [len(ix) for ix in L.groups([t for t in v if t["se"] in RECIPE_SECTIONS], "ln")]
    return int(round(sum(sizes) / len(sizes)))


def culpeper(line_len=None):
    line_len = line_len or recipe_line_len()
    d = json.load(open(BASE / "data62" / "culpeper_tokens.json"))
    out = []
    for p in d["pages"]:
        ws = p["words"]
        for k, (w, did) in enumerate(ws):
            out.append({"w": w, "u": [w] if w in SIGN_TIER else list(w), "pg": p["pg"],
                        "ln": f"{p['pg']}#{k // line_len}", "li": k % line_len == 0,
                        "lf": k % line_len == line_len - 1 or k == len(ws) - 1,
                        "pi": k == 0 or ws[k - 1][1] != did, "brk": False, "se": p["se"],
                        "div": did, "cu": None, "hd": None})
    return out


def simulate_recipe(seed=SEED):
    """Simulated recipe text on the voynich_running 10b skeleton (prereg 'pipeline check')."""
    rng = random.Random(seed)
    v = voynich()
    nv = 1500
    zipf = np.array([1.0 / (r + 1) for r in range(nv)])
    zipf /= zipf.sum()
    ingred = [f"ing{i}" for i in range(nv)]
    fill = [f"fil{i}" for i in range(nv)]
    nums = [f"num{i}" for i in range(8)]
    units = {1: "U1", 2: "U2", 3: "U3"}
    nprng = np.random.default_rng(seed)

    def zdraw(pool):
        return pool[int(nprng.choice(nv, p=zipf))]

    def entry():
        if rng.random() < 0.3:
            a, b = sorted(rng.sample([1, 2, 3], 2), reverse=True)
            return [zdraw(ingred), units[a], rng.choice(nums), units[b], rng.choice(nums)]
        tr = rng.choices([1, 2, 3], weights=[0.5, 0.3, 0.2])[0]
        return [zdraw(ingred), units[tr], rng.choice(nums)]

    out = []
    for lidx in L.groups(v, "ln"):
        n = len(lidx)
        recipe = v[lidx[0]]["se"] in RECIPE_SECTIONS
        words = []
        while len(words) < n:
            if recipe:
                words += entry() if rng.random() < 0.6 else [zdraw(fill)]
            else:
                words += entry() if rng.random() < 0.12 else [zdraw(fill)]
        for i, w in zip(lidx, words[:n]):
            t = dict(v[i])
            t["w"], t["u"] = w, [w]
            out.append(t)
    return out


SIM_TIER = {"U1": 1, "U2": 2, "U3": 3}


def tier_sim(t):
    return SIM_TIER.get(t["w"], 0)


def word_share(tokens, pred):
    return sum(1 for t in tokens if pred(t)) / len(tokens)


def match_letters(tokens, targets):
    """Greedy: for each target share (tier1, tier2, tier3) the unused letter whose
    word-containing share is closest."""
    letters = sorted({g for t in tokens for g in t["u"]})
    share = {g: 0 for g in letters}
    for t in tokens:
        for g in set(t["u"]):
            share[g] += 1
    n = len(tokens)
    share = {g: c / n for g, c in share.items()}
    used, out = set(), []
    for tg in targets:
        g = min((g for g in letters if g not in used), key=lambda g: (abs(share[g] - tg), g))
        used.add(g)
        out.append((g, share[g]))
    return out


# ------------------------------------------------------------------ P1
def p1a(tokens, tier_fn, recipe_fn):
    rows = {}
    secs = sorted({t["se"] for t in tokens})
    for name, sel in [("recipe_like", recipe_fn), ("other", lambda t: not recipe_fn(t))] + \
            [(s, (lambda s: lambda t: t["se"] == s)(s)) for s in secs]:
        sub = [t for t in tokens if sel(t)]
        if not sub:
            continue
        c = collections.Counter(tier_fn(t) for t in sub)
        n = len(sub)
        rows[name] = {"n": n, "counts": {str(k): c[k] for k in sorted(c, key=lambda x: (x is None, x or 0))},
                      "unit_share": sum(v for k, v in c.items() if k) / n}
    return rows


def p1b(tokens, unit_pred, recipe_fn, n_perm=N_PERM_P1, seed=SEED, cell=None):
    toks = [t for t in tokens if cell is None or cell(t)]
    pages = sorted({t["pg"] for t in toks})
    pix = {p: i for i, p in enumerate(pages)}
    ntok = np.zeros(len(pages))
    nun = np.zeros(len(pages))
    rec = np.zeros(len(pages), bool)
    for t in toks:
        i = pix[t["pg"]]
        ntok[i] += 1
        nun[i] += bool(unit_pred(t))
        rec[i] |= bool(recipe_fn(t))
    k = int(rec.sum())
    if k == 0 or k == len(pages):
        return {"n_pages": len(pages), "k": k, "note": "no contrast"}

    def D(mask):
        return nun[mask].sum() / ntok[mask].sum() - nun[~mask].sum() / ntok[~mask].sum()
    obs = D(rec)
    rng = np.random.default_rng(seed)
    null = np.empty(n_perm)
    for b in range(n_perm):
        m = np.zeros(len(pages), bool)
        m[rng.choice(len(pages), k, replace=False)] = True
        null[b] = D(m)
    p = (1 + (null >= obs).sum()) / (n_perm + 1)
    r_in = nun[rec].sum() / ntok[rec].sum()
    r_out = nun[~rec].sum() / ntok[~rec].sum()
    return {"n_pages": len(pages), "k_recipe_pages": k, "share_recipe": r_in, "share_other": r_out,
            "ratio": r_in / r_out if r_out else None, "D": obs, "null_mean": null.mean(),
            "null_sd": null.std(), "z": (obs - null.mean()) / null.std() if null.std() else None,
            "p_one_sided": p, "n_perm": n_perm}


# ------------------------------------------------------------------ P2
def _line_tier_seqs(tokens, tier_fn, scope):
    seqs = []
    for idx in L.groups(tokens, "ln"):
        if not scope(tokens[idx[0]]):
            continue
        s = [tier_fn(tokens[i]) for i in idx]
        s = [x for x in s if x]          # None (exclusive variant) and 0 dropped
        if len(set(s)) > 1:
            seqs.append(s)
    return seqs


def _desc_minus_asc(mat):
    """mat: (B, n, m) tiers; returns (B,) sum over lines and i<j of sign(a_i - a_j)."""
    m = mat.shape[2]
    tot = np.zeros(mat.shape[0])
    for i in range(m - 1):
        tot += np.sign(mat[:, :, i:i + 1] - mat[:, :, i + 1:]).sum(axis=(1, 2))
    return tot


def p2(tokens, tier_fn, scope=lambda t: True, n_perm=N_PERM_P2, seed=SEED, batch=200):
    seqs = _line_tier_seqs(tokens, tier_fn, scope)
    if not seqs:
        return {"n_lines": 0}
    bylen = collections.defaultdict(list)
    for s in seqs:
        bylen[len(s)].append(s)
    mats = {m: np.array(v, float) for m, v in bylen.items()}
    obs = sum(_desc_minus_asc(M[None])[0] for M in mats.values())
    npairs = 0
    desc = asc = 0
    for s in seqs:
        for i in range(len(s)):
            for j in range(i + 1, len(s)):
                if s[i] > s[j]:
                    desc += 1
                elif s[i] < s[j]:
                    asc += 1
    npairs = desc + asc
    rng = np.random.default_rng(seed)
    null = np.zeros(n_perm)
    done = 0
    while done < n_perm:
        b = min(batch, n_perm - done)
        tot = np.zeros(b)
        for m, M in mats.items():
            keys = rng.random((b, M.shape[0], m))
            order = np.argsort(keys, axis=2)
            P = np.take_along_axis(np.broadcast_to(M, (b,) + M.shape), order, axis=2)
            tot += _desc_minus_asc(P)
        null[done:done + b] = tot
        done += b
    S = obs / npairs
    nS = null / npairs
    p = (1 + (null >= obs - 1e-9).sum()) / (n_perm + 1)
    return {"n_lines": len(seqs), "desc": desc, "asc": asc, "S": S, "null_mean": nS.mean(),
            "null_sd": nS.std(), "z": (S - nS.mean()) / nS.std() if nS.std() else None,
            "p_one_sided": p, "n_perm": n_perm}


def p2_adjacent(tokens, tier_fn, scope=lambda t: True, n_perm=1000, seed=SEED):
    """Secondary: adjacent word pairs (same line, no brk) both unit-class, different tiers."""
    toks = [t for t in tokens if scope(t)]
    tiers = np.array([(tier_fn(t) or 0) for t in toks], float)
    lines = L._run_ids(toks, "ln")
    brk = np.array([bool(t.get("brk")) for t in toks])
    valid = (lines[1:] == lines[:-1]) & ~brk[1:]

    def stat(tr):
        a, b = tr[:-1], tr[1:]
        ok = valid & (a > 0) & (b > 0) & (a != b)
        return int((ok & (a > b)).sum()), int((ok & (a < b)).sum())
    d0, a0 = stat(tiers)
    obs = (d0 - a0) / max(1, d0 + a0)
    rng = np.random.default_rng(seed)
    null = np.empty(n_perm)
    for b in range(n_perm):
        perm = np.lexsort((rng.random(len(toks)), lines))
        d, a = stat(tiers[perm])
        null[b] = (d - a) / max(1, d + a)
    return {"desc": d0, "asc": a0, "S": obs, "null_mean": null.mean(), "null_sd": null.std(),
            "p_one_sided": (1 + (null >= obs - 1e-12).sum()) / (n_perm + 1), "n_perm": n_perm}


# ------------------------------------------------------------------ P3
class SlotData:
    def __init__(self, tokens):
        self.tokens = tokens
        types = {}
        self.wid = np.array([types.setdefault(t["w"], len(types)) for t in tokens])
        self.types = list(types)
        self.ntypes = len(types)
        self.lines = L._run_ids(tokens, "ln")
        brk = np.array([bool(t.get("brk")) for t in tokens])
        # pair (i, i+1) usable
        self.valid = (self.lines[1:] == self.lines[:-1]) & ~brk[1:]
        self.type_count = np.bincount(self.wid, minlength=self.ntypes)

    def shuffles(self, n, seed):
        rng = np.random.default_rng(seed)
        for _ in range(n):
            perm = np.lexsort((rng.random(len(self.wid)), self.lines))
            yield self.wid[perm]


def _H(ids, ntypes):
    c = np.bincount(ids, minlength=ntypes)
    c = c[c > 0].astype(float)
    p = c / c.sum()
    return float(-(p * np.log2(p)).sum()), len(c), int(c.sum())


def neigh_H(sd, w, member, direction):
    """member: bool array over types. Entropy of next/prev neighbour word ids of member tokens."""
    if direction == "next":
        m = sd.valid & member[w[:-1]]
        nb = w[1:][m]
    else:
        m = sd.valid & member[w[1:]]
        nb = w[:-1][m]
    if len(nb) == 0:
        return float("nan"), 0, 0
    return _H(nb, sd.ntypes)


def p3_class(sd, member, n_perm=N_PERM_P3, seed=SEED):
    out = {}
    for d in ("prev", "next"):
        h0, ntyp, n = neigh_H(sd, sd.wid, member, d)
        hs = np.array([neigh_H(sd, w, member, d)[0] for w in sd.shuffles(n_perm, seed)])
        g = (hs.mean() - h0) / hs.mean()
        out[d] = {"H_obs": h0, "H_null_mean": hs.mean(), "H_null_sd": hs.std(), "g": g,
                  "z": (hs.mean() - h0) / hs.std() if hs.std() else None, "n_pairs": n,
                  "neighbour_types": ntyp, "ttr": ntyp / n if n else None}
    closed = max(("prev", "next"), key=lambda d: out[d]["g"])
    out["closed_side"] = closed
    out["open_side"] = "next" if closed == "prev" else "prev"
    out["n_tokens"] = int(sd.type_count[member].sum())
    return out


def comparator_sets(sd, pool_member, target, n, seed, tol=0.02):
    rng = random.Random(seed)
    pool = [i for i in range(sd.ntypes) if pool_member[i]]
    lo, hi = target * (1 - tol), target * (1 + tol)
    sets, tries = [], 0
    while len(sets) < n and tries < n * 50:
        tries += 1
        rng.shuffle(pool)
        tot, chosen = 0, []
        for i in pool:
            c = sd.type_count[i]
            if tot + c > hi:
                continue
            chosen.append(i)
            tot += c
            if tot >= lo:
                break
        if lo <= tot <= hi:
            m = np.zeros(sd.ntypes, bool)
            m[chosen] = True
            sets.append(m)
    return sets


def _comp_worker(args):
    tokens_key, comps, side, n_shuf, seed = args
    sd = _SD_CACHE[tokens_key]
    shuf = list(sd.shuffles(n_shuf, seed))
    res = []
    for m in comps:
        h0, ntyp, n = neigh_H(sd, sd.wid, m, side)
        hs = np.array([neigh_H(sd, w, m, side)[0] for w in shuf])
        res.append(((hs.mean() - h0) / hs.mean(), ntyp / n if n else float("nan")))
    return res


_SD_CACHE = {}


def p3(tokens, classes, pool_pred, key, n_perm=N_PERM_P3, n_comp=N_COMP, seed=SEED, workers=16):
    """classes: {name: predicate on token}; pool_pred: comparator pool predicate on token
    (applied by type: a type is in the pool if its first token satisfies it)."""
    import multiprocessing as mp
    sd = SlotData(tokens)
    _SD_CACHE[key] = sd
    first = {}
    for t, i in zip(tokens, sd.wid):
        first.setdefault(int(i), t)
    pool = np.array([bool(pool_pred(first[i])) for i in range(sd.ntypes)])
    out = {}
    for ci, (name, pred) in enumerate(classes.items()):
        member = np.array([bool(pred(first[i])) for i in range(sd.ntypes)])
        r = p3_class(sd, member, n_perm, seed)
        side = r["closed_side"]
        comps = comparator_sets(sd, pool, r["n_tokens"], n_comp, seed + ci)
        chunks = [comps[i::workers] for i in range(workers)]
        with mp.get_context("fork").Pool(workers) as P:
            parts = P.map(_comp_worker, [(key, ch, side, N_SHUF_COMP, seed + 1000 + j)
                                          for j, ch in enumerate(chunks)])
        cg = np.array([g for part in parts for g, _ in part])
        cttr_open = None
        g_obs = r[side]["g"]
        p_comp = (1 + (cg >= g_obs).sum()) / (len(cg) + 1)
        # open side: comparator TTR on the open side
        oside = r["open_side"]
        with mp.get_context("fork").Pool(workers) as P:
            parts_o = P.map(_comp_worker, [(key, ch, oside, 2, seed + 2000 + j)
                                            for j, ch in enumerate(chunks)])
        cttr_open = np.array([tt for part in parts_o for _, tt in part])
        r["comparator"] = {"n": len(cg), "g_mean": float(cg.mean()) if len(cg) else None,
                           "g_sd": float(cg.std()) if len(cg) else None,
                           "g_p99": float(np.percentile(cg, 99)) if len(cg) else None,
                           "p_comp": p_comp,
                           "open_ttr_obs": r[oside]["ttr"],
                           "open_ttr_comp_mean": float(np.nanmean(cttr_open)) if len(cttr_open) else None,
                           "open_ttr_comp_share_below_obs": float(np.nanmean(cttr_open < r[oside]["ttr"]))
                           if len(cttr_open) else None}
        r["pass_shuffle_z3"] = bool(r[side]["z"] is not None and r[side]["z"] >= 3)
        out[name] = r
    ps = {n: (out[n]["comparator"]["p_comp"] if out[n]["pass_shuffle_z3"] else 1.0) for n in out}
    adj = holm(ps)
    for n in out:
        out[n]["p_comp_holm"] = adj[n]
        out[n]["pass"] = bool(out[n]["pass_shuffle_z3"] and adj[n] < ALPHA)
    out["_pass"] = any(out[n]["pass"] for n in classes)
    out["_min_adj_p"] = min(adj.values())
    return out


# ------------------------------------------------------------------ P4
def p4_voynich(tokens, tier_fn, n_perm=N_PERM_P1, seed=SEED):
    tiers = np.array([tier_fn(t) for t in tokens])
    pi = np.array([bool(t.get("pi")) for t in tokens])
    li = np.array([bool(t.get("li")) for t in tokens])
    out = {}
    for name, mask in [("paragraph_initial", pi), ("line_initial_not_par", li & ~pi)]:
        rest = ~mask if name == "paragraph_initial" else (~li)
        a = float((tiers[mask] == 3).mean())
        b = float((tiers[rest] == 3).mean())
        out[name] = {"n": int(mask.sum()), "tier3_share": a, "tier3_share_rest": b,
                     "tier_dist": {str(k): int((tiers[mask] == k).sum()) for k in range(4)},
                     "tier_dist_rest": {str(k): int((tiers[rest] == k).sum()) for k in range(4)}}
    # first unit-class word of each paragraph vs later unit-class words
    first, later = [], []
    par_key = "par" if "par" in tokens[0] else "div"
    seen = set()
    for t, tr in zip(tokens, tiers):
        if not tr:
            continue
        k = t.get(par_key)
        if k in seen:
            later.append(tr)
        else:
            seen.add(k)
            first.append(tr)
    first, later = np.array(first), np.array(later)
    obs = float((first == 3).mean() - (later == 3).mean())
    allv = np.concatenate([first, later])
    rng = np.random.default_rng(seed)
    null = np.empty(n_perm)
    for b in range(n_perm):
        rng.shuffle(allv)
        null[b] = (allv[:len(first)] == 3).mean() - (allv[len(first):] == 3).mean()
    out["first_unit_of_paragraph"] = {
        "n_first": len(first), "n_later": len(later),
        "tier3_share_first": float((first == 3).mean()), "tier3_share_later": float((later == 3).mean()),
        "dist_first": {str(k): int((first == k).sum()) for k in (1, 2, 3)},
        "dist_later": {str(k): int((later == k).sum()) for k in (1, 2, 3)},
        "p_info": (1 + (null >= obs).sum()) / (n_perm + 1)}
    return out


def holm(pdict, alpha=ALPHA):
    items = sorted(pdict.items(), key=lambda kv: kv[1])
    m = len(items)
    adj, run = {}, 0.0
    for i, (k, p) in enumerate(items):
        run = max(run, min(1.0, (m - i) * p))
        adj[k] = run
    return adj
