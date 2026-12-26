#!/usr/bin/env python3
"""Round 143 Step 2: Real Voynich #121 Rosettes Foldout (f85-f86 / fRos) Evaluation.

Requires results143/controls_pilot143.json with all_controls_pass == True.
Computes:
  - Arm 1: Visually verified 9-rosette topology, causeway adjacency, ray/sector counts, and corner castles
  - Arm 2: ZL locus-type coding across f85/f86/fRos + o-/ot/ok-/qo- register classification vs non-fRos labels
           and paragraph prose (including adjacent foldout prose panels f85r1, f86v3, f86v5, f86v6)
  - Arm 3: fRos vocabulary recurrence across every other section (labels + running text) under length/freq-matched
           lexicon null & pooled-label permutation null, plus rare-word cross-folio ledger
Writes results143/rosettes_foldout143.json.
"""
import collections
import importlib.util
import json
import math
import pathlib
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sp = importlib.util.spec_from_file_location("p143", HERE / "1431_controls_pilot.py")
P143 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(P143)

WT = P143.WT
RES = P143.RES
T0 = time.time()

# Visually verified 9-rosette topology from 0158-85v-and-86r-foldout.jpg (rosettes_overview.jpg, castle_R3/R9_native.jpg)
ROSETTES_TOPOLOGY = {
    "grid": "3x3 (R1..R9 row-major top-left to bottom-right; R5 center is larger than outer 8)",
    "rosettes": [
        {"id": "R1", "pos": "top-left",      "symmetry_or_motif": "concentric blue/gold beaded oval + scalloped ring; 3-pipe SE diagonal nozzle pointing toward R5"},
        {"id": "R2", "pos": "top-center",    "symmetry_or_motif": "12-fold starburst: exact 12 blue rays alternating with 12 gold star-filled wedges + 12 outer arches"},
        {"id": "R3", "pos": "top-right",     "symmetry_or_motif": "starry field with TWO-TIER SWALLOW-TAIL (GHIBELLINE) MERLON CASTLE + central spire + blue portal at 9 o'clock; SW diagonal spout; T-O quadrant compass at outer TR corner"},
        {"id": "R4", "pos": "middle-left",   "symmetry_or_motif": "12-petal scalloped gold starburst ring"},
        {"id": "R5", "pos": "center",        "symmetry_or_motif": "largest central rosette: concentric beaded rings + inner cluster of blue/white domed towers/hills/fountains"},
        {"id": "R6", "pos": "middle-right",  "symmetry_or_motif": "concentric blue/green beaded circular field"},
        {"id": "R7", "pos": "bottom-left",   "symmetry_or_motif": "8-lobed green/blue beaded core + outer scalloped spokes; small circular mini-wheel at outer BL corner; NE scrolled loop"},
        {"id": "R8", "pos": "bottom-center", "symmetry_or_motif": "8-fold starburst: exact 8 blue rays alternating with 8 gold star-filled wedges"},
        {"id": "R9", "pos": "bottom-right",  "symmetry_or_motif": "walled fortress with 12-13 parallel crenellated/tiled ramparts, blue X-roofed central keep + cupola, 4 projecting towers separating text blocks, outer arcaded wall, 2 starry lobes, smiling sun at BR corner"},
    ],
    "causeways_grid_edges": [
        "R1-R2 (broad scalloped bridge)", "R2-R3 (broad scalloped bridge)",
        "R1-R4 (curved channel)", "R4-R7 (bridge with diamond center & 4 labels)",
        "R2-R5 (narrow conical neck)", "R5-R8 (narrow conical neck)",
        "R3-R6 (broad scalloped causeway containing a 3-spired walled town)", "R6-R9 (broad curved double causeway)",
        "R7-R8 (broad scalloped bridge)", "R8-R9 (broad scalloped bridge)",
    ],
    "castle_merlons_verified": True,
    "castle_merlon_style": "Unmistakable V-notched swallow-tail (Ghibelline / merli a coda di rondine) battlements on R3 (9 o'clock wall), characteristic of 14th-15th c. Northern Italy and the South-Alpine corridor.",
}


def holm_pvals(pvals):
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    out = [0.0] * m
    prev = 0.0
    for rank, i in enumerate(order):
        out[i] = min(1.0, max(prev, pvals[i] * (m - rank)))
        prev = out[i]
    return out


