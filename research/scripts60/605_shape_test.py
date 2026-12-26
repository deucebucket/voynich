#!/usr/bin/env python3
"""Round 60 T4 statistics from results60/shape_dist.npz (PREREG60 section 3), controls, f76v pair, and Holm over the
12-test family (T1-T3 from results60/parts_test.json).  Writes results60/shape_test.json, results60/controls.json,
results60/f76v.json, results60/holm.json."""
import json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib60 import BASE, OUT, GEOMS, DB, Shape, orient, crop_mask, mark_mask, composite, dist_to_db

B = 10000; B_CTRL = 2000; ORI = ["r0", "r90", "r180", "r270", "m0", "m90", "m180", "m270"]

def stat(obs, null):  # lower is closer
    m, s = float(null.mean()), float(null.std())
    return dict(obs=float(obs), null_mean=m, null_sd=s, z=float((obs - m) / s), p=float((1 + (null <= obs).sum()) / (1 + len(null))))

def draws(rng, pairs, sec, pools, B, same, page=None):
    n = len(pairs); I = np.empty((B, n), int); J = np.empty((B, n), int)
    for k, (i, j) in enumerate(pairs):
        pool = pools["pg:" + page[i]] if page is not None else (pools[sec[i]] if same else pools["*"])
        a = rng.integers(len(pool), size=B); b = rng.integers(len(pool) - 1, size=B); b = b + (b >= a)
        I[:, k] = pool[a]; J[:, k] = pool[b]
    return I, J

def ab(Sb, pairs, sec, pools, rng, Bn, page=None):
    I0 = np.array([i for i, _ in pairs]); J0 = np.array([j for _, j in pairs]); obs = Sb[I0, J0].mean()
    out = {}
    for nm, same in (("a_same_section", True), ("b_any_section", False)):
        I, J = draws(rng, pairs, sec, pools, Bn, same); out[nm] = stat(obs, Sb[I, J].mean(1))
    if page is not None:   # exploratory null (d), same page; not in the Holm family
        I, J = draws(rng, pairs, sec, pools, Bn, True, page); out["exploratory_d_same_page"] = stat(obs, Sb[I, J].mean(1))
    return out

def holm(ps):
    k = sorted(ps, key=lambda x: ps[x]); m = len(k); adj = {}; run = 0
    for r, key in enumerate(k):
        run = max(run, min(1, (m - r) * ps[key])); adj[key] = run
    return adj

