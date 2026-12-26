#!/usr/bin/env python3
"""Review check, round 72. Writes nothing under results*/ or data*/.

1. Reproduce the EVAL obs C (363.9) and R (0.114) with the published stats().
2. The prereg (scripts72/PREREG72...md:30) says R is recomputed as the sum of the clipped r_u.
   fit_model (721_conservation.py:138-145) keeps R = 1 - one_r instead. The null (score -> _null_one)
   injects the clipped r_u (sum 0.179 EVAL), so obs and null use different R.
   Recompute obs C/phi with R = sum(clipped r_u) and score against 30 nulls of the published kind.
"""
import os, sys, importlib.util, pathlib
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["OPENBLAS_NUM_THREADS"] = "1"
WT = pathlib.Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("c721", WT / "scripts72" / "721_conservation.py")
M = importlib.util.module_from_spec(spec); sys.modules["c721"] = M; spec.loader.exec_module(M)
import numpy as np

orig_fit = M.fit_model


def fit_sum(LS, mc, Mn, pfx):
    R, r_u = orig_fit(LS, mc, Mn, pfx)
    return sum(r_u.values()), r_u


def run(label, n_null=30):
    v = M.voynich_corp()
    ev = M.quire_pages(v, "eval")
    lf = M.line_filter(v, ev)
    obs = M.stats(v, M.PFX_V, lf)
    nulls = [M._null_one((v, M.PFX_V, lf, obs["r_u"], 72000 + j))[0] for j in range(n_null)]
    out = {}
    for k in ["C", "B", "S", "P", "phi"]:
        a = np.array([n[k] for n in nulls])
        out[k] = (round(obs[k], 2), round(a.mean(), 2), round(a.std(ddof=1), 3), round((obs[k] - a.mean()) / a.std(ddof=1), 1))
    phi_ex = obs["phi"] - np.mean([n["phi"] for n in nulls])
    print(label, "N", obs["N"], "R", round(obs["R"], 4), "sum r_u", round(sum(obs["r_u"].values()), 4),
          "null R", round(np.mean([n["R"] for n in nulls]), 4))
    print("   obs, null mean, null sd, z:", out)
    print("   phi_ex", round(phi_ex, 3), "rho", round(phi_ex / obs["R"], 2))


if __name__ == "__main__":
    run("published R = 1 - one_r")
    M.fit_model = fit_sum
    run("prereg R = sum clipped r_u")
