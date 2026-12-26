#!/usr/bin/env python3
"""Round 85 controls (prereg 'Controls'): classifier gates on simulated spelling / selection worlds,
random-label negatives, the #332 qo->o plant on shuffled Voynich, Bede plants, skeleton negatives,
labels across pages, paragraph-split.

    python3 scripts85/852_controls.py [--seeds 30] [--only k1,k2]   -> results85/controls.json"""
import argparse, collections, importlib.util, json, sys, time
import numpy as np
import lib85 as K

ap = argparse.ArgumentParser()
ap.add_argument("--seeds", type=int, default=30)
ap.add_argument("--only", default="")
args = ap.parse_args()
S = args.seeds
G = K.G
spec = importlib.util.spec_from_file_location("c784", G.BASE / "scripts78/784_controls.py")
sys_argv = sys.argv; sys.argv = [sys.argv[0]]
C78 = importlib.util.module_from_spec(spec); spec.loader.exec_module(C78)
sys.argv = sys_argv
spec2 = importlib.util.spec_from_file_location("nulls23", G.BASE / "scripts23/sf23/nulls.py")
N23 = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(N23)

UNITS = G.load_units()
W0 = K.world_from_units(UNITS)
LAB0 = {g: W0["pages"][g]["L"] for g in W0["elig"]}
OUT = K.RES / "controls.json"
res = json.load(open(OUT)) if OUT.exists() else {}


def labels_of(W):
    return {g: W["pages"][g]["L"] for g in W["elig"]}


def summ(rows, want=None):
    cls = collections.Counter(r["cls"] for r in rows)
    cls5 = collections.Counter(r["cls_S5"] for r in rows)
    out = dict(n=len(rows), cls={k: v / len(rows) for k, v in cls.items()},
               cls_S5={k: v / len(rows) for k, v in cls5.items()},
               sig_H2=float(np.mean([(r.get("p_H2") or 1) < 0.05 for r in rows])),
               sig_H3=float(np.mean([r["p_H3"] < 0.05 for r in rows])),
               sig_H4=float(np.mean([r["p_H4"] < 0.05 for r in rows])),
               lamB_median=float(np.nanmedian([r["lamB"] if r["lamB"] is not None else np.nan for r in rows])) if any(r["lamB"] is not None for r in rows) else None,
               mean_obs={k: float(np.mean([r["obs"][k] for r in rows])) for k in rows[0]["obs"]})
    if want:
        out["want"] = want; out["pass_share"] = cls.get(want, 0) / len(rows)
    return out


def world_words(units, words):
    return K.world_from_units(C78.with_words(units, words))


def plant_labels(units, fn, rng):
    new = []
    for u in units:
        ws = [list(w) for w in u["words"]]
        if u["lay"] == "LABEL":
            ws = [fn(w, u, rng) for w in ws]
        new.append(ws)
    return C78.with_words(units, new)


def want(k):
    return not args.only or k in args.only.split(",")


t0 = time.time()
# ---- positive: classifier on simulated worlds (real page structure)
for mode, wcls, s0 in (("a", "SPELLING", 87700), ("a2", "SPELLING", 87800), ("b", "SELECTION", 87900)):
    if not want("sim_" + mode):
        continue
    rows = []
    for s in range(S):
        lab, rem = K.sim_labels(W0, LAB0, mode, s0 + s)
        rows.append(K.evaluate(W0, lab, 880000 + 1000 * s + (0 if mode == "a" else 300 if mode == "a2" else 600), obs_removed=rem))
    res["sim_" + mode] = summ(rows, wcls); print(mode, res["sim_" + mode], round(time.time() - t0), flush=True)

# ---- negative: random page labels
if want("neg_random"):
    rows = []
    for s in range(S):
        lab, rem = K.sim_labels(W0, LAB0, "N", 88100 + s)
        rows.append(K.evaluate(W0, lab, 890000 + 1000 * s, obs_removed=rem))
    res["neg_random"] = summ(rows, "NONE"); print("neg_random", res["neg_random"], flush=True)

# ---- #332 plant: shuffled Voynich + 50% qo->o at label loci
if want("plant332"):
    rows, s4, s4n = [], [], []
    for s in range(S):
        rng = np.random.default_rng(85500 + s)
        u = C78.shuffle_within_page(UNITS, rng)
        u = plant_labels(u, lambda w, uu, r: (["o"] + w[1:]) if (w and w[0] == "qo" and r.random() < 0.5) else w, rng)
        W = K.world_from_units(u); lab = labels_of(W)
        e = K.evaluate(W, lab, 900000 + 1000 * s)
        rows.append(e); s4.append(e["obs"]["S4"])
    res["plant332"] = summ(rows, "SPELLING")
    res["plant332"]["S4_mean"] = float(np.mean(s4))
    res["plant332"]["gate_S4_sig"] = res["plant332"]["sig_H4"]
    # same shuffle without plant, for the S4 baseline level
    for s in range(S):
        rng = np.random.default_rng(85500 + s)
        W = K.world_from_units(C78.shuffle_within_page(UNITS, rng))
        s4n.append(K.compute(W, labels_of(W))["S4"])
    res["plant332"]["S4_unplanted_mean"] = float(np.mean(s4n))
    print("plant332", res["plant332"], flush=True)

