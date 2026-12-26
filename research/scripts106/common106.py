#!/usr/bin/env python3
"""Round 106 shared helpers (prereg scripts106/PREREG106_COUPLING_STRUCTURE.md).

Thread limits, paths, logging and JSON output.  Test code lives in the 106x scripts; existing
round code is imported from scripts80 / 84 / 73 / 91 / 104.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "2"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import sys, json, time, pathlib
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
RES = BASE / "results106"
RES.mkdir(exist_ok=True)
for sub in ("scripts10", "scripts42", "scripts51", "scripts53", "scripts37", "scripts80", "scripts84",
            "scripts75", "scripts74", "scripts73", "scripts82", "scripts91", "scripts104", "scripts23"):
    p = str(BASE / sub)
    if p not in sys.path:
        sys.path.append(p)


class Log:
    def __init__(self, name):
        self.f = open(RES / name, "a")

    def __call__(self, *a):
        s = time.strftime("%H:%M:%S") + " " + " ".join(str(x) for x in a)
        print(s, flush=True)
        self.f.write(s + "\n")
        self.f.flush()


def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.floating, float)):
        return None if not np.isfinite(o) else round(float(o), 6)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.ndarray):
        return clean(o.tolist())
    return o


def jdump(obj, name):
    with open(RES / name, "w") as f:
        json.dump(clean(obj), f, indent=1, ensure_ascii=False)
