#!/usr/bin/env python3
"""#66 hybrid / stratified vocabulary.  Usage: run_66_strata.py [n_seeds] [n_proc]
Writes results13/strata66.json (+ strata66_voynich_types.json)."""
import sys, time, multiprocessing as mp
import numpy as np
from sklearn.metrics import adjusted_rand_score
from hybrid.common import L, CORPORA, save, summ, type_table, N_SEEDS
from hybrid import markovmix as M, features as F, nullgen as G, controls as C

KS = range(1, 7)
ORDER1_ON = ("voynich_running", "latin_bede")


def analyse(job):
    """One dataset -> Markov-mixture and feature-GMM model selection (+ARI if truth given)."""
    name, units, count, pos, truth, keep = job
    # nulls: one EM restart / one GMM init (they are 30-seed ensembles); real data: two
    r = M.select_k(units, KS, keep_fit=(2, 3, 4, 5, 6) if keep else (2,), restarts=2 if keep else 1)
    out = {"name": name, "n_types": len(units),
           "mm": {k: r[k] for k in ("ho", "bic", "k_ho", "k_bic", "gain", "best_gain")}}
    lab2 = M.hard_labels(r["fits"][2])
    g = F.select_k(F.build(units, count, pos), KS, n_init=2 if keep else 1)
    out["gmm"] = {k: g[k] for k in ("ho", "bic", "k_ho", "k_bic", "gain", "best_gain")}
    if truth is not None:
        ok = np.array([t is not None for t in truth])
        tr = np.array([t for t in truth if t is not None])
        out["ari_mm_k2"] = float(adjusted_rand_score(tr, lab2[ok]))
        out["ari_gmm_k2"] = float(adjusted_rand_score(tr, g["labels"][2][ok]))
        out["ari_gmm_kbic"] = float(adjusted_rand_score(tr, g["labels"][g["k_bic"]][ok]))
        pred, y = M.supervised_ceiling(units, truth)
        out["ari_supervised_ceiling"] = float(adjusted_rand_score(y[ok], pred[ok]))
        out["n_truth"] = int(ok.sum()); out["minority_share"] = float(min(np.mean(tr == v) for v in set(tr)))
        if keep:
            out["ari_mm_kho"] = float(adjusted_rand_score(tr, M.hard_labels(r["fits"][r["k_ho"]])[ok])) \
                if r["k_ho"] > 1 else 0.0
    if keep:
        out["_labels"] = {k: M.hard_labels(r["fits"][k]).tolist() for k in r["fits"]}
        out["_post2"] = r["fits"][2]["R"].max(1).tolist()
    return out


def null_job(args):
    name, units, count, pos, order, seed = args
    nu, short = G.matched_null(units, order, seed)
    r = analyse((f"{name}|o{order}|{seed}", nu, count, pos, None, False))
    r["short"] = short
    return r


def table_of(tokens):
    tt = type_table(tokens)
    return tt["units"], tt["count"], tt["pos_sums"], tt["words"]


def control_sets(corp, data):
    """{name: (units, count, pos, words, truth)} for both positive-control families."""
    out = {}
    # (a) Latin words interleaved with Italian words at known token shares
    for pa in (0.5, 0.7, 0.9):
        for la, it in (("latin_bede", "italian_prose"), ("latin_caesar", "italian_dante")):
            mix = C.mixed_vocab(corp[la], corp[it], pa, seed=66)
            u, n, p, w = table_of(mix)
            tr = C.type_truth(mix, "src")
            out[f"mix|{la}+{it}|p{pa}"] = (u, n, p, w, [tr[x] for x in w])
    # (b) Latin with a synthetic borrowed layer (a share of types re-spelled)
    don = data["italian_prose"][0]
    for model in ("perm", "donor", "swap4"):
        for frac in (0.1, 0.3):
            bl = C.borrowed_layer(corp["latin_bede"], frac, model, seed=67, donor_types=don)
            u, n, p, w = table_of(bl)
            tr = C.type_truth(bl, "layer")
            out[f"borrowed|latin_bede|{model}|f{frac}"] = (u, n, p, w, [tr[x] for x in w])
    return out


def main():
    n_seeds = int(sys.argv[1]) if len(sys.argv) > 1 else N_SEEDS
    n_proc = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    t0 = time.time()
    corp = {c: L.load_corpus(c, latin_fold=True) for c in CORPORA}
    voy = corp["voynich_running"]
    data = {c: table_of(t) for c, t in corp.items()}
    data["voynich_A"] = table_of([t for t in voy if t["cu"] == "A"])
    data["voynich_B"] = table_of([t for t in voy if t["cu"] == "B"])

    jobs, nulls = [], []
    for c, (u, n, p, w) in data.items():
        jobs.append((c, u, n, p, None, True))
        # order-1 null is a calibration check only: run it on two corpora
        for order in ((1, 2) if c in ORDER1_ON else (2,)):
            nulls += [(c, u, n, p, order, 13000 + s) for s in range(n_seeds)]
    for name, (u, n, p, w, truth) in control_sets(corp, data).items():
        jobs.append((name, u, n, p, truth, True))
    print(f"{len(jobs)} real/control fits, {len(nulls)} null fits", flush=True)
    with mp.Pool(n_proc) as pool:
        real = pool.map(analyse, jobs, chunksize=1)
        print("real done", round(time.time() - t0), flush=True)
        nres = pool.map(null_job, nulls, chunksize=1)
    print("nulls done", round(time.time() - t0), flush=True)

    res = {"n_seeds": n_seeds, "datasets": {}, "controls": {}}
    labels = {}
    for r in real:
        labels[r["name"]] = (r.pop("_labels", None), r.pop("_post2", None))
        (res["controls"] if "|" in r["name"] else res["datasets"])[r["name"]] = r
    for c in data:
        d = res["datasets"][c]
        for order in (1, 2):
            rows = [r for r in nres if r["name"].startswith(f"{c}|o{order}|")]
            if not rows:
                continue
            d[f"null_o{order}"] = {
                "mm_best_gain": summ(d["mm"]["best_gain"], [r["mm"]["best_gain"] for r in rows]),
                "mm_gain_k2": summ(d["mm"]["gain"][2], [r["mm"]["gain"][2] for r in rows]),
                "gmm_best_gain": summ(d["gmm"]["best_gain"], [r["gmm"]["best_gain"] for r in rows]),
                "gmm_gain_k2": summ(d["gmm"]["gain"][2], [r["gmm"]["gain"][2] for r in rows]),
                "mm_k_ho_null": np.bincount([r["mm"]["k_ho"] for r in rows], minlength=7).tolist(),
                "mm_k_bic_null": np.bincount([r["mm"]["k_bic"] for r in rows], minlength=7).tolist(),
                "gmm_k_bic_null": np.bincount([r["gmm"]["k_bic"] for r in rows], minlength=7).tolist(),
                "short_mean": float(np.mean([r["short"] for r in rows]))}
    save("strata66.json", res)
    lab, post = labels["voynich_running"]
    save("strata66_voynich_types.json", {"words": data["voynich_running"][3], "labels": lab, "post_k2": post})
    print("done", round(time.time() - t0))


if __name__ == "__main__":
    main()
