#!/usr/bin/env python3
"""Round 36 part A (amendment A2): substitution families / interchanging symbols.
A1 pair rate, A2 twins (same line/paragraph/page beyond a within-section page shuffle),
A3 free vs positional (slot and preceding-unit distributions, side label permuted within
pair), rare-unit one-unit variants.  Positive control: Bede with planted free and
positional variants.  Comparators: unplanted Bede/Italian (rank-matched swaps), Timm.
Writes results36/a_substitution.json."""
import sys, pathlib, random, collections
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common36 as C

N_PERM = 5000  # deviation D3: 12 swaps under Holm need p_min*12 < 0.01 (1,000 gives 0.012)
N_RARE = 1000
SWAPS = {  # name: (X, Y, where)  where = any | initial | final
    "qo/o": (["qo"], ["o"], "initial"), "ch/sh": (["ch"], ["sh"], "any"),
    "k/t": (["k"], ["t"], "any"), "p/f": (["p"], ["f"], "any"),
    "cth/ckh": (["cth"], ["ckh"], "any"), "e/ee": (["e"], ["e", "e"], "any"),
    "i/ii": (["i"], ["i", "i"], "any"), "a/o": (["a"], ["o"], "any"),
    "y/o": (["y"], ["o"], "any"), "d/s": (["d"], ["s"], "any"),
    "l/r": (["l"], ["r"], "any"), "n/r": (["n"], ["r"], "final"),
}


def variants(u, X, Y, where):
    k = len(X)
    out = []
    for i in range(len(u) - k + 1):
        if u[i:i + k] != X:
            continue
        if where == "initial" and i != 0:
            continue
        if where == "final" and i + k != len(u):
            continue
        out.append(tuple(u[:i] + Y + u[i + k:]))
    return out


def find_pairs(tokens, swaps):
    types = {}
    for t in tokens:
        types.setdefault(tuple(t["u"]), t["w"])
    tset = set(types)
    pairs = {}
    for name, (X, Y, where) in swaps.items():
        ps = set()
        elig = 0
        for u in types:
            vs = variants(list(u), X, Y, where)
            if vs:
                elig += 1
            for v in vs:
                if v in tset and v != u:
                    ps.add((types[u], types[v]))
        pairs[name] = (sorted(ps), elig)
    return pairs


def side_tokens(tokens):
    lines = C.to_lines(tokens)
    slot, prev = {}, {}
    k = 0
    for _, l in lines:
        n = len(l)
        for i, t in enumerate(l):
            slot[id(t)] = C.slot_abs(i, n) if n >= 3 else -1
            prev[id(t)] = (l[i - 1]["u"][-1] if i > 0 else "#")
    return slot, prev


