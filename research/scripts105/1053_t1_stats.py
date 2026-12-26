#!/usr/bin/env python3
"""Round 105 T1 (Gemini #1): ink-gap statistics per set, controls, gates and the preregistered verdict.
Inputs results105/work/junctions.json, lines.json, pages/*.json (1051, 1052).  -> results105/t1.json
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "2"
import collections
import json
import sys
import pathlib

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib105 as X  # noqa: E402

HAND_SETS = ["lat14_cur_cambridge_ff128", "lat15_cur_bnf_lat14650", "lat15_hyb_berlin_oct511",
             "ita15_cur_bodl_canital160", "ita15_hum_strasbourg_1808"]
G4_PAGES_EXTRA = ["f79r", "f80v", "f81r", "f112v", "f115v"]


def block(J, lines, full=True):
    """All T1 statistics on a junction list J (labels S/U/N used; D excluded) and its line list."""
    J = [r for r in J if r["lab"] in ("S", "U", "N")]
    out = {"n": collections.Counter(r["lab"] for r in J), "n_pages": len({r["page"] for r in J}),
           "n_lines": len({r["key"] for r in J})}
    if out["n"]["S"] < 10 or out["n"]["N"] < 10:
        return out
    for name, cond in (("all", lambda r: True), ("anchored", lambda r: r["anch"]), ("not_anchored", lambda r: not r["anch"])):
        sub = [r for r in J if cond(r)]
        S = [r["g"] for r in sub if r["lab"] == "S"]
        N = [r["g"] for r in sub if r["lab"] == "N"]
        U = [r["g"] for r in sub if r["lab"] == "U"]
        out[name] = {"n_S": len(S), "n_N": len(N), "n_U": len(U), "auc_S_vs_N": X.auc(S, N),
                     "auc_U_vs_N": X.auc(U, N) if len(U) >= 10 else None,
                     "median_G": {"N": float(np.median(N)) if N else None, "U": float(np.median(U)) if U else None,
                                  "S": float(np.median(S)) if S else None}}
        if full and len({r["page"] for r in sub}) >= 4 and len(S) >= 30:
            out[name]["q4"] = X.q4_f1(sub)
    out["share_anchored"] = float(np.mean([r["anch"] for r in J]))
    bl = [b for l in lines for b in l["blanks"]]
    if len(bl) >= 100 and full:
        out["gmm_blanks"] = X.gmm_fit(bl)
    return out


def main():
    J = json.loads((X.RES / "work" / "junctions.json").read_text())
    Lr = json.loads((X.RES / "work" / "lines.json").read_text())
    pages = {json.loads(f.read_text())["pid"]: json.loads(f.read_text()) for f in (X.RES / "work" / "pages").glob("*.json")}
    lines_by = collections.defaultdict(list)
    for l in Lr:
        lines_by[l["page"]].append(l)

    def sel(cond):
        js = [r for r in J if cond(r)]
        pg = {r["page"] for r in js}
        return js, [l for p in pg for l in lines_by[p]]
    voy = lambda r: r["set"] == "voynich"  # noqa: E731
    sets = {
        "B23": lambda r: voy(r) and r["cu"] == "B" and r["hd"] in ("2", "3"),
        "B23_new": lambda r: voy(r) and r["cu"] == "B" and r["hd"] in ("2", "3") and r["source"] != "manifest",
        "B23_r81": lambda r: voy(r) and r["cu"] == "B" and r["hd"] in ("2", "3") and r["source"] == "manifest",
        "B23_new_nonherbal": lambda r: voy(r) and r["cu"] == "B" and r["hd"] in ("2", "3") and r["source"] != "manifest"
        and r["se"] != "herbal",
        "B_hand2": lambda r: voy(r) and r["cu"] == "B" and r["hd"] == "2",
        "B_hand3": lambda r: voy(r) and r["cu"] == "B" and r["hd"] == "3",
        "A1_manifest": lambda r: voy(r) and r["hd"] == "1" and r["source"] == "manifest",
        "hand1_all": lambda r: voy(r) and r["hd"] == "1",
        "hand2_all": lambda r: voy(r) and r["hd"] == "2",
        "hand3_all": lambda r: voy(r) and r["hd"] == "3",
        "hand5_all": lambda r: voy(r) and r["hd"] == "5",
        "voynich_all": voy,
    }
    for se in ("herbal", "biological", "stars", "text_only", "pharmaceutical"):
        sets[f"section_{se}"] = (lambda s: lambda r: voy(r) and r["se"] == s)(se)
    for s in HAND_SETS + ["lat15_print_mazarine_inc59", "lat15_print_mazarine_inc59_deg"]:
        sets[f"ctl_{s}"] = (lambda s: lambda r: r["set"] == s)(s)
    sets["ctl_handwritten_pooled"] = lambda r: r["set"] in HAND_SETS
    res = {"sets": {}}
    for name, cond in sets.items():
        js, ls = sel(cond)
        res["sets"][name] = block(js, ls)
        a = res["sets"][name].get("all", {})
        print(name, dict(res["sets"][name]["n"]), "AUC all", a.get("auc_S_vs_N"),
              "anch", res["sets"][name].get("anchored", {}).get("auc_S_vs_N"), flush=True)
    # negative controls (G3)
    res["neg"] = {}
    for name in ("B23", "ctl_handwritten_pooled", "A1_manifest", "ctl_lat15_print_mazarine_inc59_deg"):
        js, _ = sel(sets[name])
        res["neg"][name] = X.neg_controls(js)
    # G4 mapping check
    b_man = [p for p, d in pages.items() if d["kind"] == "voynich" and d["source"] == "manifest" and d["cu"] == "B"]
    g4 = {p: pages[p]["map_check"] for p in sorted(b_man)}
    ok = sum(v["ok"] for v in g4.values())
    bad = sum(v["bad"] for v in g4.values())
    nh = [p for p in b_man if pages[p]["se"] != "herbal"]
    okn = sum(g4[p]["ok"] for p in nh)
    badn = sum(g4[p]["bad"] for p in nh)
    ctlmap = [d["map_check"] for d in pages.values() if d["kind"] != "voynich"]
    res["G4"] = {"per_page": g4, "agreement": ok / max(ok + bad, 1), "ok": ok, "bad": bad,
                 "nonherbal_agreement": okn / max(okn + badn, 1), "nonherbal_pages": nh,
                 "controls_agreement": sum(c["ok"] for c in ctlmap) / max(sum(c["ok"] + c["bad"] for c in ctlmap), 1)}
    # shift check report (round 46 request)
    sh = {}
    for p, d in pages.items():
        if d["kind"] == "voynich" and d["source"] == "manifest" and "shift" in d:
            s = {int(k): v[0] for k, v in d["shift"].items()}
            if 0 in s and s[0] > 0:
                b = min(s, key=s.get)
                sh[p] = {"best": b, "ratio_best_to_0": s[b] / s[0], "n": d["shift"]["0"][1], "hd": d["hd"], "se": d["se"]}
    res["shift_check"] = sh
    # gates and verdict
    S = res["sets"]
    hw = S["ctl_handwritten_pooled"]["all"]["auc_S_vs_N"]
    dp = S["ctl_lat15_print_mazarine_inc59_deg"]["all"]["auc_S_vs_N"]
    negs = res["neg"]
    g3 = all(abs(negs[k]["label_permuted"]["null_mean"] - 0.5) <= 0.03 and
             abs(negs[k]["fake_internal_boundaries"]["mean"] - 0.5) <= 0.03 for k in ("B23", "ctl_handwritten_pooled"))
    gates = {"G1_handwritten_auc>=0.80": hw >= 0.80, "G2_degraded_print_auc>=0.85": dp >= 0.85, "G3_negatives": g3,
             "G4_mapping>=0.80": res["G4"]["agreement"] >= 0.80}
    res["gates"] = gates

    def verdict(b, h2, h3):
        auc = b["all"]["auc_S_vs_N"]
        f1 = b["all"]["q4"]["onegly_ink_f1"]["mean"]
        D = b["gmm_blanks"]["ashman_d"]
        if auc < 0.75 or f1 < 0.55:
            return "falsified"
        part = [h for h, x in (("2", h2), ("3", h3)) if x["all"]["auc_S_vs_N"] < 0.75 or x["all"]["q4"]["onegly_ink_f1"]["mean"] < 0.55]
        if part:
            return f"partly falsified (hand {','.join(part)})"
        if auc >= 0.90 and D > 1.5:
            return "replicates (Gemini's expected effect)"
        return "replicates (graded)"
    v = verdict(S["B23"], S["B_hand2"], S["B_hand3"])
    res["verdict_rule_outcome"] = v
    res["verdict_prereg"] = v if all(gates.values()) else "inconclusive (instrument)"
    res["verdict_secondary_nonherbal_new"] = verdict(S["B23_new_nonherbal"], S["B_hand2"], S["B_hand3"])
    # Deviation D2 (post hoc): controls re-aligned with a printed serif font (Noto Serif) as start widths
    d2p = X.RES / "work" / "junctions_d2.json"
    if d2p.exists():
        J2 = json.loads(d2p.read_text())
        L2 = json.loads((X.RES / "work" / "lines_d2.json").read_text())
        lb2 = collections.defaultdict(list)
        for l in L2:
            lb2[l["page"]].append(l)
        res["d2_controls"] = {}
        for name in HAND_SETS + ["lat15_print_mazarine_inc59", "lat15_print_mazarine_inc59_deg", "handwritten_pooled"]:
            js = [r for r in J2 if (r["set"] in HAND_SETS if name == "handwritten_pooled" else r["set"] == name)]
            pg = {r["page"] for r in js}
            res["d2_controls"][name] = block(js, [l for p in pg for l in lb2[p]])
        js = [r for r in J2 if r["set"] in HAND_SETS]
        res["d2_neg_handwritten"] = X.neg_controls(js)
        d2 = res["d2_controls"]
        res["gates_d2"] = dict(gates, **{"G1_handwritten_auc>=0.80": d2["handwritten_pooled"]["all"]["auc_S_vs_N"] >= 0.80,
                                       "G2_degraded_print_auc>=0.85": d2["lat15_print_mazarine_inc59_deg"]["all"]["auc_S_vs_N"] >= 0.85})
    X.jdump(res, X.RES / "t1.json")
    print("gates", gates, "verdict", res["verdict_prereg"], "| rule outcome", v, flush=True)


if __name__ == "__main__":
    main()
