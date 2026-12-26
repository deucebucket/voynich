#!/usr/bin/env python3
"""Review check, round 69: reproduce C9 (posture) and C1 eta^2 with the published EtaPages class, then
ask how much of C9 is the pool-vs-vessel contrast (enclosure geometry) rather than group identity.
Imports 693_tests.py (its main() is guarded); writes nothing."""
import importlib.util, sys, json
from pathlib import Path
import numpy as np
B = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(B / "scripts69"))
spec = importlib.util.spec_from_file_location("t693", B / "scripts69/693_tests.py")
t = importlib.util.module_from_spec(spec); sys.argv = sys.argv[:1]; spec.loader.exec_module(t)
rows = t.load()
G = json.load(open(B / "results69/groups.json"))["groups"]
rng = np.random.default_rng(6904)
for a in ("A9_posture", "A1_headwear", "A8_size"):
    Y, pr = t.matrix(rows, a)
    E = t.EtaPages(rows, Y, pr)
    obs = E.observed(Y); nul = E.perm(Y, 4000, rng)
    print(a, "eta2 %.3f null %.3f p %.4f" % (obs, nul.mean(), t.pval(obs, nul)))
# pool vs vessel: posture by node type
typ = np.array([G[r["g"]]["node_type"] for r in rows]); y = np.array([r["A9_posture"] for r in rows])
print("posture mean pool %.2f (n %d) vessel %.2f (n %d)" % (y[typ == "pool"].mean(), (typ == "pool").sum(), y[typ == "vessel"].mean(), (typ == "vessel").sum()))
# C9 with labels = node type only (pool vs vessel), same null
Y, pr = t.matrix(rows, "A9_posture")
E2 = t.EtaPages(rows, Y, pr, labels=list(typ))
o2 = E2.observed(Y); n2 = E2.perm(Y, 4000, rng)
print("posture eta2 by node TYPE only %.3f null %.3f p %.4f" % (o2, n2.mean(), t.pval(o2, n2)))
# C9 restricted to pool figures only (groups of size >= 2 that are pools)
keep = [i for i, r in enumerate(rows) if G[r["g"]]["node_type"] == "pool"]
sub = [rows[i] for i in keep]; Ys, ps = t.matrix(sub, "A9_posture")
E3 = t.EtaPages(sub, Ys, ps); o3 = E3.observed(Ys); n3 = E3.perm(Ys, 4000, rng)
print("posture eta2 pools only %.3f null %.3f p %.4f pages %d n %d" % (o3, n3.mean(), t.pval(o3, n3), len(E3.pages), len(sub)))
# blind ARI without degenerate all-singleton pages
ag = json.load(open(B / "results69/agreement.json"))["blind_reader"]
num = sum(v["ari"] * v["n"] for p, v in ag.items() if max(v["pass1_sizes"]) > 1); den = sum(v["n"] for p, v in ag.items() if max(v["pass1_sizes"]) > 1)
print("blind ARI excluding all-singleton pages %.3f (n %d)" % (num / den, den))
