#!/usr/bin/env python3
"""Link to round 13: run the round-13 code-switching detector (scripts13/hybrid/hmm.py: d_run k=2 and stickiness, with the
within-page shuffle null) on Voynich 10b (34,873) and on the best untransformed seg/word mixtures and two matrix mixtures.
Usage: 155d_r13.py N_SEEDS.  Writes results15d/r13_link.json.  <= 4 workers (null_dist pool)."""
import json, multiprocessing as mp, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts13"))
import w15d as X  # noqa: E402
from hybrid import hmm as H  # noqa: E402
import numpy as np  # noqa: E402

L = X.L


def stat(tokens):
    r = H.d_run(tokens, (2,), full=True)
    m = r["fit"][2]
    lab = m["gamma"].argmax(1)
    return {"d_run_k2": r["d_run"][2], "self_minus_stationary": float(np.mean(np.diag(m["A"]) - m["pi"])),
            "mean_run": float(H.runs_of(lab, r["lay"]).mean())}


def main():
    n_seeds = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    sets = {"voynich_10b": X.W._voynich()}
    chosen = json.load(open(X.R15D / "r13_selection.json"))
    for mid in chosen:
        sets[mid] = X.tokens_mix(mid, "none")
    res = {"n_seeds": n_seeds, "sets": {}}
    t0 = time.time()
    with mp.Pool(4) as pool:
        for name, tokens in sets.items():
            real = stat(tokens)
            nul = L.null_dist(H.null_stat, tokens, "within_page", n_seeds, seed0=6600, pool=pool)
            res["sets"][name] = {"real": real, "within_page_null": nul}
            print(name, round(time.time() - t0), real, {k: (round(v["real"], 4), round(v["null_mean"], 4), v["z"]) for k, v in nul.items()}, flush=True)
            json.dump(res, open(X.R15D / "r13_link.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
