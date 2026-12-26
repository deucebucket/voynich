#!/usr/bin/env python3
"""Round 60 part-set pairing tests T1-T3 (PREREG60 section 3), nulls (a) same section, (b) any section, (c) shuffled marks,
positive (planted mark halves) and negative (random within-page pairings) controls, secondary variants.
Reads results60/labels.json, results60/pairs.json, results41/labels.json.  Writes results60/parts_test.json.
CPU only.  Usage: python3 scripts60/603_parts_test.py [--quick]"""
import json, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "results60"
QUICK = "--quick" in sys.argv
B = 1000 if QUICK else 10000
B_CTRL = 200 if QUICK else 2000
CODE = {"bs": "bar_s", "bc": "bar_c", "bh": "bar_h", "bd": "bar_d", "four": "four", "str": "streamer", "op": "orb_p", "os": "orb_s",
        "ox": "orb_x", "od": "orb_d", "oo": "orb_o", "ct": "cross_top", "xf": "free_cross", "sh": "shield", "init": "initial", "lp": "loop",
        "b2": "base2", "fh": "foot_hook", "star": "star", "heart": "heart", "tri": "tri", "cres": "crescent"}
DROP = {"pict"}
COARSE = {"orb_p": "orb", "orb_s": "orb", "orb_x": "orb", "orb_d": "orb", "orb_o": "orb", "bar_s": "bar", "bar_c": "bar", "bar_h": "bar", "bar_d": "bar"}
TESTS = ["T1_exact", "T2_within1", "T3_position"]

# ------------------------------------------------------------------ marks
def mark_tokens():
    L = json.load(open(BASE / "results41/labels.json"))["pass1"]
    out = []
    for k, v in L.items():
        toks = []
        for t in v["tokens"]:
            p, _, pos = t.partition(":")
            if p in DROP or p.startswith("P_") or p.startswith("Z_"): continue
            toks.append((CODE[p], pos))
        out.append(dict(id=k, staff=v["staff"] in ("S1", "S2"), toks=toks))
    return out

def mark_sets(marks, coarse=False):
    """-> list of frozensets (whole marks, non-empty) and list of (H1, H2) half pairs (staff marks with positioned tokens)"""
    cm = (lambda p: COARSE.get(p, p)) if coarse else (lambda p: p)
    whole, halves = [], []
    for m in marks:
        s = {cm(p) for p, _ in m["toks"]} | ({"staff"} if m["staff"] else set())
        if s: whole.append(frozenset(s))
        if m["staff"] and any(pos not in ("-", "") for _, pos in m["toks"]):
            both = {"staff"} | {cm(p) for p, pos in m["toks"] if pos in ("-", "")}
            v1 = both | {cm(p) for p, pos in m["toks"] if pos[:1] in ("T", "U")}
            v2 = both | {cm(p) for p, pos in m["toks"] if pos[:1] in ("M", "F")}
            hb = both | {cm(p) for p, pos in m["toks"] if pos[1:] == "C"}
            h1 = hb | {cm(p) for p, pos in m["toks"] if pos[1:] == "L"}
            h2 = hb | {cm(p) for p, pos in m["toks"] if pos[1:] == "R"}
            halves.append((frozenset(v1), frozenset(v2))); halves.append((frozenset(h1), frozenset(h2)))
    return whole, halves

def match_fn(whole, halves):
    W = set(whole); Wl = list(W); Hl = list(set(halves))
    cache = {}
    def f(a, b):
        k = (a, b) if (a, b) in cache else (b, a)
        if k in cache: return cache[k]
        u = a | b
        t1 = bool(u) and u in W
        t2 = bool(u) and any(len(u ^ m) <= 1 for m in Wl)
        t3 = bool(a) and bool(b) and any(min(len(a ^ h1) + len(b ^ h2), len(b ^ h1) + len(a ^ h2)) <= 1 for h1, h2 in Hl)
        cache[(a, b)] = r = (t1, t2, t3); return r
    return f

