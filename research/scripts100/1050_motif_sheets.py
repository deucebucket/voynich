"""Round 100, section 8a: contact sheets of every Hudd merchant mark (data31) and every Rziha masons' mark (data32)
for by-eye X/saltire and Y/fork labelling, plus the seeded 20% blind sample (seed 100). Sheets carry only the item id
(no dates, no owners), so the labeller is blind to period.  Shapes only; no meanings."""
import json, random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "results100/derived/sheets"; OUT.mkdir(parents=True, exist_ok=True)
CELL, COLS, ROWS = 170, 8, 6


def items():
    out = []
    h = json.load(open(BASE / "data31/merchant_marks/index.json"))["marks"]
    for m in h:
        out.append(dict(id="hudd:%s" % m["hudd_no"], png=str(BASE / "data31/merchant_marks" / m["files"]["png"]),
                        corpus="hudd", year=m.get("year"), pre1450=m.get("pre1450")))
    r = json.load(open(BASE / "data32/masons_marks/index.json"))["items"]
    for m in r:
        out.append(dict(id=m["id"], png=str(BASE / "data32/masons_marks/png" / (m["id"] + ".png")), corpus="rziha",
                        year=None, pre1450=m.get("pre1450"), period=(m.get("date") or {}).get("text")))
    return out


def load(p):
    im = Image.open(p).convert("RGBA"); bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    g = Image.alpha_composite(bg, im).convert("L")
    a = np.array(g); ys, xs = np.nonzero(a < 128)
    if len(ys): g = g.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    g.thumbnail((CELL - 14, CELL - 30)); return g


def sheets(its, tag):
    font = ImageFont.load_default()
    per = COLS * ROWS; names = []
    for s in range(0, len(its), per):
        page = Image.new("L", (COLS * CELL, ROWS * CELL), 255); d = ImageDraw.Draw(page)
        for k, it in enumerate(its[s:s + per]):
            r, c = divmod(k, COLS); x0, y0 = c * CELL, r * CELL
            g = load(it["png"]); page.paste(g, (x0 + (CELL - g.width) // 2, y0 + 4))
            d.rectangle([x0, y0, x0 + CELL - 1, y0 + CELL - 1], outline=180)
            d.text((x0 + 4, y0 + CELL - 18), it["id"].replace("rziha.", "r."), fill=0, font=font)
        fn = OUT / ("%s_%02d.png" % (tag, s // per)); page.save(fn); names.append(fn.name)
    return names


if __name__ == "__main__":
    its = items()
    allsheets = sheets(its, "all")
    rng = random.Random(100); samp = sorted(rng.sample(range(len(its)), round(0.2 * len(its))))
    blind = [its[i] for i in samp]; rng.shuffle(blind)
    bs = sheets(blind, "blind")
    json.dump(dict(items=[{k: v for k, v in i.items() if k != "png"} for i in its], blind_ids=[b["id"] for b in blind],
                   sheets_all=allsheets, sheets_blind=bs, cell_order="row-major, 8 x 6 per sheet"),
              open(BASE / "results100/derived/motif_items.json", "w"), indent=0)
    print(len(its), len(allsheets), len(blind), len(bs))
