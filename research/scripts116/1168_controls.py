#!/usr/bin/env python3
"""Round 116 step 8: positive controls (prereg section 7).

P1 synthetic: 200 lines rendered from the font v3 masters (hand cycled 1,2,3,5): random EVA words from the ZL
   word list (data/eva_words.jsonl), glyph gaps U(-0.03, 0.25) p, word gaps U(0.3, 0.6) p, x-height 0.3 p,
   Gaussian blur and noise; run through the image-only path (a)+(c)+(d) with the frozen weights (no CTC, no strokes).
   Truth = each rendered glyph's ink extent and its type.  Expected boundary F1 >= 0.85, type accuracy >= 0.85.
P2 real word gaps: 300 random lines of non-dev pages (seed 116116): every own-ink gap >= 0.25 p inside the line's
   ink span must contain a segment boundary (no segment spans it).  Expected recall >= 0.95.
Output: results116/controls.json
"""
import gzip
import json
import random
import sys

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib116 as L  # noqa: E402
import seg116 as S  # noqa: E402
import score116 as SC  # noqa: E402
import cv2  # noqa: E402

UNITS = ["cth", "ckh", "cph", "cfh", "ch", "sh"]
KEY = {"ch": "lig_ch", "sh": "lig_sh", "cth": "lig_cth", "ckh": "lig_ckh", "cph": "lig_cph", "cfh": "lig_cfh"}


def tokenize(w):
    out, i = [], 0
    while i < len(w):
        for u in UNITS:
            if w.startswith(u, i):
                out.append(u); i += len(u)
                break
        else:
            out.append(w[i]); i += 1
    return out


def synth_line(words, hand, rng, p=60.0):
    """render a line strip (same geometry as lib116.ink_strip at RES_PX) and its truth."""
    k = S.PX_P / p
    H = int(round((L.STRIP[1] - L.STRIP[0]) * p * k))
    cy = 0.0
    base = int(round((0.15 - L.STRIP[0]) * p * k))
    xh = 0.3 * S.PX_P
    ppu = xh / 400.0
    svgs = L.template_svgs(hand)
    glyphs, x = [], 0.3 * S.PX_P
    rast = {}
    for wi, w in enumerate(words):
        if wi:
            x += rng.uniform(0.3, 0.6) * S.PX_P
        for ui, u in enumerate(tokenize(w)):
            key = KEY.get(u, u)
            if key not in svgs or key in S.PLACEHOLDER:
                continue
            if key not in rast:
                rast[key] = L.svg_raster(svgs[key], ppu)
            r = rast[key]
            if r is None:
                continue
            im, ux0, uy0 = r
            ys, xs = np.nonzero(im > 0.3)
            im = im[:, xs.min():xs.max() + 1]
            top = int(round(base + (uy0 - 2550) * ppu))
            if ui:
                x += rng.uniform(-0.03, 0.25) * S.PX_P
            glyphs.append((x, x + im.shape[1], u, im, top))
            x += im.shape[1]
    Wc = int(x + 0.3 * S.PX_P)
    img = np.zeros((H, Wc), np.float32)
    for x0, x1, u, im, top in glyphs:
        xi = int(round(x0))
        h, w = im.shape
        y0, y1 = max(0, top), min(H, top + h)
        if y1 > y0:
            img[y0:y1, xi:xi + w] = np.maximum(img[y0:y1, xi:xi + w], im[y0 - top:y1 - top, :w][:, :max(0, min(w, Wc - xi))])
    img = cv2.GaussianBlur(img, (0, 0), 0.8)
    img = np.clip(img + np.random.default_rng(rng.randrange(1 << 30)).normal(0, 0.05, img.shape), 0, 1).astype(np.float32)
    img[img < 0.35] = 0
    truth = [(g[0] / k, g[1] / k, g[2]) for g in glyphs]
    return img, truth, dict(p=p, cy=cy, theta=0.0, ty=0.0)


def p1(w):
    rng = random.Random(L.SEED)
    words = [json.loads(l)["word"] for l in open(L.BASE / "data" / "eva_words.jsonl")]
    words = [x for x in words if x.isalpha()]
    counts = []
    hands = ["1", "2", "3", "5"]
    Tm = {}
    for i in range(200):
        hand = hands[i % 4]
        if hand not in Tm:
            Tm[hand] = S.Templates(hand)
        ws = [rng.choice(words) for _ in range(rng.randint(3, 6))]
        img, truth, line = synth_line(ws, hand, rng)
        P = S.prepare(line, [], None, synth=(img, 0.0))
        tab = S.segment_table(P, Tm[hand])
        w2 = dict(w)
        out = S.run_dp(P, Tm[hand], *tab, w2, use_ctc=False)
        segs = [(S.to_frame_x(P, s["ia"]), S.to_frame_x(P, s["ib"] + 1), L.fold(s["type"])) for s in out]
        counts.append(SC.window_counts(segs, truth, line["p"]))
    s = SC.summarize(counts)
    return dict(lines=200, **s, pass_=bool(s["F1"] >= 0.85 and (s["type_acc"] or 0) >= 0.85))


def p2(w):
    seg_mod = __import__("1165_segment")
    lines = L.load_lines()
    meta = L.page_meta()
    rng = random.Random(L.SEED)
    pool = [(pg, r["id"].replace(".", ":")) for pg, rs in lines.items() if pg not in L.DEV_PAGES for r in rs]
    pick = rng.sample(pool, 300)
    need = {}
    for pg, lid in pick:
        need.setdefault(pg, set()).add(lid)
    n_gap = n_hit = 0
    for pg, lids in sorted(need.items()):
        sf = L.VAR / "seg" / f"{pg}.json.gz"
        segs = {x["line"]: x["segs"] for x in json.load(gzip.open(sf, "rt"))} if sf.exists() else {}
        for ln, P, T, tab, trace in seg_mod.prepare_page(pg, lines[pg], meta, only=lids):
            if P is None:
                continue
            lid = ln["id"].replace(".", ":")
            cl = P["colink"]
            inked = np.nonzero(cl > 0)[0]
            if not len(inked):
                continue
            c, Wc = inked.min(), inked.max()
            while c < Wc:
                if cl[c] == 0:
                    d = c
                    while d + 1 < Wc and cl[d + 1] == 0:
                        d += 1
                    if (d - c + 1) >= 0.25 * S.PX_P:
                        n_gap += 1
                        g0, g1 = S.to_frame_x(P, c), S.to_frame_x(P, d + 1)
                        spans = any(s["x0"] < g0 and s["x1"] > g1 for s in segs.get(lid, []))
                        n_hit += 0 if spans else 1
                    c = d + 1
                else:
                    c += 1
    return dict(lines=300, gaps=n_gap, with_boundary=n_hit, recall=n_hit / max(1, n_gap),
                pass_=bool(n_hit / max(1, n_gap) >= 0.95))


def main():
    w = json.loads((L.RES / "frozen.json").read_text())["weights"]
    res = dict(P1=p1(w))
    L.log("1168_controls", f"P1 {res['P1']}")
    res["P2"] = p2(w)
    L.log("1168_controls", f"P2 {res['P2']}")
    L.dump(L.RES / "controls.json", res, indent=1)


if __name__ == "__main__":
    main()
