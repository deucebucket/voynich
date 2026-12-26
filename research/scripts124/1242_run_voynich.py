#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 124: Real Voynich evaluation for reading order around drawings (issue #372).

Preregistration: scripts124/PREREG124_SPLIT_LINE_ORDER.md
MUST only be run AFTER scripts124/1241_controls_pilot.py passes control gates.
Strictly structural, geometric, and statistical: no decipherment claims, no assigned meanings.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import collections
import importlib.util
import json
import pathlib
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
MAIN_REPO = main_root()
for sub in ("scripts10", "scripts51", "scripts80", "scripts82", "scripts86"):
    sys.path.insert(0, str(BASE / sub))

import lib10 as L  # noqa: E402
if not (BASE / "data10/corpora10b.json").exists():
    L.CORPORA_FILES["10b"] = str(MAIN_REPO / "data10/corpora10b.json")
    L.DATA = str(MAIN_REPO / "data10")

import common86 as C86  # noqa: E402

_spec = importlib.util.spec_from_file_location("pilot124", str(HERE / "1241_controls_pilot.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

RES = BASE / "results124"
RES.mkdir(exist_ok=True)


def split_first_unit(units, mode="dts"):
    if not units:
        return "$"
    u0 = units[0]
    if mode == "dts" and u0 in ("dch", "tch", "sch"):
        return u0[0]
    return u0


def after_gap_first_unit_table(toks, gaps):
    """Recompute Round 86's after-gap vs line-first (non-OP) vs mid-line first-unit table
    on gap pages BEFORE (10b unsplit) and AFTER splitting dch/tch/sch (per issue #372)."""
    lines = [ln for ln in C86.line_list(toks) if ln["lt"] == "paragraph"]
    gap_pages = {ln["pg"] for ln in lines if gaps.get(ln["ln"])}

    out = {}
    for split_mode in ("none", "dts"):
        c_gap_all = collections.Counter()
        c_gap_once = collections.Counter()
        c_lf = collections.Counter()
        c_mid = collections.Counter()

        for ln in lines:
            if ln["pg"] not in gap_pages:
                continue
            w = ln["words"]
            n = len(w)
            g = gaps.get(ln["ln"], set())
            # Line-first (non-paragraph-initial, matching Round 86 table!)
            if not ln["pi"] and n >= 1 and not C86.has_at(w[0]):
                c_lf[split_first_unit(w[0], split_mode)] += 1
            # Middle words & after-gap words
            for k in range(1, n):
                if C86.has_at(w[k - 1]) or C86.has_at(w[k]):
                    continue
                u1 = split_first_unit(w[k], split_mode)
                if k in g:
                    c_gap_all[u1] += 1
                    if len(g) == 1:
                        c_gap_once[u1] += 1
                else:
                    c_mid[u1] += 1

        # Also track raw dch/tch/sch counts specifically (before split)
        tot_ga = sum(c_gap_all.values())
        tot_go = sum(c_gap_once.values())
        tot_lf = sum(c_lf.values())
        tot_md = sum(c_mid.values())

        key_units = ["d", "t", "s", "y", "o", "sh", "ch", "qo", "k", "p", "f", "dch", "tch", "sch", "l", "a", "e", "c"]
        rows = []
        for u in key_units:
            if c_gap_all[u] + c_lf[u] + c_mid[u] == 0:
                continue
            rg = c_gap_all[u] / tot_ga if tot_ga else 0.0
            ro = c_gap_once[u] / tot_go if tot_go else 0.0
            rl = c_lf[u] / tot_lf if tot_lf else 0.0
            rm = c_mid[u] / tot_md if tot_md else 0.0
            rows.append({
                "unit": u,
                "gap_all_n": c_gap_all[u], "gap_all_rate": round(rg, 4),
                "gap_once_n": c_gap_once[u], "gap_once_rate": round(ro, 4),
                "line_first_n": c_lf[u], "line_first_rate": round(rl, 4),
                "mid_n": c_mid[u], "mid_rate": round(rm, 4),
                "gap_vs_mid_ratio": round(rg / rm, 3) if rm > 0 else None,
                "gap_vs_lf_ratio": round(rg / rl, 3) if rl > 0 else None,
            })
        out[split_mode] = {
            "totals": {"gap_all": tot_ga, "gap_once": tot_go, "line_first_non_op": tot_lf, "mid": tot_md},
            "rows": rows,
        }
    return out


def main():
    t0 = time.time()
    if not (RES / "controls_pilot124.json").exists():
        raise SystemExit("ERROR: Run scripts124/1241_controls_pilot.py BEFORE Voynich!")

    toks, gaps, lines, pages_data = P.extract_split_layout()
    voy_stop = P.build_stoplist_from_pages(pages_data, n_stop=10)

    print("=== Round 124: Real Voynich Split-Line Reading Order (primary, R=1,999) ===", flush=True)
    primary = P.evaluate_split_order(pages_data, stop=voy_stop, R_perm=1999, R_flip=10000, seed=124001)
    # Also evaluate strict same-paragraph consecutive pairs + SL restricted to consecutive-split lines
    samepar = P.evaluate_split_order(pages_data, stop=voy_stop, R_perm=1999, R_flip=10000, seed=124002,
                                     consec_key="consec_samepar", require_consec_for_sl=True)

    # Cell breakdown: Herbal A vs Herbal B vs Bio B
    cells = {}
    for cell_name in ("herbal|A", "herbal|B", "biological|B"):
        sub = [pd for pd in pages_data if pd["cell"] == cell_name]
        if len(sub) >= 3:
            cells[cell_name] = P.evaluate_split_order(sub, stop=voy_stop, R_perm=1999, R_flip=10000,
                                                      seed=P.seed_of("cell", cell_name))

    # Part 2: after-gap first-unit table with dch/tch/sch split
    after_gap_tbl = after_gap_first_unit_table(toks, gaps)

    for mname in ("comb", "ed1", "exact", "raw_comb"):
        m = primary["metrics"][mname]
        g = m["geometries"]
        c = m["contrasts"]
        print(f"[{mname}] verdict={m['verdict']} | "
              f"SL={g['SL']['ratio']:.4f} (z={g['SL']['z']:+.2f}, pH={g['SL']['p_holm']:.4f}) | "
              f"SS={g['SS']['ratio']:.4f} (z={g['SS']['z']:+.2f}, pH={g['SS']['p_holm']:.4f}; "
              f"SS_L={g['SS_L']['ratio']:.4f}, SS_R={g['SS_R']['ratio']:.4f}) | "
              f"CR={g['CR']['ratio']:.4f} (z={g['CR']['z']:+.2f}, pH={g['CR']['p_holm']:.4f}; "
              f"wrap={g['CR_wrap']['ratio']:.4f}, far={g['CR_far']['ratio']:.4f})", flush=True)
        print(f"   contrasts: SL-SS z={c['SL_vs_SS']['z']:+.2f} (p_SS>SL={c['SL_vs_SS']['p_b_gt_a']:.4f}) | "
              f"SS-CR z={c['SS_vs_CR']['z']:+.2f} (p_SS>CR={c['SS_vs_CR']['p_a_gt_b']:.4f}) | "
              f"SL-CR z={c['SL_vs_CR']['z']:+.2f} (p_SL>CR={c['SL_vs_CR']['p_a_gt_b']:.4f})", flush=True)

    print("\n=== Part 2: After-Gap First-Unit Table (dch/tch/sch split vs unsplit) ===", flush=True)
    for sm in ("none", "dts"):
        print(f"--- split_mode={sm} totals={after_gap_tbl[sm]['totals']} ---")
        for row in after_gap_tbl[sm]["rows"]:
            if row["unit"] in ("d", "t", "s", "y", "o", "sh", "ch", "qo", "dch", "tch", "sch"):
                print(f"  {row['unit']:4s}: gap={row['gap_all_rate']:.4f} ({row['gap_all_n']:3d}) | "
                      f"line_first={row['line_first_rate']:.4f} ({row['line_first_n']:3d}) | "
                      f"mid={row['mid_rate']:.4f} ({row['mid_n']:4d}) | gap/mid={row['gap_vs_mid_ratio']}")

    # Secondary diagnostic: pseudo-split unsplit paragraph lines at 62% (matching 5.24/(5.24+3.14))
    by_pg_u = collections.OrderedDict()
    for ln in lines:
        if not gaps.get(ln["ln"]) and len(ln["words"]) >= 6:
            by_pg_u.setdefault(ln["pg"], []).append(ln)
    pseudo_pages = []
    for pg, lns in by_pg_u.items():
        if len(lns) < 4:
            continue
        ents = []
        for i, ln in enumerate(lns):
            w = list(ln["words"])
            k = max(2, min(len(w) - 2, int(round(len(w) * 0.62))))
            ents.append({"ln": ln["ln"], "pg": pg, "par": ln["par"], "cell": ln["cell"],
                         "line_idx_in_pg": i, "L": w[:k], "R": w[k:]})
        consec = []
        for i in range(len(ents) - 1):
            n1 = int(ents[i]["ln"].split(":")[1])
            n2 = int(ents[i + 1]["ln"].split(":")[1])
            if n2 == n1 + 1:
                consec.append((i, i + 1))
        if consec:
            pseudo_pages.append({"pg": pg, "cell": ents[0]["cell"], "entries": ents,
                                 "consec_pairs": consec, "consec_samepar": consec, "blocks": []})
    unsplit_stop = P.build_stoplist_from_pages(pseudo_pages, n_stop=10)
    unsplit_baseline = P.evaluate_split_order(pseudo_pages, stop=unsplit_stop, R_perm=999, R_flip=5000, seed=124999)

    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "stop_words": ["".join(w) for w in sorted(voy_stop)],
        "primary": primary,
        "same_par_restricted": samepar,
        "cells": cells,
        "secondary_unsplit_baseline": unsplit_baseline,
        "after_gap_first_units": after_gap_tbl,
        "elapsed_sec": round(time.time() - t0, 2),
    }
    out_path = RES / "split_line_order124.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"Saved {out_path} in {out['elapsed_sec']}s", flush=True)


if __name__ == "__main__":
    main()