def analyse(tokens, swaps, seed, n_perm=N_PERM):
    pairs = find_pairs(tokens, swaps)
    W, wmap = C.enc([t["w"] for t in tokens])
    V = int(W.max()) + 1
    sec, _ = C.enc([t.get("se") or "x" for t in tokens])
    conts = {"page": C.enc([t["pg"] for t in tokens])[0],
             "paragraph": C.enc([t.get("par") or t["pg"] for t in tokens])[0],
             "line": C.enc([t["ln"] for t in tokens])[0]}
    plist, pswap = [], []
    names = list(swaps)
    for si, nm in enumerate(names):
        for a, b in pairs[nm][0]:
            plist.append((wmap[a], wmap[b]))
            pswap.append(si)
    out = {nm: {"pairs": len(pairs[nm][0]), "eligible_types": pairs[nm][1],
                "pair_share": len(pairs[nm][0]) / max(1, pairs[nm][1]),
                "examples": [f"{a}~{b}" for a, b in pairs[nm][0][:8]]} for nm in names}
    if not plist:
        return out
    pa = np.array([p[0] for p in plist])
    pb = np.array([p[1] for p in plist])
    pswap = np.array(pswap)
    order = np.argsort(pa, kind="stable")
    pa_s, pb_s, ps_s = pa[order], pb[order], pswap[order]
    deg = np.bincount(pa_s, minlength=V)
    start = np.concatenate([[0], np.cumsum(deg)[:-1]])

    def twin_counts(w, cont):
        K = np.unique(cont.astype(np.int64) * V + w)
        kw, kc = K % V, K // V
        d = deg[kw]
        rep = np.repeat(np.arange(len(K)), d)
        if len(rep) == 0:
            return np.zeros(len(names))
        offs = np.arange(len(rep)) - np.repeat(np.cumsum(d) - d, d)
        idx = start[kw[rep]] + offs
        q = kc[rep] * V + pb_s[idx]
        pos = np.searchsorted(K, q)
        pos[pos >= len(K)] = 0
        found = K[pos] == q
        return np.bincount(ps_s[idx][found], minlength=len(names)).astype(float)

    rng = np.random.default_rng(seed)
    obs = {lv: twin_counts(W, c) for lv, c in conts.items()}
    null = {lv: np.zeros((n_perm, len(names))) for lv in conts}
    for k in range(n_perm):
        perm = C.within_group_perm(sec, rng)
        Wp = np.empty_like(W)
        # tokens of a section are permuted among that section's positions
        srt = np.argsort(sec, kind="stable")
        Wp[srt] = W[perm]
        for lv, c in conts.items():
            null[lv][k] = twin_counts(Wp, c)
    for lv in conts:
        ps = []
        for j, nm in enumerate(names):
            r = C.null_summary(obs[lv][j], null[lv][:, j], lower=False)
            out[nm][f"twins_{lv}"] = r
            ps.append(r["p"])
        adj = C.holm(ps)
        for j, nm in enumerate(names):
            out[nm][f"twins_{lv}"]["p_holm"] = adj[j]
    for nm in names:
        out[nm]["twin"] = out[nm]["twins_page"]["p_holm"] < C.ALPHA
    # A3 free vs positional
    slot, prev = side_tokens(tokens)
    occ = collections.defaultdict(list)
    for t in tokens:
        occ[t["w"]].append(t)
    pv, pu = {}, {}
    for j, nm in enumerate(names):
        S, P, side, grp = [], [], [], []
        for g, (a, b) in enumerate(pairs[nm][0]):
            for s_, w in ((0, a), (1, b)):
                for t in occ[w]:
                    S.append(slot[id(t)])
                    P.append(prev[id(t)])
                    side.append(s_)
                    grp.append(g)
        if len(side) < 40 or sum(side) < 10 or len(side) - sum(side) < 10:
            out[nm]["position"] = {"skipped": True, "n": len(side)}
            pv[nm] = pu[nm] = 1.0
            continue
        S = np.array(S)
        Pc, _ = C.enc(P)
        side = np.array(side)
        grp = np.array(grp)

        def tv(lab, f, msk):
            f, lab = f[msk], lab[msk]
            K = int(f.max()) + 1
            a = np.bincount(f[lab == 0], minlength=K).astype(float)
            b = np.bincount(f[lab == 1], minlength=K).astype(float)
            if a.sum() == 0 or b.sum() == 0:
                return 0.0
            return 0.5 * np.abs(a / a.sum() - b / b.sum()).sum()
        ms = S >= 0
        Sm = np.where(ms, S, 0)
        allm = np.ones(len(side), bool)
        oS, oP = tv(side, Sm, ms), tv(side, Pc, allm)
        nS, nP = [], []
        for _ in range(n_perm):
            lab = side[C.within_group_perm(grp, rng)]
            lab2 = np.empty_like(lab)
            srt = np.argsort(grp, kind="stable")
            lab2[srt] = lab
            nS.append(tv(lab2, Sm, ms))
            nP.append(tv(lab2, Pc, allm))
        rS = C.null_summary(oS, nS, lower=False)
        rP = C.null_summary(oP, nP, lower=False)
        sd = collections.Counter()
        for s_, x in zip(side[ms], S[ms]):
            sd[(int(s_), C.ABS[x])] += 1
        out[nm]["position"] = {"slot_tv": rS, "prev_unit_tv": rP, "n": int(len(side)),
                               "X_side_P1_share": sd[(0, "P1")] / max(1, sum(v for (s_, _), v in sd.items() if s_ == 0)),
                               "Y_side_P1_share": sd[(1, "P1")] / max(1, sum(v for (s_, _), v in sd.items() if s_ == 1))}
        pv[nm], pu[nm] = rS["p"], rP["p"]
    act = [nm for nm in names if nm in pv]
    aS, aP = C.holm([pv[n] for n in act]), C.holm([pu[n] for n in act])
    for nm, x, y in zip(act, aS, aP):
        if out[nm]["position"].get("skipped"):
            out[nm]["class"] = "too few"
            continue
        out[nm]["position"]["slot_p_holm"] = x
        out[nm]["position"]["prev_p_holm"] = y
        if x < C.ALPHA or y < C.ALPHA:
            out[nm]["class"] = "positional"
        elif pv[nm] >= 0.05 and pu[nm] >= 0.05:
            out[nm]["class"] = "free"
        else:
            out[nm]["class"] = "undetermined"
    return out


