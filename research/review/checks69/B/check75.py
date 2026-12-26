#!/usr/bin/env python3
"""Review check, round 75. Writes nothing under results*/.
1) reproduce pooled Voynich G, delta_rho, C_nb, C_pos (seed 7500)
2) regime check for the context test: PC-V (4 planted edge rules on Currier A) plus a
   type-consistent INTERNAL respelling of a fraction phi of A2 types (same items, same contexts,
   not expressible by edge rules). Does C_nb keep power when R_closed falls to Voynich's 0.14?"""
import os, sys, pathlib, random, importlib.util, hashlib
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
WT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(WT / "scripts75"))
import common75 as C
spec = importlib.util.spec_from_file_location("r750", str(WT / "scripts75" / "750_run.py"))
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
voy = C.voynich()
fit, _ = C.split_blocks(voy)
voy = C.set_fit(voy, fit)
r = C.run_pair(voy)
print("pooled: O_id %.3f G %.4f R_closed %.3f delta_rho %.4f pairs %d C_nb %.4f z %.2f C_pos %.4f z %.2f" % (
    r["O_ho_identity"], r["G"], r["R_closed"], r["delta_rho"], r["n_pairs"], r["C_nb"]["obs"], r["C_nb"]["z"],
    r["C_pos"]["obs"], r["C_pos"]["z"]))
print("rules", r["rules"])
inv = sorted({u for t in voy for u in t["u"]})
def internal(w, phi, salt):
    h = int(hashlib.md5((salt + "|" + ".".join(w)).encode()).hexdigest(), 16)
    rng = random.Random(h)
    if len(w) < 3 or rng.random() >= phi:
        return w
    w = list(w); j = rng.randrange(1, len(w) - 1)
    w[j] = rng.choice([u for u in inv if u != w[j]])
    return tuple(w)
for phi in (0.0, 0.3, 0.5, 0.7):
    for s in range(2):
        toks = R.pcv_tokens(voy, fit)
        toks = [dict(t, u=internal(t["u"], phi, f"{phi}|{s}")) if t["side"] == "B" else t for t in toks]
        q = C.run_pair(toks, seed=7500 + s)
        shz = []
        for k in range(5):
            sh = C.shuffle_within_page(toks, 7900 + k)
            shz.append(C.evaluate(sh, [tuple(map(tuple, x[1:])) and (x[0], tuple(x[1]), tuple(x[2])) for x in q["rules_raw"]], seed=7500, n_partner=200)["C_nb"]["obs"])
        import numpy as np
        print("phi %.1f seed %d: O_id %.3f R_closed %.3f pairs %d C_nb %.4f partner z %.2f | shuffle C_nb mean %.4f max %.4f" % (
            phi, s, q["O_ho_identity"], q["R_closed"], q["n_pairs"], q["C_nb"]["obs"], q["C_nb"]["z"], np.mean(shz), np.max(shz)))
