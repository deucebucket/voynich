#!/usr/bin/env python3
"""Full-book second-opinion reading and the disagreement queue ("Check the reading").

    python3 scripts108/1088_book.py <reader>        (after: python3 scripts108/1083_read.py <reader> book)

1. results108/book_reading108.json: every mapped row of the book read by <reader> (greedy, no LM), each unit
   with its confidence and its box in page-image pixels and in page fractions (the v2 crop geometry
   inverted through the deskew frame).  Lines on pages used for training are flagged `seen_in_training`:
   only the other lines are an independent reading.
2. results108/disagreements108.json: ZL positions where the reading differs from ZL and from RF1b
   (folded), class a (ZL = RF1b) / b (ZL != RF1b), on pages with no training line; clean context = both ZL
   neighbours matched; ranked by the reading's confidence.  Candidates, not certified.
"""
import collections
import json
import math
import sys

import numpy as np
from PIL import Image

import common108 as C

LABEL = "Machine reading (round 108 OCR v2), not a transcription"


def frame_to_page(xp, yp, theta, ty):
    c, s = math.cos(theta), math.sin(theta)
    return xp * c - (yp - ty) * s, xp * s + (yp - ty) * c


class Geo:
    """input column of a v2 crop -> page pixel box."""

    def __init__(self, r, width_in):
        g = r["v2"]
        self.r = r
        self.c0, self.padw = g["c0"], g["padw"]
        self.wcrop = g["c1"] - g["c0"] + 2 * g["padw"]
        self.k = self.wcrop / width_in
        self.slope, self.icpt, self.top, self.bot = g["slope"], g["icpt"], g["top"], g["bot"]

    def box(self, col0, col1, wide=0.0):
        p = self.r["p"]
        xs = [self.c0 - self.padw + col0 * self.k - wide * p, self.c0 - self.padw + col1 * self.k + wide * p]
        pts = []
        for x in xs:
            yc = self.icpt + self.slope * x
            for y in (yc - self.top, yc + self.bot):
                pts.append(frame_to_page(x, y, self.r["theta"], self.r["ty"]))
        X, Y = [q[0] for q in pts], [q[1] for q in pts]
        return [min(X), min(Y), max(X), max(Y)]


def page_size(page, cache={}):
    if page not in cache:
        with Image.open(C.image_path(page)) as im:
            cache[page] = im.size
    return cache[page]


def frac(b, W, H):
    x0, y0, x1, y1 = max(0, b[0]), max(0, b[1]), min(W, b[2]), min(H, b[3])
    return dict(x=round(x0 / W, 5), y=round(y0 / H, 5), w=round(max(1, x1 - x0) / W, 5), h=round(max(1, y1 - y0) / H, 5))


