#!/usr/bin/env python3
"""Round 36 figure for amendment A2 parts: results36/round36_abc.png
(A3 swap positional/free, B2 label families, C2 list/verse axes)."""
import sys, pathlib, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common36 as C

A = json.load(open(C.RES / "a_substitution.json"))
B = json.load(open(C.RES / "b_names.json"))
Cc = json.load(open(C.RES / "c_cadence.json"))
fig, ax = plt.subplots(1, 3, figsize=(17, 5.8))
a = ax[0]
sw = [k for k in A["voynich"]["swaps"] if not k.startswith("_")]
z_s = [A["voynich"]["swaps"][k].get("position", {}).get("slot_tv", {}).get("z", 0) for k in sw]
z_l = [A["voynich"]["swaps"][k].get("twins_line", {}).get("z", 0) for k in sw]
y = np.arange(len(sw))
a.barh(y - 0.2, z_s, 0.4, label="A3 slot difference between the two sides (z)", color="#b5523b")
a.barh(y + 0.2, z_l, 0.4, label="A2 same-line twins vs page shuffle (z, exploratory)", color="#3b6ea5")
a.set_yticks(y, [f"{k} ({A['voynich']['swaps'][k].get('class')})" for k in sw], fontsize=8)
a.axvline(0, color="k", lw=0.5)
a.invert_yaxis()
a.legend(fontsize=7)
a.set_title("A: one-glyph swap partners (whole book)", fontsize=9)
a = ax[1]
secs = ["zodiac", "biological", "pharmaceutical", "cosmological", "astronomical", "herbal"]
o = [B["B2"][s]["drop1"]["obs"] for s in secs]
m = [B["B2"][s]["drop1"]["null_mean"] for s in secs]
y = np.arange(len(secs))
a.barh(y - 0.2, o, 0.4, label="label types in stem families", color="#3b6ea5")
a.barh(y + 0.2, m, 0.4, label="null: length-matched running-text types", color="#bbbbbb")
a.set_yticks(y, secs, fontsize=8)
a.invert_yaxis()
a.legend(fontsize=7)
a.set_title("B2: label stem families (stem + >= 3 endings)", fontsize=9)
a = ax[2]
pts = []
for kind in ("section", "currier", "hand"):
    for u, v in Cc[f"C2_{kind}"].items():
        pts.append((f"{kind[:3]}:{u}", v["list"], v["verse"]))
for lab, x, yy in pts:
    a.scatter(x, yy, color="#3b6ea5")
    a.annotate(lab, (x, yy), fontsize=7)
for u, v in Cc["C2_control_projection"].items():
    a.scatter(v["list"], v["verse"], color="#2e8b57", marker="s")
    a.annotate("ctrl " + u, (v["list"], v["verse"]), fontsize=7, color="#2e8b57")
a.axhline(0, color="k", lw=0.5)
a.axvline(0, color="k", lw=0.5)
a.set_xlabel("list axis (Latin litany minus Latin prose), Voynich-standardised")
a.set_ylabel("verse axis (hymns+psalms minus prose)")
a.set_title("C2: Voynich units on Latin genre axes (resemblance only)", fontsize=9)
fig.tight_layout()
fig.savefig(C.RES / "round36_abc.png", dpi=130)
print("wrote", C.RES / "round36_abc.png")
