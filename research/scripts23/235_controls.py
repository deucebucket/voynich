"""Control phase: masked Latin, Italian, English through every method variant, with the
within-line shuffle null and the frequency+position baseline, 30 seeds each.
Resumable: results are appended to results23/raw/controls.jsonl; rerun to continue.
usage: 235_controls.py [procs] [seeds]"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sf23 import jobs, plan
from sf23.paths import RESULTS, RAW

if __name__ == "__main__":
    procs = int(sys.argv[1]) if len(sys.argv) > 1 else 14
    seeds = int(sys.argv[2]) if len(sys.argv) > 2 else plan.SEEDS
    assert (RESULTS / "role_collapse_R1.json").exists() and (RESULTS / "dev_choices.json").exists()
    jobs.load_choices(RESULTS / "dev_choices.json")
    with open(RAW / "controls.log", "a") as log:
        jobs.run(plan.control_jobs(seeds), RAW / "controls.jsonl", procs, log)
