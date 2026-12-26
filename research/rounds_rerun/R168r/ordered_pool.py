"""A run_pool with the same signature as scripts163/1631_proposal_v.run_pool that returns rows in job order
(Pool.imap instead of imap_unordered), so work files written from it are byte-comparable between runs (168r)."""
import multiprocessing as mp
import time


def run_pool(fn, jobs, workers, tag):
    out = []
    t0 = time.time()
    with mp.get_context("fork").Pool(workers) as pool:
        for k, r in enumerate(pool.imap(fn, jobs, chunksize=1)):
            out.append(r)
            if (k + 1) % max(1, len(jobs) // 10) == 0 or k + 1 == len(jobs):
                print(time.strftime("%H:%M:%S"), f"  {tag}: {k + 1}/{len(jobs)} ({time.time() - t0:.0f}s)", flush=True)
    return out
