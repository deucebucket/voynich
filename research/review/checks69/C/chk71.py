#!/usr/bin/env python3
"""Review check, round 71: reproduce labels M7 T2 p at cut 5 and the per-panel o-initial values; then an
equivalence-style reading of M1 at cut 5 (is a +0.15 step excluded?).  Writes nothing."""
import sys
from pathlib import Path
import numpy as np
B = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(B / "scripts71"))
import lib71 as X
from itertools import combinations
ps = X.panel_set_from_tokens(X.load_voynich())
res = X.run_all(ps)
for k in ("labels:M7", "labels:M8", "labels:M1", "rings:M1"):
    r = res[k]; print(k, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in r.items() if a.startswith("p_") or a.startswith("rank")})
for s in ("labels", "rings"):
    v = np.array(X.scalar_values(ps, s, "M1"), float)
    d = v[5:].mean() - v[:5].mean()
    # exact panel-exchangeable distribution of the difference, shifted: test H0: true step = +0.15
    # (add 0.15 to the right panels' null => observed is extreme low?)  Use the 792 splits of the de-meaned values.
    diffs = []
    for L in combinations(range(12), 5):
        m = np.zeros(12, bool); m[list(L)] = True
        diffs.append(v[~m].mean() - v[m].mean())
    diffs = np.array(diffs)
    # under H1 (step +0.15 at cut 5), observed d - 0.15 should look like a null draw
    p_low = (np.sum(diffs <= d - 0.15 + 1e-12)) / len(diffs)
    se = v.std(ddof=1) * np.sqrt(1 / 5 + 1 / 7)
    print(s, "M1 panels", np.round(v, 2), "diff after-before %.3f  se %.3f  p(step>=0.15 | data, perm) %.4f" % (d, se, p_low))
