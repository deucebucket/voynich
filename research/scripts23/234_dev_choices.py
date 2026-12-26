"""Choices the preregistration leaves to the controls, made on the treebank `dev` splits
(never the eval text): the S3 window size k and the U3 prefix/suffix splitter.
Writes results23/dev_choices.json."""
import json, sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sf23 import jobs
from sf23.paths import RESULTS

LANGS, SEEDS = ("la", "it", "en"), range(5)
out = {"k_grid": {}, "splitter_grid": {}}


def reset():
    jobs._CACHE.clear()
    jobs._REFS.clear()


for k in (4, 6, 8, 12):
    jobs.CHOICES["k"] = k
    reset()
    per = {l: float(np.mean([jobs.run_job((l + "@dev", "U1", "S3", "R1", 2, "H1", "real", s))["held"] for s in SEEDS])) for l in LANGS}
    out["k_grid"][k] = {"per_language": per, "mean_held_bits_per_unit": float(np.mean(list(per.values())))}
    print("k", k, out["k_grid"][k], flush=True)
best_k = max(out["k_grid"], key=lambda k: out["k_grid"][k]["mean_held_bits_per_unit"])
jobs.CHOICES["k"] = best_k

for sp in ((1, 1), (1, 2), (2, 1), (2, 2)):
    jobs.CHOICES["splitter"] = sp
    reset()
    per = {}
    for l in LANGS:
        nw = len(jobs.tokens_for(l + "@dev", "U3"))
        rows = [jobs.run_job((l + "@dev", "U3", "S1", "R1", 2, "H1", "real", s)) for s in SEEDS]
        per[l] = float(np.mean([r["held"] * r["n_units"] / nw for r in rows]))   # bits per word
    out["splitter_grid"][f"{sp[0]},{sp[1]}"] = {"per_language": per, "mean_held_bits_per_word": float(np.mean(list(per.values())))}
    print("splitter", sp, out["splitter_grid"][f"{sp[0]},{sp[1]}"], flush=True)
best_sp = max(out["splitter_grid"], key=lambda s: out["splitter_grid"][s]["mean_held_bits_per_word"])
out["k"] = int(best_k)
out["splitter"] = [int(x) for x in best_sp.split(",")]
out["rule"] = "largest mean held-out gain over Latin, Italian, English dev splits, 5 seeds, R1/P2/H1"
(RESULTS / "dev_choices.json").write_text(json.dumps(out, indent=1))
print("chosen", out["k"], out["splitter"])
