#!/usr/bin/env python3
"""Round 60: blind labelling sheets (PREREG60 section 2).
Selects the 357 held/worn/container objects (no stars), shuffles them (seed 6001), gives random 4-letter codes,
draws 4x4 sheets with no page/id text.  Pass 2: 20% (seed 6002), new order, new codes.
Writes results60/blind_key.json (code -> id; NOT for the labeller) and results60/sheets/{p1,p2}_NN.png (stored as .jpg after labelling, to save space)."""
import json, random, string
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent.parent
D = BASE / "data56/objects"
OUT = BASE / "results60"; (OUT / "sheets").mkdir(parents=True, exist_ok=True)
TILE, PAD, NC = 300, 14, 4

def selection():
    e = json.load(open(D / "index.json"))["entries"]
    return [x for x in e if x["type"] in ("held_object", "worn_item", "container") and x["subtype"] != "star"]

def codes(n, rng, taken):
    out = []
    while len(out) < n:
        c = "".join(rng.choice(string.ascii_uppercase) for _ in range(4))
        if c not in taken: taken.add(c); out.append(c)
    return out

def font(sz):
    for f in ["/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if Path(f).exists(): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()

def sheets(tag, items):
    F = font(26); n = 0
    for s in range(0, len(items), NC * NC):
        chunk = items[s:s + NC * NC]; rows = (len(chunk) + NC - 1) // NC
        im = Image.new("RGB", (NC * (TILE + PAD) + PAD, rows * (TILE + 40 + PAD) + PAD), (128, 128, 128))
        dr = ImageDraw.Draw(im)
        for k, (code, oid) in enumerate(chunk):
            r, c = divmod(k, NC); x0 = PAD + c * (TILE + PAD); y0 = PAD + r * (TILE + 40 + PAD)
            cr = Image.open(D / "crops" / (oid + ".png")).convert("RGB")
            z = min(TILE / cr.width, TILE / cr.height); cr = cr.resize((max(1, int(cr.width * z)), max(1, int(cr.height * z))), Image.LANCZOS)
            im.paste(cr, (x0 + (TILE - cr.width) // 2, y0 + (TILE - cr.height) // 2))
            dr.text((x0 + 4, y0 + TILE + 6), code, fill=(255, 255, 255), font=F)
        im.save(OUT / "sheets" / ("%s_%02d.png" % (tag, n))); n += 1
    return n

def main():
    sel = selection(); ids = [x["id"] for x in sel]
    rng = random.Random(6001); order = ids[:]; rng.shuffle(order)
    taken = set(); c1 = codes(len(order), rng, taken)
    p1 = list(zip(c1, order))
    rng2 = random.Random(6002); sub = rng2.sample(ids, round(0.2 * len(ids))); rng2.shuffle(sub)
    c2 = codes(len(sub), rng2, taken); p2 = list(zip(c2, sub))
    n1 = sheets("p1", p1); n2 = sheets("p2", p2)
    json.dump(dict(note="code -> object id; never shown to the labellers", pass1=dict(p1), pass2=dict(p2),
                   pass1_order=[c for c, _ in p1], pass2_order=[c for c, _ in p2], n_sheets=[n1, n2]),
              open(OUT / "blind_key.json", "w"), indent=1)
    print(len(ids), "objects;", n1, "pass-1 sheets;", len(sub), "pass-2 items,", n2, "sheets")

if __name__ == "__main__":
    main()
