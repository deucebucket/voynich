#!/usr/bin/env python3
"""Round 112 step 3: freeze the classifier, draw the validation sample, render blind sheets (prereg section 3).

python3 scripts112/1123_sample.py
  -> results112/validation/frozen.json   (code hash, params, table hash)
     results112/validation/sample.json    (360 items: id, page, line, eva, hand, section; NO predicted label)
     results112/validation/key.json       (predicted labels; not shown to labellers)
     results112/validation/sheets/S01.png ... (12 items per sheet; two panels per item: line context with the
                                              cell marked, and the enlarged glyph window)
Seed 112112.  Dev pages and the named regression items are excluded.
"""
import collections
import hashlib
import json
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib112 as L  # noqa: E402

VAL = L.RES / "validation"
QUOTA = {"CLEAN": 80, "INTRUSION": 40, "MERGED": 40, "FRAGMENT": 40, "DRAWING": 40, "SPLIT": 40, "DAMAGED": 40,
         "AMBIGUOUS": 40}
PER_SHEET = 12
Image.MAX_IMAGE_PIXELS = None


def regression_ids():
    f = L.RES / "regression.json"
    if f.exists():
        return {i for it in json.loads(f.read_text())["items"] for i in it.get("instance_ids", [])}
    return set()


def draw_sample(recs, seed=L.SEED):
    rng = random.Random(seed)
    excl = regression_ids()
    pool = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in recs:
        if r["page"] in L.DEV_PAGES or r["id"] in excl:
            continue
        pool[r["primary"]][(r["hand"], r["section"])].append(r)
    sample, short = [], {}
    for cls, q in QUOTA.items():
        strata = pool.get(cls, {})
        keys = sorted(strata)
        for k in keys:
            rng.shuffle(strata[k])
        got = []
        while len(got) < q and any(strata[k] for k in keys):
            rng.shuffle(keys)
            for k in keys:
                if strata[k] and len(got) < q:
                    got.append(strata[k].pop())
        if len(got) < q:
            short[cls] = q - len(got)
        sample += [(cls, r) for r in got]
    rng.shuffle(sample)
    return sample, short, {c: sum(len(v) for v in pool[c].values()) for c in QUOTA}


_img = {}


def page_img(page):
    if page not in _img:
        _img.clear()
        _img[page] = Image.open(L.image_path(page)).convert("RGB")
    return _img[page]


def panels(r, p, cy_page=None):
    im = page_img(r["page"])
    x0, y0, x1, y1 = r["box_page"]
    cx = (x0 + x1) / 2
    yc = (y0 + y1) / 2
    # context: 2.5 p each side, 1.8 p above the box centre and 1.6 p below
    C = (int(cx - 3.0 * p), int(yc - 2.0 * p), int(cx + 3.0 * p), int(yc + 1.8 * p))
    ctx = im.crop(C)
    s = 420 / ctx.width
    ctx = ctx.resize((420, int(ctx.height * s)), Image.LANCZOS)
    d = ImageDraw.Draw(ctx)
    d.rectangle([(x0 - C[0]) * s, (y0 - C[1]) * s, (x1 - C[0]) * s, (y1 - C[1]) * s], outline=(220, 0, 0), width=1)
    pad = 0.12 * p
    Z = (int(x0 - pad), int(y0 - pad), int(x1 + pad), int(y1 + pad))
    zm = im.crop(Z)
    sz = 260 / max(zm.height, 1)
    zm = zm.resize((max(1, int(zm.width * sz)), 260), Image.LANCZOS)
    if zm.width > 300:
        zm = zm.resize((300, int(260 * 300 / zm.width)), Image.LANCZOS)
    return ctx, zm


def render(sample, lines):
    font = ImageFont.load_default()
    sheets = []
    for si in range(0, len(sample), PER_SHEET):
        chunk = sample[si:si + PER_SHEET]
        cw, chh = 740, 300
        sheet = Image.new("RGB", (cw * 2, chh * ((len(chunk) + 1) // 2)), "white")
        for j, (_, r) in enumerate(chunk):
            p = lines[r["line"]]
            ctx, zm = panels(r, p)
            ox, oy = (j % 2) * cw, (j // 2) * chh
            d = ImageDraw.Draw(sheet)
            d.rectangle([ox, oy, ox + cw - 1, oy + chh - 1], outline=(160, 160, 160))
            d.text((ox + 6, oy + 4), f"item {r['vid']}   transcribed unit: {r['eva']}   word: {r['word']}", fill=(0, 0, 0), font=font)
            sheet.paste(ctx, (ox + 6, oy + 20))
            sheet.paste(zm, (ox + 436, oy + 20))
        name = f"S{si // PER_SHEET + 1:02d}.png"
        sheet.save(VAL / "sheets" / name)
        sheets.append(dict(sheet=name, items=[r["vid"] for _, r in chunk]))
    return sheets


def main():
    recs = list(L.read_jsonl_gz(L.DATA / "glyph_instances.jsonl.gz"))
    VAL.mkdir(parents=True, exist_ok=True)
    (VAL / "sheets").mkdir(exist_ok=True)
    if (VAL / "sample.json").exists():
        sys.exit("sample already drawn (frozen); refusing to redraw")
    summ = json.loads((L.RES / "summary.json").read_text())
    tbl = hashlib.sha256(open(L.DATA / "glyph_instances.jsonl.gz", "rb").read()).hexdigest()[:16]
    sample, short, avail = draw_sample(recs)
    lines = {}
    for f in (L.VAR / "metrics").glob("*.json"):
        for ln in json.loads(f.read_text()).get("lines", []):
            lines[ln["line"].replace(".", ":", 1)] = ln["p"]
    for n, (_, r) in enumerate(sample):
        r["vid"] = f"V{n + 1:03d}"
    sheets = render(sample, lines)
    L.dump(VAL / "frozen.json", dict(code_hash=summ["code_hash"], params=summ["params"], table_sha256_16=tbl,
                                     seed=L.SEED, quota=QUOTA, available=avail, shortfall=short, n=len(sample)))
    L.dump(VAL / "sample.json", dict(items=[dict(vid=r["vid"], id=r["id"], page=r["page"], line=r["line"], eva=r["eva"],
                                                 word=r["word"], hand=r["hand"], section=r["section"]) for _, r in sample],
                                     sheets=sheets))
    L.dump(VAL / "key.json", dict(items={r["vid"]: dict(id=r["id"], stratum=c, primary=r["primary"], labels=r["labels"],
                                                        trace=r["trace"]) for c, r in sample}))
    print("sample", len(sample), "short", short, "sheets", len(sheets))


if __name__ == "__main__":
    main()
