#!/usr/bin/env python3
"""Write the weights and pass/fail rules to results15/criteria15.json.  Run BEFORE the
battery; the file is not overwritten if it exists (so the stated rules cannot drift)."""
import json
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from world import criteria as C  # noqa: E402
from world.paths import RESULTS  # noqa: E402

if __name__ == "__main__":
    p = RESULTS / "criteria15.json"
    if p.exists():
        print("criteria15.json already exists; left untouched")
    else:
        json.dump({"written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "families": C.FAMILIES,
                   "weights": C.WEIGHTS, "sizes": C.SIZES, "n_boot": C.N_BOOT, "rules": C.RULES}, open(p, "w"), indent=1)
        print("written", p)
