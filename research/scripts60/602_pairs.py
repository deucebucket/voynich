#!/usr/bin/env python3
"""Round 60: neighbour pairs under the single preregistered rule (PREREG60 section 1).
Writes results60/pairs.json with the objects (id, page, section, centre in page widths) and pairs at 0.10/0.20/0.30."""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "results60"; OUT.mkdir(exist_ok=True)
F76 = ("f76v_05", "f76v_06")

def selection():
    e = json.load(open(BASE / "data56/objects/index.json"))["entries"]
    return [x for x in e if x["type"] in ("held_object", "worn_item", "container") and x["subtype"] != "star"]

def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    i = ix * iy; u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u > 0 else 0

def same_holder(a, b):
    return bool(a["holder_bbox"] and b["holder_bbox"] and iou(a["holder_bbox"], b["holder_bbox"]) > 0.5)

def build(sel):
    W = {}
    objs = []
    for x in sel:
        if x["image"] not in W: W[x["image"]] = Image.open(BASE / x["image"]).size[0]
        b = x["bbox_px"]; w = W[x["image"]]
        objs.append(dict(id=x["id"], page=x["page"], section=x["section"], type=x["type"], subtype=x["subtype"],
                         cx=(b[0] + b[2]) / 2 / w, cy=(b[1] + b[3]) / 2 / w))
    return objs

def pairs_at(sel, objs, thr):
    byp = defaultdict(list)
    for i, o in enumerate(objs): byp[o["page"]].append(i)
    P = {}
    for p, L in byp.items():
        for i in L:
            best = None
            for j in L:
                if j == i or same_holder(sel[i], sel[j]): continue
                d = float(np.hypot(objs[i]["cx"] - objs[j]["cx"], objs[i]["cy"] - objs[j]["cy"]))
                if best is None or d < best[0]: best = (d, j)
            if best and best[0] <= thr:
                k = tuple(sorted((i, best[1])))
                P[k] = best[0]
    out = []
    for (i, j), d in sorted(P.items()):
        a, b = objs[i]["id"], objs[j]["id"]
        out.append(dict(a=a, b=b, dist=round(d, 4), page=objs[i]["page"], section=objs[i]["section"],
                        types=[objs[i]["type"], objs[j]["type"]], f76v=tuple(sorted((a, b))) == F76))
    return out

def main():
    sel = selection(); objs = build(sel)
    res = dict(rule="nearest other analysed object on the page, not the same holder (holder IoU>0.5), centre distance <= thr page widths",
               objects=objs, pairs={})
    for thr in (0.10, 0.20, 0.30):
        P = pairs_at(sel, objs, thr); res["pairs"]["%.2f" % thr] = P
        sec = defaultdict(int)
        for p in P: sec[p["section"]] += 1
        print(thr, len(P), dict(sec), "f76v in:", any(p["f76v"] for p in P))
    json.dump(res, open(OUT / "pairs.json", "w"), indent=1)

if __name__ == "__main__":
    main()
