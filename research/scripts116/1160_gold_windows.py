#!/usr/bin/env python3
"""Round 116 step 0: draw the gold and dev windows and render their labelling sheets (prereg section 3).

Test gold: 72 windows of 4.0 pitches on non-dev pages (seed 116116), stratified by hand (1:18 2:18 3:18 5:12 4:3
none:3), round-robin over sections within a hand, and by focus glyph class (gallows, bench, loop, stem, round, rare;
12 each).  The window is centred on one round-112 instance of the focus class: round 112's position is used for
SAMPLING only; labellers see pixels only.
Dev: 16 windows on the round-112 dev pages, same rule (one labelling pass; used to tune the ensemble weights).

Sheets: var/round116/sheets/<set>/<wid>.jpg: clean deskewed copy above, numbered grid copy (every 0.1 p) below.
reference.png: font v3 (all hands) glyphs with EVA names.  Window table: results116/gold/windows.json.
"""
import collections
import json
import random
import sys

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib116 as L  # noqa: E402
import cv2  # noqa: E402

cv2.setNumThreads(2)
OUT = L.VAR / "sheets"
CLASSES = ["gallows", "bench", "loop", "stem", "round", "rare"]
CLS = {"k": "gallows", "t": "gallows", "p": "gallows", "f": "gallows",
       "ch": "bench", "sh": "bench", "cth": "bench", "ckh": "bench", "cph": "bench", "cfh": "bench",
       "o": "loop", "a": "loop", "d": "loop", "g": "loop", "q": "loop",
       "i": "stem", "l": "stem", "r": "stem", "n": "stem", "m": "stem",
       "e": "round", "c": "round", "s": "round", "y": "round"}
HAND_QUOTA = {"1": 18, "2": 18, "3": 18, "5": 12, "4": 3, "None": 3}
PX_PER_P = 340          # output px per pitch on the sheets
SHEET_BAND = (-0.95, 0.55)   # sheet rows, pitches relative to cy (deviation D1: was the -1.6..0.9 strip)


