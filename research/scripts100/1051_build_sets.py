"""Round 100: build every glyph used (source sets, null pool, control sources, target inventories) as stroke skeletons.
-> results100/derived/cache/glyphs.npz (skeletons) + results100/derived/sets.json (manifest).  PREREG100 sections 1, 5, 6.
Shapes only; no meaning is assigned to any glyph."""
import importlib.util, json, random, re
from pathlib import Path
import numpy as np, cv2
from PIL import Image
import lib100d as D

BASE = D.BASE; S, T, L92, L99 = D.S, D.T, D.L92, D.L99
CAP = 40
rng_set = random.Random(100)


def rgba_mask(p):
    im = Image.open(p).convert("RGBA"); a = np.array(im)
    return (a[..., 3] > 100) & (a[..., :3].mean(-1) < 128)


def font_chars(chars, fontname=None, fontpath=None):
    fp = fontpath or S.font_for(fontname)
    return [(c, S.to_mask(S.render_char(c, fp))) for c in chars]


_n270 = None
def find_font_render(ch):
    global _n270
    if _n270 is None:
        spec = importlib.util.spec_from_file_location("n270", BASE / "scripts27/270_numeral_systems.py")
        _n270 = importlib.util.module_from_spec(spec); spec.loader.exec_module(_n270); _n270.FONTS = _n270.font_files()
    path, _ = _n270.find_font(ch, None)
    if not path: return None
    im = _n270.render_text(ch, path)
    return None if im is None else S.to_mask(np.array(im))


