#!/usr/bin/env python3
"""Round 25 glyph inventory and mode x unit compatibility matrix.
Writes results25/inventory.json and results25/compat_matrix.json (no battery numbers)."""
import json

import m25 as M


def main():
    inv = {}
    for b in ("voynich", "shuffled", "fake") + M.CONTROL_LANGS:
        singles, pooled, c = M.inventory(b)
        inv[b] = {"n_units": sum(c.values()), "singles": {g: c[g] for g in singles},
                  "pooled": {g: c[g] for g in pooled}, "pooled_total": sum(c[g] for g in pooled),
                  "targets": M.targets(b),
                  "affected_per_mode": {tg: {m: M.mute(b, tg, m)[1] for m in M.MODES} for tg in M.targets(b)}}
    inv["plant_levels"] = M.plant_levels()
    inv["exploratory"] = {"dy_da_merges": M.merge_count(), "pf_replaced_t_k": M.pf_counts()}
    json.dump(inv, open(M.R25 / "inventory.json", "w"), indent=1)

    U = ["U1", "U2", "U3", "U4"]
    modes = list(M.MODES) + ["X1_merge_dy_da", "X2_replace_p_t_f_k"]
    rule = {"M1": {"U1": "compatible", "U2": "compatible", "U3": "compatible", "U4": "compatible"},
            "M2": {"U1": "compatible", "U2": "compatible", "U3": "compatible", "U4": "compatible"},
            "M3": {"U1": "compatible", "U2": "not meaningful", "U3": "compatible", "U4": "compatible"},
            "M4": {"U1": "compatible", "U2": "not meaningful", "U3": "compatible", "U4": "compatible"},
            "X1_merge_dy_da": {"U1": "compatible", "U2": "compatible", "U3": "compatible", "U4": "compatible"},
            "X2_replace_p_t_f_k": {"U1": "compatible", "U2": "compatible", "U3": "compatible", "U4": "compatible"}}
    mat = {}
    for a in modes:
        mat[a] = {}
        for b in modes:
            mat[a][b] = "same" if a == b else ("exclusive" if a in M.MODES and b in M.MODES else "compatible")
        mat[a].update(rule[a])
    out = {"axes": {"M": modes, "U": U},
           "legend": {"compatible": "can run together", "exclusive": "same axis (one muting mode per run)",
                      "not meaningful": "with U2 every glyph is its own word: a word-internal or word-edge rule has no content",
                      "same": "the same choice"},
           "units_from_round23": {"U1": "EVA word", "U2": "glyph as word", "U3": "word parts", "U4": "uncertain spaces joined (alt carving)"},
           "matrix": mat,
           "run_in_round25": {"U1": modes, "U2": [], "U3": [], "U4": []},
           "note": "Round 25 runs every mode on U1 only. Round 23 (#158) passed no variant on its controls, so no "
                   "round-23 unit choice carries a certified frame score; U2-U4 are listed for completeness.",
           "see_also": "results23/compat_matrix.json"}
    json.dump(out, open(M.R25 / "compat_matrix.json", "w"), indent=1)
    print(json.dumps({b: {"targets": len(inv[b]["targets"]), "pooled_total": inv[b]["pooled_total"]} for b in inv if isinstance(inv[b], dict) and "targets" in inv[b]}))
    print(inv["plant_levels"], inv["exploratory"])


if __name__ == "__main__":
    main()
