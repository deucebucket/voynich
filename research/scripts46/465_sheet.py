#!/usr/bin/env python3
"""Contact sheet of the top-50 disagreement candidates (results46/disagreements.png).

Pool: clean-context disagreements (both ZL neighbours matched) on pages whose line mapping is not shifted (467).
Each tile: the line crop around the unit (+-2.2 line pitches), the model's unit boxed in red,
and the caption  rank  line  ZL word | ZL unit / RF1b unit / model unit (confidence) class.
Class a = ZL and RF1b agree, the model reads something else; class b = ZL and RF1b differ and
the model gives a third reading.
"""
import json
from PIL import Image, ImageDraw, ImageFont
import common46 as C

TILE_H, TILE_W, CAP = 120, 520, 34
COLS = 2


def main():
    allD = json.loads((C.RESULTS / "disagreements46.json").read_text())["all"]
    shifted = set(json.loads((C.RESULTS / "line_shift46.json").read_text())["flagged"])   # 467: wrong line mapping
    D = [d for d in allD if d["page"] not in shifted and d["clean_context"]]
    D.sort(key=lambda d: -d["conf"])
    D = D[:50]
    C.dump(C.RESULTS / "disagreements_top50.json", dict(rule="clean context, pages with shifted line mapping excluded, ranked by model confidence",
                                                        n_pool=sum(1 for d in allD if d["page"] not in shifted and d["clean_context"]),
                                                        top=D))
    try:
        font = ImageFont.load_default(size=15)
    except TypeError:
        font = ImageFont.load_default()
    rows = (len(D) + COLS - 1) // COLS
    sheet = Image.new("RGB", (COLS * (TILE_W + 10) + 10, rows * (TILE_H + CAP + 10) + 50), "white")
    dr = ImageDraw.Draw(sheet)
    dr.text((10, 6), "Round 46: top-50 places where the recognizer reads a unit different from both ZL and RF1b (neighbours matched, mis-mapped pages out).",
            fill="black", font=font)
    dr.text((10, 22), "Red box = model's unit. Candidates only: each is a model error or a transcription error; only the image decides.",
            fill="black", font=font)
    for k, d in enumerate(D):
        im = Image.open(C.VAR / "lines" / f"{d['name']}.png").convert("RGB")
        p = d["p"]
        a, b = max(0, int(d["x0"] - 2.2 * p)), min(im.width, int(d["x1"] + 2.2 * p))
        crop = im.crop((a, 0, b, im.height))
        cd = ImageDraw.Draw(crop)
        xc = (d["x0"] + d["x1"]) / 2 - a
        cd.rectangle((xc - 0.28 * p, max(0, d["cy"] - 0.55 * p), xc + 0.28 * p, min(im.height - 1, d["cy"] + 0.55 * p)),
                     outline=(220, 0, 0), width=3)
        s = min(TILE_H / crop.height, TILE_W / crop.width)
        crop = crop.resize((max(1, int(crop.width * s)), max(1, int(crop.height * s))))
        r, c = divmod(k, COLS)
        x, y = 10 + c * (TILE_W + 10), 40 + r * (TILE_H + CAP + 10)
        sheet.paste(crop, (x, y))
        dr.text((x, y + TILE_H + 2), f"#{k + 1} {d['line']}  ZL word '{d['zl_word']}'" + ("" if d.get("clean_context", True) else "  (neighbours not matched)"), fill="black", font=font)
        dr.text((x, y + TILE_H + 18), f"ZL {d['zl']} / RF1b {d['rf1b']} / model {d['model']} ({d['conf']:.2f})  class {d['cls']}",
                fill=(150, 0, 0), font=font)
    sheet.save(C.RESULTS / "disagreements.png", optimize=True)
    print("saved", sheet.size)


if __name__ == "__main__":
    main()
