"""Round 33 shared paths and helpers (gallows nubs, PREREG33)."""
import json
import pathlib
import sys

import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
R33 = BASE / "results33"
R28 = BASE / "results28"
sys.path.insert(0, str(BASE / "scripts28"))
import common28 as C28  # noqa: E402

SEED = 20261133
GALLOWS = ("k", "t", "p", "f", "cth", "ckh", "cph", "cfh")
records = C28.records
full_crop = C28.full_crop


def dump(path, obj):
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(path).write_text(json.dumps(obj, indent=1, default=float))


def read_eye(path=None):
    """results33/eye_labels.txt -> {id: (nub 'Y'/'N'/'U', side, height or None)}"""
    path = path or (R33 / "eye_labels.txt")
    out = {}
    for line in pathlib.Path(path).read_text().splitlines():
        if line.startswith("#") or not line.strip():
            continue
        p = line.split()
        i, nub = int(p[0]), p[1]
        side = p[2] if len(p) > 2 else "-"
        hts = [float(x) for x in p[3].split(",")] if len(p) > 3 and p[3] != "-" else []
        out[i] = (nub, side, hts, p[4:] if len(p) > 4 else [])
    return out
