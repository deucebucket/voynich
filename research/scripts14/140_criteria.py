#!/usr/bin/env python3
"""Write the pre-registered criteria to results14/criteria.json.  Run first."""
import datetime
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from positional import criteria as C  # noqa: E402
from positional.common import RESULTS, save  # noqa: E402

if __name__ == "__main__" and not ((RESULTS / "criteria.json").exists() and "--keep" in sys.argv):
    p = save("criteria.json", {
        "written": datetime.datetime.now().isoformat(timespec="seconds"),
        "note": "criteria fixed before any round-14 test was run",
        "n_seeds": C.N_SEEDS, "seed0": C.SEED0, "z": C.Z, "z_split": C.Z_SPLIT,
        "min_split_n": C.MIN_SPLIT_N, "n_perm": C.N_PERM, "criteria": C.CRITERIA})
    print("wrote", p)
