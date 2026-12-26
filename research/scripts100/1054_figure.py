# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 100 figure: best-fitting pairings per source set, drawn as  source | rule | edited source | Voynich master | real crop.
-> results100/pairings.png.  Every row is a shape derivation candidate, not a reading."""
import json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import lib100d as D

FIG = D.BASE / "results100/pairings.png"
CELL = 96


def load_skel():
    out = {}
    for f in ("glyphs.npz", "glyphs_extra.npz", "glyphs_extra_tiers.npz"):
        p = D.CACHE / f
        if p.exists():
            z = np.load(p); out.update({k: s for k, s in zip(z["keys"], np.unpackbits(z["sk"], axis=-1)[..., :D.CAN].astype(bool))})
    return out


def tile(mask):
    m = mask.astype(np.uint8)
    ys, xs = np.nonzero(m)
    if not len(ys): return np.full((CELL, CELL), 255, np.uint8)
    m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    s = (CELL - 16) / max(m.shape); m = cv2.resize(m * 255, (max(1, int(m.shape[1] * s)), max(1, int(m.shape[0] * s))), interpolation=cv2.INTER_AREA)
    out = np.full((CELL, CELL), 255, np.uint8); y0, x0 = (CELL - m.shape[0]) // 2, (CELL - m.shape[1]) // 2
    out[y0:y0 + m.shape[0], x0:x0 + m.shape[1]] = 255 - m; return out


def main(nsets=6, npairs=4):
    fit = json.load(open(D.OUT / "fit.json")); skel = load_skel()
    for f in D.OUT.glob("fit_extra_*.json"): fit.update(json.load(open(f)))
    crops = np.load(D.BASE / "results92/crops.npz")
    sets = sorted([k for k in fit if k.startswith("set|")], key=lambda k: -fit[k]["z"][0])[:nsets]
    rows = []
    for k in sets:
        f = fit[k]; pairs = [p for p in f["describe"]["pairs"] if p["D"] is not None][:npairs]
        for p in pairs:
            o, m = p["rule"].split("|"); src = skel[p["source"]]; tname = p["target"].split("|")[1]
            ed = D.orient(D.pen(D.modify(src, m)), o)
            cr = crops[tname][0] if tname in crops.files else np.zeros((10, 10), bool)
            rows.append((k[4:], p, [tile(D.pen(src)), tile(ed), tile(D.pen(skel[p["target"]])), tile(cr)]))
    # named Lavinde pairs (addendum): cipher sign | edited by the best rule | edited by Owner's own flip | Voynich query
    try:
        named = json.load(open(D.OUT / "lavinde_named.json"))
        CA = D.BASE / "data101/cipher_alphabets_1379_1450"; its = {i["id"]: i for i in json.load(open(CA / "index.json"))["items"]}
        flips = {"lavinde_k03_y__owner_crop": "id|none", "lavinde_k04_n__at176": "rot180|none", "lavinde_k13_z__f1r_04": "mirTB|none", "lavinde_k03_f__v3h3_x": "mirTB|none"}
        qs = {"lavinde_k03_y__owner_crop": cv2.imread(str(D.OUT / "owner_upload_mask.png"), 0) < 128,
              "lavinde_k04_n__at176": {m["name"]: m["mask"] for m in D.L92.voynich_masters()}["at176"],
              "lavinde_k13_z__f1r_04": D.T.svg_mask(D.BASE / "data56/objects/svg/f1r_04.svg", 1000),
              "lavinde_k03_f__v3h3_x": D.T.svg_mask(D.BASE / "results95/font_v3/glyphs/VoynichWorkshop-Hand3/x.svg", 1000)}
        for k, r in named.items():
            if k.startswith("_"): continue
            if k.startswith("cappelli"):
                sid = "cappelli pXXXI_04"; sk = D.skeleton(D.T.svg_mask(D.BASE / "data101/cappelli_retrace/svg/pXXXI_04.svg", 300))
                qs[k] = {m["name"]: m["mask"] for m in D.L92.voynich_masters()}.get("lig_" + k.split("__")[1]) if not k.endswith("ee") else D.L99.row_of(["e", "e"], gap_of="e")
            else:
                sid = r["source"].split(" ")[0]; sk = D.skeleton(D.T.svg_mask(CA / its[sid]["svg"], 300))
            o, m = r["best_rule"].split("|"); o2, m2 = flips.get(k, "id|none").split("|")
            p = dict(source=sid if sid.startswith("cappelli") else "Lavinde " + sid, rule="%s (Owner: %s)" % (r["best_rule"], flips.get(k, "-")), target="named|" + k.split("__")[1], D=r["best_D"])
            rows.append(("named pair", p, [tile(D.pen(sk)), tile(D.orient(D.pen(D.modify(sk, m)), o)), tile(D.pen(D.skeleton(qs[k]))),
                                           tile(D.orient(D.pen(D.modify(sk, m2)), o2))]))
    except FileNotFoundError:
        pass
    W = max(980, 260 + 4 * CELL + 3 * 8); H = 40 + len(rows) * (CELL + 6)
    img = Image.new("L", (W, H), 255); d = ImageDraw.Draw(img); font = ImageFont.load_default()
    d.text((6, 6), "Round 100: shape derivation candidates, not readings.  Set rows: source | edited | Voynich v2 master | real crop.  Named rows: cipher sign | best-rule edit | Voynich query | Owner's flip", fill=0, font=font)
    d.text((260, 22), "source", fill=0, font=font); d.text((260 + CELL + 8, 22), "edited", fill=0, font=font)
    d.text((260 + 2 * (CELL + 8), 22), "Voynich master", fill=0, font=font); d.text((260 + 3 * (CELL + 8), 22), "real crop", fill=0, font=font)
    for i, (sk, p, tiles) in enumerate(rows):
        y = 40 + i * (CELL + 6)
        d.text((6, y + 10), "%s" % sk, fill=0, font=font)
        d.text((6, y + 26), (p["source"].split("|", 1)[1] if "|" in p["source"] else p["source"])[:34], fill=0, font=font)
        d.text((6, y + 42), "rule: %s" % p["rule"], fill=0, font=font)
        d.text((6, y + 58), "-> %s   D = %.2f" % (p["target"].split("|")[1], p["D"]), fill=0, font=font)
        d.text((6, y + 74), "candidate, not a reading", fill=90, font=font)
        for j, t in enumerate(tiles): img.paste(Image.fromarray(t), (260 + j * (CELL + 8), y))
    img.save(FIG); print(FIG, len(rows))


if __name__ == "__main__":
    main()
