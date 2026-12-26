"""Round 56 shared helpers: page images, normalised boxes, gridded previews, box-check sheets.

Data/image work only (issue #181 / #109 / #165): no statistics, no meanings.  CPU only.
Normalised bbox = [x0, y0, x1, y1] as fractions of the full-resolution source image (same
convention as the workshop's annotation points, which are drawn on the same images).
"""
import pathlib, re, json
from PIL import Image, ImageDraw, ImageFont

BASE = pathlib.Path(__file__).resolve().parent.parent
SRC = BASE / "library" / "manuscripts" / "voynich" / "source"
Image.MAX_IMAGE_PIXELS = None

def _font(size):
    for p in ["/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/google-noto/NotoSans-Regular.ttf"]:
        if pathlib.Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

FONT = _font

def page_files():
    """page label (workshop style: 'f76v', '71v-and-72r', '85r-part-...') -> image path."""
    out = {}
    for p in sorted(SRC.glob("*.jpg")):
        m = re.match(r"^\d{4}-(.+)\.jpg$", p.name)
        out[m.group(1)] = p
    return out

PAGES = page_files()

def image_path(page):
    if page not in PAGES:
        raise KeyError(f"unknown page {page!r}; known e.g. {list(PAGES)[:5]}")
    return PAGES[page]

def load(page):
    return Image.open(image_path(page)).convert("RGB")

def to_px(box, size):
    W, H = size
    x0, y0, x1, y1 = box
    return [int(round(x0 * W)), int(round(y0 * H)), int(round(x1 * W)), int(round(y1 * H))]

def grid(page, out, region=None, maxside=1800, step=None):
    """Render page (or region=[x0,y0,x1,y1] normalised) with labelled normalised gridlines."""
    im = load(page); W, H = im.size
    r = region or [0, 0, 1, 1]
    px = to_px(r, (W, H))
    crop = im.crop(px)
    s = maxside / max(crop.size)
    crop = crop.resize((max(1, int(crop.size[0] * s)), max(1, int(crop.size[1] * s))), Image.LANCZOS)
    span = max(r[2] - r[0], r[3] - r[1])
    if step is None:
        step = 0.05 if span > 0.5 else (0.02 if span > 0.2 else (0.01 if span > 0.08 else 0.005))
    d = ImageDraw.Draw(crop); f = FONT(16)
    def X(v): return (v - r[0]) * W * s
    def Y(v): return (v - r[1]) * H * s
    import math
    v = math.ceil(r[0] / step) * step
    while v <= r[2] + 1e-9:
        x = X(v); d.line([(x, 0), (x, crop.size[1])], fill=(0, 160, 255), width=1)
        d.text((x + 2, 2), f"{v:.3f}".rstrip("0").rstrip("."), fill=(0, 90, 220), font=f)
        v += step
    v = math.ceil(r[1] / step) * step
    while v <= r[3] + 1e-9:
        y = Y(v); d.line([(0, y), (crop.size[0], y)], fill=(255, 60, 160), width=1)
        d.text((2, y + 2), f"{v:.3f}".rstrip("0").rstrip("."), fill=(200, 0, 120), font=f)
        v += step
    pathlib.Path(out).parent.mkdir(parents=True, exist_ok=True)
    crop.save(out)
    return out

def check(entries, out, maxside=2000):
    """Overlay the boxes of entries (all on one page) with their ids, plus a strip of crops."""
    page = entries[0]["page"]
    im = load(page); W, H = im.size
    s = maxside / max(W, H)
    small = im.resize((int(W * s), int(H * s)), Image.LANCZOS)
    d = ImageDraw.Draw(small); f = FONT(18)
    for e in entries:
        x0, y0, x1, y1 = to_px(e["bbox"], (W, H))
        d.rectangle([x0 * s, y0 * s, x1 * s, y1 * s], outline=(255, 0, 0), width=2)
        d.text((x0 * s + 2, y0 * s + 1), str(e["id"]).split("_")[-1], fill=(255, 0, 0), font=f)
    # crops strip
    cell = 220
    cols = 6
    rows = (len(entries) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * (cell + 24)), "white")
    ds = ImageDraw.Draw(sheet)
    for i, e in enumerate(entries):
        c = im.crop(to_px(e["bbox"], (W, H)))
        c.thumbnail((cell - 8, cell - 8))
        x, y = (i % cols) * cell, (i // cols) * (cell + 24)
        sheet.paste(c, (x + 4, y + 4))
        ds.text((x + 4, y + cell), f"{str(e['id']).split('_')[-1]} {e.get('type','')}"[:30], fill="black", font=FONT(14))
    canvas = Image.new("RGB", (max(small.size[0], sheet.size[0]), small.size[1] + sheet.size[1]), "white")
    canvas.paste(small, (0, 0)); canvas.paste(sheet, (0, small.size[1]))
    pathlib.Path(out).parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)
    return out
