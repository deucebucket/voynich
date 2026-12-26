"""Round 66: results66/networks.png -- the 19 pass-1 networks on the pages (pools outlined, pipes with flow
arrows red = cue/source, orange = gravity, grey = undirected; figures as dots coloured by hop distance,
hollow = not in water)."""
import sys, json, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from lib66 import *

HOPCOL = [(0, 90, 255), (0, 190, 170), (120, 200, 0), (240, 180, 0), (240, 90, 0), (200, 0, 0), (120, 0, 120)]


def font(sz):
    for f in ["/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        try:
            return ImageFont.truetype(f, sz)
        except OSError:
            pass
    return ImageFont.load_default()


def panel(page, TW=420):
    net = load_net(page); h, roots, iso = hops(net)
    im = Image.open(image_for(page)).convert("RGB")
    W, H = im.size; s = TW / W
    im = im.resize((TW, int(H * s))).convert("L").convert("RGB")
    im = Image.blend(im, Image.new("RGB", im.size, (255, 255, 255)), 0.35)
    d = ImageDraw.Draw(im); w3, h3 = im.size
    Pt = lambda p: (p[0] * w3, p[1] * h3)
    for n in net["nodes"]:
        if n.get("outline"):
            d.line([Pt(p) for p in n["outline"] + [n["outline"][0]]], fill=(0, 120, 255), width=2)
        elif n["type"] in ("vessel", "source"):
            b = node_box(n); d.rectangle([Pt(b[:2]), Pt(b[2:])], outline=(0, 120, 255) if n["type"] == "vessel" else (200, 0, 200), width=2)
        else:
            x, y = Pt(centre(n)); d.ellipse([x - 3, y - 3, x + 3, y + 3], outline=(90, 90, 90))
    for e in net["edges"]:
        a, b = Pt(e["pa"]), Pt(e["pb"])
        col = (150, 150, 150) if not e.get("from") else (220, 0, 0) if e["rule"] in ("cue", "source") else (255, 140, 0)
        d.line([a, b], fill=col, width=2)
        if e.get("from"):
            src, dst = (a, b) if e["from"] == e["a"] else (b, a)
            v = np.array(dst) - np.array(src); v = v / (np.linalg.norm(v) + 1e-9)
            tip = (np.array(src) + np.array(dst)) / 2 + 5 * v; l = tip - 9 * v; nn = np.array([-v[1], v[0]])
            d.polygon([tuple(tip), tuple(l + 4 * nn), tuple(l - 4 * nn)], fill=col)
    for f in net["figures"]:
        x, y = Pt(f["body"])
        hv = h.get(f["node"]) if f["node"] != "none" else None
        if hv is None:
            d.ellipse([x - 5, y - 5, x + 5, y + 5], outline=(0, 0, 0), width=2)
        else:
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=HOPCOL[min(hv, len(HOPCOL) - 1)], outline=(0, 0, 0))
    d.rectangle([0, 0, 70, 22], fill=(255, 255, 255)); d.text((4, 2), page, fill=(0, 0, 0), font=font(16))
    return im


def main():
    ims = [panel(p) for p in PAGES]
    cols = 5; rows = int(np.ceil(len(ims) / cols))
    cw = max(i.size[0] for i in ims); ch = max(i.size[1] for i in ims)
    out = Image.new("RGB", (cols * cw, rows * ch + 60), (255, 255, 255))
    for k, im in enumerate(ims):
        out.paste(im, ((k % cols) * cw, (k // cols) * ch))
    d = ImageDraw.Draw(out); f = font(18); y = rows * ch + 8; x = 10
    d.text((x, y), "figure dot colour = hops from root:", fill=(0, 0, 0), font=f); x += 330
    for k, c in enumerate(HOPCOL):
        d.ellipse([x, y + 3, x + 14, y + 17], fill=c, outline=(0, 0, 0)); d.text((x + 18, y), str(k) + ("+" if k == len(HOPCOL) - 1 else ""), fill=(0, 0, 0), font=f); x += 55
    d.text((x + 10, y), "hollow = not in water.  pipes: red = drawn cue/source, orange = gravity rule, grey = undirected", fill=(0, 0, 0), font=f)
    R66.mkdir(exist_ok=True)
    out.save(R66 / "networks.png", optimize=True)
    print(out.size)


if __name__ == "__main__":
    main()
