#!/usr/bin/env python3
"""Round 99 tests (PREREG99): set-level permutation tests, named cases, controls, per-query table.
Reads results99/dist.npz, queries.json, refs.json (from 992_measure.py).  Writes results99/set_tests.json, named.json,
controls.json, per_query.csv.  Shapes only; no meaning is assigned to any glyph."""
import csv, json, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib99 as L

OUT = L.OUT
B_PRIMARY, B_SEC, B_CAL = 2000, 400, 500
Z = np.load(OUT / "dist.npz")
Q = json.load(open(OUT / "queries.json")); R = json.load(open(OUT / "refs.json"))
refs, TK = R["refs"], R["targets"]
cells = Z["cells"]
setof = np.array([r["set"] for r in refs])
COLS = {s: np.flatnonzero(setof == s) for s in ("U", "Dpre", "Dlater", "Dpartly", "N", "P")}
NULL = COLS["N"]
qid = {q["id"]: i for i, q in enumerate(Q)}
grp = np.array([q["group"] for q in Q])
G = {g: np.flatnonzero(grp == g) for g in set(grp)}
rng = np.random.default_rng(L.SEED)
keyidx = {r["key"]: i for i, r in enumerate(refs)}


def D(mode="free", render="clean"): return Z["%s_%s" % (mode, render)]


def perm(Dm, qrows, idxR, idxN, B, strat=True):
    if len(idxR) == 0 or len(qrows) == 0: return None
    r = L.T.perm_test(Dm[qrows], np.asarray(idxR), np.asarray(idxN), cells, B, rng, strat)
    return {k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()}


def coherent(Dm, qrows, idxR, k=20, draws=300):
    scripts = sorted({refs[i]["script"] for i in NULL})
    sc_cols = {s: np.array([i for i in NULL if refs[i]["script"] == s]) for s in scripts}
    k = min(k, len(idxR))
    def tk(cols):
        cols = np.asarray(cols); kk = min(k, len(cols))
        return float(np.mean([Dm[np.ix_(qrows, rng.choice(cols, kk, replace=False))].min(1).mean() for _ in range(draws)]))
    tR = tk(idxR); ts = np.array([tk(c) for c in sc_cols.values()])
    return dict(k=k, T_R=round(tR, 4), scripts_mean=round(float(ts.mean()), 4), scripts_sd=round(float(ts.std()), 4),
                z=round(float((tR - ts.mean()) / ts.std()), 3), rank_among=int((ts < tR).sum()) + 1, n_sets=len(ts) + 1)


# ------------------------------------------------------------------ named-case statistic
def named(Dm, qrows, tcols, B=B_PRIMARY, setcols=None):
    """d_obs = mean over queries of min over target forms; null = k null letters drawn from the forms' strata."""
    tcols = np.asarray(tcols)
    sub = Dm[np.ix_(qrows, tcols)]; dobs = float(sub.min(1).mean()); targ = int(np.argmin(sub.min(0)))
    pools = []
    for c in tcols:
        p = NULL[cells[NULL] == cells[c]]
        pools.append(p if len(p) >= 5 else NULL)
    nd = np.empty(B)
    for b in range(B):
        sel = np.array([rng.choice(p) for p in pools])
        nd[b] = Dm[np.ix_(qrows, sel)].min(1).mean()
    out = dict(d_obs=round(dobs, 4), null_mean=round(float(nd.mean()), 4), null_sd=round(float(nd.std()), 4),
               ratio=round(dobs / float(nd.mean()), 3), p=float((1 + (nd <= dobs).sum()) / (B + 1)), k=len(tcols), n_queries=len(qrows))
    if setcols is not None:
        # rank of the target among all members of its set, per query (1 = the target is the nearest sign of the set)
        ranks = []
        for q in qrows:
            best_t = Dm[q, tcols].min(); ranks.append(int((Dm[q, setcols] < best_t).sum()) + 1)
        out["rank_in_set"] = ranks; out["set_size"] = int(len(setcols))
        # rank among the null letters (how many null letters are closer than the target)
        out["null_letters_closer_frac"] = round(float(np.mean([(Dm[q, NULL] < Dm[q, tcols].min()).mean() for q in qrows])), 4)
    return out


def transform_of(q, col, render="clean"):
    m, a = L.TRANSFORMS[int(Z["arg_" + render][q, col])]
    return L.L92.describe_transform(m, a)