def main():
    rng = np.random.default_rng(6030)
    Z = np.load(OUT / "shape_dist.npz")
    S, C, SP, CP, CH = Z["S"], Z["C"], Z["SP"], Z["CP"], Z["CH"]
    ids = list(Z["ids"]); marks = list(Z["marks"]); obs_all = [tuple(map(int, x)) for x in Z["obs"]]
    pj = json.load(open(OUT / "pairs.json")); objs = pj["objects"]
    sec = [o["section"] for o in objs]; page = [o["page"] for o in objs]; n = len(ids)
    Sb = S.min(2); np.fill_diagonal(Sb, np.inf); SPb = SP.min(2); np.fill_diagonal(SPb, np.inf)
    f76 = (ids.index("f76v_05"), ids.index("f76v_06")); f76k = tuple(sorted(f76))
    keep = [k for k, p in enumerate(obs_all) if tuple(sorted(p)) != f76k]
    pairs = [obs_all[k] for k in keep]
    pools = defaultdict(list)
    for i in range(n): pools[sec[i]].append(i); pools["*"].append(i); pools["pg:" + page[i]].append(i)
    pools = {k: np.array(v) for k, v in pools.items()}
    res = ab(Sb, pairs, sec, pools, rng, B, page)
    expl_d = res.pop("exploratory_d_same_page")
    # null (c): chimera marks, 488 of 2,000 per draw
    CHk = CH[keep]; obs = Sb[[i for i, _ in pairs], [j for _, j in pairs]].mean()
    nc = np.empty(B)
    for b in range(B):
        cols = rng.choice(CH.shape[1], len(marks), replace=False); nc[b] = CHk[:, cols].min(1).mean()
    res["c_chimera_marks"] = stat(obs, nc)
    out = dict(n_pairs=len(pairs), statistic="mean over neighbour pairs of the best (min) round-45 combined distance to 488 Hudd marks x 8 orientations x 5 geometries",
               primary=res, exploratory_same_page=expl_d, per_pair=[dict(a=ids[i], b=ids[j], score=float(Sb[i, j])) for i, j in pairs])
    # secondary
    secd = {}
    for thr in ("0.10", "0.30"):
        idx = {k: i for i, k in enumerate(ids)}
        pp = [(idx[p["a"]], idx[p["b"]]) for p in pj["pairs"][thr] if not p["f76v"]]
        secd["threshold_" + thr] = dict(n_pairs=len(pp), result=ab(Sb, pp, sec, pools, rng, B_CTRL))
    for s in ("bath", "zodiac", "pharma"):
        pp = [(i, j) for i, j in pairs if sec[i] == s]
        secd["section_" + s] = dict(n_pairs=len(pp), result=ab(Sb, pp, sec, pools, rng, B_CTRL))
    tp = [o["type"] for o in objs]; hp = [(i, j) for i, j in pairs if "held_object" in (tp[i], tp[j])]
    secd["held_pairs"] = dict(n_pairs=len(hp), result=ab(Sb, hp, sec, pools, rng, B_CTRL))
    out["secondary"] = secd
    # controls
    planted = json.load(open(OUT / "shape_planted.json"))
    pos = ab(SPb, pairs, sec, pools, rng, B, page)
    ppos = [k for k, p in enumerate(pairs) if any({ids[p[0]], ids[p[1]]} == {q["a"], q["b"]} for q in planted["planted"])]
    pl_scores = [float(SPb[pairs[k]]) for k in ppos]
    fp = 0; fpd = 0; nrep = 100; byp = defaultdict(list)
    for i, p in enumerate(page): byp[p].append(i)
    for rep in range(nrep):
        npairs = []
        for i, _ in pairs:
            L = byp[page[i]]; a, b = rng.choice(len(L), 2, replace=False); npairs.append((L[a], L[b]))
        r = ab(Sb, npairs, sec, pools, rng, B_CTRL, page)
        fp += r["a_same_section"]["p"] < 0.05; fpd += r["exploratory_d_same_page"]["p"] < 0.05
    controls = dict(T4_positive_f025=dict(K=planted["K"], result=pos, planted_pair_scores_mean=float(np.mean(pl_scores)),
                                          real_pair_scores_mean=float(obs)),
                    T4_negative=dict(replicates=nrep, fpr_p_lt_005=fp / nrep, exploratory_fpr_same_page_null=fpd / nrep))
    pt = json.load(open(OUT / "parts_test.json"))
    controls["parts_positive_f025"] = pt["positive_control_f025"]; controls["parts_positive_sweep"] = pt["positive_sweep"]
    controls["parts_negative"] = pt["negative_control"]
    out["controls"] = controls
    # f76v pair: full distance row
    mm = [mark_mask(x) for x in marks]
    db = DB([Shape(orient(m, o)) for m in mm for o in range(8)])
    A = crop_mask(BASE / "data56/objects/crops/f76v_05.png"); Bm = crop_mask(BASE / "data56/objects/crops/f76v_06.png")
    D = np.stack([dist_to_db(db, composite(A, Bm, g)) for g in GEOMS])          # (5, 488*8)
    D3 = D.reshape(len(GEOMS), len(marks), 8)
    per_mark = D3.min((0, 2)); order = np.argsort(per_mark)
    top = []
    for r, mi in enumerate(order[:5]):
        g, o = np.unravel_index(D3[:, mi, :].argmin(), (len(GEOMS), 8))
        top.append(dict(rank=r + 1, mark=marks[mi], distance=float(per_mark[mi]), geometry=GEOMS[g], orientation=ORI[o]))
    h93 = marks.index("93"); g93, o93 = np.unravel_index(D3[:, h93, :].argmin(), (len(GEOMS), 8))
    score = float(Sb[f76]); allp = Sb[np.triu_indices(n, 1)]
    obs_scores = Sb[[i for i, _ in pairs], [j for _, j in pairs]]
    f76v = dict(pair=["f76v_05", "f76v_06"], score=score, distance_page_widths=[p["dist"] for p in pj["pairs"]["0.20"] if p["f76v"]][0],
                rank_among_neighbour_pairs=int((obs_scores < score).sum()) + 1, n_neighbour_pairs=len(pairs) + 1,
                rank_among_all_pairs=int((allp < score).sum()) + 1, n_all_pairs=int(len(allp)),
                percentile_all_pairs=float((allp < score).mean() * 100),
                nearest_marks=top, hudd93=dict(rank=int((per_mark < per_mark[h93]).sum()) + 1, distance=float(per_mark[h93]),
                                               geometry=GEOMS[g93], orientation=ORI[o93]),
                parts=pt["f76v"])
    # Holm over 12
    ps = {}
    for t, r in pt["primary"].items():
        for k, v in r.items(): ps["%s|%s" % (t, k)] = v["p"]
    for k, v in res.items(): ps["T4_shape|%s" % k] = v["p"]
    adj = holm(ps)
    hol = {k: dict(p=ps[k], p_holm=adj[k], passes=adj[k] < 0.05) for k in sorted(ps)}
    tests = sorted({k.split("|")[0] for k in ps})
    support = {t: all(hol[k]["passes"] for k in hol if k.startswith(t + "|")) for t in tests}
    json.dump(out, open(OUT / "shape_test.json", "w"), indent=1)
    json.dump(controls, open(OUT / "controls.json", "w"), indent=1)
    json.dump(f76v, open(OUT / "f76v.json", "w"), indent=1)
    json.dump(dict(family=hol, supports_pairing_all_three_nulls=support), open(OUT / "holm.json", "w"), indent=1)
    print(json.dumps(res, indent=1)); print(json.dumps(controls["T4_positive_f025"], indent=1), controls["T4_negative"])
    print(json.dumps(f76v, indent=1)); print(json.dumps(hol, indent=1)); print(support)

if __name__ == "__main__":
    main()
