#!/usr/bin/env python3
"""Round 14, test 5: rerun of the section-confound control only.  The first run mixed
two texts whose pseudo skeletons have different page orders, so page ids were
inconsistent and the same_page null was not valid for that control.  keying.confound_mix
now lays text B on text A's layout.  The first run is kept under "confound_first_run"."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from positional import keying, keytest  # noqa: E402
from positional import report as R  # noqa: E402
from positional.common import load, save  # noqa: E402

if __name__ == "__main__":
    out = R.load("key_indicator.json")
    voy = load("voynich_running")
    if "confound_first_run" not in out:
        out["confound_first_run"] = out["confound"]
    out["confound"] = {}
    for lab, b in (("bede_caesar", "latin_caesar"), ("bede_decameron", "italian_prose")):
        mix = keying.confound_mix(load("latin_bede"), load(b), voy, seed=14)
        out["confound"][lab] = {"whole_body": keytest.key_test(keytest.paragraph_table(mix))}
    save("key_indicator.json", out)