# ------------------------------------------------------------------ objects/pairs
def load(thr="0.20", coarse=False, source="pass1"):
    lab = json.load(open(OUT / "labels.json"))[source]
    pj = json.load(open(OUT / "pairs.json"))
    objs = pj["objects"]; ids = [o["id"] for o in objs]; idx = {k: i for i, k in enumerate(ids)}
    cm = (lambda p: COARSE.get(p, p)) if coarse else (lambda p: p)
    sets = [frozenset(cm(p) for p in lab[k]) for k in ids]
    pairs = [(idx[p["a"]], idx[p["b"]]) for p in pj["pairs"][thr] if not p["f76v"]]
    sec = [o["section"] for o in objs]; page = [o["page"] for o in objs]
    return ids, sets, pairs, sec, page, pj

class Matrix:
    """match table over unique object sets -> fast lookup by object index"""
    def __init__(self, sets, f):
        self.u = sorted(set(sets), key=lambda s: (len(s), sorted(s))); ui = {s: k for k, s in enumerate(self.u)}
        self.oid = np.array([ui[s] for s in sets])
        n = len(self.u); self.M = np.zeros((3, n, n), bool)
        for i in range(n):
            for j in range(i, n):
                r = f(self.u[i], self.u[j])
                for t in range(3): self.M[t, i, j] = self.M[t, j, i] = r[t]
    def count(self, I, J):   # I, J arrays (..., npairs)
        a, b = self.oid[I], self.oid[J]
        return self.M[:, a, b].sum(-1)  # (3, ...)

def draw_pairs(rng, pairs, sec, pools, B, same_section, page=None):
    """B x len(pairs) random pairs of distinct objects (same section as the observed pair, or any; or same page if page given)"""
    n = len(pairs); I = np.empty((B, n), int); J = np.empty((B, n), int)
    for k, (i, j) in enumerate(pairs):
        pool = pools["pg:" + page[i]] if page is not None else (pools[sec[i]] if same_section else pools["*"])
        a = rng.integers(len(pool), size=B); b = rng.integers(len(pool) - 1, size=B); b = b + (b >= a)
        I[:, k] = pool[a]; J[:, k] = pool[b]
    return I, J

def stat(obs, null, upper=True):
    m, s = float(null.mean()), float(null.std())
    p = (1 + (null >= obs).sum()) / (1 + len(null)) if upper else (1 + (null <= obs).sum()) / (1 + len(null))
    return dict(obs=float(obs), null_mean=m, null_sd=s, z=(obs - m) / s if s > 0 else None, p=float(p))

def perm_marks(marks, rng):
    """null (c): permute tokens across marks, every mark keeps its token count; staff attribute stays with the mark"""
    toks = [t for m in marks for t in m["toks"]]; rng.shuffle(toks); out = []; k = 0
    for m in marks:
        n = len(m["toks"]); out.append(dict(id=m["id"], staff=m["staff"], toks=toks[k:k + n])); k += n
    return out

def run_all(sets, pairs, sec, marks, rng, B, coarse=False, nullc=True, page=None):
    whole, halves = mark_sets(marks, coarse)
    MX = Matrix(sets, match_fn(whole, halves))
    I0 = np.array([i for i, _ in pairs]); J0 = np.array([j for _, j in pairs])
    obs = MX.count(I0, J0)
    n = len(sets); pools = defaultdict(list)
    for i in range(n):
        pools[sec[i]].append(i); pools["*"].append(i)
        if page is not None: pools["pg:" + page[i]].append(i)
    pools = {k: np.array(v) for k, v in pools.items()}
    res = {}
    for nm, same in (("a_same_section", True), ("b_any_section", False)):
        I, J = draw_pairs(rng, pairs, sec, pools, B, same)
        nulls = MX.count(I, J)   # (3, B)
        for t in range(3): res.setdefault(TESTS[t], {})[nm] = stat(obs[t], nulls[t])
    if page is not None:   # exploratory null (d), added after the quick debug run showed null (a) fails the negative control
        I, J = draw_pairs(rng, pairs, sec, pools, B, True, page)
        nulls = MX.count(I, J)
        for t in range(3): res.setdefault(TESTS[t], {})["exploratory_d_same_page"] = stat(obs[t], nulls[t])
    if nullc:
        nc = np.zeros((3, B))
        uo = sorted({(sets[i], sets[j]) for i, j in pairs}, key=str); cnt = Counter((sets[i], sets[j]) for i, j in pairs)
        for b in range(B):
            w, h = mark_sets(perm_marks(marks, rng), coarse); f = match_fn(w, h)
            for a_, b_ in uo:
                r = f(a_, b_)
                for t in range(3): nc[t, b] += r[t] * cnt[(a_, b_)]
        for t in range(3): res[TESTS[t]]["c_shuffled_marks"] = stat(obs[t], nc[t])
    return res, MX, obs

