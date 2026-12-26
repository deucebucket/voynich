#!/usr/bin/env python3
"""Round 83 extras (prereg 'reported beside them'): h1, inventory, plain type/token and doubling
against 10 within-page shuffles (common76.extras, seeds 7650-7659) for Voynich EVAL and each arm's
Voynich FIT-selected setting (reported family); ED1/LEX z come from lines.json.
Writes results83/extras.json."""
import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common83 as K  # noqa: E402
import importlib.util
C = K.C
spec = importlib.util.spec_from_file_location("l83", pathlib.Path(__file__).resolve().parent / "833_lines.py")
l83 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(l83)


def main():
    V = K.jload(K.RES / "verdict.json")
    l83.setup()
    H, SK = l83._W["H"], l83._W["SK"]
    out = {"voynich_eval": C.extras(C.text_from_tokens(H["eval"]), SK["eval"])}
    for arm in K.ARMS:
        v = V["arms"][arm]["voynich"]
        LN = K.jload(K.RES / "lines.json")
        g = [x for x in LN["groups"] if x["target"] == "voynich" and x["arm"] == arm and x["variant"] == v["variant"]
             and x["mode"] == v["mode"]][0]
        s = g["search"][v["family"]]
        t = l83.src(arm, "eval").squeeze(np.asarray(s["key"]), v["K"], s["p"], v["variant"], v["mode"])
        out[arm] = C.extras(t, SK["eval"])
        out[arm]["groups"] = [[u for u, k in zip(K.jload(K.RES / "calibration.json")["arms"][arm]["alpha"], s["key"]) if k == j]
                              for j in range(v["K"])]
    K.jdump(out, K.RES / "extras.json")
    print(out)


if __name__ == "__main__":
    main()
