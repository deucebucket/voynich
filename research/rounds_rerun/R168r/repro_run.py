#!/usr/bin/env python3
"""168r runner (prereg rounds_rerun/R168r/PREREG168R_REPRODUCIBILITY.md, issue #694).

Runs round 168 (`scripts168/1681_sdhalf_recal.py` controls + eval) or round 49 (`scripts49/490_pc.py`,
`491_search.py`, `492_circles.py`, `493_verdict.py`) imported unchanged, with only the output directory redirected
to results168r/runs/<tag>/ (git-ignored).  Set PYTHONHASHSEED in the environment; it is recorded in run_info.json.
`--ordered` patches scripts163's run_pool with ordered_pool.run_pool (job-order rows).

    PYTHONHASHSEED=0 python3 repro_run.py r168 h0 [workers] [--ordered]
    PYTHONHASHSEED=0 python3 repro_run.py r49 h0
"""
import importlib
import json
import os
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parents[1]
RUNS = BASE / "results168r" / "runs"


def run168(out, workers, ordered):
    sys.path.insert(0, str(BASE / "scripts168"))
    M = importlib.import_module("1681_sdhalf_recal")
    if ordered:
        sys.path.insert(0, str(HERE))
        import ordered_pool
        M.R.run_pool = ordered_pool.run_pool
    M.OUT = out
    M.WORK = out / "work"
    M.WORK.mkdir(parents=True, exist_ok=True)
    M.controls(workers)
    M.evaluate(workers)


def run49(out):
    sys.path.insert(0, str(BASE / "scripts49"))
    C = importlib.import_module("common49")
    C.RES = out
    pc = importlib.import_module("490_pc")
    se = importlib.import_module("491_search")
    se.OUT = out / "search.jsonl"
    ci = importlib.import_module("492_circles")
    ve = importlib.import_module("493_verdict")
    for m in (pc, se, ci, ve):
        m.M.RES = out
    pc.main()
    se.main()
    ci.main()
    ve.main()


if __name__ == "__main__":
    os.nice(10)
    which, tag = sys.argv[1], sys.argv[2]
    rest = [a for a in sys.argv[3:] if not a.startswith("--")]
    workers = int(rest[0]) if rest else 4
    out = RUNS / f"{which}_{tag}"
    out.mkdir(parents=True, exist_ok=True)
    info = {"which": which, "tag": tag, "PYTHONHASHSEED": os.environ.get("PYTHONHASHSEED"),
            "ordered": "--ordered" in sys.argv, "started": time.strftime("%Y-%m-%d %H:%M:%S")}
    (out / "run_info.json").write_text(json.dumps(info, indent=1))
    if which == "r168":
        run168(out, workers, "--ordered" in sys.argv)
    else:
        run49(out)
    info["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    (out / "run_info.json").write_text(json.dumps(info, indent=1))
