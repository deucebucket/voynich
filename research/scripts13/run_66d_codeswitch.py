#!/usr/bin/env python3
"""#66 test 1b: code-switching (regimes in runs).  Usage: run_66d_codeswitch.py [n_seeds] [n_proc]
-> results13/codeswitch66.json"""
import sys, time, multiprocessing as mp
import numpy as np
from hybrid.common import L, save, summ, N_SEEDS
from hybrid import hmm as H, controls as C
from run_66b_crosstab import cramers_v

KS = (1, 2, 3, 4)


def q(x):
    x = np.asarray(x)
    return {"mean": float(x.mean()), "median": float(np.median(x)), "q25": float(np.quantile(x, .25)),
            "q75": float(np.quantile(x, .75)), "p90": float(np.quantile(x, .9)), "max": int(x.max()),
            "hist_1_12plus": np.bincount(np.minimum(x, 12), minlength=13)[1:].tolist()}


def real_job(args):
    name, tokens = args
    r = H.d_run(tokens, KS, full=True)
    lay = r["lay"]
    out = {"n_tokens": len(tokens), "ho_mix": r["ho_mix"], "ho_hmm": r["ho_hmm"], "d_run": r["d_run"],
           "k_ho_hmm": max(r["ho_hmm"], key=r["ho_hmm"].get)}
    m = r["fit"][2]
    lab = m["gamma"].argmax(1)
    out["k2"] = {"A": m["A"], "pi": m["pi"], "runs": q(H.runs_of(lab, lay)),
                 "self_minus_stationary": float(np.mean(np.diag(m["A"]) - m["pi"]))}
    if "src" in tokens[0]:
        truth = np.array([t["src"] == "a" for t in tokens]).astype(int)
        ts = H.switches(truth, lay)
        mixlab = H.fit(lay, 2, memoryless=True, seed=50)["gamma"].argmax(1)
        out["k2"].update({
            "token_accuracy": float(max((lab == truth).mean(), (lab != truth).mean())),
            "f1_tol1": H.boundary_f1(H.switches(lab, lay), ts, 1),
            "f1_tol2": H.boundary_f1(H.switches(lab, lay), ts, 2),
            "f1_tol1_memoryless_labels": H.boundary_f1(H.switches(mixlab, lay), ts, 1),
            "true_runs": q(H.runs_of(truth, lay))})
    if tokens[0].get("cu") is not None or name == "voynich_running":
        out["alignment"] = {f"k{k}": align(tokens, r["fit"][k]["gamma"].argmax(1), lay)
                            for k in sorted({2, out["k_ho_hmm"]} - {1})}
    return name, out


def align(tokens, lab, lay):
    rng = np.random.default_rng(66)
    res = {}
    for key in ("cu", "hd", "se", "li", "lf", "pi"):
        ok = np.array([t[key] is not None for t in tokens])
        meta = np.array([str(t[key]) for t in tokens])
        v, ua, ub, T = cramers_v(lab[ok], meta[ok])
        base = [cramers_v(np.roll(lab, int(rng.integers(50, len(lab) - 50)))[ok], meta[ok])[0] for _ in range(30)]
        res[key] = {"cramers_v": summ(v, base), "cols": ub, "table_tokens": T}
    sw = H.switches(lab, lay)
    lb = np.array([tokens[i]["ln"] != tokens[i - 1]["ln"] for i in range(1, len(tokens))])
    usable = ~lay.reset[1:]
    res["switch_at_line_break"] = {"share_of_switches": float(np.mean(lb[sw - 1])) if len(sw) else None,
                                   "share_of_adjacent_pairs": float(lb[usable].mean()),
                                   "switch_rate_at_line_break": float(np.mean(np.isin(np.flatnonzero(lb & usable) + 1, sw))),
                                   "switch_rate_inside_line": float(np.mean(np.isin(np.flatnonzero(~lb & usable) + 1, sw)))}
    pg = {}
    for t, l in zip(tokens, lab):
        pg.setdefault((t["pg"], t["cu"]), []).append(l)
    res["page_share_state1_by_currier"] = {str(c): float(np.mean([np.mean(v) for (p, cu), v in pg.items() if cu == c]))
                                           for c in ("A", "B")}
    return res


def main():
    n_seeds = int(sys.argv[1]) if len(sys.argv) > 1 else N_SEEDS
    n_proc = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    t0 = time.time()
    voy = L.load_corpus("voynich_running")
    sk = L.skeleton_of(voy)
    bede, prose = L.load_corpus("latin_bede", latin_fold=True), L.load_corpus("italian_prose")
    caes = L.load_corpus("latin_caesar", latin_fold=True)
    bn, pn = L.load_corpus("latin_bede", seg="natural", latin_fold=True), L.load_corpus("italian_prose", seg="natural")
    sets = {
        "voynich_running": voy, "latin_bede": bede, "italian_prose": prose,
        "cs_phrase_2_12|bede+prose": C.code_switch(bede, prose, sk, 66),
        "cs_phrase_2_12|caesar+prose": C.code_switch(caes, prose, sk, 67),
        "cs_sentence|bede+prose": C.code_switch(bn, pn, sk, 66, mode="sentence"),
        "vocab_mix_no_runs|bede+prose": C.mixed_vocab(bede, prose, 0.5, seed=66),
    }
    res = {"n_seeds": n_seeds, "sets": {}}
    with mp.Pool(n_proc) as pool:
        for name, out in pool.map(real_job, list(sets.items()), chunksize=1):
            res["sets"][name] = out
        print("real done", round(time.time() - t0), flush=True)
        for name, tokens in sets.items():
            for kind in ("within_page", "within_line"):
                res["sets"][name][kind] = L.null_dist(H.null_stat, tokens, kind, n_seeds, seed0=6600, pool=pool)
            print(name, round(time.time() - t0),
                  {k: (round(v["d_run_k2"]["real"], 4), round(v["d_run_k2"]["null_mean"], 4), v["d_run_k2"]["z"])
                   for k, v in res["sets"][name].items() if k.startswith("within")}, flush=True)
            save("codeswitch66.json", res)
    print("done", round(time.time() - t0))


if __name__ == "__main__":
    main()
