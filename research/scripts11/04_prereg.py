#!/usr/bin/env python3
"""Write the criteria BEFORE the main runs: results11/preregistration.json.
Refuses to overwrite, so the file's timestamp and content stay as first written."""
import json, sys, time, hashlib, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from rolecons.paths import RESULTS, SCRIPTS

path = RESULTS / "preregistration.json"
if path.exists():
    sys.exit("preregistration.json already exists; not overwriting")
import numpy as np
tune = json.load(open(RESULTS / "tuning.json"))["languages"]


def freeze(t):
    """Decay rate: the SMALLEST rho whose mean held-out gain is within one pooled sd of the
    best cell (ties between rates go to the simpler, shorter-range model).  beta: the best
    cell's value."""
    best = max(t["table"], key=lambda k: t["table"][k]["gain_bits_mean"])
    beta = best.split("|")[1]
    cells = {float(k.split("|")[0]): v for k, v in t["table"].items() if k.endswith("|" + beta)}
    sd = float(np.sqrt(np.mean([v["gain_bits_sd"] ** 2 for v in cells.values()])))
    top = max(v["gain_bits_mean"] for v in cells.values())
    rho = min(r for r, v in cells.items() if v["gain_bits_mean"] >= top - sd)
    return {"blind_rho": rho, "blind_beta": float(beta), "own_rho": t["own_rho"], "argmax_rho": t["blind_rho"], "pooled_sd": sd}


hyper = {n: freeze(t) for n, t in tune.items()}
json.dump(hyper, open(RESULTS / "hyper.json", "w"), indent=1)
doc = {
    "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "what_was_seen_before_this_file": [
        "Smoke tests (single seeds) on the FIRST eval split (split seed 11) of it_isdt; the split was then re-drawn (seed 2611).",
        "Gold-only facts on struct/dev documents (02_gold_structure.py).",
        "Dev-document tuning (03_tune.py). No eval-document result of the final split has been computed.",
        "The smoke tests showed that the joint sampler (regime U at intermediate context sizes) does not mix, which is why the primary analysis is regime P.",
    ],
    "primary_treebanks": {"Latin": "la_proiel", "Italian": "it_isdt"},
    "primary_model": "P-blind: flow learned without gold on separate documents (stage A), then each context window of the eval documents solved as its own puzzle with the flow clamped and no lexicon; one word type = one slot inside a window. Metric: many-to-one accuracy (cluster->slot map fitted on all scored eval tokens).",
    "secondary_models": {
        "P-own": "same, with the flow fitted on gold slots of separate documents of the same language; metric: plain accuracy of named slots",
        "+rep": "either model plus a prior from how often the type occurs inside its window (an ablation: this information survives shuffling)",
        "U-joint": "structure learned jointly with a global lexicon and window-level type consistency; reported with convergence diagnostics",
    },
    "n_seeds": 30,
    "gain_rule": "G = mean(paragraph) - mean(sentence) over seeds; s = sqrt((sd_par^2 + sd_sent^2)/2). The gain is PRESENT iff G > 3*s.",
    "hypothesis_pass": [
        "(i) the gain is PRESENT on the real text of la_proiel AND it_isdt",
        "(ii) the gain is NOT PRESENT on the same texts with words shuffled inside each paragraph (whole pipeline re-run on shuffled text, a new shuffle per seed)",
        "(iii) G_real - G_shuffled > 3 * sqrt((s_real^2 + s_shuffled^2)/2)",
    ],
    "usefulness_bar": "Separately reported: mean accuracy at paragraph context must exceed the frequency-only baseline (6 frequency bands, many-to-one; for P-own the band->slot map learned on struct documents) and the random baselines. A gain that passes (i)-(iii) but stays below the frequency-only baseline is reported as 'gain confirmed, not yet useful'.",
    "repeated_words_prediction": "The gain (paragraph minus sentence) is larger for tokens whose type is repeated inside the paragraph than for tokens whose type occurs once in it.",
    "word_order_positive_control": "For it_isdt, en_ewt, es_ancora (SVO), hi_hdtb, ko_kaist, tr_boun (SOV), ga_idt (VSO): among the SVO/SOV/VSO templates (built from OTHER languages), the one with the highest held-out gain on the blinded text must be the language's measured order, and its margin over the runner-up must exceed 3 sd of the seed spread. Latin and Arabic-PADT are mixed-order in their own trees and are reported without a pass/fail.",
    "unit_positive_control": "True sentences must give a higher held-out gain than pseudo-lines of the same mean length (margin > 3 sd).",
    "phase4_gate": "Voynich is run only if (i)-(iii) hold for P-blind or P-own; only the regime(s) that passed are run. If neither passes, Phase 4 does not run.",
    "hyperparameters_frozen": hyper,
    "hyperparameter_rule": freeze.__doc__ + " beta=0.01 is the lower edge of the grid {0.01, 0.1} for every language; it was not extended.",
    "script_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in sorted(list(SCRIPTS.glob("*.py")) + list((SCRIPTS / "rolecons").glob("*.py")) + list((SCRIPTS / "kernel_rs" / "src").glob("*.rs")))},
}
json.dump(doc, open(path, "w"), indent=1)
print("written", path)