# ---- Bede plants (a) substitution / (b) selection at label loci
BEDE = C78.language_words("latin_bede")
if want("bede_plants"):
    for mode, wcls, s0 in (("a", "SPELLING", 85600), ("b", "SELECTION", 85650)):
        rows = []
        for s in range(S):
            rng = np.random.default_rng(s0 + s)
            u = C78.fill_text(UNITS, BEDE, rng)
            if mode == "a":
                u = plant_labels(u, lambda w, uu, r: (["o"] + w[1:]) if (w and w[0] != "o" and len(w) >= 2 and r.random() < 0.35) else w, rng)
            else:
                pool = collections.defaultdict(list)
                for uu in u:
                    if uu["lay"] == "PARA":
                        for w in uu["words"]:
                            if w and w[0] == "o":
                                pool[uu["pg"]].append(w)

                def selfn(w, uu, r):
                    p = pool.get(uu["pg"])
                    if p and r.random() < 0.35:
                        same = [x for x in p if len(x) == len(w)] or p
                        return list(same[int(r.integers(len(same)))])
                    return w
                u = plant_labels(u, selfn, rng)
            W = K.world_from_units(u)
            rows.append(K.evaluate(W, labels_of(W), 910000 + 1000 * s + (0 if mode == "a" else 500)))
        res["bede_" + mode] = summ(rows, wcls); print("bede", mode, res["bede_" + mode], flush=True)

# ---- skeleton negatives
if want("texts"):
    texts = {"latin_bede": BEDE, "italian_dante": C78.language_words("italian_dante"),
             "enc_bede": C78.language_words("latin_bede", enc=True)}
    for k, (name, Wd) in enumerate(texts.items()):
        rows = []
        for s in range(S):
            rng = np.random.default_rng(85700 + 30 * k + s)
            W = K.world_from_units(C78.fill_text(UNITS, Wd, rng))
            rows.append(K.evaluate(W, labels_of(W), 920000 + 100000 * k + 1000 * s))
        res["neg_" + name] = summ(rows, "NONE"); print(name, res["neg_" + name], flush=True)
    rows = []
    flat = [dict(u=w, w="".join(w)) for u in UNITS for w in u["words"]]
    for s in range(S):
        gen = N23.timm_tokens(flat, 85790 + s)
        new, j = [], 0
        for u in UNITS:
            n = len(u["words"]); new.append([g["u"] for g in gen[j:j + n]]); j += n
        W = world_words(UNITS, new)
        rows.append(K.evaluate(W, labels_of(W), 1300000 + 1000 * s))
    res["neg_timm"] = summ(rows, "NONE"); print("timm", res["neg_timm"], flush=True)
    rows = []
    for s in range(S):
        rng = np.random.default_rng(85820 + s)
        W = K.world_from_units(C78.shuffle_within_page(UNITS, rng))
        rows.append(K.evaluate(W, labels_of(W), 1400000 + 1000 * s))
    res["neg_shuffled_voynich"] = summ(rows, "NONE"); print("shuffled", res["neg_shuffled_voynich"], flush=True)

# ---- #332 negatives: labels across pages; paragraph split
if want("across"):
    rows = []
    E = W0["elig"]
    for s in range(S):
        rng = np.random.default_rng(85850 + s)
        while True:
            perm = rng.permutation(len(E))
            if not np.any(perm == np.arange(len(E))):
                break
        lab = {E[i]: LAB0[E[perm[i]]] for i in range(len(E))}
        rows.append(K.evaluate(W0, lab, 1500000 + 1000 * s))
    res["neg_across_pages"] = summ(rows); print("across", res["neg_across_pages"], flush=True)
if want("parasplit"):
    rows = []
    for s in range(S):
        rng = np.random.default_rng(85900 + s)
        pages = {}
        for g, d in W0["pages"].items():
            P, Pln = list(d["P"]), list(d["Pln"])
            L = []
            if g in W0["elig"]:
                lines = list(dict.fromkeys(Pln)); rng.shuffle(lines); take = set()
                need = len(d["L"])
                for ln in lines:
                    if sum(1 for x in Pln if x in take) >= need:
                        break
                    take.add(ln)
                L = [w for w, x in zip(P, Pln) if x in take]
                P2 = [(w, x) for w, x in zip(P, Pln) if x not in take]
                P, Pln = [a for a, _ in P2], [b for _, b in P2]
            pages[g] = dict(P=P, Pln=Pln, L=L, bif=d["bif"])
        W = K.finish_world(pages)
        rows.append(K.evaluate(W, labels_of(W), 1600000 + 1000 * s))
    res["neg_parasplit"] = summ(rows, "NONE"); print("parasplit", res["neg_parasplit"], flush=True)

json.dump(res, open(OUT, "w"), indent=1)
print("done", round(time.time() - t0))