def render_sheet(img, ln, xl, path, wid):
    p, cy, th, ty = ln["p"], ln["cy"], ln["theta"], ln["ty"]
    y0, y1 = cy + SHEET_BAND[0] * p, cy + SHEET_BAND[1] * p
    sc = PX_PER_P / p
    crop = L.frame_crop(img, th, ty, xl - 0.15 * p, y0, xl + (L.WIN + 0.15) * p, y1, sc)
    h, w = crop.shape[:2]
    off = int(round(0.15 * p * sc))
    band = 46
    sheet = np.full((h * 2 + band * 3 + 50, w, 3), 255, np.uint8)
    sheet[50:50 + h] = crop
    gy = 50 + h + band * 2
    g = crop.copy()
    n = int(round(L.WIN / L.GRID))
    for i in range(n + 1):
        x = off + int(round(i * L.GRID * PX_PER_P))
        major = i % 5 == 0
        col = (0, 60, 220) if major else (230, 40, 40)
        ov = g.copy()
        cv2.line(ov, (x, 0), (x, h - 1), col, 2 if major else 1)
        g = cv2.addWeighted(ov, 0.75, g, 0.25, 0)
    sheet[gy:gy + h] = g
    # target-line markers (deviation D1): green arrows at the line centre on both copies
    yc = int(round((cy - y0) * sc))
    for top in (50, gy):
        for xa, d in ((2, 1), (w - 3, -1)):
            tri = np.array([[xa, top + yc - 14], [xa, top + yc + 14], [xa + d * 26, top + yc]], np.int32)
            cv2.fillPoly(sheet, [tri], (0, 170, 0))
    for i in range(n + 1):
        x = off + int(round(i * L.GRID * PX_PER_P))
        major = i % 5 == 0
        col = (0, 60, 220) if major else (200, 30, 30)
        txt = str(i)
        (tw, th_), _ = cv2.getTextSize(txt, cv2.FONT_HERSHEY_SIMPLEX, 0.62, 2 if major else 1)
        cv2.putText(sheet, txt, (x - tw // 2, gy - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.62, col, 2 if major else 1,
                    cv2.LINE_AA)
        cv2.putText(sheet, txt, (x - tw // 2, gy + h + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.62, col, 2 if major else 1,
                    cv2.LINE_AA)
        cv2.line(sheet, (x, gy - 8), (x, gy), col, 1)
    cv2.putText(sheet, f"window {wid}: label ONLY the line between the green arrows (top: clean; bottom: grid 0-{n})",
                (10, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2, cv2.LINE_AA)
    path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(path.with_suffix('.jpg')), cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])


def reference_panel(path):
    keys = ["a", "c", "d", "e", "g", "i", "l", "m", "n", "o", "q", "r", "s", "y", "k", "t", "p", "f",
            "lig_ch", "lig_sh", "lig_cth", "lig_ckh", "lig_cph", "lig_cfh", "plume", "x", "v", "j", "b", "h"]
    names = {"lig_ch": "ch", "lig_sh": "sh", "lig_cth": "cth", "lig_ckh": "ckh", "lig_cph": "cph", "lig_cfh": "cfh",
             "plume": "' (plume)"}
    svgs = L.template_svgs(None, keys)
    cells = []
    for k in keys:
        if k not in svgs:
            continue
        r = L.svg_raster(svgs[k], 0.2)
        if r is None:
            continue
        im = (255 - r[0] * 255).astype(np.uint8)
        cells.append((names.get(k, k), im))
    cw, chh = 230, 250
    cols = 10
    rows = (len(cells) + cols - 1) // cols
    P = np.full((rows * chh + 60, cols * cw), 255, np.uint8)
    cv2.putText(P, "Reference: font v3 glyphs, each with its EVA name directly below it (other shapes: 'other')",
                (10, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.9, 0, 2, cv2.LINE_AA)
    for i, (nm, im) in enumerate(cells):
        r, c = divmod(i, cols)
        s = min((cw - 30) / im.shape[1], 170 / im.shape[0])
        im2 = cv2.resize(im, (max(1, int(im.shape[1] * s)), max(1, int(im.shape[0] * s))), interpolation=cv2.INTER_AREA)
        y = 60 + r * chh + 5 + (170 - im2.shape[0])
        x = c * cw + (cw - im2.shape[1]) // 2
        P[y:y + im2.shape[0], x:x + im2.shape[1]] = np.minimum(P[y:y + im2.shape[0], x:x + im2.shape[1]], im2)
        (tw, _), _ = cv2.getTextSize(nm, cv2.FONT_HERSHEY_SIMPLEX, 1.0, 2)
        cv2.putText(P, nm, (c * cw + (cw - tw) // 2, 60 + r * chh + 215), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0,), 2,
                    cv2.LINE_AA)
        cv2.rectangle(P, (c * cw + 2, 60 + r * chh), (c * cw + cw - 2, 60 + r * chh + chh - 8), 180, 1)
    cv2.imwrite(str(path), P, [cv2.IMWRITE_PNG_COMPRESSION, 9])


def main():
    rng = random.Random(L.SEED)
    meta = L.page_meta()
    lines = L.load_lines()
    lmap = {r["id"].replace(".", ":"): r for rs in lines.values() for r in rs}
    freq = collections.Counter()
    inst = collections.defaultdict(list)       # (hand, section, class, dev) -> instances
    for r in L.read_jsonl_gz(L.INST112):
        freq[r["eva"]] += 1
    for r in L.read_jsonl_gz(L.INST112):
        c = CLS.get(r["eva"])
        if c is None and freq[r["eva"]] < 200:
            c = "rare"
        if c is None:
            continue
        if r["line"] not in lmap:
            continue
        dev = r["page"] in L.DEV_PAGES
        inst[(r["hand"], r["section"], c, dev)].append(r)
    sections = collections.defaultdict(set)
    for (h, s, c, dev) in inst:
        sections[(h, dev)].add(s)

    def draw(hand, cls, dev, sec_cycle, used_lines):
        secs = sorted(sections[(hand, dev)])
        rng.shuffle(secs)
        order = secs[sec_cycle % len(secs):] + secs[:sec_cycle % len(secs)]
        for s in order:
            pool = inst.get((hand, s, cls, dev), [])
            if not pool:
                continue
            for _ in range(50):
                r = rng.choice(pool)
                if r["line"] in used_lines:
                    continue
                ln = lmap[r["line"]]
                p = ln["p"]
                xc = (r["box_frame"][0] + r["box_frame"][2]) / 2
                xl = xc - L.WIN / 2 * p
                tx0, tx1 = ln.get("tx0") or xl, ln.get("tx1") or xl + L.WIN * p
                xl = min(max(xl, tx0 - 0.3 * p), tx1 + 0.3 * p - L.WIN * p)
                return dict(page=r["page"], line=r["line"], hand=hand, section=s, cls=cls, focus=r["id"],
                            xl=round(xl, 1), xr=round(xl + L.WIN * p, 1), p=p, cy=ln["cy"], theta=ln["theta"],
                            ty=ln["ty"], trace=r["trace"])
        return None

    wins = []
    # test: hand quota, classes round-robin across the hand quota
    order = []
    for h, q in HAND_QUOTA.items():
        order += [h] * q
    rng.shuffle(order)
    cls_cycle = [CLASSES[i % 6] for i in range(72)]
    rng.shuffle(cls_cycle)
    used = set()
    sec_i = collections.Counter()
    for i, (h, c) in enumerate(zip(order, cls_cycle)):
        w = None
        for c2 in [c] + [x for x in CLASSES if x != c]:
            w = draw(h, c2, False, sec_i[h], used)
            if w:
                break
        sec_i[h] += 1
        used.add(w["line"])
        w["wid"] = f"g{i + 1:03d}"
        w["set"] = "test"
        wins.append(w)
    # dev: 16 windows on dev pages
    dev_h = collections.Counter(meta[p]["hand"] for p in L.DEV_PAGES if p in meta)
    dh = [h for h in sorted(dev_h) for _ in range(dev_h[h] * 2)][:16]
    while len(dh) < 16:
        dh.append(dh[len(dh) % len(dh)])
    for i, h in enumerate(dh):
        w = None
        for c2 in CLASSES[i % 6:] + CLASSES[:i % 6]:
            w = draw(h, c2, True, i, used)
            if w:
                break
        used.add(w["line"])
        w["wid"] = f"d{i + 1:03d}"
        w["set"] = "dev"
        wins.append(w)
    L.dump(L.RES / "gold" / "windows.json", dict(note="gold (test) and dev windows; xl/xr frame x; grid line i at "
                                                 "xl + i*0.1*p; round 112's focus instance was used for sampling only",
                                                 seed=L.SEED, windows=wins), indent=1)
    imgs = {}
    for w in sorted(wins, key=lambda w: w["page"]):
        if w["page"] not in imgs:
            imgs = {w["page"]: L.load_rgb(w["page"])}
        render_sheet(imgs[w["page"]], dict(p=w["p"], cy=w["cy"], theta=w["theta"], ty=w["ty"]), w["xl"],
                     OUT / w["set"] / f"{w['wid']}.png", w["wid"])
    reference_panel(OUT / "reference.png")
    c = collections.Counter((w["set"], w["hand"]) for w in wins)
    L.log("1160_gold_windows", f"{len(wins)} windows: {dict(c)}; classes "
          f"{dict(collections.Counter(w['cls'] for w in wins if w['set'] == 'test'))}; sections "
          f"{dict(collections.Counter(w['section'] for w in wins if w['set'] == 'test'))}")


if __name__ == "__main__":
    main()
