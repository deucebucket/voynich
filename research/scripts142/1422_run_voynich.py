#!/usr/bin/env python3
"""Round 142 (Round 25b) Step 2: Real Voynich Mute-One-Symbol-at-a-Time Evaluation (#161).

Requires results142/controls_pilot142.json with all_controls_pass == True.
Tests EVERY Voynich glyph unit (atomic units including all 4 bench gallows + raw 1-char EVA sensitivity)
across all 3 preregistered muting modes:
  - Mode 1 (M_SPLIT): hidden word-separator / hyphen joining A + g + B
  - Mode 2 (M_DEL_MID): meaningless mid-word filler / silent hyphen pref + g + suf
  - Mode 3 (M_STRIP_EDGE): optional word-initial / word-final marker (edge_attest + PPMI substitutability)
Writes results142/symbol_muting142.json.
"""
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common142 as K  # noqa: E402
import common140 as K140  # noqa: E402

T0 = time.time()


def run_pass(label, unit_lists):
    sp, dl = K.eval_split_and_del_mid(unit_lists, min_interior=50, min_attest_freq=3, seed=14290)
    ed = K.eval_strip_edge(unit_lists, min_edge=50, min_attest_freq=3, seed=14291)

    top_sp = sorted(sp.items(), key=lambda kv: -kv[1]["excess_split"])
    top_dl = sorted(dl.items(), key=lambda kv: -kv[1]["excess_del_mid"])
    top_ei = sorted(ed["initial"].items(), key=lambda kv: -(kv[1]["edge_attest"] * kv[1]["ppmi_sub"]))
    top_ef = sorted(ed["final"].items(), key=lambda kv: -(kv[1]["edge_attest"] * kv[1]["ppmi_sub"]))

    hits_join = [g for g, v in top_sp if v["both_attest"] >= 0.35 and v["excess_split"] >= 0.30]
    hits_join_ge2u = [g for g, v in top_sp if v["both_attest_ge2u"] >= 0.35 and v["excess_split_ge2u"] >= 0.30]
    hits_mid = [g for g, v in top_dl if v["del_attest"] >= 0.35 and v["excess_del_mid"] >= 0.30]
    hits_edge_i = [g for g, v in top_ei if v["edge_attest"] >= 0.60 and v["ppmi_ratio_vs_rand"] >= 2.0]
    hits_edge_f = [g for g, v in top_ef if v["edge_attest"] >= 0.60 and v["ppmi_ratio_vs_rand"] >= 2.0]

    print(f"\n=== {label} ===")
    print("  M_SPLIT top-6 (hits_ge1u=" + str(hits_join) + ", hits_ge2u=" + str(hits_join_ge2u) + "):")
    for g, v in top_sp[:6]:
        print(f"    {g:5s}: n={v['n_interior']:5d} both_att={v['both_attest']:.4f} (+{v['excess_split']:.4f}) | ge2u={v['both_attest_ge2u']:.4f} (+{v['excess_split_ge2u']:.4f})")
    print("  M_DEL_MID top-6 (hits=" + str(hits_mid) + "):")
    for g, v in top_dl[:6]:
        print(f"    {g:5s}: n={v['n_interior']:5d} del_att={v['del_attest']:.4f} rand={v['rand_del_attest']:.4f} excess={v['excess_del_mid']:+.4f}")
    print(f"  M_STRIP_EDGE initial top-6 (rand_ppmi={ed['rand_ppmi_mean']}, hits={hits_edge_i}):")
    for g, v in top_ei[:6]:
        print(f"    {g:5s}: n={v['n_edge']:5d} att={v['edge_attest']:.4f} n_pairs={v['n_ppmi_pairs']:3d} ppmi={v['ppmi_sub']:.4f} ({v['ppmi_ratio_vs_rand']:.2f}x)")
    print(f"  M_STRIP_EDGE final top-6 (hits={hits_edge_f}):")
    for g, v in top_ef[:6]:
        print(f"    {g:5s}: n={v['n_edge']:5d} att={v['edge_attest']:.4f} n_pairs={v['n_ppmi_pairs']:3d} ppmi={v['ppmi_sub']:.4f} ({v['ppmi_ratio_vs_rand']:.2f}x)")

    return {
        "n_units_tested_split_del": len(sp),
        "hits_join_linker": hits_join,
        "hits_join_linker_ge2u": hits_join_ge2u,
        "hits_mid_filler": hits_mid,
        "hits_edge_initial_marker": hits_edge_i,
        "hits_edge_final_marker": hits_edge_f,
        "M_SPLIT": dict(top_sp),
        "M_DEL_MID": dict(top_dl),
        "M_STRIP_EDGE": ed,
    }


def main():
    pilot = json.loads((K.RES / "controls_pilot142.json").read_text())
    assert pilot["all_controls_pass"], "Controls pilot failed!"

    words = []
    with open(K.WT / "data" / "eva_words.jsonl") as fh:
        for line in fh:
            r = json.loads(line)
            lt = r.get("locus_type") or ""
            if len(lt) >= 2 and lt[1] == "P":
                words.append(r["word"])

    units_atomic = [K140.tokenize_voy_word(w, K140.VOY_MULTI_FULL) for w in words]
    units_raw1 = [list(w) for w in words]

    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "n_running_words": len(words),
        "atomic_units": run_pass("VOYNICH ATOMIC UNITS (cph/cfh/cth/ckh/ch/sh/qo)", units_atomic),
        "raw_eva_chars": run_pass("VOYNICH RAW 1-CHAR EVA SENSITIVITY", units_raw1),
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (K.RES / "symbol_muting142.json").write_text(json.dumps(out, indent=2))
    print("\nDONE Round 142 in", out["elapsed_sec"], "s")


if __name__ == "__main__":
    main()
