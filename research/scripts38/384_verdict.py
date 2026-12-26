#!/usr/bin/env python3
"""Round 38 verdict from results38/*.json per the prereg rule. -> results38/verdict.json"""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common38 as C  # noqa: E402

R = C.RES


def main():
    ctl = json.load(open(R / "controls_celsus.json"))
    t1 = json.load(open(R / "voynich_t1.json"))
    t23 = json.load(open(R / "voynich_t2_t3.json"))
    sc = json.load(open(R / "standard_controls.json"))
    req = ctl["requirements"]
    controls_ok = req["pos_T1_pass"] and req["pos_T2_pass"] and req["pos_T3_pass"] and req["neg_T1_fail"]
    lang_t1_false_pass = any(sc[k][c]["p"] < C.ALPHA for k in ("latin_bede", "encrypted_bede", "italian_prose", "timm")
                             for c in ("currierA", "hand1", "pharma_vs_herbalA_hand1"))
    T1, T2, T3 = t1["pass"], t23["T2_pass"], t23["T3_pass"]
    if not T1:
        v = "not supported"
    elif T2 or T3:
        v = "supported (recipe-sign-like distribution)"
    else:
        v = "section effect only (not supported as a weight sign)"
    out = {"controls_ok": controls_ok, "standard_control_T1_false_pass": lang_t1_false_pass,
           "shuffle_T2_pass": sc["voynich_within_page_shuffle"]["T2"]["pass"],
           "shuffle_T3_p": sc["voynich_within_page_shuffle"]["T3"]["p"],
           "T1_pass": T1, "T2_pass": T2, "T3_pass": T3, "verdict": v,
           "T1_p": {k: t1["ckh"][k]["p"] for k in t1["ckh"]},
           "T2_p": {f: [x["shuffle"]["p"], x["vs_B"]["p"]] for f, x in t23["ckh"]["T2"]["features"].items()},
           "T3_p": t23["ckh"]["T3"]["p"]}
    C.dump("verdict.json", out)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