# ------------------------------------------------------------------ controls
def rank_letters(tokens):
    c = collections.Counter(g for t in tokens for g in t["u"])
    return [g for g, _ in c.most_common()]


def rank_initials(tokens):
    c = collections.Counter(t["u"][0] for t in tokens)
    return [g for g, _ in c.most_common()]


def matched_swaps(voy, ctrl):
    """map each Voynich swap to control letters at the same frequency rank"""
    vr, cr = rank_letters(voy), rank_letters(ctrl)
    vi, ci = rank_initials(voy), rank_initials(ctrl)
    out = {}
    for nm, (X, Y, where) in SWAPS.items():
        def m(seq, initial):
            res = []
            for g in seq:
                if initial:
                    r = vi.index(g) if g in vi else None
                    res.append(ci[r] if r is not None and r < len(ci) else None)
                else:
                    r = vr.index(g) if g in vr else None
                    res.append(cr[r] if r is not None and r < len(cr) else None)
            return res
        ini = where == "initial"
        x, y = m(X, ini), m(Y, ini)
        if None in x or None in y or x == y:
            continue
        out[nm] = (x, y, where)
    return out


def plant(tokens, sw_free, sw_pos, seed):
    """free: 50% of occurrences of words containing X1 get one X1 -> Y1 (first occurrence);
    positional: line-initial words starting with X2 get X2 -> Y2."""
    rng = random.Random(seed)
    out = []
    X1, Y1 = sw_free
    X2, Y2 = sw_pos
    for t in tokens:
        u = list(t["u"])
        if t["li"] and u and u[0] == X2:
            u = [Y2] + u[1:]
        elif X1 in u and rng.random() < 0.5:
            i = u.index(X1)
            u = u[:i] + [Y1] + u[i + 1:]
        t = dict(t)
        t["u"], t["w"] = u, "".join(u)
        out.append(t)
    return out