# ------------------------------------------------------------------ controls
def plant(sets, pairs, marks, frac, rng, part_freq):
    whole, halves = mark_sets(marks)
    order = rng.permutation(len(pairs)); used = set(); chosen = []
    K = round(frac * len(pairs))
    for k in order:
        i, j = pairs[k]
        if i in used or j in used: continue
        chosen.append(k); used |= {i, j}
        if len(chosen) == K: break
    new = list(sets); parts = list(part_freq); w = np.array([part_freq[p] for p in parts], float); w /= w.sum()
    for k in chosen:
        i, j = pairs[k]
        h1, h2 = halves[rng.integers(len(halves))]
        hs = [set(h1), set(h2)]
        for h in hs:
            if rng.random() < 0.3:
                if len(h) >= 2 and rng.random() < 0.5: h.discard(sorted(h)[rng.integers(len(h))])
                else: h.add(parts[rng.choice(len(parts), p=w)])
        if rng.random() < 0.5: hs = hs[::-1]
        new[i], new[j] = frozenset(hs[0]), frozenset(hs[1])
    return new, len(chosen)

def neg_pairs(pairs, page, rng):
    byp = defaultdict(list)
    for i, p in enumerate(page): byp[p].append(i)
    out = []
    for i, _ in pairs:
        L = byp[page[i]]; a, b = rng.choice(len(L), 2, replace=False); out.append((L[a], L[b]))
    return out