def sets():
    out = {}
    for key, sub in (("goth_tex", "gothic_textura_fonts"), ("goth_frak", "gothic_fraktur_fonts")):
        idx = json.load(open(BASE / "data45" / sub / "index.json")); idx = idx if isinstance(idx, list) else idx["items"]
        out[key] = [("%s %s" % (i["font"], i["meaning"]), T.svg_mask(BASE / "data45" / i["svg_path"], 300)) for i in idx if i["meaning"].islower()]
    idx = json.load(open(BASE / "data45/cappelli_abbrev_signs/index.json")); idx = idx if isinstance(idx, list) else idx["items"]
    out["cappelli"] = [(i["id"].split(".")[-1], T.svg_mask(BASE / "data45" / i["svg_path"], 300)) for i in idx]
    dated = L99.dated_sets()
    out["alch_pre"] = [(i["id"], L99.ref_mask(i)) for i in dated if i["set"] == "Dpre"]
    out["alch_later"] = [(i["id"], L99.ref_mask(i)) for i in dated if i["set"] == "Dlater"]
    out["alch_uni"] = [(i["key"], T.svg_mask(i["svg"], 300)) for i in L99.unicode_set()]
    pa = []
    for sub in ("planetary_zodiac", "apothecary"):
        idx = json.load(open(BASE / "data32" / sub / "index.json")); idx = idx if isinstance(idx, list) else idx["items"]
        for i in idx:
            cp = i["id"].split(".")[-1]; pa.append(("%s:%s" % (sub, cp), T.svg_mask(BASE / "data32" / sub / "svg" / (cp + ".svg"), 300)))
    out["planet_apoth"] = pa
    out["latin_min"] = font_chars("abcdefghijklmnopqrstuvwxyz", "NotoSerif-Regular.ttf")
    rn = []
    for cp in [0x2170, 0x2174, 0x2179, 0x217C, 0x217D, 0x217E, 0x217F] + list(range(0x2180, 0x2189)):
        m = find_font_render(chr(cp))
        if m is not None and m.sum() > 20: rn.append(("U+%04X" % cp, m))
    for f in sorted((BASE / "data27/glyphs/latin_ms_number_marks").glob("*.png")):
        rn.append(("ms_number_mark:" + f.stem, S.to_mask(np.array(Image.open(f).convert("L")))))
    out["roman_num"] = rn
    hm = json.load(open(BASE / "data31/merchant_marks/index.json"))["marks"]
    out["marks_pre"] = [("hudd:%s" % m["hudd_no"], rgba_mask(BASE / "data31/merchant_marks" / m["files"]["png"])) for m in hm if m.get("year") and m["year"] < 1450]
    out["marks_later"] = [("hudd:%s" % m["hudd_no"], rgba_mask(BASE / "data31/merchant_marks" / m["files"]["png"])) for m in hm if m.get("year") and m["year"] >= 1450]
    # secondary
    rz = json.load(open(BASE / "data32/masons_marks/index.json"))["items"]
    def rzm(i): return rgba_mask(BASE / "data32/masons_marks/png" / (i["id"] + ".png"))
    out["masons_pre"] = [(i["id"], rzm(i)) for i in rz if str(i.get("pre1450")).lower() in ("yes", "true")]
    out["masons_later"] = [(i["id"], rzm(i)) for i in rz if str(i.get("pre1450")).lower() in ("no", "false")]
    idx = json.load(open(BASE / "data32/runes/index.json")); idx = idx if isinstance(idx, list) else idx["items"]
    out["runes"] = [(i["id"], T.svg_mask(BASE / "data32/runes/svg" / (i["id"].split(".")[-1] + ".svg"), 300)) for i in idx]
    out["latin_cap"] = font_chars("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "NotoSerif-Regular.ttf")
    out["greek_min"] = font_chars([chr(c) for c in range(0x3B1, 0x3CA) if c != 0x3C2], "NotoSerif-Regular.ttf")
    out["greek_cap"] = font_chars([chr(c) for c in range(0x391, 0x3AA) if c != 0x3A2], "NotoSerif-Regular.ttf")
    out["latin_min_libserif"] = font_chars("abcdefghijklmnopqrstuvwxyz", "LiberationSerif-Regular.ttf")   # PC1 source
    return out


# deviation 1: only 25 of the 37 round-27 null scripts have a font on this machine; 11 more scripts with installed
# Noto fonts are added (first 36 letters of each, by cmap coverage) so the coherent null has >= 35 scripts.
EXTRA_NULL = {"balinese": (0x1B05, 0x1B33, "Noto Sans Balinese"), "javanese": (0xA984, 0xA9B2, "Noto Sans Javanese"),
              "meetei": (0xABC0, 0xABDA, "Noto Sans Meetei Mayek"), "nko": (0x07CA, 0x07EA, "Noto Sans NKo"),
              "olchiki": (0x1C5A, 0x1C77, "Noto Sans Ol Chiki"), "oriya": (0x0B15, 0x0B39, "Noto Sans Oriya"),
              "sundanese": (0x1B8A, 0x1BA0, "Noto Sans Sundanese"), "thaana": (0x0780, 0x07A5, "Noto Sans Thaana"),
              "yi": (0xA000, 0xA48C, "Noto Sans Yi"), "hangul_jamo": (0x3131, 0x3163, "Noto Sans CJK KR"),
              "bopomofo": (0x3105, 0x3129, "Noto Sans CJK KR")}


def extra_null(cap=36):
    import subprocess, unicodedata
    from fontTools.ttLib import TTFont
    out = {}
    for sc, (a, b, fam) in EXTRA_NULL.items():
        path = subprocess.run(["fc-match", "-f", "%{file}", fam], capture_output=True, text=True).stdout.strip()
        tt = TTFont(path, fontNumber=0) if path.endswith(".ttc") else TTFont(path)
        cmap = tt.getBestCmap(); res = []
        for cp in range(a, b + 1):
            ch = chr(cp)
            if cp not in cmap or unicodedata.category(ch).startswith(("M", "C", "Z", "N")): continue
            m = S.to_mask(S.render_char(ch, path))
            if m.sum() > 20 and S.Shape(m).ok: res.append(("%s U+%04X" % (ch, cp), m))
            if len(res) >= cap: break
        if len(res) >= 8: out[sc] = res
    return out


def warp(mask):
    src = L92.prep(mask); h, w = src.shape; c = (w / 2, h / 2)
    A = np.array([[0.9, 0.12, 0], [-0.12, 0.9, 0]], np.float32); A[:, 2] = np.array(c) - A[:, :2] @ np.array(c)
    img = cv2.warpAffine(src, A, (w, h), flags=cv2.INTER_LINEAR, borderValue=0)
    return cv2.warpAffine(img, cv2.getRotationMatrix2D(c, 6, 1.0), (w, h), flags=cv2.INTER_LINEAR, borderValue=0) > 110


def main():
    skel, man = {}, dict(sets={}, null={}, targets={}, pc1={})
    def add(gid, mask):
        sk = D.skeleton(mask)
        if sk is None or sk.sum() < 5: return False
        skel[gid] = sk; return True
    # source sets (cap 40, seeded)
    for key, items in sets().items():
        if len(items) > CAP: items = [items[i] for i in sorted(random.Random("100:" + key).sample(range(len(items)), CAP))]
        ids = []
        for name, m in items:
            gid = "%s|%s" % (key, name)
            if add(gid, m): ids.append(gid)
        man["sets"][key] = ids; print(key, len(ids), flush=True)
    # null pool
    for sc, (names, srcs) in L92.null_scripts(36).items():
        ids = []
        for n, s in zip(names, srcs):
            gid = "null|%s|%s" % (sc, n.split()[-1])
            if add(gid, L92.transform(s, 0)): ids.append(gid)
        man["null"][sc] = ids
    for sc, items in extra_null().items():
        ids = []
        for n, m in items:
            gid = "null|%s|%s" % (sc, n.split()[-1])
            if add(gid, m): ids.append(gid)
        man["null"][sc] = ids
    print("null", sum(len(v) for v in man["null"].values()), flush=True)
    # targets: Voynich core
    core, _ = L99.masters()
    vt = []
    for c in core:
        if c["name"] == "qo": continue
        gid = "voy|" + c["name"]
        if add(gid, c["mask"]): vt.append(gid)
    man["targets"]["voy"] = vt
    for sd in range(1, 6):
        ids = []
        for g in vt:
            gid = "scr%d|%s" % (sd, g.split("|")[1]); skel[gid] = D.scramble(skel[g], sd * 1000 + vt.index(g)); ids.append(gid)
        man["targets"]["scr%d" % sd] = ids
    # PC1 synthetic ciphers: Noto Sans a-z, 3 random non-identity variant rules, p(unedited) = 0.25, warp, pen
    base = font_chars("abcdefghijklmnopqrstuvwxyz", "NotoSans-Regular.ttf")
    for seed in range(101, 106):
        r = np.random.default_rng(seed)
        rules = [int(x) for x in r.choice(np.arange(1, len(D.VRULES)), 3, replace=False)]
        ids, truth = [], []
        for ch, m in base:
            sk = D.skeleton(m)
            ri = 0 if r.random() < 0.25 else rules[int(r.integers(0, 3))]
            o, mo = D.VRULES[ri]
            edited = np.ascontiguousarray(D.orient(D.pen(D.modify(sk, mo)), o))
            gid = "pc1_%d|%s" % (seed, ch)
            if add(gid, warp(edited)): ids.append(gid); truth.append(D.RULES[ri])
        man["targets"]["pc1_%d" % seed] = ids
        man["pc1"][str(seed)] = dict(rules=[D.RULES[i] for i in rules], per_letter=truth)
    # PC2 Cherokee (40 seeded from U+13A0-13F4)
    fp = next((p for p in ("/usr/share/fonts/google-noto-vf/NotoSansCherokee[wght].ttf", "/usr/share/fonts/truetype/noto/NotoSansCherokee-Regular.ttf") if __import__("os").path.exists(p)), "/usr/share/fonts/google-noto-vf/NotoSansCherokee[wght].ttf")
    cps = sorted(random.Random(100).sample(range(0x13A0, 0x13F5), 40))
    ids = []
    for cp in cps:
        gid = "cherokee|U+%04X" % cp
        if add(gid, S.to_mask(S.render_char(chr(cp), fp))): ids.append(gid)
    man["targets"]["cherokee"] = ids
    # PC3 Glagolitic and negatives: the null-pool letters of that script as targets
    print("null scripts:", {k: len(v) for k, v in man["null"].items()}, flush=True)
    for sc in ("glagolitic", "ethiopic", "thai", "tamil", "georgian", "armenian"):
        if sc not in man["null"]: print("not available as target:", sc); continue
        ids = []
        for g in man["null"][sc]:
            gid = "tgt_%s|%s" % (sc, g.split("|")[-1]); skel[gid] = skel[g]; ids.append(gid)
        man["targets"]["tgt_" + sc] = ids
    man["complexity"] = {g: D.complexity(s) for g, s in skel.items()}
    keys = sorted(skel)
    np.savez_compressed(D.CACHE / "glyphs.npz", keys=np.array(keys), sk=np.packbits(np.stack([skel[k] for k in keys]), axis=-1))
    json.dump(man, open(D.OUT / "sets.json", "w"), indent=0)
    print("glyphs", len(keys))


if __name__ == "__main__":
    main()
