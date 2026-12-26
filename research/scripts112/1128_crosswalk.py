#!/usr/bin/env python3
"""Round 112: crosswalk from the font's round-22 aligned records to round-112 instances.

Reads results95/work/recs.pkl (round 22's aligned records, as font v3 uses them; from DATA_ROOT) and
data112/glyph_instances.jsonl.gz; for each record, the best-overlapping instance on the same line (IoU of the
round-22 box with box_frame, same frame).  -> data112/r22_crosswalk.json  {records: [{page, line, box, unit, id,
iou, primary, clean}]}.  Usage rule for the font: clean and iou >= 0.3; unmatched = not clean.
"""
import collections
import json
import pickle
import sys

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib112 as L  # noqa: E402


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    i = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u > 0 else 0.0


def main():
    # recs.pkl is a local intermediate written by this project's own scripts95/951_masters.py (not downloaded data)
    src = sys.argv[sys.argv.index("--recs") + 1] if "--recs" in sys.argv else L.DATA_ROOT / "results95" / "work" / "recs.pkl"
    recs = pickle.load(open(src, "rb"))
    by_line = collections.defaultdict(list)
    for r in L.read_jsonl_gz(L.DATA / "glyph_instances.jsonl.gz"):
        by_line[r["line"]].append(r)
    out, n_match, n_clean = [], 0, 0
    for r in recs:
        line = r.get("line")
        box = [float(v) for v in r["box"]]
        cand = by_line.get(line, [])
        best, bi = None, 0.0
        for c in cand:
            v = iou(c["box_frame"], box)
            if v > bi:
                best, bi = c, v
        d = dict(page=r["page"], line=line, box=[int(v) for v in r["box"]], unit=r.get("unit"))
        if best is not None:
            d.update(id=best["id"], eva=best["eva"], iou=round(bi, 3), primary=best["primary"], clean=bool(best["clean"]))
            n_match += bi >= 0.3
            n_clean += bi >= 0.3 and best["clean"]
        else:
            d.update(id=None, iou=0.0, primary=None, clean=False)
        out.append(d)
    L.dump(L.DATA / "r22_crosswalk.json", dict(
        note="round-22 aligned records -> round-112 instances (same line, best IoU in the round-17 frame). "
             "Use a crop only if clean and iou >= 0.3; unmatched = not clean.",
        n=len(out), n_iou_ge_0_3=n_match, n_clean_and_iou_ge_0_3=n_clean, records=out), indent=None)
    print(len(out), "records;", n_match, "matched (IoU >= 0.3);", n_clean, "clean and matched")


if __name__ == "__main__":
    main()
