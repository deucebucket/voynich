#!/usr/bin/env python3
"""Round 172 post-hoc (descriptive, not preregistered): the suf_i -> pre_i+1 junction cell.

(1) Ablation contributions with the junction cell removed from A_pre and A_suf.
(2) The junction cell split by the transcription's space certainty after word i (10b field `sa`):
    pairs whose separating space is "certain" vs "uncertain", each against its own within-line
    shuffle null (30 seeds).  An uncertain space is where a misplaced word break would move units
    between a suffix and the next prefix.
Same splitter, classes (K = 11), null and per-bit calibration as 1722.  Writes results172/junction_172.json.
"""
import importlib
import json
import pathlib
import sys

import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts172"))
h = importlib.import_module("1722_head_to_head")

ev = json.loads((BASE / "results172/eval_172a.json").read_text())["runs"]
out = {"without_junction": {}}
for nm, r in ev.items():
    X = {k: v["lag1"]["X"] for k, v in r["cells"].items()}
    j = X["suf>pre"]
    A = r["A"]
    out["without_junction"][nm] = {"junction_X": j, "A_pre": A[0][0] - j, "A_core": A[1][0], "A_suf": A[2][0] - j,
                                   "diag_X": {s: X[f"{s}>{s}"] for s in h.SLOTS}}

t = h.vtoks()
c = h.arr_from_tokens(t)
rng = np.random.default_rng(172900)
m = h._pair_masks(c.line, c.brk)[1]
sa = np.array([x.get("sa") for x in t])[:-1]
res = {}
for lab, sel in (("certain", sa == "certain"), ("uncertain", sa == "uncertain"), ("all", np.ones(len(sa), bool))):
    mm = m & sel

    def mi(cls):
        x, y = cls[2][:-1][mm], cls[0][1:][mm]
        return h.mi_table(np.bincount(x * 11 + y, minlength=121).reshape(11, 11))
    real = mi(c.cls)
    nl = np.array([mi(c.cls[:, h._line_perm(c.line, rng)]) for _ in range(30)])
    res[lab] = {"n_pairs": int(mm.sum()), "MI": real, "null_mean": float(nl.mean()), "null_sd": float(nl.std(ddof=1)),
                "z": float((real - nl.mean()) / nl.std(ddof=1)), "ratio": float(real / nl.mean()),
                "X": float((real - nl.mean()) / np.sqrt(c.H[2] * c.H[0]))}
out["junction_by_space_certainty"] = res
(BASE / "results172/junction_172.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
