"""Round 69: material for the readers (PREREG69 sections 1 and 3).
- blind group reader: 4 pages (seed 6901) from pages with >= 2 groups, page image with the pass-1 figure
  boxes drawn and numbered (nothing else) -> var/round69/blind/<page>_figs.jpg (+ zoomed halves);
  the number -> figure key stays in var/round69/blind_key.json (not shown to the reader).
- text readers: per page the paragraph and label lists from corpus 10b -> data69/textlist_<page>.json.
CPU only."""
import json, random
from collections import Counter
from PIL import Image, ImageDraw
import lib69
from lib69 import PAGES, VAR, D69



def font(sz):
    from PIL import ImageFont
    for f in ["/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        try:
            return ImageFont.truetype(f, sz)
        except OSError:
            pass
    return ImageFont.load_default(size=sz)


def main():
    F = lib69.figures()
    ng = Counter()
    for p in PAGES:
        ng[p] = len({lib69.gid(f) for f in F if f["page"] == p and lib69.gid(f)})
    elig = [p for p in PAGES if ng[p] >= 2]
    rng = random.Random(6901)
    blind = sorted(rng.sample(elig, 4), key=PAGES.index)
    print("eligible", len(elig), "blind pages", blind)
    out = VAR / "blind"; out.mkdir(parents=True, exist_ok=True)
    key = {}
    for p in blind:
        figs = [f for f in F if f["page"] == p]
        order = list(range(len(figs))); random.Random(f"6901{p}").shuffle(order)
        im = Image.open(lib69.lib66.image_for(p)).convert("RGB"); W, H = im.size
        d = ImageDraw.Draw(im); fn = font(max(60, W // 28))
        key[p] = {}
        for num, i in enumerate(order, 1):
            f = figs[i]; b = f["box"]
            key[p][str(num)] = f["figure"]
            xy = [b[0] * W, b[1] * H, b[2] * W, b[3] * H]
            d.rectangle(xy, outline=(255, 0, 255), width=max(3, W // 600))
            tb = d.textbbox((xy[0] + 4, xy[1] + 4), str(num), font=fn)
            d.rectangle([tb[0] - 4, tb[1] - 4, tb[2] + 4, tb[3] + 4], fill=(255, 255, 255), outline=(255, 0, 255), width=3)
            d.text((xy[0] + 4, xy[1] + 4), str(num), fill=(200, 0, 200), font=fn)
        sm = im.resize((int(W * 1600 / H), 1600), Image.LANCZOS); sm.save(out / f"{p}_figs.jpg", quality=88)
        for k, (ya, yb) in enumerate([(0, 0.55), (0.45, 1.0)]):
            cr = im.crop((0, int(ya * H), W, int(yb * H)))
            cr.resize((1600, int(1600 * cr.size[1] / cr.size[0])), Image.LANCZOS).save(out / f"{p}_figs_half{k}.jpg", quality=88)
    json.dump({"seed": 6901, "eligible": elig, "pages": blind, "key": key}, open(VAR / "blind_key.json", "w"), indent=1)

    toks = lib69.page_tokens()
    for p in PAGES:
        pars, labs = lib69.text_units(toks[p])
        P = []
        for par, r in pars.items():
            lines = []
            for ln, ts in r["lines"].items():
                w = [t["w"] for t in ts]
                lines.append({"line": ln, "n_words": len(w), "first": " ".join(w[:3]), "last": " ".join(w[-2:])})
            P.append({"paragraph": par, "n_lines": len(lines), "lines": lines})
        L = [{"label": ln, "locus": r["loc"], "words": " ".join(r["words"])} for ln, r in labs.items()]
        json.dump({"page": p, "paragraphs": P, "labels": L}, open(D69 / f"textlist_{p}.json", "w"), indent=1)
        print(p, len(P), "paragraphs", len(L), "labels")


if __name__ == "__main__":
    main()
