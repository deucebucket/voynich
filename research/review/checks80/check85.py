#!/usr/bin/env python3
"""Review 3 spot check, round 85: observed B, S4, S3 and a 100-draw page null (report: 1,000)."""
import os, sys, pathlib
os.environ["OMP_NUM_THREADS"] = "1"
BASE = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "scripts85"))
import lib85 as K
U = K.G.load_units()
W = K.world_from_units(U)
LAB = {g: W["pages"][g]["L"] for g in W["elig"]}
obs = K.compute(W, LAB)
null = K.sim_dist(W, LAB, "N", range(85000, 85100))
print("pages", len(W["elig"]), "label tokens", obs["n"])
for k in ("oL", "B", "S4", "S3", "S2"):
    z = K.zrow(obs[k], K.arr(null, k), "up")
    print("%-3s obs %.3f null %.3f z %+.1f" % (k, obs[k], z["null_mean"], z["z"]))
