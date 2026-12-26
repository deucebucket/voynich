#!/usr/bin/env python3
"""Round 114: specimen sheet - the same lines (f1r.1-3, f2r.1) in every alphabet, each in its own font.
Out: results114/specimen.png"""
import json
from PIL import Image, ImageDraw, ImageFont, features
import lib114 as K

ORDER = ["eva", "takahashi", "rf1b", "stolfi", "currier", "fsg", "bennett", "v101"]
NAMES = {"eva": "EVA (ZL3b)", "takahashi": "Takahashi (IT)", "rf1b": "RF1b", "stolfi": "Stolfi elements (our reading)",
         "currier": "Currier (CD)", "fsg": "FSG (FG)", "bennett": "Bennett (ZL by Table 1)", "v101": "v101 (GC)"}
LOCS = [("f1r", "1"), ("f1r", "2"), ("f2r", "1")]


def main():
    layers = json.loads((K.OUT / "alphabet_layers.json").read_text())
    lab = ImageFont.load_default(size=22) if hasattr(ImageFont, "load_default") else None
    rows = []
    for a in ORDER:
        for pg, n in LOCS:
            t = dict((x[0], x[1]) for x in layers[a].get(pg, [])).get(n, "")
            rows.append((a, f"{pg}.{n}", t))
    H = 64
    img = Image.new("RGB", (2300, 40 + H * len(rows)), (244, 236, 216))
    d = ImageDraw.Draw(img)
    eng = ImageFont.Layout.RAQM if features.check("raqm") else ImageFont.Layout.BASIC
    for i, (a, loc, t) in enumerate(rows):
        y = 20 + i * H
        f = ImageFont.truetype(str(K.OUT / "fonts" / f"VoynichWorkshopAlphabet-{a}.ttf"), 40, layout_engine=eng)
        d.text((10, y + 10), f"{NAMES[a]}  {loc}", fill=(110, 96, 75), font=lab)
        d.text((470, y + 4), t, fill=(42, 33, 22), font=f)
        d.text((10, y + 38), t[:60], fill=(150, 130, 100), font=ImageFont.load_default(size=13))
        if loc == LOCS[-1][0] + "." + LOCS[-1][1]:
            d.line((0, y + H - 2, 2300, y + H - 2), fill=(200, 190, 170))
    img.save(K.OUT / "specimen.png", optimize=True)
    print("raqm" if eng == ImageFont.Layout.RAQM else "basic")


if __name__ == "__main__":
    main()
