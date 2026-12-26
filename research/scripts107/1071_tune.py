#!/usr/bin/env python3
"""Round 107 step 1 (prereg 'Fitting budget'): tune one family on FIT pages.
usage: 1071_tune.py R1|R2|R2cf|R3
64 candidates: 48 seeded Latin hypercube (seed 107500 + family index) + 16 sequential local steps
(Gaussian, sd 10% of each range in unit space, clipped); addendum A: E1 arm SPELL / SET alternates over
the 48 hypercube candidates and the local steps are 8 + 8 around the best of each arm; 2 generator seeds per candidate; objective =
mean D against the Voynich FIT values with sd_half.  Appends results107/tune_<fam>.jsonl (resumable)."""
import sys, json, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib107 as X
import numpy as np

N_LHS, N_LOCAL, N_SEED = 48, 16, 2
FAM_IX = {"R1": 0, "R2": 1, "R3": 2, "R2cf": 3}
ARMS = ["SPELL", "SET"]

def lhs(n, d, seed):
    rng = np.random.default_rng(seed)
    out = np.empty((n, d))
    for j in range(d):
        out[:, j] = (rng.permutation(n) + rng.random(n)) / n
    return out

def main():
    fam = sys.argv[1]
    space = X.SPACE[fam]
    ref = X.ref()
    tgt, sd = ref["fit"], ref["sd_half"]
    path = X.RES / f"tune_{fam}.jsonl"
    rows = [json.loads(l) for l in open(path)] if path.exists() else []
    log = open(X.RES / f"run1071_{fam}_log.txt", "a")
    U = lhs(N_LHS, len(space), 107500 + FAM_IX[fam])
    rng = np.random.default_rng(107600 + FAM_IX[fam])
    for k in range(N_LHS + N_LOCAL):
        if k < N_LHS:
            u, arm = U[k], ARMS[k % 2]
        else:
            arm = ARMS[(k - N_LHS) % 2]
            best = min((r for r in rows[:k] if r["par"]["e1"] == arm), key=lambda r: r["obj"])
            u = np.clip(np.array(best["u"]) + rng.normal(0, 0.1, len(space)), 0, 1)
        if k < len(rows):
            continue   # resume: rng draws above are replayed so the sequence is identical
        par = X.from_unit(space, u)
        par["e1"] = arm
        t0 = time.time()
        ds, ms = [], []
        for s in range(N_SEED):
            run, lab = X.GEN[fam](par, 1070000 + 10 * k + s, "fit")
            m = X.battery(run, lab)
            ms.append(m)
            ds.append(X.dist(X.zvec(m, tgt, sd)))
        row = {"k": k, "u": [float(x) for x in u], "par": par, "obj": float(np.mean(ds)), "D_seeds": ds,
               "mean": X.mean_vec(ms)}
        rows.append(row)
        with open(path, "a") as f:
            f.write(json.dumps(row) + "\n")
        print(f"{fam} k={k} obj={row['obj']:.3f} best={min(r['obj'] for r in rows):.3f} par={ {a: (round(b, 3) if isinstance(b, float) else b) for a, b in par.items()} } {time.time() - t0:.0f}s",
              file=log, flush=True)

if __name__ == "__main__":
    main()
