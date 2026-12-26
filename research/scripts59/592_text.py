#!/usr/bin/env python3
"""Round 59 step 2: per-page text measures M1-M13 (corpus 10b) for Voynich and the five control
corpora laid on the herbal skeleton. Output: results59/text_measures.json
Run only after results59/counts_rater*.json exist (prereg: counts locked before text measures).
"""
import json
import sys
import pathlib

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common59 as K  # noqa: E402

CONTROLS = ["latin_bede", "italian_dante", "encrypted_bede", "timm", "shuffled"]


def main():
    for f in ("counts_raterA.json", "counts_raterB.json"):
        assert (K.RES / f).exists(), "counts must be locked first"
    out = {"pages": K.pages(), "measures": K.MEASURES, "corpora": {}}
    voy = K.control_corpus("voynich")
    M, imp = K.measure_matrix(voy)
    out["corpora"]["voynich"] = {"M": M.tolist(), "imputed": imp, "prefix_units": sorted(K.PREFIX_UNITS)}
    for name in CONTROLS:
        toks = K.control_corpus(name)
        pu = K.top_line_initial_units(toks)
        vg = name in ("timm", "shuffled")
        Mc, impc = K.measure_matrix(toks, prefix_units=pu, voynich_glyphs=vg)
        out["corpora"][name] = {"M": Mc.tolist(), "imputed": impc, "prefix_units": sorted(pu)}
    K.jdump(out, K.RES / "text_measures.json")
    print("voynich imputed", imp)
    print("voynich column medians", dict(zip(K.MEASURES, np.round(np.median(M, 0), 3))))
    print("herbal tokens", len(voy))


if __name__ == "__main__":
    main()
