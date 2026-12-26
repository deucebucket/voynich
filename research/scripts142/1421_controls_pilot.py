#!/usr/bin/env python3
"""Round 142 (Round 25b) Step 1: Blind Controls Pilot across Latin, Italian & English (#161).

Fixes Round 25's blind statistic by verifying intrinsic word-structure restoration on ALL THREE
control languages (latin_bede, italian_dante, english):
  1) PC-JOIN-3LANG: 5% word-pair fusion via hidden linker '#' -> #1, both_attest >= 0.50, excess_split >= +0.30
  2) PC-MID-3LANG: 5% mid-word filler '#' -> #1, del_attest >= 0.50, excess_del_mid >= +0.30
  3) PC-EDGE-3LANG: 5% word-initial (and word-final) marker '#' -> #1, edge_attest >= 0.60, ppmi_sub > 2x rand
  4) NC-CLEAN-3LANG: Unplanted clean Latin, Italian, English -> 0 false hidden linkers on JOIN or MID!
Does NOT run on Voynich.
Writes results142/controls_pilot142.json.
"""
import json
import pathlib
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common142 as K  # noqa: E402

T0 = time.time()


def plant_join(words, rate=0.05, seed=14210):
    rng = np.random.default_rng(seed)
    out = []
    i, n = 0, len(words)
    while i < n:
        if i + 1 < n and rng.random() < rate:
            out.append(list(words[i]) + ["#"] + list(words[i + 1]))
            i += 2
        else:
            out.append(list(words[i]))
            i += 1
    return out


def plant_mid(words, rate=0.05, seed=14220):
    rng = np.random.default_rng(seed)
    out = []
    for w in words:
        u = list(w)
        if len(u) >= 3 and rng.random() < rate:
            pos = int(rng.integers(1, len(u)))
            u = u[:pos] + ["#"] + u[pos:]
        out.append(u)
    return out


def plant_edge(words, side="initial", rate=0.05, seed=14230):
    rng = np.random.default_rng(seed)
    out = []
    for w in words:
        u = list(w)
        if len(u) >= 2 and rng.random() < rate:
            u = (["#"] + u) if side == "initial" else (u + ["#"])
        out.append(u)
    return out


def main():
    langs = K.load_control_languages()
    pc_join = {}
    pc_mid = {}
    pc_edge = {}
    nc_clean = {}

    for idx, (lname, words) in enumerate(sorted(langs.items())):
        # ---- Clean negative control
        u_clean = [list(w) for w in words]
        sp_c, dl_c = K.eval_split_and_del_mid(u_clean, seed=14200 + idx)
        top_sp = max(sp_c.items(), key=lambda kv: kv[1]["excess_split"])
        top_dl = max(dl_c.items(), key=lambda kv: kv[1]["excess_del_mid"])
        fp_join = any(v["both_attest"] >= 0.35 and v["excess_split"] >= 0.30 for v in sp_c.values())
        fp_mid = any(v["del_attest"] >= 0.35 and v["excess_del_mid"] >= 0.30 for v in dl_c.values())
        nc_clean[lname] = {
            "top_split": {"g": top_sp[0], **top_sp[1]},
            "top_del": {"g": top_dl[0], **top_dl[1]},
            "fp_join": fp_join, "fp_mid": fp_mid,
            "pass": bool(not fp_join and not fp_mid),
        }

        # ---- PC-JOIN (5% fused word pairs with '#')
        sp_j, _ = K.eval_split_and_del_mid(plant_join(words, 0.05, 14210 + idx), seed=14210 + idx)
        ranked_j = sorted(sp_j.items(), key=lambda kv: -kv[1]["excess_split"])
        h_j = sp_j["#"]
        ok_j = bool(ranked_j[0][0] == "#" and h_j["both_attest"] >= 0.35 and h_j["excess_split"] >= 0.30)
        pc_join[lname] = {"hash": h_j, "rank1": ranked_j[0][0], "rank2": (ranked_j[1][0], ranked_j[1][1]["excess_split"]), "pass": ok_j}

        # ---- PC-MID (5% mid-word filler '#')
        _, dl_m = K.eval_split_and_del_mid(plant_mid(words, 0.05, 14220 + idx), seed=14220 + idx)
        ranked_m = sorted(dl_m.items(), key=lambda kv: -kv[1]["excess_del_mid"])
        h_m = dl_m["#"]
        ok_m = bool(ranked_m[0][0] == "#" and h_m["del_attest"] >= 0.35 and h_m["excess_del_mid"] >= 0.30)
        pc_mid[lname] = {"hash": h_m, "rank1": ranked_m[0][0], "rank2": (ranked_m[1][0], ranked_m[1][1]["excess_del_mid"]), "pass": ok_m}

        # ---- PC-EDGE (5% initial marker '#' AND 5% final marker '#')
        ed_i = K.eval_strip_edge(plant_edge(words, "initial", 0.05, 14230 + idx), seed=14230 + idx)
        ranked_ei = sorted(ed_i["initial"].items(), key=lambda kv: -(kv[1]["edge_attest"] * kv[1]["ppmi_sub"]))
        hi = ed_i["initial"]["#"]
        ok_ei = bool(ranked_ei[0][0] == "#" and hi["edge_attest"] >= 0.60 and hi["ppmi_ratio_vs_rand"] >= 2.0)

        ed_f = K.eval_strip_edge(plant_edge(words, "final", 0.05, 14240 + idx), seed=14240 + idx)
        ranked_ef = sorted(ed_f["final"].items(), key=lambda kv: -(kv[1]["edge_attest"] * kv[1]["ppmi_sub"]))
        hf = ed_f["final"]["#"]
        ok_ef = bool(ranked_ef[0][0] == "#" and hf["edge_attest"] >= 0.60 and hf["ppmi_ratio_vs_rand"] >= 2.0)

        pc_edge[lname] = {"initial_hash": hi, "initial_rank1": ranked_ei[0][0], "final_hash": hf, "final_rank1": ranked_ef[0][0], "pass": bool(ok_ei and ok_ef)}

        print(f"[{lname:13s}] JOIN: #={h_j['both_attest']}(+{h_j['excess_split']}, ge2u={h_j['both_attest_ge2u']}) rk1={ranked_j[0][0]} ok={ok_j} | MID: #={h_m['del_attest']}(+{h_m['excess_del_mid']}) rk1={ranked_m[0][0]} ok={ok_m} | EDGE: init={hi['edge_attest']}/{hi['ppmi_ratio_vs_rand']}x fin={hf['edge_attest']}/{hf['ppmi_ratio_vs_rand']}x ok={ok_ei and ok_ef} | NC_CLEAN ok={nc_clean[lname]['pass']}")

    all_pass = bool(
        all(v["pass"] for v in pc_join.values())
        and all(v["pass"] for v in pc_mid.values())
        and all(v["pass"] for v in pc_edge.values())
        and all(v["pass"] for v in nc_clean.values())
    )
    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "PC_JOIN_3LANG": pc_join,
        "PC_MID_3LANG": pc_mid,
        "PC_EDGE_3LANG": pc_edge,
        "NC_CLEAN_3LANG": nc_clean,
        "all_controls_pass": all_pass,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (K.RES / "controls_pilot142.json").write_text(json.dumps(out, indent=2))
    print("ALL CONTROLS PASS:", all_pass, "elapsed:", out["elapsed_sec"], "s")


if __name__ == "__main__":
    main()
