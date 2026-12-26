#!/usr/bin/env python3
"""Round 170 Arm B: hand-attributed leaf-turn coupling (R121 / R150 statistic) with Cochran heterogeneity.

The pair statistic (`_ed1_or_eq`, `_page_pair_c11_rate`) and the stratified permutation design are verbatim from
scripts150/1501_proposal_l_markov_barcode.py::eval_r121_leaf_turn (copied because that file hardcodes a worktree path);
the only addition is per-hand attribution of turns and the heterogeneity statistic.  Design: PREREG170 section 4.
Usage: python3 1702_leafturn.py real|controls
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import collections
import json
import math
import pathlib
import random
import re
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(HERE))
import lib170 as X  # noqa: E402

RES = X.RES
HANDS = {"1": "H1", "2": "H2", "3": "H3"}
N_PERM = 2000


def _ed1_or_eq(a, b):
    if a == b:
        return True
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    if la == lb:
        diff = 0
        for x, y in zip(a, b):
            if x != y:
                diff += 1
                if diff > 1:
                    return False
        return True
    if la > lb:
        a, b = b, a
        la, lb = lb, la
    i = j = diff = 0
    while i < la and j < lb:
        if a[i] == b[j]:
            i += 1
            j += 1
        else:
            diff += 1
            if diff > 1:
                return False
            j += 1
    return True


def _page_pair_c11_rate(wa, wb):
    if not wa or not wb:
        return 0.0
    ca, cb = collections.Counter(wa), collections.Counter(wb)
    by_len = collections.defaultdict(list)
    for w, n in cb.items():
        by_len[len(w)].append((w, n))
    hits = 0
    for w1, n1 in ca.items():
        L = len(w1)
        for L2 in (L - 1, L, L + 1):
            for w2, n2 in by_len.get(L2, ()):
                if _ed1_or_eq(w1, w2):
                    hits += n1 * n2
    return hits / (len(wa) * len(wb))


def page_data(run):
    cod = json.load(open(BASE / "results42" / "codicology.json"))
    pg_quire = {}
    for q_name, q_obj in (cod.get("quires", {}) or {}).items():
        for _bid, leaves in (q_obj.get("bifolia") or {}).items():
            for leaf in leaves:
                for pg in leaf.get("pages", []):
                    pg_quire[pg] = q_name
    order, pg_words = [], collections.defaultdict(list)
    votes = collections.defaultdict(collections.Counter)
    for t in run:
        pg = t["pg"]
        if pg not in pg_words:
            order.append(pg)
        w = "".join(t["u"])
        if len(w) >= 2:
            pg_words[pg].append(w)
        votes[pg][(pg_quire.get(pg, -1), t.get("hd"), t.get("cu"))] += 1
    strat = {pg: votes[pg].most_common(1)[0][0] for pg in order}
    return order, dict(pg_words), strat


def fkey(pg):
    m = re.match(r"^f(\d+)([rv])(\d*)$", pg)
    return (int(m.group(1)), m.group(2), m.group(3)) if m else None


def pairs_of(order, pg_words, strat):
    turns, facings = [], []
    for a, b in zip(order[:-1], order[1:]):
        if strat[a] != strat[b] or len(pg_words.get(a, [])) < 15 or len(pg_words.get(b, [])) < 15:
            continue
        fa, fb = fkey(a), fkey(b)
        if not fa or not fb:
            continue
        if fa[0] == fb[0] and fa[1] == "r" and fb[1] == "v":
            turns.append((a, b))
        elif fb[0] == fa[0] + 1 and fa[1] == "v" and fb[1] == "r":
            facings.append((a, b))
    return turns, facings


def analyse(order, pg_words, strat, n_perm=N_PERM, seed=170001, unstrat=True):
    turns, facings = pairs_of(order, pg_words, strat)
    by_strat = collections.defaultdict(list)
    for pg in order:
        if len(pg_words.get(pg, [])) >= 15:
            by_strat[strat[pg]].append(pg)
    cache = {}
    for st, pgs in by_strat.items():
        if len(pgs) < 3:
            continue
        for i in range(len(pgs)):
            for j in range(i + 1, len(pgs)):
                v = _page_pair_c11_rate(pg_words[pgs[i]], pg_words[pgs[j]])
                cache[(pgs[i], pgs[j])] = v
                cache[(pgs[j], pgs[i])] = v
    # unstratified cache is needed only for the artifact diagnostic
    allp = [pg for pg in order if len(pg_words.get(pg, [])) >= 15]
    if unstrat:
        for i in range(len(allp)):
            for j in range(i + 1, len(allp)):
                if (allp[i], allp[j]) not in cache:
                    v = _page_pair_c11_rate(pg_words[allp[i]], pg_words[allp[j]])
                    cache[(allp[i], allp[j])] = v
                    cache[(allp[j], allp[i])] = v
    tur = {k: [(a, b) for a, b in turns if strat[a][1] == k and (a, b) in cache] for k in HANDS}
    rng = np.random.default_rng(seed)

    def stat(pairs, pm):
        v = [cache[(pm.get(a, a), pm.get(b, b))] for a, b in pairs if (pm.get(a, a), pm.get(b, b)) in cache]
        return float(np.mean(v)) if v else float("nan")

    ident = {}
    obs = {k: stat(tur[k], ident) for k in HANDS}
    allt = [p for k in HANDS for p in tur[k]]
    obs_pool = stat(allt, ident)
    nulls = {k: [] for k in HANDS}
    null_pool, null_un = [], []
    for _ in range(n_perm):
        pm = {}
        for st, pgs in by_strat.items():
            sh = list(pgs)
            rng.shuffle(sh)
            pm.update(dict(zip(pgs, sh)))
        for k in HANDS:
            nulls[k].append(stat(tur[k], pm))
        null_pool.append(stat(allt, pm))
        if unstrat:
            sh = list(allp)
            rng.shuffle(sh)
            null_un.append(stat(allt, dict(zip(allp, sh))))
    out = {"n_turns": {k: len(tur[k]) for k in HANDS}, "hands": {}}
    for k, h in HANDS.items():
        nv = np.array(nulls[k])
        mu, sd = float(nv.mean()), float(nv.std())
        out["hands"][h] = {"ratio": obs[k] / mu, "se": sd / mu, "z": (obs[k] - mu) / max(sd, 1e-9),
                           "p": float((np.sum(nv >= obs[k]) + 1) / (len(nv) + 1))}
    npool = np.array(null_pool)
    out["pooled"] = {"ratio": obs_pool / float(npool.mean()),
                     "p": float((np.sum(npool >= obs_pool) + 1) / (len(npool) + 1))}
    if unstrat:
        nu = np.array(null_un)
        out["pooled_unstratified"] = {"ratio": obs_pool / float(nu.mean()),
                                      "p": float((np.sum(nu >= obs_pool) + 1) / (len(nu) + 1))}
    r = np.array([out["hands"][h]["ratio"] for h in HANDS.values()])
    se = np.array([out["hands"][h]["se"] for h in HANDS.values()])
    w = 1 / se ** 2
    rw = float((w * r).sum() / w.sum())
    q = float((w * (r - rw) ** 2).sum())
    # chi-square(2) survival function: exp(-q/2)
    out["Q"] = q
    out["p_Q"] = float(math.exp(-q / 2))
    return out


def verdict(o):
    if o["pooled"]["p"] >= 0.01:
        return "NOT_PRESENT"
    return "PRESENT_HOMOGENEOUS" if o["p_Q"] > 0.05 else "PRESENT_HETEROGENEOUS"


def plant_coupling(order, pg_words, strat, hands, frac, seed):
    """Copy `frac` of each v page's words (turn pairs) from its r page, for the given hands only."""
    rng = random.Random(seed)
    turns, _ = pairs_of(order, pg_words, strat)
    new = {k: list(v) for k, v in pg_words.items()}
    for a, b in turns:
        if strat[a][1] in hands:
            wa, wb = pg_words[a], new[b]
            for i in range(len(wb)):
                if rng.random() < frac:
                    wb[i] = rng.choice(wa)
    return new


