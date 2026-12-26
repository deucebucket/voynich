#!/usr/bin/env python3
"""Round 85 verdict (prereg 'Classifier' and 'Controls'): gates, then the class.

    python3 scripts85/853_verdict.py   -> results85/verdict.json"""
import json
import lib85 as K

T = json.load(open(K.RES / "tests.json"))
C = json.load(open(K.RES / "controls.json"))
gates = {}


def g(name, ok, detail):
    gates[name] = dict(pass_=bool(ok), detail=detail)


for k, want in (("sim_a", "SPELLING"), ("sim_a2", "SPELLING"), ("sim_b", "SELECTION")):
    g(k, C[k]["cls"].get(want, 0) >= 0.80, C[k]["cls"])
r = C["neg_random"]
g("neg_random", r["cls"].get("NONE", 0) >= 0.90 and max(r["sig_H2"], r["sig_H3"], r["sig_H4"]) <= 0.10,
  dict(cls=r["cls"], H2=r["sig_H2"], H3=r["sig_H3"], H4=r["sig_H4"]))
p = C["plant332"]
g("plant332_S4", p["sig_H4"] >= 0.80, dict(sig_H4=p["sig_H4"], S4=p["S4_mean"], S4_unplanted=p["S4_unplanted_mean"], cls=p["cls"]))
for k, want in (("bede_a", "SPELLING"), ("bede_b", "SELECTION")):
    g(k, C[k]["cls"].get(want, 0) >= 0.80, C[k]["cls"])
for k in ("neg_latin_bede", "neg_italian_dante", "neg_enc_bede", "neg_timm", "neg_shuffled_voynich"):
    r = C[k]
    g(k, r["cls"].get("NONE", 0) >= 0.90 and max(r["sig_H2"], r["sig_H3"], r["sig_H4"]) <= 0.10,
      dict(cls=r["cls"], H2=r["sig_H2"], H3=r["sig_H3"], H4=r["sig_H4"]))
g("neg_across_pages", C["neg_across_pages"]["sig_H4"] <= 0.10, dict(H4=C["neg_across_pages"]["sig_H4"], cls=C["neg_across_pages"]["cls"]))
g("neg_parasplit", C["neg_parasplit"]["cls"].get("NONE", 0) >= 0.90, C["neg_parasplit"]["cls"])

classifier_ok = all(gates[k]["pass_"] for k in ("sim_a", "sim_a2", "sim_b"))
c = T["classify"]
cls = c["cls"] if classifier_ok else "NOT SEPARABLE"
if classifier_ok and c.get("cls_S5") and c["cls_S5"] != c["cls"]:
    cls_full = f"{c['cls']}, page-level split (S5: {c['cls_S5']})"
else:
    cls_full = cls
out = dict(gates=gates, classifier_gate=classifier_ok, verdict=cls_full, classify=c,
           tests=[{k: r.get(k) for k in ("test", "stat", "obs", "null_mean", "z", "p", "holm", "mean_a", "mean_a2", "mean_b", "lambda")} for r in T["tests"]])
json.dump(out, open(K.RES / "verdict.json", "w"), indent=1, default=float)
for k, v in gates.items():
    print(("PASS " if v["pass_"] else "FAIL ") + k, v["detail"])
print("VERDICT:", cls_full)
