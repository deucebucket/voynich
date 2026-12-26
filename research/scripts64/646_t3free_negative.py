#!/usr/bin/env python3
"""Round 64, added after the main run (deviation D4): negative control for the start-free decan test (T3free), which the
preregistered negative-control list left out. Observed attributes shuffled within ring (keeps each ring's composition),
100 replicates, 1,000 null draws (within-sign permutation, as in T3free). -> results64/t3free_negative.json"""
import json, sys, importlib.util
import numpy as np
from multiprocessing import Pool
from pathlib import Path
H = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("t644", H / "644_tests.py"); t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)

def one(args):
    a, k = args
    recs = t.load(); st = t.Struct(recs); rng = np.random.default_rng(6460 + k); X = t.vec(recs, a)
    hits = 0
    for _ in range(100):
        Y = t.perm_within(st.rings, X, rng, 1)[0]
        hits += t.battery(st, Y, rng, 1000, want=("T3free",))["T3free"]["p"] < 0.05
    return a, hits / 100

if __name__ == "__main__":
    E = json.load(open(t.OUT / "tests.json"))["eligible"]
    with Pool(len(E)) as p:
        res = dict(p.map(one, [(a, k) for k, a in enumerate(E)]))
    json.dump(res, open(t.OUT / "t3free_negative.json", "w"), indent=1); print(res)
