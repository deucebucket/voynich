"""Round 66: gridded views of the bath pages for the network readers (PREREG66 section 1).
Writes var/round66/grid/<page>_full.jpg (whole page, grid every 0.05 in normalised coords) and
<page>_q<r><c>.jpg (3x2 overlapping tiles at higher resolution, same normalised grid labels).  CPU only."""
import pathlib, glob
from PIL import Image, ImageDraw, ImageFont

BASE = pathlib.Path(__file__).resolve().parent.parent
SRC = BASE / "library/manuscripts/voynich/source"
OUT = BASE / "var/round66/grid"
PAGES = ["f75r", "f75v", "f76v", "f77r", "f77v", "f78r", "f78v", "f79r", "f79v", "f80r", "f80v",
         "f81r", "f81v", "f82r", "f82v", "f83r", "f83v", "f84r", "f84v"]


def image_for(page):
    c = sorted(SRC.glob(f"*-{page}.jpg"))
    assert len(c) == 1, (page, c)
    return c[0]


def font(sz):
    for f in ["/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        try:
            return ImageFont.truetype(f, sz)
        except OSError:
            pass
    return ImageFont.load_default()


def grid(im, x0, y0, x1, y1, W, H, step, sz):
    """im is the crop [x0,x1]x[y0,y1] of normalised coords, resized; draw lines at multiples of step."""
    d = ImageDraw.Draw(im)
    w, h = im.size
    f = font(sz)
    k = int(x0 / step)
    while k * step <= x1 + 1e-9:
        v = k * step
        if v >= x0:
            px = (v - x0) / (x1 - x0) * w
            major = abs(round(v / 0.1) * 0.1 - v) < 1e-6
            d.line([(px, 0), (px, h)], fill=(255, 0, 0) if major else (255, 140, 0), width=2 if major else 1)
            d.text((px + 2, 2), f"{v:.2f}", fill=(200, 0, 0), font=f)
        k += 1
    k = int(y0 / step)
    while k * step <= y1 + 1e-9:
        v = k * step
        if v >= y0:
            py = (v - y0) / (y1 - y0) * h
            major = abs(round(v / 0.1) * 0.1 - v) < 1e-6
            d.line([(0, py), (w, py)], fill=(0, 0, 255) if major else (0, 140, 255), width=2 if major else 1)
            d.text((2, py + 2), f"{v:.2f}", fill=(0, 0, 200), font=f)
        k += 1
    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for p in PAGES:
        src = Image.open(image_for(p)).convert("RGB")
        W, H = src.size
        full = src.resize((int(W * 1500 / H), 1500), Image.LANCZOS)
        grid(full, 0, 0, 1, 1, W, H, 0.05, 16).save(OUT / f"{p}_full.jpg", quality=88)
        for r, (ya, yb) in enumerate([(0, 0.4), (0.3, 0.7), (0.6, 1.0)]):
            for c, (xa, xb) in enumerate([(0, 0.6), (0.4, 1.0)]):
                cr = src.crop((int(xa * W), int(ya * H), int(xb * W), int(yb * H)))
                cr = cr.resize((1400, int(1400 * cr.size[1] / cr.size[0])), Image.LANCZOS)
                grid(cr, xa, ya, xb, yb, W, H, 0.02, 14).save(OUT / f"{p}_q{r}{c}.jpg", quality=88)
        print(p, W, H, flush=True)


if __name__ == "__main__":
    main()
