#!/usr/bin/env python3
"""Round 71 controls (prereg scripts71/PREREG71_ZODIAC_STEP.md): positive A (planted o-initial
shift), positive B (planted vocabulary shift), positive C (spliced texts), negative 1 (shuffled
panel order), language controls.  Negative 2 (word shuffle) is in 710_tests.py.
-> results71/controls.json"""
import sys, json, random, pathlib, collections
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts23"))
import lib71 as X
from sf23.nulls import timm_tokens

N_REP = 200
HOLM1 = 0.05 / 17


def copy_ps(ps):
    return {"labels": [[dict(t) for t in p] for p in ps["labels"]],
            "rings": [[[dict(t) for t in line] for line in pl] for pl in ps["rings"]]}


def plant_o(ps, k, stream, rng):
    ps = copy_ps(ps)
    panels = ps["labels"] if stream == "labels" else [[t for line in pl for t in line] for pl in ps["rings"]]
    for i in range(k, X.NP):
        P = panels[i]
        rate = np.mean([t["u"][0] == "o" for t in P])
        q = min(1.0, 0.15 / max(1e-9, 1 - rate))
        for t in P:
            if t["u"][0] != "o" and rng.random() < q:
                t["u"] = ["o"] + list(t["u"]); t["w"] = "o" + t["w"]
    return ps


def plant_vocab(ps, k, stream, r, pool, rng):
    ps = copy_ps(ps)
    panels = ps["labels"] if stream == "labels" else [[t for line in pl for t in line] for pl in ps["rings"]]
    for i in range(k, X.NP):
        for t in panels[i]:
            if rng.random() < r:
                s = rng.choice(pool)
                t["w"], t["u"] = s["w"], list(s["u"])
    return ps


def summarize(rows, measures):
    out = {}
    for key in measures:
        loc = np.mean([r["res"][key]["p_T4"] < 0.05 and r["res"][key]["argmax"] == r["k"] for r in rows])
        loc1 = np.mean([r["res"][key]["p_T4"] < 0.05 and abs(r["res"][key]["argmax"] - r["k"]) <= 1 for r in rows])
        out[key] = {"located": float(loc), "located_pm1": float(loc1)}
    return out


def k5_power(rows, measures):
    out = {}
    for key in measures:
        out[key] = {"T2_holm_level": float(np.mean([r["res"][key]["p_T2_5"] < HOLM1 for r in rows])),
                    "T2_05": float(np.mean([r["res"][key]["p_T2_5"] < 0.05 for r in rows])),
                    "T3_05": float(np.mean([r["res"][key]["p_T3_5"] < 0.05 for r in rows])),
                    "rank_le2": float(np.mean([r["res"][key]["rank5"] <= 2 for r in rows])),
                    "call": float(np.mean([r["res"][key]["p_T2_5"] < HOLM1 and r["res"][key]["p_T3_5"] < 0.05
                                           and r["res"][key]["rank5"] <= 2 for r in rows]))}
    return out


def keys_for(stream):
    return [f"{s}:{m}" for s, m in X.TESTS if s == stream]


