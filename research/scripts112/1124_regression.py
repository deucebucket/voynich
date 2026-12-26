#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 112: the named regression items (prereg section 4).  -> results112/regression.json

Round-17 frame boxes are compared with the instance boxes in the map frame (the same frame on pages with a
round-17 darkness cache, which f43v and f54r have).  The matched instance is the one on the named line whose
box overlaps the given box most (IoU), else the nearest centre.
"""
import json
import sys

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib112 as L  # noqa: E402

ITEMS = [
    dict(name="f43v l10 f_flatbar (Owner's case)", page="f43v", line="f43v:10", box=[2445, 935, 2504, 1016], expect="intrusion",
         src="font v3 f_flatbar source (results95/font_v3/masters.json)"),
    dict(name="f43v l10 p (font agent)", page="f43v", line="f43v:10", box=[1769, 935, 1806, 985], expect="intrusion",
         src="font agent message, round-17 frame"),
    dict(name="f43v l10 paragraph t (font agent)", page="f43v", line="f43v:10", box=[835, 935, 845, 994], expect="intrusion",
         src="font agent message, round-17 frame"),
    dict(name="f43v l10 y (font agent, negative)", page="f43v", line="f43v:10", box=[1425, 975, 1450, 1013], expect="not intrusion",
         src="font agent message, round-17 frame"),
    dict(name="f54r @165 (line 11, the row round 17 missed)", page="f54r", line="f54r:11", eva="@165", expect="located",
         row_y=2794.5),
]


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    i = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u > 0 else 0.0


def main():
    recs = [r for r in L.read_jsonl_gz(L.DATA / "glyph_instances.jsonl.gz") if r["page"] in ("f43v", "f54r")]
    out = []
    for it in ITEMS:
        cand = [r for r in recs if r["line"] == it["line"]]
        res = dict(it)
        if "box" in it:
            b = it["box"]
            best = max(cand, key=lambda r: (iou(r["box_frame"], b),
                                            -abs((r["box_frame"][0] + r["box_frame"][2]) / 2 - (b[0] + b[2]) / 2)))
            over = [r for r in cand if iou(r["box_frame"], b) > 0]
            res["instance_ids"] = sorted({best["id"]} | {r["id"] for r in over})
            res["matched"] = dict(id=best["id"], eva=best["eva"], box_frame=best["box_frame"], iou=round(iou(best["box_frame"], b), 3),
                                  primary=best["primary"], labels=best["labels"], foreign_by=best["metrics"]["foreign_by"])
            res["overlapping"] = [dict(id=r["id"], eva=r["eva"], primary=r["primary"], labels=r["labels"],
                                       foreign_by=r["metrics"]["foreign_by"]) for r in over]
            ln = it["line"].split(":")[1]
            upper = str(int(ln) - 1)
            hits = [r for r in over + [best] if "INTRUSION" in r["labels"] and upper in r["metrics"]["foreign_by"]]
            notclean_upper = [r for r in over + [best] if not r["clean"] and r["metrics"]["foreign_by"].get(upper, 0) > 0]
            if it["expect"] == "intrusion":
                res["pass"] = bool(hits or notclean_upper)
            else:
                res["pass"] = "INTRUSION" not in best["labels"]
        else:
            m = [r for r in cand if r["eva"] == it["eva"]]
            res["instance_ids"] = [r["id"] for r in m]
            if m:
                r = m[0]
                yc = (r["box_frame"][1] + r["box_frame"][3]) / 2
                res["matched"] = dict(id=r["id"], box_frame=r["box_frame"], primary=r["primary"], labels=r["labels"],
                                      foreign_by=r["metrics"]["foreign_by"], own_len=r["metrics"]["own_len"])
                res["y_centre"] = round(yc, 1)
                res["pass"] = abs(yc - it["row_y"]) <= 0.5 * 72.0
                res["note"] = ("own ink = strokes owned by line 11 only (by construction); INTRUSION here would mean ink "
                               "owned by lines 10/12 inside its window, which is reported, not tuned")
            else:
                res["pass"] = False
        out.append(res)
    L.dump(L.RES / "regression.json", dict(items=out))
    for r in out:
        print(r["name"], "PASS" if r["pass"] else "FAIL", r.get("matched", {}).get("id"), r.get("matched", {}).get("primary"),
              r.get("matched", {}).get("labels"), r.get("matched", {}).get("foreign_by"))


if __name__ == "__main__":
    main()
