#!/usr/bin/env python3
"""Round 15d battery: every mixture job + missing parents.  Appends to results15d/battery_mix.jsonl; finished jobs skipped.
30-seed nulls (features.compute), 4 workers."""
import json, multiprocessing as mp, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import w15d as X  # noqa: E402


def jobs():
    js = [[m, t, "full"] for m, t in X.all_variant_jobs()]
    js.sort(key=lambda j: (j[1] != "none", j[0]))
    return [["quechua_wikipedia", t, "full"] for t in ("alpha", "mark_edge")] + js


def work(job):
    t0 = time.time()
    try:
        toks = X.tokens_job(job)
        res = X.W.F.compute(toks)
        if "|" in job[0]:
            res["mix_info"] = X.build_mix(job[0])[1]
    except Exception as e:
        return {"job": job, "error": f"{type(e).__name__}: {e}"}
    res.update({"job": job, "seconds": round(time.time() - t0, 1)})
    return res


def main():
    path = X.R15D / "battery_mix.jsonl"
    done = set()
    if path.exists():
        done = {tuple(json.loads(l)["job"]) for l in open(path) if '"error"' not in l}
    todo = [j for j in jobs() if tuple(j) not in done]
    print(f"[mix] {len(todo)} to run, {len(done)} done", flush=True)
    with mp.Pool(X.W.N_WORKERS) as pool, open(path, "a") as f:
        for k, res in enumerate(pool.imap_unordered(work, todo), 1):
            f.write(json.dumps(res) + "\n"); f.flush()
            print(f"[mix] {k}/{len(todo)} {res['job']} {res.get('seconds', res.get('error'))}", flush=True)


if __name__ == "__main__":
    main()
