#!/usr/bin/env python3
"""Round 85 Voynich tests (prereg 'Primary tests'): label o-register, spelling vs selection.

    python3 scripts85/851_tests.py   -> results85/tests.json"""
import json, time
import numpy as np
import lib85 as K

t0 = time.time()
U = K.G.load_units()
W = K.world_from_units(U)
LAB = {g: W["pages"][g]["L"] for g in W["elig"]}
obs = K.compute(W, LAB, need_s7=True)
null = K.sim_dist(W, LAB, "N", range(85000, 86000))
bnull = K.sim_dist(W, LAB, "N", range(86000, 87000), source="bif")
sims = {m: K.sim_dist(W, LAB, m, range(s0, s0 + 200)) for m, s0 in (("a", 87000), ("a2", 87200), ("b", 87400))}
print("sims done", round(time.time() - t0), flush=True)

S7 = K.sign_flip(obs["S7_pages"])
tests = [("H1", "oL", "up"), ("H2", "B", "up"), ("H3", "S5", "two"), ("H4", "S4", "up"),
         ("H5", "S7", "up"), ("H6", "S3", "two"), ("H7", "S8", "two")]
rows = []
for h, k, side in tests:
    if k == "S7":
        r = dict(test=h, stat=k, obs=S7["D"], p=S7["p"], side=side, pages=S7["pages"], n_pos=S7["n_pos"])
    else:
        r = dict(test=h, stat=k, **K.zrow(obs[k], K.arr(null, k), side))
        b = K.zrow(obs[k], K.arr(bnull, k), side)
        r["bif"] = dict(null_mean=b["null_mean"], z=b["z"], p=b["p"])
        for m in sims:
            r["mean_" + m] = float(K.arr(sims[m], k).mean()); r["sd_" + m] = float(K.arr(sims[m], k).std(ddof=1))
        r["lambda"] = K.lam(obs[k], r["mean_a"], r["mean_b"])
    rows.append(r)
adj = K.holm([r["p"] for r in rows])
for r, a in zip(rows, adj):
    r["holm"] = a
badj = K.holm([r["bif"]["p"] for r in rows if "bif" in r])
for r, a in zip([r for r in rows if "bif" in r], badj):
    r["bif"]["holm"] = a
# S7 on the sims (context: where does the shared-stem excess sit under (a) and (b))
s7sim = {}
for m, s0 in (("N", 85000), ("a", 87000), ("b", 87400)):
    vals = []
    for s in range(s0, s0 + 50):
        rng = np.random.default_rng(s)
        e = K.page_rates(W, LAB) if m != "N" else None
        lab, rem = K.draw(W, LAB, rng, m, e)
        r = K.compute(W, lab, rem, need_s7=True)
        if r["S7_pages"]:
            vals.append(K.sign_flip(r["S7_pages"], n_rand=2000)["D"])
    s7sim[m] = dict(mean=float(np.mean(vals)), sd=float(np.std(vals, ddof=1)), n=len(vals))
rows[4]["sims"] = s7sim

cls = K.classify(obs, null, sims["a"], sims["b"])
ctx = {k: dict(obs=obs[k], null=float(K.arr(null, k).mean()), **{m: float(K.arr(sims[m], k).mean()) for m in sims})
       for k in ("oL", "S1", "S2", "S3h", "S4r", "W", "covB")}
desc = K.descriptive(W, LAB)
out = dict(pages=W["elig"], n_label=obs["n"], counts={k: obs[k] for k in ("n_o_stem", "n_S5", "nB", "one", "n_rev")},
           tests=rows, classify=cls, context=ctx, descriptive=desc, S7_pages=obs["S7_pages"])
json.dump(out, open(K.RES / "tests.json", "w"), indent=1, default=float)
print(json.dumps(dict(classify=cls, tests=[{k: r.get(k) for k in ("test", "stat", "obs", "null_mean", "z", "p", "holm", "mean_a", "mean_b", "lambda")} for r in rows]), indent=1, default=float))
print("done", round(time.time() - t0))
