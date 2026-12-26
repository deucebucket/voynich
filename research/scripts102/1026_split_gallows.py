#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 102 addendum (exploratory, dated 2026-11-22): what sits between and under the legs of the split,
stretched bench gallows (round 35 G1a @132/@216 left half, G1b @133/@196 right half).

Owner: [project hypothesis, see Research Questions in the ledger]

python3 scripts102/1026_split_gallows.py  -> results102/split_gallows.json, results102/split_gallows.png,
                                             results102/split_gallows/<locus>_{span,interior}.png
Boxes: results35/locations.json (page-image pixels of the Yale source images).  Structural only.
"""
import collections
import json
import pickle
import random
import sys

import numpy as np
import cv2
from PIL import Image

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib102 as K  # noqa: E402
import lib10 as L  # noqa: E402
import importlib

A = importlib.import_module("1022_partA_clusters")
Image.MAX_IMAGE_PIXELS = None
OUTD = K.RES / "split_gallows"
LEFT, RIGHT = ("@132", "@216"), ("@133", "@196")
REF = ["s", "r", "o", "e", "d", "l", "y", "a", "i", "n", "q", "k", "t"]


def img_dir():
    for root in (K.BASE, K.MAIN):
        p = root / "library/manuscripts/voynich/source"
        if p.exists():
            return p


def pairs():
    Lc = json.loads(K.first_existing("results35/locations.json").read_text())
    occ = {o["id"]: o for o in json.loads(K.first_existing("results35/occurrences.json").read_text())["occurrences"]}
    by = collections.defaultdict(dict)
    for k, r in Lc.items():
        o = occ.get(k)
        if not o or r["conf"] == "none":
            continue
        if o["code"] in LEFT:
            by[o["locus"]]["L"] = (k, o, r)
        elif o["code"] in RIGHT:
            by[o["locus"]]["R"] = (k, o, r)
    return {loc: v for loc, v in sorted(by.items())}


def dark(gray):
    g = gray.astype(np.float32)
    bg = cv2.GaussianBlur(g, (0, 0), 25)
    d = np.clip((bg - g) / np.maximum(bg, 1), 0, 1)
    return d


def components(d, thr=0.18, min_area=30):
    b = (d > thr).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(b, 8)
    out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a >= min_area:
            out.append(dict(x=int(x), y=int(y), w=int(w), h=int(h), area=int(a), mask=(lab[y:y + h, x:x + w] == i)))
    return out


def ref_embeddings():
    meta = json.loads((K.RES / "work" / "partA_meta.json").read_text())
    z = np.load(K.RES / "work" / "partA_feats.npz")
    y = np.array([m["eva"] for m in meta])
    emb = {a: z["img"][y == a] for a in REF if (y == a).any()}
    # height ratios of ordinary s / r to o on the same page (canvas = x-height 48)
    hs = collections.defaultdict(list)
    for name in ("s", "r", "o"):
        for pk, m, fl in pickle.load(open(A.CROPS / f"{name}.pkl", "rb")):
            a, _ = pk
            ys = np.nonzero((a > 0.35 * 255).any(1))[0]
            if len(ys):
                hs[(name, m["page"])].append(ys.max() - ys.min() + 1)
    ratios = {"s": [], "r": []}
    for (name, pg), v in hs.items():
        if name in ratios and hs.get(("o", pg)):
            om = np.median(hs[("o", pg)])
            ratios[name] += [h / om for h in v]
    return emb, ratios


def embed_mask(mask):
    c = np.zeros((mask.shape[0] + 4, mask.shape[1] + 4), np.float32)
    c[2:-2, 2:-2] = mask
    e = A.embed(c)
    return (e / (np.linalg.norm(e) + 1e-6)).ravel()


def nearest(emb, v, k=5):
    out = {}
    for a, M in emb.items():
        d = np.sqrt(np.maximum(((M - v) ** 2).sum(1), 0))
        out[a] = float(np.sort(d)[:k].mean())
    return sorted(out.items(), key=lambda kv: kv[1])


def text_null(spans, n_draw=10000, seed=K.SEED):
    """Spans of the same unit length starting right after the first unit of paragraph-first lines:
    how many of the 10 contain an s or r?"""
    toks = L.load_corpus("voynich_running", version="10b")
    pfl = K.para_first_lines(toks)
    lines = collections.defaultdict(list)
    for t in toks:
        if t["ln"] in pfl:
            lines[t["ln"]].extend(K.carve(t["w"], K.B0_MULTI))
    seqs = [v for v in lines.values() if len(v) > 12]
    rng = random.Random(seed)
    real = sum(any(u in ("s", "r") for u in s) for s in spans)
    vals = []
    for _ in range(n_draw):
        c = 0
        for s in spans:
            q = rng.choice(seqs)
            c += any(u in ("s", "r") for u in q[1:1 + len(s)]) if len(s) else 0
        vals.append(c)
    vals = np.array(vals)
    return dict(real=int(real), null_mean=float(vals.mean()), null_sd=float(vals.std()),
                p_ge=float((1 + (vals >= real).sum()) / (n_draw + 1)), n_draw=n_draw)


def interior_units(zl_line):
    """ZL text between the {c@132;h}/{c@216;h} and {c@133;h}/{c@196;h} groups."""
    import re
    s = zl_line
    m1 = re.search(r"\{c@(132|216);h?\}", s)
    m2 = re.search(r"\{[ci]@(133|196);h\}", s)
    if not m1 or not m2:
        return None
    mid = re.sub(r"<[^>]*>|\[[^\]]*\]", "", s[m1.end():m2.start()])
    return mid


def main():
    OUTD.mkdir(parents=True, exist_ok=True)
    emb, ratios = ref_embeddings()
    P = pairs()
    src = img_dir()
    recs, spans_text = [], []
    for loc, v in P.items():
        rec = dict(locus=loc)
        o = (v.get("L") or v.get("R"))[1]
        rec["zl_line"] = o["zl_line"]
        rec["rf_line"] = o.get("rf_line")
        rec["gc_line"] = o.get("gc_line")
        if "L" in v and "R" in v:
            (kl, ol, rl), (kr, orr, rr) = v["L"], v["R"]
            mid = interior_units(ol["zl_line"])
            rec["zl_between"] = mid
            units = K.carve(mid.replace(".", "").replace(",", ""), K.B0_MULTI) if mid is not None else []
            rec["zl_between_units"] = units
            spans_text.append(units)
            im = np.array(Image.open(src / rl["img"]).convert("L"))
            x0l, y0l, x1l, y1l = rl["box"]
            x0r, y0r, x1r, y1r = rr["box"]
            h = max(y1l - y0l, y1r - y0r)
            X0, X1 = max(0, x0l - 30), min(im.shape[1], x1r + 30)
            hh = min(h, 60)                      # tall boxes (stems inside the box): less extra headroom
            Y0, Y1 = max(0, min(y0l, y0r) - 4 * hh), min(im.shape[0], max(y1l, y1r) + hh)
            span = im[Y0:Y1, X0:X1]
            Image.fromarray(span).save(OUTD / f"{loc}_span.png")
            ix0, ix1 = x1l - 5, x0r + 5
            iy0, iy1 = max(0, min(y0l, y0r) - int(1.5 * h)), min(im.shape[0], max(y1l, y1r) + int(0.5 * h))
            rec["boxes"] = dict(left=rl["box"], right=rr["box"], img=rl["img"], conf=[rl["conf"], rr["conf"]])
            if ix1 - ix0 > 8:
                inter = im[iy0:iy1, ix0:ix1]
                Image.fromarray(inter).save(OUTD / f"{loc}_interior.png")
                d = dark(im[max(0, iy0 - 200):iy1 + 200, max(0, ix0 - 200):ix1 + 200])
                d = d[iy0 - max(0, iy0 - 200):iy0 - max(0, iy0 - 200) + (iy1 - iy0),
                      ix0 - max(0, ix0 - 200):ix0 - max(0, ix0 - 200) + (ix1 - ix0)]
                comps = components(d)
                hs = [c["h"] for c in comps]
                ref_h = float(np.median([c["h"] for c in comps if c["h"] < 1.5 * np.median(hs)])) if comps else None
                cl = []
                for c in sorted(comps, key=lambda c: c["x"]):
                    nn = nearest(emb, embed_mask(c["mask"]))
                    cl.append(dict(x=c["x"], w=c["w"], h=c["h"], h_ratio=c["h"] / ref_h if ref_h else None,
                                   nearest=nn[:3]))
                rec["interior_components"] = cl
        else:
            rec["one_half_only"] = True
        recs.append(rec)
    # tall 2-shape: interior component nearest s or r, with height ratio vs ordinary s/r ratio distribution
    allr = np.array(ratios["s"] + ratios["r"])
    tall = []
    for r in recs:
        for c in r.get("interior_components", []):
            if c["nearest"][0][0] in ("s", "r") and c["h_ratio"]:
                c["pct_vs_ordinary_sr"] = float((allr < c["h_ratio"]).mean())
                tall.append(dict(locus=r["locus"], **{k: c[k] for k in ("h_ratio", "pct_vs_ordinary_sr")},
                                 nearest=c["nearest"][0]))
    res = dict(note="exploratory, dated 2026-11-22; structural only", n_loci=len(recs),
               n_both_halves=sum("boxes" in r for r in recs), loci=recs,
               text_rate=text_null(spans_text), sr_like_interior_components=tall,
               ordinary_sr_height_ratio=dict(median=float(np.median(allr)), p90=float(np.percentile(allr, 90)),
                                             n=int(len(allr))))
    K.dump(K.RES / "split_gallows.json", res)
    # contact sheet
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    both = [r for r in recs if "boxes" in r]
    fig, axes = plt.subplots((len(both) + 1) // 2, 2, figsize=(14, 2.6 * ((len(both) + 1) // 2)))
    for ax in np.atleast_1d(axes).ravel():
        ax.axis("off")
    for ax, r in zip(np.atleast_1d(axes).ravel(), both):
        ax.imshow(np.array(Image.open(OUTD / f"{r['locus']}_span.png")), cmap="gray")
        ax.axis("off")
        ax.set_title(f"{r['locus']}  ZL between halves: '{r['zl_between']}'", fontsize=8)
    fig.suptitle("Round 102 addendum: split bench gallows (legs + interior), page-image crops. Structural only.",
                 fontsize=9)
    plt.tight_layout(rect=(0, 0, 1, 0.98))
    fig.savefig(K.RES / "split_gallows.png", dpi=100)
    print(json.dumps(res["text_rate"]), len(tall), tall)


if __name__ == "__main__":
    main()
