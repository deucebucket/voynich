"""Thread-pool map (the Rust kernel releases the GIL).

WORKERS is capped at 4: the machine is shared (controller instruction, 2026-11-18).  The
main ladder run had already started with 14 threads when the cap arrived and was left to
finish; every later run uses 4."""
import os
from concurrent.futures import ThreadPoolExecutor

os.environ.setdefault("OMP_NUM_THREADS", "1")
WORKERS = 4


def pmap(fn, jobs, workers=WORKERS):
    with ThreadPoolExecutor(min(workers, WORKERS)) as ex:
        return list(ex.map(fn, jobs))
