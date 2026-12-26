#!/usr/bin/env python3
"""Round 28 step 1: crops of every EVA gallows (k t p f cth ckh cph cfh) on the 90 mapped pages.

Inputs (not recomputed): results22/transcription_auto.json (image glyph boxes, full-resolution
deskewed page coordinates), results22/reference.json (corpus-10b units of the same lines),
results17/cache/dark/<page>.npz (the full-resolution deskewed darkness maps the boxes refer to),
corpus 10b (context: words, positions, paragraphs, hand).

The image and the transcription are put in correspondence by the round-22 many-to-many aligner
(tools/glyphs/align.py, trained on all mapped lines exactly as scripts22/223 does).  A reference
gallows gets a crop when the alignment gives it at least one image piece; the crop is the union box
of those pieces, re-cut from the darkness map at full resolution (no 56x56 down-scaling), plus a
margin.  If the image piece also carries a neighbouring unit (1:2 operation, e.g. "t ch"), the
crop includes that neighbour; that is recorded in `op`.

Writes results28/gallows_crops.npz (imgs: N x 96 x 96 uint8, height-normalised, plus raw boxes)
and results28/gallows_meta.json (one record per crop with context).
"""
import collections
import json
import pathlib
import sys

import numpy as np
import cv2

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "tools"))
sys.path.insert(0, str(BASE / "scripts10"))
from glyphs import align  # noqa: E402
import lib10 as L  # noqa: E402

R22, R17, OUT = BASE / "results22", BASE / "results17", BASE / "results28"
GALLOWS = ("k", "t", "p", "f", "cth", "ckh", "cph", "cfh")
S = 96          # output canvas


def written_tokens():
    """corpus 10b running tokens grouped by line, with written-symbol units (as round 22)."""
    split = {"qo": ["q", "o"], "pch": ["p", "ch"], "tch": ["t", "ch"], "fch": ["f", "ch"], "dch": ["d", "ch"], "sch": ["s", "ch"]}
    lines = collections.OrderedDict()
    for t in L.load_corpus("voynich_running", version="10b"):
        u = []
        for x in t["u"]:
            u += split.get(x, [x])
        lines.setdefault(t["ln"], []).append(dict(w=t["w"], u=u, hd=t["hd"], cu=t["cu"], se=t["se"], par=t["par"],
                                                   li=t["li"], lf=t["lf"], pg=t["pg"]))
    return lines


def main():
    tr = json.loads((R22 / "transcription_auto.json").read_text())
    refj = json.loads((R22 / "reference.json").read_text())
    auto = align.auto_lines(tr)
    ref = {tuple(k.split("|", 1)): v for k, v in refj["lines"].items()}
    boxes = {}
    for pg in tr["pages"]:
        for ln in pg["lines"]:
            boxes[(str(pg["page"]), str(ln["line"]))] = [g["box"] for w in ln["words"] for g in w["glyphs"]]
    keys = sorted(k for k in auto if k in ref and auto[k] and ref[k])
    m = align.M2M().train([(auto[k], ref[k]) for k in keys])
    toks = written_tokens()
    # first line of each paragraph
    par_first = {}
    for ln, ts in toks.items():
        for t in ts:
            par_first.setdefault(t["par"], ln)

    recs, imgs = [], []
    darks = {}
    for k in keys:
        page, lid = k
        a, b = align.flatten(auto[k]), align.flatten(ref[k])
        bx = boxes[k]
        # index maps: flat auto position -> glyph index in line; flat ref position -> (word, pos in word)
        ai, gi = {}, 0
        for i, s in enumerate(a):
            if s != align.SP:
                ai[i] = gi
                gi += 1
        rpos, wi, pi_ = {}, 0, 0
        for j, s in enumerate(b):
            if s == align.SP:
                wi, pi_ = wi + 1, 0
            else:
                rpos[j] = (wi, pi_)
                pi_ += 1
        words = ref[k]
        ts = toks.get(lid)
        if ts is None or len(ts) != len(words):
            continue
        i = j = 0
        for ca, ub in m.align(a, b):
            for t_, u in enumerate(ub):
                if u in GALLOWS and len(ca) > 0 and all(c != align.SP for c in ca):
                    gidx = [ai[i + q] for q in range(len(ca))]
                    bb = np.array([bx[g] for g in gidx])
                    box = [int(bb[:, 0].min()), int(bb[:, 1].min()), int(bb[:, 2].max()), int(bb[:, 3].max())]
                    w_, p_ = rpos[j + t_]
                    wu = words[w_]
                    tok = ts[w_]
                    recs.append(dict(page=page, line=lid, word_i=w_, pos=p_, unit=u, word="".join(wu), wlen=len(wu),
                                     prev=wu[p_ - 1] if p_ > 0 else "#", next=wu[p_ + 1] if p_ + 1 < len(wu) else "#",
                                     hand=tok["hd"], cu=tok["cu"], se=tok["se"], par=tok["par"],
                                     par_first_line=par_first.get(tok["par"]) == lid, line_initial_word=w_ == 0,
                                     line_final_word=w_ == len(words) - 1, n_words_line=len(words),
                                     op=f"{len(ca)}:{len(ub)}", op_units=list(ub), box=box))
            i += len(ca)
            j += len(ub)
    # crops
    for r in recs:
        if r["page"] not in darks:
            darks = {r["page"]: np.load(R17 / "cache" / "dark" / f"{r['page']}.npz")["d"]}
        d = darks[r["page"]]
        x0, y0, x1, y1 = r["box"]
        h = y1 - y0
        mg = int(0.12 * h) + 2
        X0, Y0, X1, Y1 = max(0, x0 - mg), max(0, y0 - mg), min(d.shape[1], x1 + mg), min(d.shape[0], y1 + mg)
        c = d[Y0:Y1, X0:X1]
        sc = (S - 4) / max(c.shape)
        c2 = cv2.resize(c, (max(1, int(round(c.shape[1] * sc))), max(1, int(round(c.shape[0] * sc)))), interpolation=cv2.INTER_AREA)
        can = np.zeros((S, S), np.uint8)
        oy, ox = (S - c2.shape[0]) // 2, (S - c2.shape[1]) // 2
        can[oy:oy + c2.shape[0], ox:ox + c2.shape[1]] = c2
        imgs.append(can)
        r["crop_box"] = [X0, Y0, X1, Y1]
        r["scale"] = sc
    for n, r in enumerate(recs):
        r["id"] = n
    OUT.mkdir(exist_ok=True)
    np.savez_compressed(OUT / "gallows_crops.npz", imgs=np.array(imgs, np.uint8))
    (OUT / "gallows_meta.json").write_text(json.dumps(dict(
        note="one record per reference gallows with at least one aligned image piece; see scripts28/281",
        n=len(recs), by_unit=dict(collections.Counter(r["unit"] for r in recs)),
        by_op=dict(collections.Counter(r["op"] for r in recs)), records=recs), indent=0))
    print(len(recs), collections.Counter(r["unit"] for r in recs), collections.Counter(r["op"] for r in recs))


if __name__ == "__main__":
    main()
