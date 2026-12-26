#!/usr/bin/env python3
"""Round 71 main tests (prereg scripts71/PREREG71_ZODIAC_STEP.md): T1-T4 on the 12 zodiac
panels, sign-level secondary, drawing reference, own-shuffle null.  -> results71/tests.json"""
import sys, json, random, pathlib, collections
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib71 as X

N_SHUF = 200


def shuffle_ps(ps, seed):
    rng = random.Random(seed)
    sk = X.skeleton(ps)
    lab = [t for p in ps["labels"] for t in p]
    rin = [t for p in X.flat_rings(ps) for t in p]
    rng.shuffle(lab); rng.shuffle(rin)
    return X.deal(lab, rin, sk)


def main():
    toks = X.load_voynich()
    ps = X.panel_set_from_tokens(toks)
    sk = X.skeleton(ps)
    meta = {"panels": X.PANELS, "signs": X.SIGNS, "label_words": sk["labels"],
            "ring_words": [sum(x) for x in sk["rings"]],
            "rings_ge5": [sum(1 for n in x if n >= 5) for x in sk["rings"]]}
    # hand / Currier / quire from the ZL headers
    hdr = {}
    for d in (json.loads(l) for l in open(X.BASE / "data/eva_words.jsonl")):
        if d["page_id"] in X.PANELS:
            hdr.setdefault(d["page_id"], set()).add((d["hand"], d["currier_language"], d["quire"]))
    meta["headers"] = {p: sorted(map(list, hdr[p])) for p in X.PANELS}

    values = {}
    for s, m in X.TESTS:
        if m in ("M1", "M2", "M3", "M4", "M5", "M9"):
            values[f"{s}:{m}"] = [float(v) for v in X.scalar_values(ps, s, m)]
    res = X.run_all(ps)
    hA = X.holm({k: v["p_T2_5"] for k, v in res.items()})
    hB = X.holm({k: v["p_T4"] for k, v in res.items()})
    hA4 = X.holm({k: v["p_T2_4"] for k, v in res.items()})
    for k in res:
        res[k]["holm_T2_5"] = hA[k]; res[k]["holm_T4"] = hB[k]; res[k]["holm_T2_4"] = hA4[k]
        r = res[k]
        r["call_cut5"] = bool(hA[k] < 0.05 and r["p_T3_5"] < 0.05 and r["rank5"] <= 2)
        r["call_cut4"] = bool(hA4[k] < 0.05 and r["p_T3_4"] < 0.05 and r["rank4"] <= 2)
        r["call_elsewhere"] = bool(hB[k] < 0.05 and r["argmax"] not in (4, 5))

    # drawing reference
    figs = json.load(open(X.BASE / "results64/figures.json"))
    draw = {}
    for attr in ("tub", "nude"):
        v = []
        for p in X.PANELS:
            b = [f["bin"][attr] for f in figs if f["panel"] == p and f["bin"][attr] is not None]
            v.append(float(np.mean(b)))
        v = np.array(v)
        r = X.test_matrix(np.abs(v[:, None] - v[None, :]))
        r["values"] = list(map(float, v))
        draw[attr] = r

    sign = X.sign_test(ps)

    # own-shuffle null: words shuffled across panels within each stream
    F5 = collections.defaultdict(list); fp2 = collections.Counter(); fp4 = collections.Counter()
    for i in range(N_SHUF):
        r = X.run_all(shuffle_ps(ps, 7100 + i))
        for k, v in r.items():
            F5[k].append(v["F_cuts"][4])
            fp2[k] += v["p_T2_5"] < 0.05; fp4[k] += v["p_T4"] < 0.05
    shuf = {}
    for k in res:
        a = np.array(F5[k]); obs = res[k]["F_cuts"][4]
        shuf[k] = {"F5_obs": obs, "mean": float(a.mean()), "sd": float(a.std(ddof=1)),
                   "z": float((obs - a.mean()) / a.std(ddof=1)) if a.std() > 0 else None,
                   "ratio": float(obs / a.mean()) if a.mean() > 0 else None,
                   "fpr_T2_5": fp2[k] / N_SHUF, "fpr_T4": fp4[k] / N_SHUF}

    X.dump({"meta": meta, "values": values, "tests": res, "drawing": draw, "sign_level": sign,
            "own_shuffle": shuf, "n_shuffle": N_SHUF}, "tests.json")
    for k, v in res.items():
        print(f"{k:12s} F5 {v['F_cuts'][4]:7.2f} rank5 {v['rank5']:2d} T2 {v['p_T2_5']:.4f} (Holm {v['holm_T2_5']:.3f}) "
              f"T3 {v['p_T3_5']:.4f} | cut4 T2 {v['p_T2_4']:.4f} T3 {v['p_T3_4']:.4f} | scan p {v['p_T4']:.4f} "
              f"argmax {v['argmax']} (Holm {v['holm_T4']:.3f})  shufz {shuf[k]['z']}")
    for a, v in draw.items():
        print("draw", a, "argmax", v["argmax"], "T2_5", v["p_T2_5"], "T2_4", v["p_T2_4"], "T3_5", v["p_T3_5"], "T3_4", v["p_T3_4"], "scan", v["p_T4"])


if __name__ == "__main__":
    main()