def main():
    toks = X.load_voynich()
    ps = X.panel_set_from_tokens(toks)
    sk = X.skeleton(ps)
    out = {}

    # ---------------- positive A: planted o-initial shift
    pa = {}
    for stream in ("labels", "rings"):
        rng = random.Random(71000 + (stream == "rings"))
        rows = []
        for i in range(N_REP):
            k = rng.randint(1, 11)
            rows.append({"k": k, "res": X.run_all(plant_o(ps, k, stream, rng))})
        rows5 = [{"k": 5, "res": X.run_all(plant_o(ps, 5, stream, rng))} for i in range(N_REP)]
        ks = keys_for(stream)
        pa[stream] = {"random_k": summarize(rows, ks), "k5": k5_power(rows5, ks)}
        print("posA", stream, pa[stream]["random_k"][f"{stream}:M1"], pa[stream]["k5"][f"{stream}:M1"], flush=True)
    out["positive_A_o_shift"] = pa

    # ---------------- positive B: planted vocabulary shift
    pools = {"labels": [t for t in toks if t["lt"] == "label" and t["pg"] not in X.PANELS],
             "rings": [t for t in toks if t["lt"] == "circle" and t["pg"] not in X.PANELS]}
    out["positive_B_pool_sizes"] = {s: len(v) for s, v in pools.items()}
    pb = {}
    for r in (0.15, 0.30):
        for stream in ("labels", "rings"):
            rng = random.Random(72000 + int(r * 100) + (stream == "rings"))
            rows = []
            for i in range(N_REP):
                k = rng.randint(1, 11)
                rows.append({"k": k, "res": X.run_all(plant_vocab(ps, k, stream, r, pools[stream], rng))})
            rows5 = [{"k": 5, "res": X.run_all(plant_vocab(ps, 5, stream, r, pools[stream], rng))} for i in range(N_REP)]
            ks = keys_for(stream)
            pb[f"r{r}:{stream}"] = {"random_k": summarize(rows, ks), "k5": k5_power(rows5, ks)}
            print("posB", r, stream, {k: v["located"] for k, v in pb[f"r{r}:{stream}"]["random_k"].items()}, flush=True)
    out["positive_B_vocab_shift"] = pb

    # ---------------- language corpora
    bede = X.L.load_corpus("latin_bede", version=X.VERSION)
    caesar = X.L.load_corpus("latin_caesar", version=X.VERSION)
    dante = X.L.load_corpus("italian_dante", version=X.VERSION)
    enc, _ = X.L.substitution_encrypt(bede, seed=1)
    nl, nr = sum(sk["labels"]), sum(sum(x) for x in sk["rings"])
    nl5, nr5 = sum(sk["labels"][:5]), sum(sum(x) for x in sk["rings"][:5])

    def consecutive(c, off=0):
        return X.deal(c[off:off + nl], c[off + nl:off + nl + nr], sk)

    def splice(a, b):
        lab = a[:nl5] + b[:nl - nl5]
        rin = a[nl5:nl5 + nr5] + b[nl - nl5:nl - nl5 + nr - nr5]
        return X.deal(lab, rin, sk)

    # ---------------- positive C: spliced texts at cut 5
    pc = {}
    for name, a, b in (("bede|dante", bede, dante), ("bede|caesar", bede, caesar)):
        r = X.run_all(splice(a, b))
        pc[name] = {k: {kk: v[kk] for kk in ("p_T2_5", "p_T3_5", "rank5", "p_T4", "argmax")} for k, v in r.items()}
        print("posC", name, {k: (round(v["p_T2_5"], 4), v["argmax"]) for k, v in r.items()}, flush=True)
    out["positive_C_splice"] = pc

    # ---------------- negative 1: shuffled panel order
    rng = np.random.default_rng(71500)
    mats = X.all_matrices(ps)
    fp2 = collections.Counter(); fp4 = collections.Counter()
    for i in range(N_REP):
        order = list(rng.permutation(X.NP))
        for (s, m), D in mats.items():
            r = X.test_matrix(D, observed_order=order)
            fp2[f"{s}:{m}"] += r["p_T2_5"] < 0.05; fp4[f"{s}:{m}"] += r["p_T4"] < 0.05
    out["negative_1_shuffled_order"] = {k: {"fpr_T2_5": fp2[k] / N_REP, "fpr_T4": fp4[k] / N_REP} for k in fp2}
    print("neg1 max fpr", max(v / N_REP for v in fp2.values()), max(v / N_REP for v in fp4.values()), flush=True)

    # ---------------- language controls dealt into the panel skeleton
    zod_lab = [t for p in ps["labels"] for t in p]
    zod_rin = [t for p in X.flat_rings(ps) for t in p]
    timm = X.deal(timm_tokens(zod_lab, 71), timm_tokens(zod_rin, 71), sk)
    lc = {}
    for name, cps in (("bede", consecutive(bede)), ("dante", consecutive(dante)),
                      ("enc_bede", consecutive(enc)), ("timm", timm),
                      ("bede_offset20000", consecutive(bede, 20000)), ("dante_offset20000", consecutive(dante, 20000))):
        r = X.run_all(cps)
        lc[name] = {k: {kk: v[kk] for kk in ("p_T2_5", "p_T3_5", "rank5", "p_T4", "argmax")} for k, v in r.items()}
        lc[name]["_n_T2_05"] = int(sum(v["p_T2_5"] < 0.05 for v in r.values()))
        lc[name]["_n_T2_holm"] = int(sum(h < 0.05 for h in X.holm({k: v["p_T2_5"] for k, v in r.items()}).values()))
        lc[name]["_n_T4_holm"] = int(sum(h < 0.05 for h in X.holm({k: v["p_T4"] for k, v in r.items()}).values()))
        print("lang", name, lc[name]["_n_T2_05"], lc[name]["_n_T2_holm"], lc[name]["_n_T4_holm"], flush=True)
    out["language_controls"] = lc
    X.dump(out, "controls.json")


if __name__ == "__main__":
    main()
