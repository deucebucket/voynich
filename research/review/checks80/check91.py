#!/usr/bin/env python3
"""Review 3 spot check, round 91: observed opener statistics and a 200-permutation N1 null (report: 1,999).
T6 (reading order) is skipped here: best_orders is the slow part and is not needed for T1a, T4, T5a, T5b."""
import os, sys, pathlib
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np
BASE = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "scripts91"))
import common91 as C
toks = C.build("voynich")
D = C.Data(toks)
st = C.OpenerStats(D); st.echo = C.echo_matrix(D)
obs = st.stats(np.arange(D.n))
rng = np.random.default_rng(91)
vals = {k: [] for k in obs}
for _ in range(200):
    s = st.stats(C.permute_within(D.groups["N1"], D.n, rng))
    for k in obs:
        vals[k].append(s[k])
print("paragraphs", D.n, "classes", list(zip(D.classes, [int((D.cls == k).sum()) for k in range(D.ncls)])))
for k in ("T1a", "T1c", "T3a", "T4", "T5a", "T5b"):
    a = np.array(vals[k]); print("%-4s obs %.4f null %.4f sd %.4f z %+.2f" % (k, obs[k], a.mean(), a.std(ddof=1), (obs[k] - a.mean()) / a.std(ddof=1)))
