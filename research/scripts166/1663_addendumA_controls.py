#!/usr/bin/env python3
"""Round 166 Addendum A: re-decide every control of results166/controls_166.json under the rank-1 rule
(scripts166/ADDENDUM166A_RANK_RULE.md). No new distances, no Voynich. Writes results166/controls_166A.json.
Rank-1 rule: detection iff the statistic is lower than EVERY alphabet of F1, F2 and F3 (p_emp = 1/(N_f+1) in each)
and d >= 0.8 against each family."""
import json
from pathlib import Path
import numpy as np

OUT = Path(__file__).resolve().parent.parent / "results166"
FAMS = ("F1", "F2", "F3")

def det(r):
    return all(abs(r[f]["p_emp"] - 1.0 / (1 + r[f]["n_null"])) < 1e-12 and r[f]["d"] >= 0.8 for f in FAMS)

def main():
    c = json.load(open(OUT / "controls_166.json")); R = c["results"]; o = {}
    o["PC_ROTATED_COPY"] = float(np.mean([det(r["e8"]) for r in R["PC_ROTATED_COPY"]["rows"]]))
    o["PC_8_COPY"] = float(np.mean([det(r["e8"]) for r in R["PC_8_COPY"]["rows"]]))
    o["PC_CROSSFONT"] = float(np.mean([det(r["e8"]) for r in R["PC_CROSSFONT"]["rows"]]))
    o["PC_CURSIVE"] = float(np.mean([det(r["res"]["t2"]) for r in R["PC_CURSIVE"]["rows"]]))
    o["PC_PARTIAL"] = {f: float(np.mean([det(r["e8"]) for r in v["rows"]])) for f, v in R["PC_PARTIAL"].items()}
    o["NC_PAIRS"] = float(np.mean([det(r["res"]["up"]) or det(r["res"]["e8"]) for r in R["NC_PAIRS"]["rows"]]))
    o["NC_PAIRS_T2"] = float(np.mean([det(r["res"]["t2"]) for r in R["NC_PAIRS_T2"]["rows"]]))
    nct = {t: float(np.mean([det(r["res"]["up"]) or det(r["res"]["e8"]) for r in v["rows"]])) for t, v in R["NC_TARGET"].items()}
    g = dict(PC_ROTATED_COPY=o["PC_ROTATED_COPY"] >= 0.90, PC_CROSSFONT=o["PC_CROSSFONT"] >= 0.80, NC_PAIRS=o["NC_PAIRS"] <= 0.05,
             PC_8_COPY=o["PC_8_COPY"] >= 0.80, PC_CURSIVE=o["PC_CURSIVE"] >= 0.80, NC_PAIRS_T2=o["NC_PAIRS_T2"] <= 0.05)
    main_ok = g["PC_ROTATED_COPY"] and g["PC_CROSSFONT"] and g["NC_PAIRS"]
    status = "PASS" if main_ok else ("INSTRUMENT_BLIND" if not (g["PC_ROTATED_COPY"] and g["PC_CROSSFONT"]) else "INSTRUMENT_NONSPECIFIC")
    out = dict(round=166, rule="rank-1 in F1, F2 and F3 and d >= 0.8 vs each (Addendum A)", rates=o, gates=g, main_status=status,
               gallows_T1_status="PASS" if (g["PC_8_COPY"] and g["NC_PAIRS"]) else "UNCERTIFIED",
               gallows_T2_status="PASS" if (g["PC_CURSIVE"] and g["NC_PAIRS_T2"]) else "NOT_INTERPRETABLE",
               nc_target_rate=nct, n_seeds={k: len(v["rows"]) for k, v in R.items() if isinstance(v, dict) and "rows" in v})
    json.dump(out, open(OUT / "controls_166A.json", "w"), indent=1); print(json.dumps({k: out[k] for k in ("rates", "gates", "main_status", "gallows_T1_status", "gallows_T2_status", "nc_target_rate")}, indent=1))

if __name__ == "__main__":
    main()
