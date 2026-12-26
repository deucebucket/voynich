#!/usr/bin/env python3
"""Round 42 exploratory (not preregistered): how strong must a planted drift be before the
scribe seriation pipeline recovers it?  Same synthetic as the 2a positive control, larger delta.
Writes results42/seriation_sensitivity.json."""
import sys, pathlib, importlib.util
import multiprocessing as mp
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
spec = importlib.util.spec_from_file_location("s421", HERE / "421_seriation.py")
S = importlib.util.module_from_spec(spec); sys.modules["s421"] = S; spec.loader.exec_module(S)
C = S.C


def main():
    out = {}
    with mp.Pool(12) as pool:
        for setname, fs in (("S_letter", C.S_LETTER), ("S_full", C.S_FULL)):
            for delta in (0.10, 0.15, 0.20):
                reps = pool.map(S._rep_scribes, [(100 + r, delta, fs) for r in range(20)])
                taus = [r["tau"] for r in reps]
                out[f"{setname}_delta{delta}"] = {"far_end_conversion": 4 * delta,
                                                  "median_abs_tau": float(np.median(taus)),
                                                  "share_stable": float(np.mean([r["stable"] for r in reps])),
                                                  "share_tau_ge_0.8": float(np.mean([t >= 0.8 for t in taus]))}
                print(setname, delta, out[f"{setname}_delta{delta}"])
    C.dump("seriation_sensitivity.json", out)


if __name__ == "__main__":
    main()
