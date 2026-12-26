#!/usr/bin/env python3
"""Round 25 job runner.  Usage: 252_run.py STAGE [--workers N]
Stages (run in this order): clean pc pcval neg | (gate: 253_pc_verdict.py) | null ctrl voy expl
Each job builds one text (m25.build), runs the round-15b battery (30-seed nulls) and the core
statistics, and appends one line to results25/raw/<stage>.jsonl.  Finished jobs are skipped on a
rerun (resumable).  Progress with ETA goes to results25/raw/<stage>.log."""
import json
import multiprocessing as mp
import sys
import time

import m25 as M


def work(spec):
    try:
        return M.run_job(spec)
    except Exception as e:  # recorded, rerun picks it up again
        return {"id": M.job_id(spec), "spec": spec, "error": f"{type(e).__name__}: {e}"}


def main():
    stage = sys.argv[1]
    nw = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 12
    if stage in ("null", "ctrl", "voy", "expl"):
        gate = M.R25 / "pc_verdict.json"
        if not gate.exists() or not json.load(open(gate))["method_pass"]:
            raise SystemExit("positive control has not passed: Voynich stages are not run")
    for b in ("voynich", "shuffled", "fake") + M.CONTROL_LANGS:     # build before fork
        M.base_text(b)
    M.pool()
    done = set(M.load_stage(stage))
    todo = [j for j in M.jobs(stage) if M.job_id(j) not in done]
    log = open(M.RAW / f"{stage}.log", "a")
    msg = f"[{stage}] {time.strftime('%F %T')} {len(todo)} to run, {len(done)} done, {nw} workers"
    print(msg, flush=True)
    log.write(msg + "\n")
    t0 = time.time()
    with mp.Pool(nw) as pool, open(M.RAW / f"{stage}.jsonl", "a") as f:
        for k, r in enumerate(pool.imap_unordered(work, todo, chunksize=1), 1):
            f.write(json.dumps(r) + "\n")
            f.flush()
            el = time.time() - t0
            eta = el / k * (len(todo) - k)
            line = f"[{stage}] {k}/{len(todo)} {r.get('seconds', r.get('error'))}s elapsed {el/60:.1f}m eta {eta/60:.1f}m {r['id'][:90]}"
            log.write(line + "\n")
            log.flush()
            if k % 25 == 0 or k == len(todo) or "error" in r:
                print(line, flush=True)


if __name__ == "__main__":
    main()