def main():
    rng = np.random.default_rng(6010)
    marks = mark_tokens()
    ids, sets, pairs, sec, page, pj = load()
    out = dict(n_objects=len(ids), n_pairs=len(pairs), n_marks=len(marks), B=B,
               n_marks_nonempty=len(mark_sets(marks)[0]), n_half_splits=len(mark_sets(marks)[1]),
               pair_sections=dict(Counter(sec[i] for i, _ in pairs)),
               pairs_with_nonempty_union=int(sum(bool(sets[i] | sets[j]) for i, j in pairs)),
               pairs_both_nonempty=int(sum(bool(sets[i]) and bool(sets[j]) for i, j in pairs)))
    res, MX, obs = run_all(sets, pairs, sec, marks, rng, B, page=page)
    out["exploratory_same_page"] = {t: res[t].pop("exploratory_d_same_page") for t in TESTS}
    out["primary"] = res
    # matched pairs listing
    whole, halves = mark_sets(marks); f = match_fn(whole, halves)
    out["matched_pairs"] = [dict(a=ids[i], b=ids[j], a_parts=sorted(sets[i]), b_parts=sorted(sets[j]), match=dict(zip(TESTS, f(sets[i], sets[j]))),
                                 example_marks=[m["id"] for m in marks if (frozenset(sets[i] | sets[j]) == mark_sets([m])[0][0] if mark_sets([m])[0] else False)][:8])
                            for i, j in pairs if any(f(sets[i], sets[j]))]
    print("primary", json.dumps({t: {k: (round(v["obs"]), round(v["null_mean"], 2), round(v["p"], 4)) for k, v in r.items()} for t, r in res.items()}))
    # f76v
    i5, i6 = ids.index("f76v_05"), ids.index("f76v_06")
    r = f(sets[i5], sets[i6])
    u = sets[i5] | sets[i6]
    out["f76v"] = dict(a_parts=sorted(sets[i5]), b_parts=sorted(sets[i6]), union=sorted(u), match=dict(zip(TESTS, r)),
                       exact_marks=[m["id"] for m in marks if mark_sets([m])[0] and mark_sets([m])[0][0] == u],
                       within1_marks=[m["id"] for m in marks if mark_sets([m])[0] and len(mark_sets([m])[0][0] ^ u) <= 1][:40],
                       hudd93_set=sorted(mark_sets([m for m in marks if m["id"] == "93"])[0][0]) if any(m["id"] == "93" for m in marks) else "not labelled in round 41")
    # positive control (main f=0.25, B draws) and sweep
    pf = Counter(p for s in sets for p in s)
    ps, K = plant(sets, pairs, marks, 0.25, np.random.default_rng(6020), pf)
    pres, _, _ = run_all(ps, pairs, sec, marks, rng, B, nullc=False, page=page)
    out["positive_control_f025"] = dict(K=K, result=pres)
    sweep = {}
    for frac in (0.05, 0.10, 0.25, 0.50):
        det = {t: {"a_same_section": 0, "b_any_section": 0} for t in TESTS}
        for rep in range(5 if QUICK else 20):
            ps, K = plant(sets, pairs, marks, frac, np.random.default_rng(7000 + rep + int(frac * 1000)), pf)
            pr, _, _ = run_all(ps, pairs, sec, marks, rng, B_CTRL, nullc=False)
            for t in TESTS:
                for nm in det[t]: det[t][nm] += pr[t][nm]["p"] < 0.01
        sweep[str(frac)] = dict(K=K, detection_rate={t: {k: v / (5 if QUICK else 20) for k, v in d.items()} for t, d in det.items()})
    out["positive_sweep"] = sweep
    print("pos", json.dumps({t: {k: round(v["p"], 4) for k, v in r.items()} for t, r in pres.items()}), json.dumps(sweep))
    # negative control: random within-page pairings, null (a)
    fp = {t: 0 for t in TESTS}; fpd = {t: 0 for t in TESTS}; nrep = 20 if QUICK else 100
    for rep in range(nrep):
        npairs = neg_pairs(pairs, page, rng)
        nr, _, _ = run_all(sets, npairs, sec, marks, rng, B_CTRL, nullc=False, page=page)
        for t in TESTS:
            fp[t] += nr[t]["a_same_section"]["p"] < 0.05; fpd[t] += nr[t]["exploratory_d_same_page"]["p"] < 0.05
    out["negative_control"] = dict(replicates=nrep, fpr_p_lt_005={t: v / nrep for t, v in fp.items()},
                                   exploratory_fpr_same_page_null={t: v / nrep for t, v in fpd.items()})
    print("neg", out["negative_control"])
    # secondary (descriptive, no Holm)
    sec_out = {}
    r2, _, _ = run_all(load(coarse=True)[1], pairs, sec, marks, rng, B_CTRL, coarse=True, nullc=False); sec_out["coarse_vocabulary"] = r2
    for thr in ("0.10", "0.30"):
        _, s_, p_, se_, _, _ = load(thr); r3, _, _ = run_all(s_, p_, se_, marks, rng, B_CTRL, nullc=False)
        sec_out["threshold_" + thr] = dict(n_pairs=len(p_), result=r3)
    for s in ("bath", "zodiac", "pharma"):
        pp = [(i, j) for i, j in pairs if sec[i] == s]
        if pp: r4, _, _ = run_all(sets, pp, sec, marks, rng, B_CTRL, nullc=False); sec_out["section_" + s] = dict(n_pairs=len(pp), result=r4)
    tp = [o["type"] for o in pj["objects"]]
    hp = [(i, j) for i, j in pairs if "held_object" in (tp[i], tp[j])]
    if hp: r5, _, _ = run_all(sets, hp, sec, marks, rng, B_CTRL, nullc=False); sec_out["held_pairs"] = dict(n_pairs=len(hp), result=r5)
    r6, _, _ = run_all(load(source="round56")[1], pairs, sec, marks, rng, B_CTRL, nullc=False)
    sec_out["round56_tags_not_blind"] = r6
    out["secondary"] = sec_out
    json.dump(out, open(OUT / "parts_test.json", "w"), indent=1)
    print("saved")

if __name__ == "__main__":
    main()