def permute_within(pg_words, groups, seed):
    """Permute the page word lists among pages of the same group (stratum or hand)."""
    rng = random.Random(seed)
    new = dict(pg_words)
    for g, pgs in groups.items():
        pgs = [p for p in pgs if p in pg_words]
        sh = pgs[:]
        rng.shuffle(sh)
        for p, q in zip(pgs, sh):
            new[p] = pg_words[q]
    return new


def main(mode):
    run = X.L.voynich()
    order, pg_words, strat = page_data(run)
    if mode == "real":
        o = analyse(order, pg_words, strat)
        o["verdict"] = verdict(o)
        X.save_json(o, RES / "leafturn_real.json")
        print(json.dumps(o, indent=1))
        return
    res = {"NC-LT": [], "PC-LT-ONE": [], "PC-LT-ALL": [], "PC-POOLED-MIX": []}
    byst = collections.defaultdict(list)
    byhand = collections.defaultdict(list)
    for p in order:
        byst[strat[p]].append(p)
        byhand[strat[p][1]].append(p)
    for s in range(30):
        base_nc = permute_within(pg_words, byst, 170200 + s)          # no coupling, stratum structure kept
        res["NC-LT"].append(analyse(order, base_nc, strat, n_perm=1000, seed=s, unstrat=False))
        res["PC-LT-ONE"].append(analyse(order, plant_coupling(order, base_nc, strat, {"3"}, 0.2, 170300 + s),
                                        strat, n_perm=1000, seed=s, unstrat=False))
        res["PC-LT-ALL"].append(analyse(order, plant_coupling(order, base_nc, strat, {"1", "2", "3"}, 0.2, 170400 + s),
                                        strat, n_perm=1000, seed=s, unstrat=False))
        hv = permute_within(pg_words, byhand, 170600 + s)             # only hand vocabulary survives
        res["PC-POOLED-MIX"].append(analyse(order, hv, strat, n_perm=1000, seed=s, unstrat=True))
        print("seed", s, flush=True)
        X.save_json(res, RES / "leafturn_controls.json")




def dose_ladder():
    """Extra (reported) runs: PC-LT-ONE / PC-LT-ALL at higher planted doses, 30 seeds each."""
    run = X.L.voynich()
    order, pg_words, strat = page_data(run)
    byst = collections.defaultdict(list)
    for p in order:
        byst[strat[p]].append(p)
    res = {}
    for frac in (0.5, 0.8):
        for name, hands in (("ONE", {"3"}), ("ALL", {"1", "2", "3"})):
            rows = []
            for s in range(30):
                base_nc = permute_within(pg_words, byst, 170200 + s)
                rows.append(analyse(order, plant_coupling(order, base_nc, strat, hands, frac, 170300 + s),
                                    strat, n_perm=1000, seed=s, unstrat=False))
            res[f"PC-LT-{name}@{frac}"] = rows
            print(name, frac, "done", flush=True)
            X.save_json(res, RES / "leafturn_dose_ladder.json")


if __name__ == "__main__":
    if sys.argv[1] == "ladder":
        dose_ladder()
    else:
        main(sys.argv[1])
