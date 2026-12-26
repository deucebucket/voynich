#!/usr/bin/env python3
"""Template step 2: the Voynich evaluation, run only after the prereg is merged and step 1 passed."""
import json
import sys

from kit_paths import RESEARCH, RESULTS

sys.path.insert(0, str(RESEARCH / "scripts10"))
import lib10 as L  # noqa: E402

N_SEEDS = 200


def main():
    voy = L.load_corpus("voynich_running", version="10b")
    res = L.null_dist(L.next_word_cond_entropy, voy, "within_page", n_seeds=N_SEEDS)
    (RESULTS / "eval.json").write_text(json.dumps({"voynich_running": res}, indent=1, default=float))


if __name__ == "__main__":
    main()
