#!/usr/bin/env python3
"""Round 106: collect the five test outputs into results106/verdict.json and results106/tables.md."""
import common106 as U
import json


def load(n):
    return json.load(open(U.RES / n))


def f(x, d=2):
    return "-" if x is None else (f"{x:+.{d}f}" if isinstance(x, float) else str(x))


def main():
    t1, t2, t3, t4, t4m, t5 = (load(n) for n in ("t1_reset.json", "t2_within_hand.json", "t3_wrapped_verse.json",
                                                 "t4_wrap.json", "t4_mapping_check.json", "t5_keys.json"))
    V = {"T1": {"gate": t1["gate"], "voynich_r82": t1["r82_quoted"]["voynich:full"], "verdict": t1["verdict"]},
         "T2": {"gate": t2["gate"], "cells": t2["cells"], "verdict": t2["verdict"]},
         "T3": {"gate": t3["gate"], "blind_under_both": t3["blind_under_both"], "verdict": t3["verdict"]},
         "T4": {"gate": t4["gate"], "voynich": {k: {x: v[x] for x in ("rho_w", "z", "p_one", "ci95", "n_pairs")}
                                              for k, v in t4["voynich"].items()},
                "mapping_check": {k: t4m[k]["rho_w"] for k in t4m if k.startswith("image")},
                "verdict": t4["verdict"]},
         "T5": {"gate": t5["gate"], "negative_range": t5["negative_range"], "voynich": t5["voynich_keyed_like"],
                "verdict": t5["verdict"]}}
    U.jdump(V, "verdict.json")
    L = ["# Round 106 tables", ""]
    L += ["## T1: R82 PARDROP instrument on new controls (ED1; LEX in last columns)", "",
          "| text | within z | across z | excess within | excess across | excess ratio | dz | PARDROP z | label | LEX ratio | LEX PARDROP z |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    rows = [(n, v["summary"]) for n, v in t1["texts"].items()] + [("R82: " + n, v) for n, v in t1["r82_quoted"].items()]
    for n, s in rows:
        e, lx = s["ED1"], s.get("LEX", {})
        L.append(f"| {n} | {f(e['within_z'],1)} | {f(e['across_z'],1)} | {f(e['excess_within'])} | {f(e['excess_across'])} | "
                 f"{f(e['excess_ratio'])} | {f(e['dz'],1)} | {f(e['pardrop_z'],1)} | {e['label']} | {f(lx.get('excess_ratio'))} | {f(lx.get('pardrop_z'),1)} |")
    L += ["", "## T2: component excess, page units, rarefied (200 permutations)", "",
          "| carving | pair | label | R | z IF | z C | E_IF | E_C | pages X/Y | tokens X/Y |", "|---|---|---|---|---|---|---|---|---|---|"]
    for carv, R in t2["results"].items():
        for n, r in R.items():
            if "js_IF" not in r:
                L.append(f"| {carv} | {n} | {r['label']} | | | | | | | |")
                continue
            L.append(f"| {carv} | {n} | {r['label']} | {('inf' if r['R'] is None else format(r['R'], '.2f'))} | {r['js_IF']['z']:+.1f} | {r['js_C']['z']:+.1f} | "
                     f"{r['js_IF']['excess']:.4f} | {r['js_C']['excess']:.4f} | {r['n_pages']['X']}/{r['n_pages']['Y']} | "
                     f"{r['n_tokens']['X']}/{r['n_tokens']['Y']} |")
        for n, v in t2["negatives"][carv].items():
            L.append(f"| {carv} | {n} (10 splits) | NONE {v['n_NONE']}/10 | | | | | | | |")
    L += ["", "## T3: R80 analyze under layouts (maxPer = largest periodic z)", "",
          "| text:layout | lines | class | maxPer | stat | label | RHY NM | RHY PER_2 | LEN NM |", "|---|---|---|---|---|---|---|---|---|"]
    for k, v in t3["results"].items():
        s = v["stats"]
        L.append(f"| {k} | {v['n_lines']} | {v['class']['class']} | {v['max_per_z']:+.1f} | {v['max_per_stat']} | {v['label']} | "
                 f"{s['RHY'].get('NM')} | {s['RHY'].get('PER_2')} | {s['LEN'].get('NM')} |")
    L += ["", "## T4: room on line n vs first-word length of line n+1", "",
          "| text | pairs | rho_w | z | p | 95% CI | next length by room third (least, mid, most) |", "|---|---|---|---|---|---|---|"]
    items = list(t4["controls"].items()) + [("Voynich " + k, v) for k, v in t4["voynich"].items()] + \
        [("Voynich " + k, t4m[k]) for k in t4m if k.startswith("image")]
    for n, v in items:
        L.append(f"| {n} | {v['n_pairs']} | {v['rho_w']:+.3f} | {v['z']:+.1f} | {v['p_one']:.4f} | [{v['ci95'][0]:+.3f}, {v['ci95'][1]:+.3f}] | "
                 + ", ".join(f"{x:.2f}" for x in v["mean_next_len_by_room_third"]) + " |")
    L += ["", f"Mapping check: {len(t4m['flagged'])} pages flagged by the +-1-line signature test: {', '.join(t4m['flagged'])}.", "",
          "## T5: ratio (z) per test; 200-seed nulls", "",
          "| corpus | T3b | ISO | BIF-S | BIF-B |", "|---|---|---|---|---|"]
    for n, r in t5["results"].items():
        L.append(f"| {n} | {r['R91']['T3b']['ratio']:.3f} ({r['R91']['T3b']['z']:+.1f}) | {r['R91']['ISO']['ratio']:.4f} ({r['R91']['ISO']['z']:+.1f}) | "
                 f"{r['BIF']['S']['ratio']:.2f} ({r['BIF']['S']['z']:+.0f}) | {r['BIF']['B']['ratio']:.2f} ({r['BIF']['B']['z']:+.0f}) |")
    L += ["", f"Negative range (Gemini negatives; BIF-S also two-text Latin): {t5['negative_range']}"]
    open(U.RES / "tables.md", "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
