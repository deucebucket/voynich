#!/usr/bin/env python3
"""Page-block bootstrap (60 replicates) for the jobs in results15/boot_jobs.json.
Appends to results15/boot_<size>.jsonl; finished jobs are skipped.  At most 4 workers."""
import json
import multiprocessing as mp
import pathlib
import sys
import zlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from world import features as F  # noqa: E402
from world.criteria import FEATURES, N_BOOT  # noqa: E402
from world.layout import tokens_for  # noqa: E402
from world.paths import N_WORKERS, RESULTS  # noqa: E402


def work(job):
    toks = tokens_for(*job)
    seed0 = 50000 + zlib.crc32("|".join(job).encode()) % 100000 * 1000
    reps = [F.compute_boot(toks, seed0 + 10 * b) for b in range(N_BOOT)]
    return {"job": job, "reps": [[r[f] for f in FEATURES] for r in reps]}


def main():
    plan = json.load(open(RESULTS / "boot_jobs.json"))
    for size, js in plan.items():
        path = RESULTS / f"boot_{size}.jsonl"
        done = {tuple(json.loads(l)["job"]) for l in open(path)} if path.exists() else set()
        todo = [tuple(j) for j in js if tuple(j) not in done]
        print(f"[boot {size}] {len(todo)} to run", flush=True)
        with mp.Pool(N_WORKERS) as pool, open(path, "a") as f:
            for k, res in enumerate(pool.imap_unordered(work, todo), 1):
                f.write(json.dumps(res) + "\n")
                f.flush()
                print(f"[boot {size}] {k}/{len(todo)} {res['job']}", flush=True)


if __name__ == "__main__":
    main()
