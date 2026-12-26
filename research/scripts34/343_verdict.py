#!/usr/bin/env python3
"""Round 34: apply the preregistered pass rules to results34/p1p4.json, check that
each prediction behaves on the controls, and give the verdict.  Also an exploratory P2
robustness check (paragraph-initial lines removed; line-edge words removed) that is
not part of the verdict.  Writes results34/verdict.json.

Pass rules (prereg, operationalised; see REPORT34 Deviations):
  P1  corrected NMI (real - shuffle mean) below the 5th percentile of the control-language
      random-letter-set distribution (Bede+Italian pooled; a language is compared with
      the other language only) AND real NMI not above the shuffle (one-sided p >= 0.05).
      Judged on the whole text ("all"); A and B reported.
  P2  p < 0.01 in both A and B.     P3  p < 0.01 in both A and B (qo-initial; o reported).
  P4  p < 0.01 on the whole text (qo; o reported).
  Informative only if the positive control passes and Bede, Italian and Timm all fail.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, pathlib, json
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common34 as C  # noqa: E402

d = json.loads((C.RES / "p1p4.json").read_text())
ref = {l: np.array([o["nmi_corr"] for o in d["p1_reference"][l]]) for l in ("bede", "italian")}


def ref5(name):
    if name == "bede":
        v = ref["italian"]
    elif name == "italian":
        v = ref["bede"]
    else:
        v = np.r_[ref["bede"], ref["italian"]]
    return float(np.percentile(v, 5))


def passes(name):
    c = d["cells"][name]
    out = {}
    p1 = c["all"]["P1"]
    out["P1"] = {"pass": bool(p1["nmi_corr"] < ref5(name) and p1["p_struct"] >= 0.05),
                 "arm_reference": bool(p1["nmi_corr"] < ref5(name)), "arm_shuffle": bool(p1["p_struct"] >= 0.05),
                 "nmi_corr": p1["nmi_corr"], "ref5": ref5(name), "p_struct": p1["p_struct"]}
    out["P2"] = {"pass": bool(c["A"]["P2"]["p"] < 0.01 and c["B"]["P2"]["p"] < 0.01),
                 "pA": c["A"]["P2"]["p"], "pB": c["B"]["P2"]["p"]}
    out["P3"] = {"pass": bool(c["A"]["P3"]["p"] < 0.01 and c["B"]["P3"]["p"] < 0.01),
                 "pA": c["A"]["P3"]["p"], "pB": c["B"]["P3"]["p"]}
    out["P4"] = {"pass": bool(c["all"]["P4"]["p"] < 0.01), "p": c["all"]["P4"]["p"]}
    return out


res = {n: passes(n) for n in ("sim", "bede", "italian", "timm", "voynich")}
informative = {}
for P in ("P1", "P2", "P3", "P4"):
    why = []
    if not res["sim"][P]["pass"]:
        why.append("fails on positive control")
    for n in ("bede", "italian", "timm"):
        if res[n][P]["pass"]:
            why.append(f"passes on {n}")
    informative[P] = {"informative": not why, "reasons": why}
vpass = [P for P in ("P1", "P2", "P3", "P4") if informative[P]["informative"] and res["voynich"][P]["pass"]]
k = len(vpass)
verdict = "supported" if k >= 3 else ("not supported" if k <= 1 else "mixed")


# ---------------------------------------------- exploratory P2 robustness
def p2_variant(tokens, V, variant, rng):
    if variant == "no_par_initial_lines":
        bad = {t["ln"] for t in tokens if t["pi"]}
        tokens = [t for t in tokens if t["ln"] not in bad]
    elif variant == "no_line_edge_words":
        tokens = [t for t in tokens if not t["li"] and not t["lf"]]
    return C.p2_test(tokens, V, rng)


corp = C.load_all_corpora()
rob = {}
rng = np.random.default_rng(34300)
for n in ("sim", "bede", "italian", "timm", "voynich"):
    V = C.roles_for(n, corp[n])["V"]
    cells = C.split_cells(corp[n], C.IS_LANG[n])
    for var in ("no_par_initial_lines", "no_line_edge_words"):
        for cell in ("A", "B"):
            r = p2_variant(cells[cell], V, var, rng)
            rob.setdefault(n, {}).setdefault(var, {})[cell] = {k2: r[k2] for k2 in ("D", "z", "p", "n_signs")}

out = {"per_corpus": res, "informative": informative, "voynich_passes_counted": vpass,
       "n_pass": k, "verdict": verdict, "p2_robustness_exploratory": rob}
C.dump(out, "verdict.json")
print(json.dumps({"informative": informative, "voynich": res["voynich"], "verdict": verdict,
                  "counted": vpass}, indent=1))
for n, v in rob.items():
    for var, cc in v.items():
        print(n, var, {c: (round(x["D"], 4), round(x["z"], 1), x["p"]) for c, x in cc.items()})