def main():
    reader = sys.argv[1]
    d = json.loads((C.VAR / "read" / reader / "book.json").read_text())
    L = {r["name"]: r for r in json.loads((C.RESULTS / "lines108.json").read_text())["lines"]}
    train_pages = {r["page"] for r in L.values() if r["split"] == "train"}
    pages = collections.defaultdict(list)
    for l in d["lines"]:
        r = L[l["name"]]
        g = Geo(r, l["width"])
        W, Hh = page_size(r["page"])
        units = []
        for u in l["units"]:
            b = g.box(4 * u["s"], 4 * (u["e"] + 1))
            units.append(dict(u=C.unit_disp(u["u"]) if u["u"] != " " else " ", conf=u["conf"],
                              box=[round(v, 1) for v in b]))
        lb = g.box(0, l["width"])
        n = r["id"].split(".", 1)[1]
        pages[r["page"]].append(dict(
            id=r["id"], n=n, kind="zl_line" if r["src"] != "row" else "unmapped_row", status=r["status"],
            text="".join(C.unit_disp(u["u"]) if u["u"] != " " else "." for u in l["units"]),
            mean_conf=round(float(np.mean([u["conf"] for u in l["units"]])) if l["units"] else 0.0, 4),
            min_conf=round(min([u["conf"] for u in l["units"]], default=0.0), 4),
            units=units, box_px=[round(v, 1) for v in lb], box=frac(lb, W, Hh),
            seen_in_training=r["split"] == "train", page_has_training_lines=r["page"] in train_pages,
            zl=C.readable(r["zl"]).replace(" ", ".") if r.get("zl") else None,
            rf1b=C.readable(r["rf"]).replace(" ", ".") if r.get("rf") else None))
    for p in pages:
        pages[p].sort(key=lambda x: x["box_px"][1])
    C.dump(C.RESULTS / "book_reading108.json", dict(
        label=LABEL, reader=reader, decoding="greedy (no language model)",
        conf="per unit: maximum softmax probability over the unit's CTC frames",
        coords="box_px: page-image pixels [x0, y0, x1, y1] of library/manuscripts/voynich/source/<NNNN>-<page>.jpg; "
               "box: page fractions",
        independence="lines with seen_in_training = true were training lines of this model; only the others are "
                     "an independent reading",
        n_pages=len(pages), n_lines=sum(len(v) for v in pages.values()), pages=dict(sorted(pages.items()))))

    # ---------------- disagreement queue
    items = []
    for l in d["lines"]:
        r = L[l["name"]]
        if r["page"] in train_pages or not r.get("zl") or not r.get("rf") or r.get("zl_q"):
            continue
        hyp, zl, rf = l["hyp"], r["zl"], C.fold_rf(r["rf"])
        _, ops = C.levenshtein_ops(hyp, zl)
        _, ops_rf = C.levenshtein_ops(rf, zl)
        m = {}
        for op, a, b, ai, bi in ops:
            if bi is not None:
                m[bi] = (op, ai)
        mrf = {bi: (op, a) for op, a, b, ai, bi in ops_rf if bi is not None}
        g = Geo(r, l["width"])
        W, Hh = page_size(r["page"])
        words = zl.split(" ")
        starts, k = [], 0
        for w in words:
            starts.append(k); k += len(w) + 1
        for j, ch in enumerate(zl):
            if ch == " " or j not in m or m[j][0] != "S":
                continue
            ai = m[j][1]
            mu = hyp[ai]
            rfu = mrf.get(j, ("D", None))[1] if mrf.get(j, ("D",))[0] != "D" else None
            if mu == rfu:
                continue
            cls = "a" if rfu == ch else "b"
            clean = all(m.get(jj, ("D",))[0] == "=" for jj in (j - 1, j + 1) if 0 <= jj < len(zl))
            u = l["units"][ai]
            wi = max(i for i, s in enumerate(starts) if s <= j)
            b = g.box(4 * u["s"], 4 * (u["e"] + 1), wide=1.2)
            items.append(dict(line=r["id"], page=r["page"], j=j, zl=C.unit_disp(ch), rf1b=C.unit_disp(rfu) if rfu else None,
                              machine=C.unit_disp(mu), conf=u["conf"], cls=cls, clean_context=clean,
                              zl_word=C.readable(words[wi]), machine_line=C.readable(hyp).replace(" ", "."),
                              zl_line=C.readable(zl).replace(" ", "."),
                              glyph_box_px=[round(v, 1) for v in g.box(4 * u["s"], 4 * (u["e"] + 1))],
                              region=dict(page=r["page"], **frac(b, W, Hh))))
    items.sort(key=lambda x: (-x["clean_context"], -x["conf"]))
    C.dump(C.RESULTS / "disagreements108.json", dict(
        reader=reader, note="candidates, not certified: each is a machine error or a transcription question; only "
                            "a look at the image decides. Pages with any training line are excluded.",
        n=len(items), n_clean=sum(x["clean_context"] for x in items),
        by_class=dict(collections.Counter(x["cls"] for x in items)), items=items))
    print(len(pages), "pages", sum(len(v) for v in pages.values()), "lines;", len(items), "disagreements",
          sum(x["clean_context"] for x in items), "clean")


if __name__ == "__main__":
    main()
