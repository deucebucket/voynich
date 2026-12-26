#!/usr/bin/env python3
"""Review 3 spot check, round 81, on a slice: every third of the 1,241 aligned lines (aligner re-trained on
the slice, spaces removed), anchored and all-measured AUC of the ink gap for transcribed space vs word-internal,
after final-class and other glyphs, and AUC_FS."""
import os, sys, pathlib, importlib.util
os.environ["OMP_NUM_THREADS"] = "1"
BASE = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("r81", BASE / "scripts81" / "811_ink_gaps.py")
R = importlib.util.module_from_spec(spec); sys.modules["r81"] = R; spec.loader.exec_module(R)
F, _ = R.final_class()
lines, st = R.voynich_lines()
sub = lines[::3]
m = R.train_m2m([([c for c, _ in l["pieces"]], l["units"]) for l in sub])
labels, _ = m.class_labels()
recs = [r for r in R.build_junctions(sub, m, labels) if r["lab"] != "D"]
for name, rs in (("all measured", recs), ("anchored", [r for r in recs if r["anch"]])):
    q = R.q2_block(rs, F)
    print("%-13s n %5d  AUC S/N %.3f  after F %.3f  after other %.3f  AUC_FS %.3f  medians S %.2f U %.2f N %.2f" % (
        name, len(rs), q["auc_S_vs_N"], q["auc_S_vs_N_after_F"], q["auc_S_vs_N_after_nonF"], q["auc_FS"],
        q["median"]["S"], q["median"]["U"] or float("nan"), q["median"]["N"]))
