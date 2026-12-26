#!/usr/bin/env python3
"""Bootstrap (80% page subsampling without replacement, 60 replicates) for results15d/boot_jobs.json.  Replicates for
Voynich and any parent already bootstrapped in results15b/15c are read from there (same seeds by job name), not recomputed.
<= 4 workers."""
import importlib.util, json, multiprocessing as mp, pathlib, sys, zlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import w15d as X  # noqa: E402
spec = importlib.util.spec_from_file_location("b15b", X.BASE / "scripts15b" / "154b_bootstrap.py")
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)


def work(job):
    toks = X.tokens_job(job)
    seed0 = 70000 + zlib.crc32("|".join(job).encode()) % 100000 * 1000
    reps = [B.compute_boot_sub(toks, seed0 + 10 * b) for b in range(B.N_BOOT)]
    return {"job": job, "reps": [[r[f] for f in X.W.FEATURES] for r in reps]}


def main():
    plan = json.load(open(X.R15D / "boot_jobs.json"))["full"]
    old = set()
    for d in (X.C.R15B, X.C.R15C):
        p = d / "boot_full.jsonl"
        if p.exists():
            old |= {tuple(json.loads(l)["job"]) for l in open(p)}
    path = X.R15D / "boot_full.jsonl"
    done = {tuple(json.loads(l)["job"]) for l in open(path)} if path.exists() else set()
    todo = [tuple(j) for j in plan if tuple(j) not in old and tuple(j) not in done]
    print(f"[boot] {len(todo)} to run", flush=True)
    with mp.Pool(X.W.N_WORKERS) as pool, open(path, "a") as f:
        for k, res in enumerate(pool.imap_unordered(work, todo), 1):
            f.write(json.dumps(res) + "\n"); f.flush()
            print(f"[boot] {k}/{len(todo)} {res['job']}", flush=True)


if __name__ == "__main__":
    main()
