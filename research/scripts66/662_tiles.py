"""Round 66: blind figure tiles for item tagging (PREREG66 section 2).
Each pass-1 figure: box + 15% margin, full resolution, longest side <= 640 px, on a neutral grey tile with a
random 4-letter code; random order (seed 6602).  Key -> data66/tiles_key.json (not shown to taggers).
Pass-2 subset: seeded 20% (seed 6603) -> data66/tiles_pass2_codes.json.  Tiles in var/round66/tiles/."""
import sys, json, string
import numpy as np
from PIL import Image
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from lib66 import *


def main():
    out = VAR / "tiles"; out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("*.jpg"):
        f.unlink()
    figs = []
    for p in PAGES:
        net = load_net(p)
        for f in net["figures"]:
            figs.append((p, f["id"], f["box"]))
    rng = np.random.default_rng(6602)
    order = rng.permutation(len(figs))
    codes, used = [], set()
    while len(codes) < len(figs):
        c = "".join(rng.choice(list(string.ascii_uppercase), 4))
        if c not in used:
            used.add(c); codes.append(c)
    key = {}
    imgs = {}
    for k, i in enumerate(order):
        p, fid, b = figs[i]
        if p not in imgs:
            imgs = {p: Image.open(image_for(p)).convert("RGB")}
        im = imgs[p]; W, H = im.size
        w, h = b[2] - b[0], b[3] - b[1]
        x0, y0 = max(0, b[0] - 0.15 * w), max(0, b[1] - 0.15 * h)
        x1, y1 = min(1, b[2] + 0.15 * w), min(1, b[3] + 0.15 * h)
        cr = im.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)))
        s = min(1.0, 640 / max(cr.size))
        cr = cr.resize((max(1, int(cr.size[0] * s)), max(1, int(cr.size[1] * s))), Image.LANCZOS)
        tile = Image.new("RGB", (cr.size[0] + 40, cr.size[1] + 40), (128, 128, 128))
        tile.paste(cr, (20, 20))
        tile.save(out / f"{codes[k]}.jpg", quality=92)
        key[codes[k]] = dict(page=p, figure=fid)
    json.dump(key, open(D66 / "tiles_key.json", "w"), indent=1)
    allc = sorted(key)
    r2 = np.random.default_rng(6603)
    sub = sorted(r2.choice(allc, size=int(round(0.2 * len(allc))), replace=False).tolist())
    json.dump(dict(seed=6603, codes=sub), open(D66 / "tiles_pass2_codes.json", "w"), indent=1)
    print(len(key), "tiles;", len(sub), "pass-2")


if __name__ == "__main__":
    main()
