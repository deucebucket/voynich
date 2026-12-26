"""Voynich phase.  Runs ONLY the variants whose method passed on the controls
(results23/method_pass.json); no Voynich number is computed for any other variant.
Resumable: results23/raw/voynich.jsonl.   usage: 237_voynich.py [procs]"""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sf23 import jobs, plan
from sf23.paths import RESULTS, RAW

if __name__ == "__main__":
    procs = int(sys.argv[1]) if len(sys.argv) > 1 else 14
    gate = json.load(open(RESULTS / "method_pass.json"))
    assert gate["meta"]["incomplete_cells"] == [] and gate["meta"]["jobs_with_errors"] == 0, "controls not complete"
    passed = {tuple(p) for p in gate["passed"]}
    todo = plan.voynich_jobs(passed)
    jobs.load_choices(RESULTS / "dev_choices.json")
    with open(RAW / "voynich.log", "a") as log:
        print(f"{len(passed)} method cells passed -> {len(todo)} Voynich jobs", file=log, flush=True)
        if todo:
            jobs.run(todo, RAW / "voynich.jsonl", procs, log)
