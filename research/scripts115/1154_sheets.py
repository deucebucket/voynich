#!/usr/bin/env python3
"""Round 115 step 5: blind review sheets for the by-eye gold set (T2) and the missed-symbol precision (T3).

gold   320 glyphs of the ink reading, stratified by hand x confidence tercile x flagged/unflagged (seeded), each
       shown as a crop with context and the glyph box outlined; NO reading is shown.  Key: results115/gold_key.json
spots  120 flagged spots (a1-edge, a1-excess, a2 with strong ones, r), the spot outlined in red and the ZL unit
       windows of the line in blue (so 'no unit covers it' can be judged); no reading shown.
Sheets: DATA_ROOT/var/round115/sheets/{gold,spots}_NN.png (5 x 4 cells).  Labels are typed into
results115/gold_labels.json / spot_labels.json by the reviewer, then scored by 1155_score.py.
"""
import collections
import json
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib115 as L  # noqa: E402

SHEETS = L.VAR / "sheets"
CELL_W, CELL_H = 300, 210
COLS, ROWS = 5, 4


def crop_cell(img, box_frac, others=(), pad_x=1.2, pad_y=0.9, colour=(220, 0, 0)):
    W, H = img.size
    x0, y0, x1, y1 = box_frac[0] * W, box_frac[1] * H, box_frac[2] * W, box_frac[3] * H
    w, h = max(x1 - x0, 20), max(y1 - y0, 30)
    cx0, cx1 = x0 - pad_x * max(w, 40), x1 + pad_x * max(w, 40)
    cy0, cy1 = y0 - pad_y * h, y1 + pad_y * h
    c = img.crop((int(cx0), int(cy0), int(cx1), int(cy1))).convert("RGB")
    s = min(CELL_W / c.width, (CELL_H - 18) / c.height)
    c = c.resize((max(1, int(c.width * s)), max(1, int(c.height * s))))
    d = ImageDraw.Draw(c)
    for ob in others:
        d.rectangle([(ob[0] * W - cx0) * s, (ob[1] * H - cy0) * s, (ob[2] * W - cx0) * s, (ob[3] * H - cy0) * s],
                    outline=(40, 90, 230), width=1)
    d.rectangle([(x0 - cx0) * s, (y0 - cy0) * s, (x1 - cx0) * s, (y1 - cy0) * s], outline=colour, width=2)
    return c


def sheet(cells, path):
    S = Image.new("RGB", (COLS * CELL_W, ROWS * CELL_H), "white")
    d = ImageDraw.Draw(S)
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 16)
    except OSError:
        font = ImageFont.load_default()
    for i, (num, im) in enumerate(cells):
        x, y = (i % COLS) * CELL_W, (i // COLS) * CELL_H
        S.paste(im, (x, y + 18))
        d.text((x + 4, y), str(num), fill=(0, 0, 0), font=font)
        d.rectangle([x, y, x + CELL_W - 1, y + CELL_H - 1], outline=(180, 180, 180))
    S.save(path)


def main():
    rng = random.Random(L.SEED + 5)
    SHEETS.mkdir(parents=True, exist_ok=True)
    recs = list(L.read_jsonl_gz(L.DATA / "ink_transcription" / "ink115.jsonl.gz"))
    inst_box = collections.defaultdict(list)
    hand = {}
    for r in L.read_jsonl_gz(L.INST112):
        inst_box[r["line"]].append(r["box_frac"])
        hand[r["line"]] = str(r.get("hand") or "?")
    # ---------------- gold sample
    strata = collections.defaultdict(list)
    for ln in recs:
        for j, g in enumerate(ln["glyphs"]):
            if g["t"] == " ":
                continue
            terc = 0 if g["conf"] < 0.5 else 1 if g["conf"] < 0.9 else 2
            flagged = bool(set(g.get("f") or []) - {"low"})
            strata[(hand.get(ln["line"], "?"), terc, flagged)].append((ln["line"], ln["page"], j, g))
    keys = sorted(strata)
    gold = []
    per = max(1, 320 // len(keys))
    for k in keys:
        v = strata[k]
        rng.shuffle(v)
        gold += v[:per]
    rest = [x for k in keys for x in strata[k][per:]]
    rng.shuffle(rest)
    gold += rest[:max(0, 320 - len(gold))]
    rng.shuffle(gold)
    key = []
    imgs = {}
    cells = []
    for n, (line, page, j, g) in enumerate(gold, 1):
        if page not in imgs:
            imgs.clear()
            from PIL import Image as _I
            _I.MAX_IMAGE_PIXELS = None
            imgs[page] = _I.open(L.image_path(page))
        cells.append((n, crop_cell(imgs[page], g["box"])))
        key.append(dict(n=n, line=line, page=page, j=j, t=g["t"], conf=g["conf"], src=g["src"], zl=g["zl"],
                        rf=g["rf"], v101=g["v101"], f=g.get("f"), hyg=g.get("hyg"), id=g.get("id"), box=g["box"],
                        hand=hand.get(line, "?")))
        if len(cells) == COLS * ROWS:
            sheet(cells, SHEETS / f"gold_{(n - 1) // 20 + 1:02d}.png"); cells = []
    if cells:
        sheet(cells, SHEETS / f"gold_{(len(gold) - 1) // 20 + 1:02d}.png")
    L.dump(L.RES / "gold_key.json", dict(note="ink-reading glyphs shown blind on var/round115/sheets/gold_NN.png",
                                        strata=[list(k) for k in keys], items=key), indent=1)
    # ---------------- spots sample
    sp = json.loads((L.DATA / "ink_transcription" / "missed_spots.json").read_text())["spots"]
    groups = collections.defaultdict(list)
    for s in sp:
        c = s["cls"] + ("-strong" if s.get("strong") else "")
        groups[c].append(s)
    quota = {"a1-edge": 35, "a1-edge-strong": 15, "a2": 30, "a1-excess": 20, "r": 20}
    pick = []
    for c, q in quota.items():
        v = groups.get(c, [])
        rng.shuffle(v)
        pick += [(c, s) for s in v[:q]]
    rng.shuffle(pick)
    cells, skey = [], []
    for n, (c, s) in enumerate(pick, 1):
        page = s["page"]
        if page not in imgs:
            imgs.clear()
            imgs[page] = Image.open(L.image_path(page))
        others = [b for b in inst_box[s["line"]] if not (s.get("id") and b == s.get("box"))]
        cells.append((n, crop_cell(imgs[page], s["box"], others, pad_x=1.5, pad_y=0.8)))
        skey.append(dict({k: v for k, v in s.items() if k != "clusters"}, n=n, cls=c, cls_raw=s["cls"]))
        if len(cells) == COLS * ROWS:
            sheet(cells, SHEETS / f"spots_{(n - 1) // 20 + 1:02d}.png"); cells = []
    if cells:
        sheet(cells, SHEETS / f"spots_{(len(pick) - 1) // 20 + 1:02d}.png")
    L.dump(L.RES / "spot_key.json", dict(note="flagged spots shown blind on var/round115/sheets/spots_NN.png",
                                        quota=quota, available={c: len(v) for c, v in groups.items()}, items=skey),
           indent=1)
    L.log("1154_sheets", f"gold {len(key)} spots {len(skey)}")


if __name__ == "__main__":
    main()
