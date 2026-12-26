#!/usr/bin/env python3
"""Round 165, exploratory (post hoc, not preregistered; written after eval): how many of the 25 R107_v2 metrics sit
at the D cap (|z| >= ZCAP = 10, or undefined -> capped) for each corpus block against the EVAL target, and the share
of blocks capped per metric.  Descriptive only; no verdict depends on it.  Reads results165/work/blocks_full.json
(RANKMAP arm) and writes results165/cap_audit_165.json.
"""
import collections
import importlib
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
X = importlib.import_module("1651_proposal_x")
L107 = X.L107


def main():
    X.setup()
    er, el = L107.half("eval")
    target = L107.battery(er, el)
    rows = json.load(open(X.WORK / "blocks_full.json"))
    cap = collections.defaultdict(list)
    per_metric = collections.defaultdict(collections.Counter)
    n_rows = collections.Counter()
    for r in rows:
        arm, nm = r["name"].split("|", 1)
        if arm != "RANKMAP":
            continue
        bat = {k: (float("nan") if v is None else v) for k, v in r["battery"].items()}
        z = L107.zvec(bat, target, X.G["SD_HALF"])
        capped = [m for m in L107.METRICS if not (z[m] == z[m]) or abs(z[m]) >= L107.ZCAP]
        cap[nm].append(len(capped))
        n_rows[nm] += 1
        for m in capped:
            per_metric[m][nm] += 1
    out = {"note": "exploratory, post hoc; capped = |z| >= 10 or undefined against the EVAL battery",
           "n_metrics": len(L107.METRICS),
           "capped_metrics_per_block_mean": {nm: float(np.mean(v)) for nm, v in sorted(cap.items())},
           "D_floor_from_caps_mean": {nm: float(np.sqrt(np.mean(v) * 100 / len(L107.METRICS))) for nm, v in sorted(cap.items())},
           "share_of_blocks_capped_per_metric": {m: sum(c.values()) / sum(n_rows.values()) for m, c in per_metric.items()}}
    X.R.jdump(out, X.OUT / "cap_audit_165.json")
    print(json.dumps(out["capped_metrics_per_block_mean"], indent=0))


if __name__ == "__main__":
    main()
