#!/usr/bin/env python3
"""Review check, round 70: C2 recovery share when W (never masked by the edge rules) is excluded,
i.e. at least one Holm-significant positive stripped G or P test (Holm over the 15, as published).
Reads results70/controls.json; writes nothing."""
import json, pathlib, statistics as st
WT = pathlib.Path(__file__).resolve().parents[3]
C = json.load(open(WT / "results70/controls.json"))
for name, seeds in C["C2"].items():
    rec_all = rec_gp = 0
    for s in seeds.values():
        sig = [k for k, p in s["holm"].items() if p <= 0.05 and s["ops"][k.split(".")[0]][k.split(".")[1]]["z"] > 0]
        rec_all += bool(sig)
        rec_gp += any(not k.endswith(".W") for k in sig)
    medG = {op: round(st.median(s["ops"][op]["G"]["z"] for s in seeds.values()), 1) for op in ("S0", "Sa", "Sc")}
    print(f"{name}: recovery any {rec_all}/30, without W {rec_gp}/30, median G z {medG}")
