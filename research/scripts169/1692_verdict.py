#!/usr/bin/env python3
"""Round 169 verdict: applies the PREREG169 criteria to results169/run_169.json -> results169/verdict_169.json."""
import sys
import json
import pathlib

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib169 as K  # noqa: E402

rows = json.loads((K.RES / "run_169.json").read_text())
real = {(r["name"], r["subset"]): r for r in rows if "subset" in r}
pcs = [r for r in rows if "seed" in r]
V = {"round": 169}


def bcall(F):
    return "RULE" if F >= 0.8 else ("LIST" if F <= 0.2 else "MIXED")


# ---------------- gates
pr = [r["B"]["m3"]["type"]["F"] for r in pcs if r["name"] == "pc_rule"]
pl = [r["B"]["m3"]["type"]["F"] for r in pcs if r["name"] == "pc_list"]
po = [r["C_word"]["z"] for r in pcs if r["name"] == "pc_order"]
prz = [r["C_word"]["z"] for r in pcs if r["name"] == "pc_rule"]
g = {
    "G-PC-RULE": {"F3_values": pr, "n_pass": sum(f >= 0.8 for f in pr), "pass": sum(f >= 0.8 for f in pr) >= 27},
    "G-PC-LIST": {"F3_values": pl, "n_pass": sum(f <= 0.2 for f in pl), "pass": sum(f <= 0.2 for f in pl) >= 27},
    "G-ORDER": {"pc_order_z": po, "pc_rule_z": prz, "n_order": sum(z > 3 for z in po),
                "n_rule_null": sum(abs(z) < 3 for z in prz),
                "pass": sum(z > 3 for z in po) >= 27 and sum(abs(z) < 3 for z in prz) >= 27},
}
pc_a1 = {}
for nm in ("pc_rule", "pc_list"):
    d = [r["A"]["Gtok1"]["h2"]["mean"] - r["target_iid"] for r in pcs if r["name"] == nm]
    d0 = [r["A"]["Gtok0"]["h2"]["mean"] - r["target_iid"] for r in pcs if r["name"] == nm]
    pc_a1[nm] = {"Gtok1_minus_iid": [float(np.mean(d)), float(np.min(d)), float(np.max(d))],
                 "Gtok0_minus_iid_mean": float(np.mean(d0))}
g["PC_A_P1_check"] = pc_a1
vF = real[("voynich", "all")]["B"]["m3"]["type"]["F"]
sF = real[("shuffled", "all")]["B"]["m3"]["type"]["F"]
g["G-NEG"] = {"F_voy": vF, "F_shuf": sF, "pass": bcall(vF) == bcall(sF) and abs(vF - sF) <= 0.05}
sat = {"voynich": real[("voynich", "all")]["A"]["Gtok0"]["h2"]["mean"] - real[("voynich", "all")]["target_iid"],
       "pc_rule": pc_a1["pc_rule"]["Gtok0_minus_iid_mean"]}
g["G-SAT"] = {"gap": sat, "pass": all(v > 0.10 for v in sat.values())}
V["gates"] = g
blind = not (g["G-PC-RULE"]["pass"] and g["G-PC-LIST"]["pass"])

