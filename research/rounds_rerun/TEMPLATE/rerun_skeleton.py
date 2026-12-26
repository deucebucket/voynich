#!/usr/bin/env python3
"""Rule-10 rerun skeleton.  Copy to scripts<N>r/<N>r1_<topic>.py and fill the three marked parts:
STATISTIC, PLANT/DETECT, GATES.  Everything else (transcriptions, carvings, strata, controls, nulls, power,
Holm, results schema) comes from lib_r10.

    python3 scripts<N>r/<N>r1_<topic>.py --scale ci     # minutes; pilot=True, writes to --out (scratch)
    python3 scripts<N>r/<N>r1_<topic>.py --scale full   # the preregistered counts; writes results<N>r/

The CI scale exists to test the pipeline and time it; its numbers are not evidence (the results file says
"pilot": true and results.validate() would refuse it as a full run).
"""
import argparse
import pathlib
import sys
import time

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from lib_r10 import controls as K, nulls as N, power as P, results as W, strata as S, transcriptions as T  # noqa: E402
from lib_r10.gates import GateSet  # noqa: E402

ROUND = "<N>r"
PREREG = "scripts<N>r/PREREG<N>R_<TOPIC>.md"
SCALES = {  # fixed in the prereg
    "ci":   dict(n_seeds=20, control_seeds=20, plant_seeds=30, detect_seeds=20, pilot=True),
    "full": dict(n_seeds=1000, control_seeds=200, plant_seeds=30, detect_seeds=200, pilot=False),
}
CARVINGS = ("glyph", "s3", "stolfi", "raw")
SPACES = ("split", "merge")
AXES = ("all", "hand", "currier", "section")


# ---- 1. STATISTIC: takes a lib_r10.frame.Frame (fast path) and returns a float or {name: float} ----
def statistic(F):
    raise NotImplementedError("import the original round's definition and express it on a Frame")


# ---- 2. PLANT / DETECT: the positive control (power curve over >= 30 seeds per effect) ----
def plant(base_tokens, effect, seed):
    raise NotImplementedError


def detect(tokens, seed, n_seeds):
    raise NotImplementedError


# ---- 3. GATES: every named control on its own ----
def gates(cells, curve):
    G = GateSet(ROUND)
    # G.record("NC latin_bede |z| < 4", passed=..., value=..., threshold="|z| < 4", run="zl/glyph/split/all")
    return G.verdict()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", choices=SCALES, default="ci")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    cfg = SCALES[a.scale]
    t0 = time.time()
    tids = [t for t in T.available() if t != "lib10"]
    cells = S.run_grid({"stat": statistic}, transcriptions=tids, carvings=CARVINGS, spaces=SPACES, axes=AXES,
                       n_seeds=cfg["n_seeds"], control_seeds=cfg["control_seeds"], log=print)
    base = K.load_set("zl", "glyph", include=("voynich",))["voynich"]
    curve = P.power_curve(plant, lambda d, s: detect(d, s, cfg["detect_seeds"]), base,
                          effects=(0.10, 0.25, 0.50, 1.00), n_seeds=cfg["plant_seeds"])
    doc = W.document(ROUND, PREREG, cells, config={"scale": a.scale, **cfg, "carvings": CARVINGS, "spaces": SPACES,
                                                   "axes": AXES, "transcriptions": tids},
                     power={"planted": curve}, gates=gates(cells, curve), pilot=cfg["pilot"],
                     runtime={"seconds": round(time.time() - t0, 1)})
    out = a.out or (f"results{ROUND}/eval_{ROUND}.json" if a.scale == "full" else None)
    if out is None:
        raise SystemExit("--out is required for a CI run (scratch path, never results*/)")
    print("wrote", W.write(out, doc))


if __name__ == "__main__":
    main()
