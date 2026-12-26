#!/usr/bin/env python3
"""Round 21 shared code: paths, pool (max 4 workers), json dump."""
import sys, json, pathlib, multiprocessing as mp
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts10"))
import lib10 as L  # noqa: E402

RES = BASE / "results21"
RES.mkdir(exist_ok=True)
IMG = BASE / "library" / "manuscripts" / "voynich" / "source"
VERSION = "10b"
MAXW = 4
_G = {}


def _call(a):
    return a[0](a[1])


def pmap(fn, items, workers=MAXW):
    with mp.get_context("fork").Pool(min(workers, MAXW)) as p:
        return p.map(_call, [(fn, a) for a in items], chunksize=1)


def dump(obj, name):
    with open(RES / name, "w") as f:
        json.dump(obj, f, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))


def load(name):
    with open(RES / name) as f:
        return json.load(f)
