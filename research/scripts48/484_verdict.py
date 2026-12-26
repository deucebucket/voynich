#!/usr/bin/env python3
"""Round 48 verdict: applies the preregistered rules to results48/{picture,mantel,labels}.json -> results48/verdict.json."""
import json
import pathlib

RES = pathlib.Path(__file__).resolve().parent.parent / "results48"


def main():
    pic = json.load(open(RES / "picture.json"))
    man = json.load(open(RES / "mantel.json"))
    lab = json.load(open(RES / "labels.json"))
    prim = man["voynich_primary"]
    reading = pic["reading"]
    if not man["controls_pass"]:
        mv = "uninformative: a Mantel control failed"
    elif prim["p_one_sided"] < 0.05 and prim["r"] > 0:
        mv = "link found (supports H-link; no meaning implied)"
    elif reading == "identity-validated":
        mv = "no detectable link at this power"
    else:
        mv = "no link found, but the picture measure does not capture plant identity: weak evidence for H-independent"
    out = {
        "picture_reading": reading,
        "picture_validation": {"V1_all": [pic["V1_all"]["n"], pic["V1_all"]["mean_pct"], pic["V1_all"]["p_one_sided"]],
                               "V1_same": [pic["V1_same"]["n"], pic["V1_same"]["mean_pct"], pic["V1_same"]["p_one_sided"]],
                               "V2": [pic["V2"]["n"], pic["V2"]["mean_pct"], pic["V2"]["p_one_sided"]],
                               "V3": [pic["V3"]["accuracy"], pic["V3"]["null_mean"], pic["V3"]["p_one_sided"]]},
        "mantel_primary": prim, "mantel_controls_pass": man["controls_pass"], "mantel_verdict": mv,
        "R1": lab["verdict_R1"], "R2": lab["verdict_R2"],
        "R1_numbers": [lab["R1_exact"]["hits"], lab["R1_exact"]["n_links"], lab["R1_exact"]["null_mean"], lab["R1_exact"]["p_one_sided"]],
        "R2_numbers": [lab["R2"]["mean_pct"], lab["R2"]["p_one_sided"]],
    }
    json.dump(out, open(RES / "verdict.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