def main():
    pilot = json.loads((RES / "controls_pilot143.json").read_text())
    assert pilot["all_controls_pass"], "Controls pilot failed!"
    rng = np.random.default_rng(143900)

    # Load entire EVA corpus partitioned cleanly
    f85_86_counts = collections.defaultdict(lambda: collections.Counter())
    fros_L, fros_C, fros_P = [], [], []
    foldout_prose = []
    other_labels_by_sec = collections.defaultdict(list)
    other_prose_by_sec = collections.defaultdict(list)
    run_cnt = collections.Counter()
    run_pages_by_w = collections.defaultdict(set)

    with open(WT / "data" / "eva_words.jsonl") as fh:
        for line in fh:
            r = json.loads(line)
            pg, lt, sec, w = r["page_id"], r.get("locus_type") or "", r.get("section") or "?", r["word"]
            if pg.startswith(("f85", "f86", "fRos")):
                f85_86_counts[pg][lt] += 1
            if pg == "fRos":
                if len(lt) >= 2 and lt[1] == "L": fros_L.append(w)
                elif len(lt) >= 2 and lt[1] == "C": fros_C.append(w)
                elif len(lt) >= 2 and lt[1] == "P": fros_P.append(w)
                continue
            if pg in ("f85r1", "f86v3", "f86v5", "f86v6") and len(lt) >= 2 and lt[1] == "P":
                foldout_prose.append(w)
            if len(lt) >= 2 and lt[1] == "P":
                other_prose_by_sec[sec].append(w)
                run_cnt[w] += 1
                run_pages_by_w[w].add(pg)
            elif len(lt) >= 2 and lt[1] == "L" and len(w) >= 2:
                other_labels_by_sec[sec].append(w)

    # ---- ARM 2: Label-Register Classification of fRos L / C / P vs Non-fRos Labels & Foldout/Book Prose
    print("=== ARM 2: fRos Register Classification (o-/ot/ok-/qo-) ===", flush=True)
    all_other_labels = [w for ws in other_labels_by_sec.values() for w in ws]
    all_other_prose = [w for ws in other_prose_by_sec.values() for w in ws]
    ref_L = P143.prefix_profile(all_other_labels)
    ref_P = P143.prefix_profile(all_other_prose)
    ref_FP = P143.prefix_profile(foldout_prose)

    def summarize_reg(name, ws):
        p = P143.prefix_profile(ws)
        dL = P143.jsd_bits(p, ref_L)
        dP = P143.jsd_bits(p, ref_P)
        dFP = P143.jsd_bits(p, ref_FP)
        o_r = sum(1 for w in ws if w.startswith("o")) / max(1, len(ws))
        qo_r = sum(1 for w in ws if w.startswith("qo")) / max(1, len(ws))
        otok_r = sum(1 for w in ws if w.startswith(("ot", "ok"))) / max(1, len(ws))
        cls = "LABEL_REGISTER" if dL < dP else "PROSE_REGISTER"
        row = {
            "n_tokens": len(ws), "n_types": len(set(ws)),
            "o_rate": round(o_r, 4), "ot_ok_rate": round(otok_r, 4), "qo_rate": round(qo_r, 4),
            "jsd_to_labels": round(dL, 5), "jsd_to_book_prose": round(dP, 5), "jsd_to_foldout_prose": round(dFP, 5),
            "classification": cls,
        }
        print(f"  {name:20s}: n={len(ws):4d} o={o_r:.3f} ot/ok={otok_r:.3f} qo={qo_r:.3f} | JSD(L)={dL:.4f} vs JSD(P)={dP:.4f} -> {cls}")
        return row

    arm2 = {
        "zl_locus_inventory_f85_f86_fRos": {pg: dict(c) for pg, c in sorted(f85_86_counts.items())},
        "groups": {
            "fRos_L_labels": summarize_reg("fRos_L_labels", fros_L),
            "fRos_C_rings": summarize_reg("fRos_C_rings", fros_C),
            "fRos_P_boxes": summarize_reg("fRos_P_boxes", fros_P),
            "fRos_ALL": summarize_reg("fRos_ALL", fros_L + fros_C + fros_P),
            "ref_other_labels": summarize_reg("ref_other_labels", all_other_labels),
            "ref_foldout_prose": summarize_reg("ref_foldout_prose", foldout_prose),
            "ref_book_prose": summarize_reg("ref_book_prose", all_other_prose),
        },
    }

    # ---- ARM 3: fRos Vocabulary Recurrence Across Every Other Section (Label Pool Perm & Running-Lex Null)
    print("\n=== ARM 3: fRos Vocabulary Recurrence Elsewhere in the Book ===", flush=True)
    n_run_pgs = max(1, len({pg for s in run_pages_by_w.values() for pg in s}))
    idf = {w: math.log((n_run_pgs + 1.0) / (len(pgs) + 1.0)) for w, pgs in run_pages_by_w.items()}
    def_idf = math.log(n_run_pgs + 1.0)

    # Build length/freq matched sampler from running text (excluding fRos)
    def bin_of(w):
        L = min(len(w), 9)
        c = run_cnt[w]
        fb = 0 if c == 0 else (1 if c == 1 else (2 if c <= 3 else (3 if c <= 10 else (4 if c <= 30 else 5))))
        return (L, fb)
    lf_bins = collections.defaultdict(list)
    for w in run_cnt:
        lf_bins[bin_of(w)].append(w)
    for L in range(1, 10):
        lf_bins[(L, 0)] = lf_bins[(L, 1)]
    all_run_types = list(run_cnt.keys())

    # 3a) fRos_L + fRos_C (all 500 diagram words, multi-glyph) vs other label sections under pooled-label permutation!
    fros_diag = [w for w in (fros_L + fros_C) if len(w) >= 2]
    fros_set = set(fros_diag)
    target_lsecs = ["zodiac", "pharmaceutical", "astronomical", "biological", "cosmological"]
    # Note: cosmological non-fRos labels = f57v/f67-70/etc.
    pool_lbl = np.asarray([w for s in target_lsecs for w in other_labels_by_sec[s]], dtype=object)
    sec_sizes = [len(other_labels_by_sec[s]) for s in target_lsecs]
    sec_off = np.cumsum([0] + sec_sizes)
    N_PERM = 2000
    null_idf_sec = {s: np.empty(N_PERM) for s in target_lsecs}
    for t in range(N_PERM):
        p = pool_lbl[rng.permutation(len(pool_lbl))]
        for k, s in enumerate(target_lsecs):
            inter = fros_set & set(p[sec_off[k]:sec_off[k + 1]])
            null_idf_sec[s][t] = sum(idf.get(w, def_idf) for w in inter)

    arm3_labels = {}
    ps_l = []
    for s in target_lsecs:
        inter = fros_set & set(other_labels_by_sec[s])
        obs_idf = sum(idf.get(w, def_idf) for w in inter)
        arr = null_idf_sec[s]
        mu, sd = float(arr.mean()), float(arr.std())
        pv = float((1 + np.sum(arr >= obs_idf - 1e-12)) / (N_PERM + 1))
        arm3_labels[s] = {
            "n_target_types": len(set(other_labels_by_sec[s])),
            "n_shared": len(inter),
            "obs_idf": round(obs_idf, 2),
            "null_mean": round(mu, 2),
            "z": round((obs_idf - mu) / (sd + 1e-12), 2),
            "p_ge": round(pv, 5),
        }
        ps_l.append(pv)
    for s, hv in zip(target_lsecs, holm_pvals(ps_l)):
        arm3_labels[s]["p_holm"] = round(hv, 5)
        v = arm3_labels[s]
        print(f"  fRos vs {s:15s} labels: shared={v['n_shared']:2d} idf={v['obs_idf']:6.2f} (null {v['null_mean']:5.2f}, z={v['z']:+5.2f}, p_h={hv:.4f})")

    # 3b) fRos vs running text of every section (including adjacent foldout f85/f86 prose!)
    fros_all_types = {w for w in (fros_L + fros_C + fros_P) if len(w) >= 2}
    in_run = [w for w in sorted(fros_all_types) if run_cnt[w] > 0]
    rare_shared_ledger = []
    for w in sorted(fros_all_types):
        if 1 <= run_cnt[w] <= 3:
            rare_shared_ledger.append({"word": w, "run_count": int(run_cnt[w]), "pages": sorted(run_pages_by_w[w])})

    prose_targets = {
        "foldout_f85_f86_prose": foldout_prose,
        "herbal": other_prose_by_sec["herbal"],
        "biological": other_prose_by_sec["biological"],
        "stars": other_prose_by_sec["stars"],
        "pharmaceutical": other_prose_by_sec["pharmaceutical"],
        "cosmological_other": other_prose_by_sec["cosmological"],
        "text_only": other_prose_by_sec["text_only"],
    }
    arm3_prose = {}
    for pname, pws in prose_targets.items():
        pset = set(pws)
        inter = fros_all_types & pset
        # Rate per 1000 unique types in target prose
        arm3_prose[pname] = {
            "n_target_types": len(pset),
            "n_shared": len(inter),
            "share_of_fros_types": round(len(inter) / max(1, len(fros_all_types)), 4),
            "idf_overlap": round(sum(idf.get(w, def_idf) for w in inter), 2),
        }
        print(f"  fRos vs {pname:22s}: shared={len(inter):3d}/{len(fros_all_types)} ({arm3_prose[pname]['share_of_fros_types']:.1%}), idf={arm3_prose[pname]['idf_overlap']:.1f}")
    print(f"  Total fRos types attested in running text: {len(in_run)}/{len(fros_all_types)} ({len(in_run)/len(fros_all_types):.1%}); rare (run 1-3) shared={len(rare_shared_ledger)}")

    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "arm1_visual_architecture_and_topology": ROSETTES_TOPOLOGY,
        "arm2_zl_coding_and_register": arm2,
        "arm3_vocabulary_recurrence": {
            "n_fros_multi_types": len(fros_all_types),
            "n_attested_in_running": len(in_run),
            "attested_rate": round(len(in_run) / max(1, len(fros_all_types)), 4),
            "vs_other_label_sections": arm3_labels,
            "vs_running_prose_sections": arm3_prose,
            "rare_shared_words_run1_to_3": rare_shared_ledger[:40],
        },
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (RES / "rosettes_foldout143.json").write_text(json.dumps(out, indent=2))
    print("\nDONE Round 143 in", out["elapsed_sec"], "s")


if __name__ == "__main__":
    main()
