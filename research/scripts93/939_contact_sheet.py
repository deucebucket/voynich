#!/usr/bin/env python3
"""Round 93: contact sheet of opener crops grouped by eye form (F), roofed first, longest roof first within
a group; each thumbnail shows only the left part of the crop (opener + roof).  -> results93/openers.png
(and results93/openers_composite.png for the composite / split / attached-element openers at larger size)."""
import collections
from PIL import Image, ImageDraw, ImageFont
import common93 as C
import lib93 as T

ORDER = ["p", "t", "k", "f", "bench", "split", "composite", "other_gallows", "not_gallows", "unreadable"]
TW, TH = 170, 125
COLS = 16


def font(sz):
    for f in ("/usr/share/fonts/google-noto/NotoSans-Regular.ttf", "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf", "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, sz)
        except OSError:
            pass
    return ImageFont.load_default()


def thumb(par, w, h):
    """the magnified opener panel (top part of the v2 crop: x-2.5p .. x+5.5p, without its ruler)"""
    im = Image.open(C.WORK / "crops" / f"{par}.png").convert("RGB")
    strip_h = int(round(1100 / 16 * 6.7)) + 46 + 10        # strip + ruler + gap below the panel (933_crops)
    panel = im.crop((0, 0, 900, max(10, im.height - strip_h - 40)))
    panel = panel.crop((0, int(panel.height * 0.25), 900, panel.height))   # drop the top quarter (lines above)
    s = min(w / panel.width, h / panel.height)
    return panel.resize((max(1, int(panel.width * s)), max(1, int(panel.height * s))))


def sheet(groups, path, tw, th, cols, title):
    f, fs = font(22), font(12)
    hrow = th + 18
    H = 50
    for g, rs in groups:
        H += 34 + ((len(rs) + cols - 1) // cols) * hrow
    sh = Image.new("RGB", (cols * tw + 20, H), "white")
    d = ImageDraw.Draw(sh)
    d.text((10, 10), title, fill="black", font=f)
    y = 50
    for g, rs in groups:
        d.text((10, y), f"{g}  (n = {len(rs)})", fill=(150, 0, 0), font=f)
        y += 34
        for i, r in enumerate(rs):
            x = 10 + (i % cols) * tw
            yy = y + (i // cols) * hrow
            sh.paste(thumb(r["par"], tw - 6, th), (x, yy))
            lab = r["lab"]
            txt = f"{r['par']}" + (f" R{float(lab.get('RL') or 0):.0f}" if T.tb(lab.get("R")) else "") + \
                  (f" +{lab.get('AT')}" if lab.get("AT") not in (None, "none") else "")
            d.text((x, yy + th + 1), txt, fill="black", font=fs)
        y += ((len(rs) + cols - 1) // cols) * hrow
    sh = sh.quantize(colors=48, method=Image.Quantize.MEDIANCUT)
    sh.save(path, optimize=True)


def main():
    cat = [r for r in C.load("catalogue.json")["rows"] if r.get("lab") and r["lab"].get("Q") != "wrong_place"]
    g = collections.defaultdict(list)
    for r in cat:
        g[r["lab"].get("F", "unreadable")].append(r)
    groups = []
    for f in ORDER + sorted(set(g) - set(ORDER)):
        if g.get(f):
            rs = sorted(g[f], key=lambda r: (-T.tb(r["lab"].get("R")), -float(r["lab"].get("RL") or 0)))
            groups.append((f, rs))
    sheet(groups, C.RES / "openers.png", TW, TH, COLS,
          "Round 93: paragraph-opener crops by eye form (roofed first, longest roof first); label R = roof length in x-heights")
    special = [r for r in cat if r["lab"].get("F") in ("composite", "split") or r["lab"].get("AT") not in (None, "none")]
    sg = collections.defaultdict(list)
    for r in special:
        key = r["lab"]["F"] if r["lab"]["F"] in ("composite", "split") else f"attached {r['lab'].get('AT')}"
        sg[key].append(r)
    sheet(sorted(sg.items()), C.RES / "openers_composite.png", 420, 300, 6,
          "Round 93: split-bench and attached-element openers (magnified)")
    print("groups", [(a, len(b)) for a, b in groups], "special", len(special))


if __name__ == "__main__":
    main()
