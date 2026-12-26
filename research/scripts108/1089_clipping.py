#!/usr/bin/env python3
"""O4 clipping fraction (prereg): share of lines whose crop cuts ink at either end (ink in the text band in
the crop's outermost 0.1p and in the 1p strip just outside), for round 46's published crops (test lines),
round 46's rule at the map row, and the v2 crops.  Writes results108/clipping108.json."""
import json

import common108 as C


def frac(rows, key):
    rows = [r for r in rows if r.get(key) is not None]
    n = len(rows)
    a = sum(1 for r in rows if any(r[key]))
    return dict(n=n, clipped=a, share=a / max(1, n), left=sum(r[key][0] for r in rows) / max(1, n),
                right=sum(r[key][1] for r in rows) / max(1, n))


def main():
    L = json.loads((C.RESULTS / "lines108.json").read_text())["lines"]
    test = [r for r in L if r["split"] == "test"]
    mapped = [r for r in L if r["src"] == "map"]
    out = dict(test=dict(published_r46=frac(test, "clip_pub46"), r46_rule_at_map_row=frac(test, "clip_r46"),
                         v2=frac(test, "clip_v2")),
               all_mapped=dict(r46_rule_at_map_row=frac(mapped, "clip_r46"), v2=frac(mapped, "clip_v2")),
               note="the ink test cannot tell text from a drawing or paint edge next to the line, so a crop that "
                    "ends beside a drawing counts as clipped")
    C.dump(C.RESULTS / "clipping108.json", out)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
