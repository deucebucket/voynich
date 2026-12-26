"""Paths, lib10 import and the worker cap."""
import os
import pathlib
import sys

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"

BASE = pathlib.Path(__file__).resolve().parent.parent.parent
SCRIPTS = BASE / "scripts15"
RESULTS = BASE / "results15"
DATA = BASE / "data15"
RAW = DATA / "raw"
for _d in (RESULTS, RAW):
    _d.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(BASE / "scripts10"))
import lib10 as L  # noqa: E402

VOY = "voynich_running"
N_WORKERS = 4           # hard cap: the machine is shared
N_SEEDS = 30
USER_AGENT = "Mozilla/5.0 (compatible; corpus-research-fetch/1.0)"
