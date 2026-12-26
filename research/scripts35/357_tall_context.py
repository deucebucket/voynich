#!/usr/bin/env python3
"""Round 35 helper: tall context views (the box extended upward by 6 box heights, the page image as
is, box outlined) for bench / gallows odd glyphs whose stems rise above the line and were not boxed.
results35/work/tall/<code>.png ; argument: list of codes."""
import json
import sys

from PIL import Image, ImageDraw

import common35 as C
import importlib.util

spec = importlib.util.spec_from_file_location("c351", C.BASE / "scripts35" / "351_locate.py")
c351 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c351)
Image.MAX_IMAGE_PIXELS = None


def main(codes):
    L = json.loads(C.LOC.read_text())
    occ = {o["id"]: o for o in json.loads((C.R35 / "occurrences.json").read_text())["occurrences"]}
    out = C.R35 / "work" / "tall"
    out.mkdir(parents=True, exist_ok=True)
    tiles = []
    for k, r in sorted(L.items()):
        o = occ.get(k)
        if not o or o["code"] not in codes or r["conf"] == "none":
            continue
        x0, y0, x1, y1 = r["box"]
        h = y1 - y0
        im = Image.open(C.IMG / r["img"]).convert("RGB")
        X0, Y0, X1, Y1 = max(0, x0 - 80), max(0, y0 - 6 * h), min(im.size[0], x1 + 80), min(im.size[1], y1 + h)
        c = im.crop((X0, Y0, X1, Y1))
        ImageDraw.Draw(c).rectangle([x0 - X0, y0 - Y0, x1 - X0, y1 - Y0], outline=(255, 0, 0), width=2)
        s = 300 / max(c.size)
        c = c.resize((max(1, int(c.size[0] * s)), max(1, int(c.size[1] * s))))
        t = Image.new("RGB", (310, 350), "white")
        t.paste(c, (5, 40))
        ImageDraw.Draw(t).text((4, 4), f"{o['code']} {k} [{r['conf']}]", fill="black", font=c351.font(15))
        ImageDraw.Draw(t).text((4, 21), (o["zl_word"] or "")[:34], fill=(90, 90, 90), font=c351.font(13))
        tiles.append(t)
    cols = 4
    for p in range(0, len(tiles), 12):
        ch = tiles[p:p + 12]
        sh = Image.new("RGB", (cols * 310, ((len(ch) + cols - 1) // cols) * 350), "white")
        for i, t in enumerate(ch):
            sh.paste(t, ((i % cols) * 310, (i // cols) * 350))
        f = out / f"{'_'.join(c[1:] for c in codes)[:40]}_{p // 12}.png"
        sh.save(f)
        print(f)


if __name__ == "__main__":
    main(sys.argv[1:])
