"""Helpers shared by the R14r / R19r reruns (lib_r10 does the science; this only schedules it).

  run_blocks(jobs, workers)   run independent grid blocks in at most 4 worker processes (fork) and merge the cells
  patch_parallel_power(w)     make lib_r10.power.power_curve run its seeds in a fork pool of w workers (4 max); the
                              plant / detect functions must be module-level (or closures defined before the pool
                              forks); results are identical to the serial run, only faster
  cell_index(cells)           {(tid, carving, spaces, stratum, statistic): cell}
  flag_pilot(cells, ok_fn)    label cells below the preregistered size as pilot / descriptive
"""
import multiprocessing as mp
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from lib_r10 import power as P, strata as S  # noqa: E402

MAX_WORKERS = 4
_JOB = {}


def _block_worker(args):
    fn, kwargs = args
    return fn(**kwargs)


def run_blocks(jobs, workers=MAX_WORKERS):
    """jobs: list of (module-level function, kwargs).  Returns the list of their results in order."""
    workers = min(workers, MAX_WORKERS)
    if workers <= 1:
        return [_block_worker(j) for j in jobs]
    ctx = mp.get_context("fork")
    with ctx.Pool(workers) as pool:
        return pool.map(_block_worker, jobs, chunksize=1)


def _seed_worker(s):
    detect, data_fn = _JOB["detect"], _JOB["data_fn"]
    return P._outcome(detect(data_fn(s), s))


def patch_parallel_power(workers=MAX_WORKERS):
    workers = min(workers, MAX_WORKERS)

    def _run(detect, data_fn, seeds):
        _JOB["detect"], _JOB["data_fn"] = detect, data_fn
        ctx = mp.get_context("fork")
        with ctx.Pool(workers) as pool:
            out = pool.map(_seed_worker, list(seeds), chunksize=1)
        return [o[0] for o in out], [o[1] for o in out]

    P._run = _run


def cell_index(cells):
    return {(c.get("transcription"), c.get("carving"), c.get("spaces"), c.get("stratum"), c.get("statistic")): c
            for c in cells}


def flag_pilot(cells, ok_fn):
    """ok_fn(cell) -> (is_adequate: bool, size: number, need: number).  Writes cell['power_status'] and
    cell['pilot'] (True = descriptive only, below the preregistered size)."""
    for c in cells:
        if c.get("not_applicable") or c.get("skipped"):
            continue
        ok, size, need = ok_fn(c)
        c["pilot"] = not ok
        c["power_status"] = {"size": size, "needed_for_90pct": need, "adequate": bool(ok)}
    return cells
