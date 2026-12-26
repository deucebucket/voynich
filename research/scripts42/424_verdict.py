#!/usr/bin/env python3
"""Round 42 verdicts by the preregistered rules.  Writes results42/verdict.json."""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common42 as C  # noqa: E402

ld = lambda n: json.load(open(C.RES / n))


def main():
    hv, hc, se, sc = ld("habits_voynich.json"), ld("habits_controls.json"), ld("seriation.json"), ld("seriation_controls.json")
    ink, cod = ld("ink.json"), ld("codicology.json")
    s = hc["summary"]
    p1_ok = s["positive_voynich_ok"] and s["positive_bede_ok"]
    ctrl_ok = s["negative_ok"] and not s["standard_language_false_pass"]
    habits = hv["section_controlled_habits"]
    if not p1_ok:
        hverd = "underpowered (Voynich planted-habit positive control failed): no section-controlled habit claimed"
    elif ctrl_ok and habits:
        hverd = "section-controlled scribe habits exist"
    else:
        hverd = "no section-controlled scribe habit"
    g = sc["gate_S_letter"]
    ser = se["runs"]["S_letter_M1"]
    if not g["positive_pass"]:
        cverd = "uninformative (planted-drift positive control failed): no order reported as an order"
    elif g["negative_pass"] and ser["stable"]:
        cverd = "a stable relative order of scribes"
    else:
        cverd = "no stable order"
    ab = se["currier_AB"]
    v = {"habits": hverd, "habits_controls": s, "section_controlled_habits": habits,
         "omnibus_HB": hv["omnibus"]["HB"], "timm_HB_pass": s["timm_pass"]["HB"],
         "chronology_seriation": cverd, "seriation_gate_S_letter": g, "seriation_gate_S_full": sc["gate_S_full"],
         "quire_gate": sc["gate_quires"],
         "voynich_order_S_letter": ser["order"], "voynich_order_support": ser["order_support"],
         "voynich_stable": ser["stable"],
         "currier_AB_rule_outcome": ab["verdict"],
         "currier_AB_reported_as": ab["verdict"] if g["positive_pass"] else "uninformative (rests on 2a, whose positive control failed); rule outcome " + ab["verdict"],
         "ink_usable_measures": ink["usable_measures"],
         "ink_any_hand_contrast_holm_lt_0.01": any(x[m]["p_holm"] < C.ALPHA for x in ink["tests"].values()
                                                    for m in ink["usable_measures"]),
         "codicology_agreement": cod["agreement_test"], "codicology_controls": cod["controls"],
         "mixed_bifolia": cod["mixed_bifolia"]}
    C.dump("verdict.json", v)
    print(json.dumps({k: v[k] for k in ("habits", "chronology_seriation", "currier_AB_reported_as",
                                        "ink_any_hand_contrast_holm_lt_0.01")}, indent=1))


if __name__ == "__main__":
    main()
