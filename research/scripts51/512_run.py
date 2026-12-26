#!/usr/bin/env python3
"""Round 51 Part B4: generate every round-51 simulator corpus and compute the round-37
fingerprint plus round-47 X1-X4 (full corpora seeds 0-10, 20 split halves of the seed-10 target).

  python3 scripts51/512_run.py        # resumes (skips jobs already in the jsonl files)
Outputs: results51/fingerprints.jsonl, results51/splits.jsonl
"""
import sys, json, time, pathlib, multiprocessing as mp
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sim51 as M  # noqa: E402
import common47 as C47  # noqa: E402

C = C47.C
R37 = C._load("run37", C.BASE / "scripts37" / "371_run.py")
RES = C.BASE / "results51"
RES.mkdir(exist_ok=True)
N_SEEDS, TARGET_SEED, N_SPLITS = 10, 10, 20
WORKERS = 8
FP = RES / "fingerprints.jsonl"
SP = RES / "splits.jsonl"


def work(job):
    t0 = time.time()
    kind, name, seed, split = job
    try:
        tok = M.make(name, seed)
        if split is None:
            r = {"job": list(job), "x": C47.xmetrics(tok), "fp": R37.clean(C.fingerprint(tok, seed=seed, battery=True))}
        else:
            a, b = R37.halves(tok, split)
            r = {"job": list(job), "xA": C47.xmetrics(a), "xB": C47.xmetrics(b),
                 "A": R37.clean(C.fingerprint(a, seed=split, battery=False)),
                 "B": R37.clean(C.fingerprint(b, seed=split, battery=False))}
        r["sec"] = round(time.time() - t0, 1)
        return r
    except Exception as e:  # noqa: BLE001
        import traceback
        return {"job": list(job), "error": f"{type(e).__name__}: {e}", "tb": traceback.format_exc()[-1500:]}


def jobs():
    full = [("sim", s[0], k, None) for s in M.SETTINGS for k in range(N_SEEDS + 1)]
    splits = [("sim", s[0], TARGET_SEED, k) for s in M.SETTINGS for k in range(N_SPLITS)]
    return full, splits


def done(path):
    if not path.exists():
        return set()
    return {tuple(json.loads(l)["job"]) for l in open(path) if '"error"' not in l}


def main():
    full, splits = jobs()
    M.S.pools()
    M.S.skeleton()
    M.H._lines()
    M.H.opener_dist()
    for path, js in ((FP, full), (SP, splits)):
        d = done(path)
        todo = [j for j in js if tuple(j) not in d]
        print(path.name, len(todo), "to do,", len(d), "done", flush=True)
        if not todo:
            continue
        with mp.get_context("fork").Pool(WORKERS) as pool, open(path, "a") as f:
            for i, r in enumerate(pool.imap_unordered(work, todo, chunksize=1)):
                f.write(json.dumps(r) + "\n")
                f.flush()
                if "error" in r:
                    print("ERROR", r["job"], r["error"], r.get("tb", "")[-600:], flush=True)
                elif i % 10 == 0:
                    print(i, r["job"], r["sec"], flush=True)


if __name__ == "__main__":
    main()
