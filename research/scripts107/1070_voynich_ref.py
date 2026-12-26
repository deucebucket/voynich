#!/usr/bin/env python3
"""Round 107 step 0 (prereg; addendum A split and metrics): usage 1070_voynich_ref.py [worker n_workers]. Voynich FIT / EVAL battery and the 60 random page halves (30 splits,
lib104.half_ranks seeds 107001-107030) -> sd_half.  Resumable (results107/ref_halves.jsonl).
-> results107/voynich_ref.json"""
import sys, json, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib107 as X
import numpy as np

def main():
    ck = X.RES / "ref_halves.jsonl"
    done = {}
    if ck.exists():
        for line in open(ck):
            d = json.loads(line); done[(d["seed"], d["h"])] = d["m"]
    w, nw = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, 1)
    log = open(X.RES / f"run1070_w{w}_log.txt", "a")
    t0 = time.time()
    for i, s in enumerate(X.SPLIT_SEEDS):
        if i % nw != w or ((s, 0) in done and (s, 1) in done):
            continue
        for h, (run, lab) in enumerate(X.page_split(s)):
            m = X.battery(run, lab)
            done[(s, h)] = m
            with open(ck, "a") as f:
                f.write(json.dumps({"seed": s, "h": h, "m": m}) + "\n")
        print(f"split {s} done {time.time() - t0:.0f}s", file=log, flush=True)
    done = {}
    for line in open(ck):
        d = json.loads(line); done[(d["seed"], d["h"])] = d["m"]
    if not all((s, h) in done for s in X.SPLIT_SEEDS for h in (0, 1)):
        return
    halves = [done[(s, h)] for s in X.SPLIT_SEEDS for h in (0, 1)]
    sd = {m: float(np.nanstd([x[m] if x.get(m) is not None else np.nan for x in halves], ddof=1)) for m in X.METRICS}
    mean = {m: float(np.nanmean([x[m] if x.get(m) is not None else np.nan for x in halves])) for m in X.METRICS}
    out = {"fit": X.battery(*X.half("fit")), "eval": X.battery(*X.half("eval")), "sd_half": sd,
           "halves_mean": mean, "n_halves": len(halves), "split_seeds": X.SPLIT_SEEDS,
           "calibration": {k: v for k, v in X.calib().items() if k != "spell_any"}}
    out["calibration"]["mg_cov"] = {str(k): v for k, v in out["calibration"]["mg_cov"].items()}
    X.jdump(out, X.RES / "voynich_ref.json")
    print("done", time.time() - t0, file=log, flush=True)

if __name__ == "__main__":
    main()
