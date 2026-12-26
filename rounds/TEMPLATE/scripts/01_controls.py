#!/usr/bin/env python3
"""Template step 1: run the statistic on the controls, the positive control and the shuffle null.

Replace the statistic below with yours. Writes results/controls.json. Run from anywhere.
"""
import json
import sys

from kit_paths import RESEARCH, RESULTS

sys.path.insert(0, str(RESEARCH / "scripts10"))
import lib10 as L  # noqa: E402

N_SEEDS = 200  # rule 10: at least 200 for the main statistic
CONTROLS = ["latin_bede", "latin_caesar", "italian_dante", "italian_prose"]


def statistic(tokens):
    return L.next_word_cond_entropy(tokens)


def main():
    out = {"statistic": "next_word_cond_entropy", "n_seeds": N_SEEDS, "controls": {}}
    for name in CONTROLS:
        toks = L.load_corpus(name, version="10b")
        out["controls"][name] = L.null_dist(statistic, toks, "within_page", n_seeds=N_SEEDS)
    # Positive control: plant the structure your test claims to detect, at a stated strength, and record
    # the detection rate over >= 30 seeds. Example helpers: L.substitution_encrypt, L.interleave.
    (RESULTS / "controls.json").write_text(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
