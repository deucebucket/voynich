#!/usr/bin/env python3
"""Round 61c step 1 (PREREG61c): fit the single-core models with the real-crop cores to
  * the synthetic composites (calibration and held-out: d_real, o_real, loop, two_lobe), and
  * the round-61b real items (f/p, the 400 k + 400 t, the named cases: d_real, o_real, two_lobe; the loop core and
    the 61b master cores are taken from results61b/fits.json, which used the same seeded draws; a determinism
    check refits the loop core for 12 of them).
Usage: python3 scripts61c/61c1_fit.py pilot   (pilot composites only -> results61c/pilot_fits.json)
       python3 scripts61c/61c1_fit.py main    (everything else -> results61c/fits.json)
CPU only, 4 processes, run under nice."""
import json, sys, time
import multiprocessing as mp
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib61c as L

T0 = time.time()
def log(*a): print("[%6.0fs]" % (time.time() - T0), *a, flush=True)

NPROC = 4
TPL = None
SEED_COMP_FIT = 6120000
N_DET = 12


def job(a):
    key, mask, seed, models = a
    try:
        r = L.fit_models(mask, seed, TPL, models)
    except Exception as e:          # recorded, not hidden
        r = dict(error=repr(e))
    return key, r


def run(jobs):
    res = {}
    with mp.get_context("fork").Pool(NPROC) as p:
        for n, (k, r) in enumerate(p.imap_unordered(job, jobs, chunksize=1)):
            res[k] = r
            if n % 50 == 0: log("done", n, "/", len(jobs))
    return res


def main():
    global TPL
    mode = sys.argv[1]
    TPL = L.templates61c()
    cm = json.load(open(L.OUT / "composites_meta.json"))["items"]
    z = np.load(L.OUT / "composites.npz"); cmasks = LB_unpack(z)
    four = ("d_real", "o_real", "loop", "two_lobe")
    if mode == "pilot":
        idx = [j for j, c in enumerate(cm) if c["split"] == "pilot"]
        jobs = [("comp_%d" % j, cmasks[j], SEED_COMP_FIT + j, four) for j in idx]
        res = run(jobs)
        items = [dict(cm[j], key="comp_%d" % j, seed=SEED_COMP_FIT + j, fit=res["comp_%d" % j]) for j in idx]
        json.dump(dict(note="pilot composites (seed 61290), not part of any control", items=items), open(L.OUT / "pilot_fits.json", "w"))
        for core in ("d", "o", "two_lobe"):
            m = [L.score_m({k: it["fit"][k]["cost"] for k in four}) for it in items if it["core"] == core]
            log(core, "m mean %.3f" % np.mean(m), "m>0 %.2f" % np.mean(np.array(m) > 0), np.round(sorted(m), 2).tolist())
        return

    # ---- main
    idx = [j for j, c in enumerate(cm) if c["split"] in ("cal", "held")]
    jobs = [("comp_%d" % j, cmasks[j], SEED_COMP_FIT + j, four) for j in idx]
    b61 = json.load(open(L.BASE / "results61b/fits.json"))["items"]
    meta61, masks61 = L.LB.load61()
    real = [it for it in b61 if it["group"] in ("f", "p", "k", "t", "named") and "error" not in it["fit"]]
    jobs += [(it["key"], masks61[it["idx"]], it["seed"], ("d_real", "o_real", "two_lobe")) for it in real]
    rng = np.random.default_rng(61204)
    det = [real[i] for i in sorted(rng.choice(len(real), N_DET, replace=False))]
    jobs += [("det_" + it["key"], masks61[it["idx"]], it["seed"], ("loop",)) for it in det]
    log("jobs", len(jobs))
    res = run(jobs)
    items = [dict(cm[j], group="synthetic_" + cm[j]["core"], key="comp_%d" % j, seed=SEED_COMP_FIT + j, fit=res["comp_%d" % j]) for j in idx]
    split = json.load(open(L.OUT / "split.json"))["split"]
    for it in real:
        f = dict(res[it["key"]])
        for k_new, k_old in (("loop", "loop"), ("d_master", "d"), ("o_master", "o")):
            f[k_new] = it["fit"][k_old]
        out = {k: v for k, v in it.items() if k != "fit"}
        out["fit"] = f
        out["split"] = split.get(it.get("page")) if it["group"] != "named" else "named"
        items.append(out)
    detc = [dict(key=it["key"], loop_61b=it["fit"]["loop"]["cost"], loop_61c=res["det_" + it["key"]].get("loop", {}).get("cost")) for it in det]
    json.dump(dict(note="round 61c fits; cost = lib61b symmetric truncated centre-line chamfer; loop / d_master / o_master "
                        "for real items copied from results61b/fits.json (same seeded draws)",
                   params=dict(HN=L.LB.HN, TAU=L.LB.TAU, N_RAND=L.LB.N_RAND, N_LOCAL=L.LB.N_LOCAL, MAXFEV=L.LB.MAXFEV,
                               seed_comp_fit=SEED_COMP_FIT),
                   determinism_check=detc, items=items), open(L.OUT / "fits.json", "w"))
    log("wrote fits.json; errors:", sum("error" in it["fit"] for it in items),
        "determinism max |diff|:", max(abs(d["loop_61b"] - d["loop_61c"]) for d in detc))


def LB_unpack(z):
    return L.LB.unpack(z["ms"], z["mb"])


if __name__ == "__main__":
    main()
