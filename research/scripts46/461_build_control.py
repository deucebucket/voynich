#!/usr/bin/env python3
"""Positive-control line set: the round-15 Lima prints (Doctrina christiana 1584, Tercero
cathecismo 1585), silver lines.

Source: var/ocr-models/work/train/silver/*.xml (round-15 OCR work).  A silver line is one on
which three independent pretrained recognizers (Reichenau, CATMuS-large, CATMuS-small) agree
within one edit; round 15's QC against a located reference text put the silver line error at
~0.19 (doctrina) -- the labels are machine readings, not a hand transcription.  The control
therefore measures whether the round-46 pipeline (same crops-to-kraken path, same network,
trained from scratch on a comparable number of lines) learns a known Latin-alphabet script
to a low error against its labels.

Line count is matched to the Voynich set: columns are drawn in a seeded random order until the
total reaches 1,241 lines.  Crop = bounding box of the TextLine polygon, +-25% of its height.
Writes var/round46/control_lines/<col>_<k>.png/.gt.txt and results46/control_lines46.json.
"""
import random
import re
import numpy as np
from PIL import Image
import common46 as C

SILVER = C.BASE / "var" / "ocr-models" / "work" / "train" / "silver"
N_TARGET = 1241


def lines_of(xml):
    t = xml.read_text(encoding="utf-8")
    img = re.search(r'imageFilename="([^"]+)"', t).group(1)
    out = []
    for blk in re.findall(r"<TextLine\b.*?</TextLine>", t, re.S):
        pts = re.search(r'<Coords points="([^"]+)"', blk).group(1)
        txt = re.search(r"<Unicode>(.*?)</Unicode>", blk, re.S)
        if not txt or not txt.group(1).strip():
            continue
        xy = np.array([[int(v) for v in p.split(",")] for p in pts.split()])
        out.append((xy, txt.group(1).strip()))
    return img, out


def main():
    cols = sorted(SILVER.glob("*.xml"))
    rng = random.Random(C.SEED)
    rng.shuffle(cols)
    out_dir = C.VAR / "control_lines"
    out_dir.mkdir(parents=True, exist_ok=True)
    recs, total = [], 0
    for x in cols:
        if total >= N_TARGET:
            break
        img_path, ls = lines_of(x)
        book = img_path.split("/")[-2]
        im = Image.open(img_path).convert("L")
        col = f"{book[:3]}_{x.stem}"
        for k, (xy, txt) in enumerate(ls):
            y0, y1 = xy[:, 1].min(), xy[:, 1].max()
            pad = int(0.25 * (y1 - y0))
            box = (max(0, xy[:, 0].min() - 8), max(0, y0 - pad), min(im.width, xy[:, 0].max() + 8), min(im.height, y1 + pad))
            name = f"{col}_{k}"
            im.crop(box).save(out_dir / f"{name}.png")
            (out_dir / f"{name}.gt.txt").write_text(txt)
            recs.append(dict(name=name, page=col, book=book, text=txt))
        total += len(ls)
    C.dump(C.RESULTS / "control_lines46.json", dict(source=str(SILVER.relative_to(C.BASE)), n_lines=len(recs),
                                                     n_columns=len({r["page"] for r in recs}), lines=recs))
    print(len(recs), "lines", len({r["page"] for r in recs}), "columns")


if __name__ == "__main__":
    main()