def rare_units(tokens, seed, n=N_RARE):
    cnt = collections.Counter(g for t in tokens for g in t["u"])
    tot = sum(cnt.values())
    rare = {g for g, c in cnt.items() if c / tot < 0.001}
    common = [g for g, c in cnt.most_common(20)]
    wf = collections.Counter(t["w"] for t in tokens)
    types = {t["w"]: t["u"] for t in tokens}
    tset = set(types)

    def has_var(u, i):
        for g in common:
            v = "".join(u[:i] + [g] + u[i + 1:])
            if v != "".join(u) and v in tset:
                return True
        v = "".join(u[:i] + u[i + 1:])
        return bool(v) and v in tset

    rw = [w for w, u in types.items() if any(g in rare for g in u)]
    obs = np.mean([has_var(types[w], next(i for i, g in enumerate(types[w]) if g in rare))
                   for w in rw]) if rw else float("nan")
    band = lambda c: 0 if c == 1 else (1 if c <= 3 else 2)
    pool = collections.defaultdict(list)
    for w, u in types.items():
        if not any(g in rare for g in u):
            pool[(len(u), band(wf[w]))].append(w)
    rng = random.Random(seed)
    null = []
    for _ in range(n):
        vals = []
        for w in rw:
            cand = pool.get((len(types[w]), band(wf[w]))) or pool.get((len(types[w]), 0)) or []
            if not cand:
                continue
            m = rng.choice(cand)
            vals.append(has_var(types[m], rng.randrange(len(types[m]))))
        null.append(np.mean(vals))
    # same page: rare-unit tokens with a one-unit variant on their own page, vs page shuffle
    def var_set(u):
        vs = set()
        for i, g in enumerate(u):
            if g not in rare:
                continue
            for c in common:
                vs.add("".join(u[:i] + [c] + u[i + 1:]))
            vs.add("".join(u[:i] + u[i + 1:]))
        vs.discard("".join(u))
        return vs & tset
    vsets = {w: var_set(types[w]) for w in rw}
    ridx = [i for i, t in enumerate(tokens) if t["w"] in vsets and vsets[t["w"]]]
    pages = [t["pg"] for t in tokens]
    secs = [t.get("se") or "x" for t in tokens]

    def page_rate(words):
        ps = collections.defaultdict(set)
        for w, p in zip(words, pages):
            ps[p].add(w)
        hits = sum(1 for i in ridx if vsets[tokens[i]["w"]] & ps[pages[i]])
        return hits / max(1, len(ridx))
    words = [t["w"] for t in tokens]
    o_pg = page_rate(words)
    bysec = collections.defaultdict(list)
    for i, s_ in enumerate(secs):
        bysec[s_].append(i)
    nl = []
    for _ in range(200):
        wp = words[:]
        for idx in bysec.values():
            ws = [words[i] for i in idx]
            rng.shuffle(ws)
            for i, w in zip(idx, ws):
                wp[i] = w
        # the rare token itself keeps its position (it is the query), only the page context moves
        for i in ridx:
            wp[i] = words[i]
        nl.append(page_rate(wp))
    same_page = C.null_summary(o_pg, nl, lower=False)
    same_page["n_tokens"] = len(ridx)
    return {"rare_units": sorted(rare), "n_rare_unit_word_types": len(rw),
            "variant_same_page_200perm": same_page,
            "variant_in_book": C.null_summary(obs, null, lower=False),
            "examples": [f"{w}" for w in rw[:25]]}


def job(args):
    name, kind = args
    corp = C.corpora()
    voy = corp["voynich"]
    if name == "voynich":
        toks, sw = voy, SWAPS
    elif name == "voynich_bio":
        toks, sw = [t for t in voy if t["se"] == "biological"], SWAPS
    elif name == "timm":
        toks, sw = corp["timm"], SWAPS
    elif name in ("bede", "italian"):
        toks = corp[name]
        sw = matched_swaps(voy, toks)
    elif name == "bede_planted":
        base = corp["bede"]
        sw0 = matched_swaps(voy, base)
        X1, Y1 = sw0["ch/sh"][0][0], sw0["ch/sh"][1][0]
        X2, Y2 = sw0["qo/o"][0][0], sw0["qo/o"][1][0]
        toks = plant(base, (X1, Y1), (X2, Y2), C.SEED + 7)
        sw = {"planted_free": ([X1], [Y1], "any"), "planted_positional": ([X2], [Y2], "initial")}
    if kind == "swaps":
        r = analyse(toks, sw, C.SEED + 6)
        r["_swap_letters"] = {k: [v[0], v[1], v[2]] for k, v in sw.items()}
    else:
        r = rare_units(toks, C.SEED + 8)
    return name, kind, r


def main():
    jobs = [(n, "swaps") for n in ("bede_planted", "voynich", "voynich_bio", "timm", "bede", "italian")]
    jobs += [("voynich", "rare"), ("timm", "rare"), ("bede", "rare")]
    out = {}
    C.corpora()
    with Pool(9) as pool:
        for name, kind, r in pool.imap_unordered(job, jobs):
            out.setdefault(name, {})[kind] = r
            print("done", name, kind, flush=True)
    out["_meta"] = {"n_perm": N_PERM, "seed": C.SEED + 6}
    C.dump(out, "a_substitution.json")


if __name__ == "__main__":
    main()
