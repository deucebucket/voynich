#!/usr/bin/env python3
"""Round 47 Part B: generate every hybrid corpus and compute the round-37 fingerprint plus X1-X4.
Also X1-X4 for Voynich (full and the 20 round-37 page halves), the round-37 base settings
(seeds 0-9, regenerated with round-37 code) and the within-page shuffled Voynich (round-37 seeds).

  python3 scripts47/472_run.py        # resumes (skips jobs already in the jsonl files)
Outputs: results47/fingerprints.jsonl, results47/splits.jsonl
"""
import sys, json, time, pathlib, multiprocessing as mp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common47 as C47  # noqa: E402
import sim47 as H  # noqa: E402

C = C47.C
L = C.L
R37 = C._load("run37", C.BASE / "scripts37" / "371_run.py")
N_SEEDS, TARGET_SEED, N_SPLITS = 10, 10, 20
WORKERS = 10
FP = C47.RES / "fingerprints.jsonl"
SP = C47.RES / "splits.jsonl"


def corpus(kind, name, seed, info):
    if kind in ("hyb", "base"):
        return H.make(name, seed, info)
    if kind in ("voynich", "voynich_check"):
        return H.skeleton()
    if kind == "shuffle":
        return L.shuffle_tokens(H.skeleton(), "within_page", 3710 + seed)
    raise ValueError(kind)


def work(job):
    t0 = time.time()
    kind, name, seed, split = job
    try:
        info = {}
        tok = corpus(kind, name, seed, info)
        if split is None:
            r = {"job": list(job), "x": C47.xmetrics(tok), "info": info}
            if kind in ("hyb", "voynich_check"):
                r["fp"] = R37.clean(C.fingerprint(tok, seed=seed, battery=True))
            r["sec"] = round(time.time() - t0, 1)
            return r
        a, b = R37.halves(tok, split)
        r = {"job": list(job), "xA": C47.xmetrics(a), "xB": C47.xmetrics(b)}
        if kind == "hyb":
            r["A"] = R37.clean(C.fingerprint(a, seed=split, battery=False))
            r["B"] = R37.clean(C.fingerprint(b, seed=split, battery=False))
        r["sec"] = round(time.time() - t0, 1)
        return r
    except Exception as e:  # noqa: BLE001
        import traceback
        return {"job": list(job), "error": f"{type(e).__name__}: {e}", "tb": traceback.format_exc()[-1500:]}


def jobs():
    full = [("voynich", "voynich", 0, None), ("voynich_check", "voynich", 0, None)]
    full += [("shuffle", "voynich_shuffled", s, None) for s in range(N_SEEDS)]
    full += [("base", n, s, None) for n in H.BASE37.values() for s in range(N_SEEDS)]
    full += [("hyb", s[0], k, None) for s in H.SETTINGS for k in range(N_SEEDS + 1)]
    splits = [("voynich", "voynich", 0, k) for k in range(N_SPLITS)]
    splits += [("hyb", s[0], TARGET_SEED, k) for s in H.SETTINGS for k in range(N_SPLITS)]
    return full, splits


def done(path):
    if not path.exists():
        return set()
    return {tuple(json.loads(l)["job"]) for l in open(path) if '"error"' not in l}


def main():
    full, splits = jobs()
    S = H.S
    S.pools()
    H.skeleton()
    H._lines()
    H.opener_dist()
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
                elif i % 20 == 0:
                    print(i, r["job"], r["sec"], flush=True)


if __name__ == "__main__":
    main()