# ---------------- per corpus / subset
tab = {}
for (nm, sub), r in sorted(real.items()):
    if "skipped" in r:
        tab[f"{nm}|{sub}"] = {"skipped": r["skipped"], "n_fit": r["n_fit"], "n_eval": r["n_eval"]}
        continue
    A, B, C = r["A"], r["B"], r["C"]
    iid, tgt = r["target_iid"], r["target"]
    # A1
    a1m = None
    for m in (1, 2, 3):
        hv = A[f"Gtok{m}"]["h2_values"]
        if all(abs(h - iid) <= 0.02 for h in hv) and A[f"Gtok{m}"]["oov"]["mean"] >= r["oov_eval"] - 0.02:
            a1m = m
            break
    h = lambda k: A[k]["h2"]["mean"]
    ce = C["eval_glyph_within_word"]["mean"]
    row = {
        "n_fit": r["n_fit"], "n_eval": r["n_eval"], "target": tgt, "target_fit": r["target_fit"], "target_iid": iid,
        "word_order_part": iid - tgt, "word_shuffle_z": C["eval_word_within_page"]["z"],
        "oov_eval": r["oov_eval"],
        "C": {"eval_word": C["eval_word_within_page"]["mean"], "eval_glyph": ce,
              "fit_word": C["fit_word_within_page"]["mean"], "fit_word_global": C["fit_word_global"]["mean"],
              "fit_glyph": C["fit_glyph_within_word"]["mean"],
              "f_in": (ce - C["eval_word_within_page"]["mean"]) / (ce - tgt),
              "glyph_sd": C["eval_glyph_within_word"]["sd"], "word_sd": C["eval_word_within_page"]["sd"]},
        "A": {k: {"h2": v["h2"]["mean"], "sd": v["h2"]["sd"], "oov": v["oov"]["mean"] if "oov" in v else None,
                  **({"share": v["share"]} if "share" in v else {})} for k, v in A.items()},
        "A1": {"m_star": a1m, "call": "FLOOR_NOT_LEXICAL" if a1m else "FLOOR_STANDS"},
        "A3": {"type_rule_part": h("Gtok0") - h("Gtyp3"), "frequency_part": h("Gtyp3") - h("Gtok3"),
               "whole_word_part": h("Gtok3") - iid, "total_inside": h("Gtok0") - iid},
        "B": {f"m{m}": {tr: {"F": B[f"m{m}"][tr]["F"], "z": B[f"m{m}"][tr]["z"],
                              "gain_real": B[f"m{m}"][tr]["real"]["gain"], "gain_sim": B[f"m{m}"][tr]["sim"]["mean"],
                              "ce0": B[f"m{m}"][tr]["real"]["ce0"], "ceN": B[f"m{m}"][tr]["real"]["ceN"],
                              "n_unseen": B[f"m{m}"][tr]["real"]["n_unseen"]}
                         for tr in ("type", "token")} for m in (1, 2, 3, 4)},
    }
    F3 = B["m3"]["type"]["F"]
    row["B_call"] = "INSTRUMENT_BLIND" if blind else bcall(F3)
    row["rule_fraction"] = float(np.clip(F3, 0, 1))
    # literal
    lit = A["literal_typ3_novel"]["h2_values"]
    lit_call = "mixed"
    if all(abs(x - tgt) <= 0.02 for x in lit):
        lit_call = "rule"
    elif "v2" in A and abs(h("literal_typ3_novel") - h("v2")) <= 0.05 and abs(h("Glist") - iid) <= 0.02:
        lit_call = "list"
    row["lead_literal"] = {"novel_typ3_h2": h("literal_typ3_novel"), "call": lit_call}
    if "v2" in A:
        v2 = h("v2")
        row["A2"] = {"v2": v2, "v2_on_fit": A["v2_on_fit"]["h2"]["mean"], "gap_total": v2 - tgt,
                     "word_order_part": iid - tgt, "inside_word_part": v2 - iid,
                     "order3_chain_part": v2 - h("Gtok3"), "whole_word_residual": h("Gtok3") - iid,
                     "order1_chain_part": v2 - h("Gtok1")}
        row["ladder_v2"] = [(0, 0.0, v2)] + [(N, A[f"ladder_v2_N{N}"]["share"], h(f"ladder_v2_N{N}"))
                                              for N in (50, 200, 1000)] + [("all", 1.0, h("Glist"))]
    b3 = h("Gtyp3")
    row["ladder_typ3"] = [(0, 0.0, b3)] + [(N, A[f"ladder_typ3_N{N}"]["share"], h(f"ladder_typ3_N{N}"))
                                            for N in (50, 200, 1000)] + [("all", 1.0, h("Glist"))]
    row["ladder_typ3_closure"] = [(N, sh, (b3 - x) / (b3 - h("Glist")) if b3 != h("Glist") else None)
                                  for N, sh, x in row["ladder_typ3"]]
    tab[f"{nm}|{sub}"] = row
V["table"] = tab

# ---------------- C separation (all)
fv = tab["voynich|all"]["C"]
sep = {}
for c in ("latin_bede", "italian_dante", "encrypted_bede"):
    fc = tab[f"{c}|all"]["C"]
    d = fv["f_in"] - fc["f_in"]
    sd = float(np.sqrt(fv["glyph_sd"] ** 2 + fc["glyph_sd"] ** 2))
    sep[c] = {"f_in_voy": fv["f_in"], "f_in_ctrl": fc["f_in"], "diff": d, "pooled_glyph_sd": sd,
              "separates": abs(d) > 0.05 and abs(d) > 3 * sd}
V["C_separation"] = {"pairs": sep, "call": "separates" if all(s["separates"] for s in sep.values())
                     else "does not separate"}

V["final"] = {"voynich_all_B_call": tab["voynich|all"]["B_call"], "F3": vF,
              "A1": tab["voynich|all"]["A1"]["call"], "A2": tab["voynich|all"].get("A2"),
              "per_subset_B": {s: tab[f"voynich|{s}"].get("B_call") for s in K.SUBSETS},
              "per_subset_F3": {s: (tab[f"voynich|{s}"].get("B") or {}).get("m3", {}).get("type", {}).get("F")
                                for s in K.SUBSETS}}
K.jdump(V, K.RES / "verdict_169.json")
print(json.dumps(V["gates"], default=str)[:3000])
print(json.dumps(V["final"], indent=1))