def main():
    res = dict(params=dict(B_primary=B_PRIMARY, B_secondary=B_SEC, seed=L.SEED, n_refs={s: int(len(c)) for s, c in COLS.items()},
                           n_queries={g: int(len(v)) for g, v in G.items()}, edges=Z["edges"].tolist()))
    sets3 = [s for s in ("U", "Dpre", "Dlater") if len(COLS[s])]
    # ---- 1. primary family
    prim = {}
    for g in ("masters", "ring"):
        for s in sets3:
            prim["%s|%s" % (s, g)] = perm(D(), G[g], COLS[s], NULL, B_PRIMARY, True)
    adj = L.holm([v["p"] for v in prim.values()])
    for (k, v), a in zip(prim.items(), adj): v["p_holm"] = round(float(a), 5); v["closer_than_null"] = bool(a < 0.05)
    res["primary"] = prim
    # ---- secondary
    sec = {}
    for g in ("masters", "ring", "extended", "f1r_red", "split", "latin_neg"):
        if g not in G: continue
        for s in sets3:
            for mode, render, strat, lab in (("free", "clean", False, "plain"), ("up", "clean", True, "upright"), ("free", "fast", True, "fast_hand"),
                                              ("free", "clean", True, "matched")):
                if g in ("masters", "ring") and lab == "matched": continue
                sec["%s|%s|%s" % (s, g, lab)] = perm(D(mode, render), G[g], COLS[s], NULL, B_SEC, strat)
    res["secondary"] = sec
    res["coherent_script"] = {"%s|%s" % (s, g): coherent(D(), G[g], COLS[s]) for g in ("masters", "ring") for s in sets3}
    json.dump(res, open(OUT / "set_tests.json", "w"), indent=1)

    # ---- 2. named cases
    ring_v = [qid[q["id"]] for q in Q if q["group"] == "ring" and q.get("code") == "v"]
    CASES = [("N1", "tin_ore", ["m:qo"], "qo unit"), ("N2", "tin", ["m:q"], "q"), ("N2b", "jupiter_sign", ["m:q"], "q"),
             ("N3", "distill", None, "f57v ring-3 v (8 crops)"), ("N4", "distill", ["f1r:f1r_02", "f1r:f1r_04"], "f1r red V (2)"),
             ("N5", "sublimate", ["m:lig_cth"], "cth"), ("N6", "sublimate", ["m:lig_ckh"], "ckh"),
             ("N7", "precipitate", ["m:lig_cth"], "cth"), ("N8", "precipitate", ["m:lig_ckh"], "ckh"),
             ("N9", "dissolve", ["x:f_hook"], "hooked f (f_hook)"), ("N10", "retort", ["m:d"], "d")]
    usable = [q["id"] for q in Q if q["group"] == "split" and q.get("quality") == "usable"]
    EXPL = [("E1", "gum", ["split:f30v.1"], "f30v.1 split opener, whole"), ("E2", "gum", usable, "usable split openers, whole (%d)" % len(usable)),
            ("E3", "gum", ["split:composite_132_s_133"], "@132 + s + @133 composite")]
    rows = []
    for cid, t, qids, qlabel in CASES + EXPL:
        qrows = ring_v if qids is None else [qid[x] for x in qids]
        for s in ("U", "Dpre", "Dlater"):
            tcols = [keyidx[k] for k in TK.get(t, {}).get(s, []) if k in keyidx]
            row = dict(case=cid, target=t, query=qlabel, set=s, exploratory=cid.startswith("E"))
            if not tcols: row["available"] = False; rows.append(row); continue
            row["available"] = True; row["target_keys"] = [refs[c]["key"] for c in tcols]
            row["clean_free"] = named(D(), qrows, tcols, B_PRIMARY, COLS[s])
            row["clean_upright"] = named(D("up"), qrows, tcols, B_SEC, COLS[s])
            row["fast_free"] = named(D("free", "fast"), qrows, tcols, B_SEC, COLS[s])
            sub = D()[np.ix_(qrows, tcols)]; qi, ti = np.unravel_index(np.argmin(sub), sub.shape)
            row["best_transform"] = transform_of(qrows[qi], tcols[ti]); row["best_form"] = refs[tcols[ti]]["key"]
            rows.append(row)
    fam = [r for r in rows if r.get("available") and not r["exploratory"]]
    adj = L.holm([r["clean_free"]["p"] for r in fam])
    for r, a in zip(fam, adj): r["clean_free"]["p_holm"] = round(float(a), 5); r["closer_than_null"] = bool(a < 0.05)
    # partial split crops: D listed only
    partial = []
    for q in Q:
        if q["group"] == "split" and q.get("quality", "").startswith("partial"):
            tcols = [keyidx[k] for k in TK["gum"]["U"]]
            partial.append(dict(query=q["id"], quality=q["quality"], D_gum_U=round(float(D()[qid[q["id"]], tcols].min()), 4),
                                rank_in_U=int((D()[qid[q["id"]], COLS["U"]] < D()[qid[q["id"]], tcols].min()).sum()) + 1,
                                null_letters_closer_frac=round(float((D()[qid[q["id"]], NULL] < D()[qid[q["id"]], tcols].min()).mean()), 4)))
    json.dump(dict(n_family=len(fam), rows=rows, split_partial_listed=partial), open(OUT / "named.json", "w"), indent=1)

    # ---- 3. controls
    C = {}
    pc1 = {}
    for s in sets3:
        g = "pc1_" + s
        if g not in G: continue
        for s2 in sets3:
            pc1["%s->%s" % (s, s2)] = perm(D(), G[g], COLS[s2], NULL, B_CAL if s != s2 else B_PRIMARY, True)
    for s in sets3:
        k = "%s->%s" % (s, s)
        if k in pc1 and pc1[k]: pc1[k]["gate_pass"] = bool(pc1[k]["p"] < 0.01)
    C["PC1_derived_script"] = pc1
    # PC2: 60 null letters (random) + the 10 planted master copies as R, masters group
    sel = rng.choice(NULL, 60, replace=False); rest = np.setdiff1d(NULL, sel)
    pc2 = perm(D(), G["masters"], np.concatenate([sel, COLS["P"]]), rest, B_PRIMARY, True)
    pc2["gate_pass"] = bool(pc2["p"] < 0.01); pc2["n_planted"] = int(len(COLS["P"]))
    base = perm(D(), G["masters"], sel, rest, B_CAL, True); pc2["same_60_without_planted_p"] = base["p"]
    C["PC2_planted"] = pc2
    # PC3
    pc3 = []
    for i in G.get("pc3", []):
        q = Q[i]; tcols = [keyidx[k] for k in TK[q["target"]][q["set"]] if k in keyidx]
        r = named(D(), [i], tcols, B_CAL); pc3.append(dict(query=q["id"], target=q["target"], set=q["set"], p=r["p"], ratio=r["ratio"]))
    frac = float(np.mean([r["p"] < 0.05 for r in pc3])) if pc3 else None
    C["PC3_named_machinery"] = dict(rows=pc3, frac_p_below_005=frac, gate_pass=bool(frac is not None and frac >= 0.8))
    # calibration: each null script as R vs the others (masters group)
    cal = {}
    for sc in sorted({refs[i]["script"] for i in NULL}):
        cols = np.array([i for i in NULL if refs[i]["script"] == sc]); others = np.setdiff1d(NULL, cols)
        cal[sc] = perm(D(), G["masters"], cols, others, B_CAL, True)["p"]
    C["calibration_null_scripts"] = dict(p=cal, fpr_005=float(np.mean([p < 0.05 for p in cal.values()])), n=len(cal))
    C["negative_latin"] = {s: perm(D(), G["latin_neg"], COLS[s], NULL, B_CAL, True) for s in sets3}
    json.dump(C, open(OUT / "controls.json", "w"), indent=1)

    # ---- per-query table
    with open(OUT / "per_query.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["query", "name", "group", "set", "nearest_key", "nearest_sign", "D", "transform", "nearest_null", "D_null", "D_ratio"])
        Dm = D()
        for g in ("masters", "extended", "ring", "f1r_red", "split"):
            for i in G.get(g, []):
                jn = NULL[np.argmin(Dm[i, NULL])]
                for s in sets3:
                    j = COLS[s][np.argmin(Dm[i, COLS[s]])]
                    w.writerow([Q[i]["id"], Q[i]["name"], g, s, refs[j]["key"], refs[j].get("sign"), round(float(Dm[i, j]), 4), transform_of(i, j),
                                refs[jn]["key"], round(float(Dm[i, jn]), 4), round(float(Dm[i, j] / Dm[i, jn]), 3)])
    print(json.dumps(prim, indent=0)); print(json.dumps({k: v.get("gate_pass") for k, v in pc1.items() if v}, indent=0))
    print("PC2", pc2["p"], "PC3", frac, "cal fpr", C["calibration_null_scripts"]["fpr_005"])
    for r in rows:
        if r.get("available"): print(r["case"], r["target"], r["set"], r["query"], r["clean_free"]["d_obs"], r["clean_free"]["ratio"], r["clean_free"]["p"], r["clean_free"].get("p_holm"), r["clean_free"]["rank_in_set"])


if __name__ == "__main__":
    main()
