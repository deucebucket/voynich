#!/usr/bin/env python3
"""Round 86 deviation D2 (post hoc, descriptive): is the gap closure only edge-glyph masking?
Round-70-style stripping applied identically to gap, matched within-line and break records:
  Sa: first unit of B's first word removed if in {y, s, d, t, o, sh} and the word has >= 2 units
      (y added to round 70's set because it is the largest after-gap excess in round 86)
  Sc: Sa plus last unit of A's last word removed if m/g (>= 2 units)
  Sd: A's second-to-last word vs B's second word (edge words dropped)
-> results86/stripped.json"""
import sys, time, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common86 as C  # noqa: E402

PFX = {"y", "s", "d", "t", "o", "sh"}
MRK = {"m", "g"}


def strip(recs, op):
    out = []
    for r in recs:
        A, B = list(r["A"]), list(r["B"])
        if op == "Sd":
            if len(A) < 2 or len(B) < 2:
                continue
            A, B = A[:-1], B[1:]
        else:
            if len(B[0]) >= 2 and B[0][0] in PFX:
                B[0] = B[0][1:]
            if op == "Sc" and len(A[-1]) >= 2 and A[-1][-1] in MRK:
                A[-1] = A[-1][:-1]
        if C.has_at(A[-1]) or C.has_at(B[0]):
            continue
        out.append(dict(r, A=tuple(A), B=tuple(B)))
    return out


def main():
    t0 = time.time()
    voy = C.K.with_par(C.K.voynich())
    gaps, _ = C.gap_map(voy)
    base = C.records(voy, gaps)
    out = {}
    for op in ("Sa", "Sc", "Sd"):
        recs = strip(base, op)
        eng = C.Engine(recs)
        gi = [i for i, r in enumerate(recs) if r["type"] == "gap"]
        row = {"gap": eng.test(gi, 2000, 8651)}
        for nm, fn in (("wl", C.match_wl), ("brk", C.match_brk)):
            zs = {m: [] for m in C.MEASURES}
            for d in range(10):
                sel = [x for x in fn(recs, gi, 8660 + d) if x is not None]
                rr = eng.test(sel, 500, 8670 + d, True)
                for m in C.MEASURES:
                    zs[m].append(rr[m]["z"])
            row[nm] = {m: {"z_mean": float(np.mean(zs[m])), "z_sd": float(np.std(zs[m]))} for m in C.MEASURES}
        row["D_wl"] = C.dtest(eng, list(zip(gi, C.match_wl(recs, gi, 8660))), 300, 40, 8680)
        out[op] = row
        print(op, {m: round(row["gap"][m]["z"], 1) for m in C.MEASURES},
              {m: round(row["wl"][m]["z_mean"], 1) for m in C.MEASURES},
              {m: round(row["brk"][m]["z_mean"], 1) for m in C.MEASURES},
              {m: round(row["D_wl"][m]["z"], 1) for m in C.MEASURES}, round(time.time() - t0), flush=True)
    C.jdump(out, C.RES / "stripped.json")


if __name__ == "__main__":
    main()
