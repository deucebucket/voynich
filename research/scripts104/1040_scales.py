#!/usr/bin/env python3
"""Round 104 step 0: Voynich full-corpus panel, Voynich own-half scales s_m (30 complementary page
halves, seeds 104100-104129) and the control panels (prereg 'Scale and distance').
-> results104/scales.json"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "2"
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import lib104 as X
L = X.L

def main():
    X.RES.mkdir(exist_ok=True)
    v = X.voynich()
    out = {"voynich": X.panel(v), "halves": []}
    for i in range(30):
        a, b = X.half_ranks(v, 104100 + i)
        out["halves"].append({"A": X.panel(X.subset_by_page_rank(v, a)), "B": X.panel(X.subset_by_page_rank(v, b))})
    diff = {m: [h["A"][m] - h["B"][m] for h in out["halves"]] for m in X.PANEL}
    out["scale"] = {m: float(np.std(d, ddof=1)) for m, d in diff.items()}
    ctr = {}
    bede, _ = X.source("bede")
    dante, _ = X.source("dante")
    ctr["bede"] = X.panel(bede)
    ctr["dante"] = X.panel(dante)
    enc, _ = L.substitution_encrypt(bede, seed=1)
    ctr["encrypted_bede"] = X.panel(enc)
    ctr["shuffled_voynich"] = X.panel(L.shuffle_tokens(v, "within_page", 20261117))
    try:
        sys.path.insert(0, str(X.BASE / "scripts23"))
        from sf23 import nulls
        ctr["timm"] = X.panel(nulls.timm_tokens(v, 8))
    except Exception as e:  # stated in the report if it fails
        ctr["timm_error"] = repr(e)
    out["controls"] = ctr
    X.jdump(out, X.RES / "scales.json")
    print({m: round(out["scale"][m], 4) for m in X.PANEL})

if __name__ == "__main__":
    main()
