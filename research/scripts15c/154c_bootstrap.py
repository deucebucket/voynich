#!/usr/bin/env python3
"""Bootstrap (80% page subsampling, 60 replicates) for the new jobs of results15c/boot_jobs.json.
Uses compute_boot_sub from scripts15b/154b_bootstrap.py (imported).  Replicates for Voynich and the 35 old
languages are read from results15b/boot_full.jsonl, not recomputed.  <= 4 workers."""
import importlib.util, json, multiprocessing as mp, pathlib, sys, zlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import w15c as C  # noqa: E402
spec = importlib.util.spec_from_file_location("b15b", C.BASE / "scripts15b" / "154b_bootstrap.py")
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)


def work(job):
    toks = C.tokens_for(*job)
    seed0 = 70000 + zlib.crc32("|".join(job).encode()) % 100000 * 1000
    reps = [B.compute_boot_sub(toks, seed0 + 10 * b) for b in range(B.N_BOOT)]
    return {"job": job, "reps": [[r[f] for f in C.W.FEATURES] for r in reps]}


def main():
    plan = json.load(open(C.R15C / "boot_jobs.json"))["full"]
    old = {tuple(json.loads(l)["job"]) for l in open(C.R15B / "boot_full.jsonl")}
    path = C.R15C / "boot_full.jsonl"
    done = {tuple(json.loads(l)["job"]) for l in open(path)} if path.exists() else set()
    todo = [tuple(j) for j in plan if tuple(j) not in old and tuple(j) not in done]
    print(f"[boot] {len(todo)} to run", flush=True)
    with mp.Pool(C.W.N_WORKERS) as pool, open(path, "a") as f:
        for k, res in enumerate(pool.imap_unordered(work, todo), 1):
            f.write(json.dumps(res) + "\n"); f.flush()
            print(f"[boot] {k}/{len(todo)} {res['job']}", flush=True)


if __name__ == "__main__":
    main()
