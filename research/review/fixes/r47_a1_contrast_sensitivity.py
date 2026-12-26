#!/usr/bin/env python3
"""Review fix for round 47 Part A1 (review/REVIEW_37_68.md): the preregistered contrast is
mean gap(G) - mean gap(O), which leaves the -y lines (the class with the largest gap) out of
the comparison group. This prints the preregistered contrast next to G vs all other lines
(Y pooled with O), page edge and local edge, same within-page permutation null. Imports round
47's functions unchanged; writes nothing.

  python3 review/fixes/r47_a1_contrast_sensitivity.py
"""
import sys, pathlib, importlib.util
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE / "scripts47"))
import common47 as C47  # noqa: E402

spec = importlib.util.spec_from_file_location("lineend47", BASE / "scripts47" / "471_lineend.py")
LE = importlib.util.module_from_spec(spec)
spec.loader.exec_module(LE)


def main(n_perm=2000):
    voy = C47.C.voynich()
    rows = C47.line_table(voy)
    recs = [x for x in LE.image_lines(voy, rows) if x["indent"] <= 3.0]
    lab = np.array([x["cls"] for x in recs])
    lab2 = np.where(lab == "G", "G", "O")
    pages = [x["pg"] for x in recs]
    print(f"lines {len(recs)}, G {int((lab == 'G').sum())}")
    for key in ("gap", "gap_loc"):
        v = np.array([x[key] for x in recs])
        for name, labels, seed in (("prereg G - O (Y left out)", lab, 4711), ("G - all other lines", lab2, 4712)):
            r = C47.perm_within_page(lambda l_: LE.diff_mean(v, l_), labels, pages, n_perm, seed)
            print(f"{key:8s} {name:28s} obs {r['obs']:+.2f} null {r['null_mean']:+.2f} z {r['z']:+.2f} p {r['p_two_sided']:.3f}")


if __name__ == "__main__":
    main()
