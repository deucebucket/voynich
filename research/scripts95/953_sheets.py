#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 95 / font v3, step 3: review sheets for Owner and the specimen.

Writes results95/font_v3/sheets/:
  master_vs_crops_NN.png   per mastered glyph: the v3 outline | the crop agreement map with the completeness check
                           (green = stroke added by the fix, red box = extra stroke flagged) | the 12 best real crops
  hand_comparison_NN.png   per glyph: unified + Hand 1..5 outlines side by side, crop counts, IoU with unified
  v2_vs_v3_NN.png          every glyph: v2 (grey) next to v3 (black), with the v3 source
  flagged.png              every glyph flagged uncertain (list in results95/font_v3/flagged.json)
  specimen.png             alphabet, ligatures, alternates (ss01-ss04), odd glyphs, sample passage in all six families
"""
import json
import sys
from pathlib import Path

import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common95 as K  # noqa: E402
from common95 import E, XH, CH, CW  # noqa: E402

OUT = K.OUT
SH = OUT / "sheets"
MAST = K.WORK / "masters"
FAMS = [("VoynichWorkshop", "Unified")] + [(f"VoynichWorkshop-Hand{h}", f"Hand {h}") for h in K.HANDS]
LAB = ImageFont.load_default(16)
SMALL = ImageFont.load_default(13)
BIG = ImageFont.load_default(24)
PASSAGE = [("f1r:1", "fachys ykal ar ataiin shol shory cthres y kor sholdy"),
           ("f1r:2", "sory ckhar or y kair chtaiin shar ase cthar cthar dan"),
           ("f1r:3", "syaiir sheky or ykaiin shod cthoary cthes daraiin sy"),
           ("f1r:4", "soiin oteey oteos roloty cthiar daiin okaiin or okan"),
           ("f1r:5", "sair y chear cthaiin cphar cfhaiin"),
           ("f54r:11", "daiin okor or ol ckhol chor cho@165; dam or sho chol dom")]


def font(slug, size):
    return ImageFont.truetype(str(OUT / "fonts" / slug / f"{slug}.ttf"), size, layout_engine=ImageFont.Layout.RAQM)


def v2font(size):
    return ImageFont.truetype(str(E.OUT / "v2" / "voynich_eva_v2.ttf"), size, layout_engine=ImageFont.Layout.RAQM)


def glyph_img(F, ch, box=(150, 170), fill=0):
    """render one character centred in a box (fits by shrinking)."""
    im = Image.new("L", box, 255)
    d = ImageDraw.Draw(im)
    l, t, r, b = d.textbbox((0, 0), ch, font=F, anchor="ls")
    if r - l <= 0:
        return im
    s = min((box[0] - 16) / (r - l), (box[1] - 16) / (b - t), 1.0)
    if s < 1.0:
        F = F.font_variant(size=max(8, int(F.size * s)))
        l, t, r, b = d.textbbox((0, 0), ch, font=F, anchor="ls")
    d.text(((box[0] - (r - l)) / 2 - l, (box[1] - (b - t)) / 2 - t), ch, font=F, fill=fill, anchor="ls")
    return im


def crop_tile(c, box=(96, 96)):
    c = np.clip(c.astype(np.float32) / (255 if c.dtype == np.uint8 else 1), 0, 1)
    ys, xs = np.nonzero(c > 0.1)
    if not len(ys):
        return Image.new("L", box, 255)
    p = 6
    c = c[max(0, ys.min() - p):ys.max() + p, max(0, xs.min() - p):xs.max() + p]
    s = min(box[0] / c.shape[1], box[1] / c.shape[0])
    g = cv2.resize((255 - c * 255).astype(np.uint8), (max(1, int(c.shape[1] * s)), max(1, int(c.shape[0] * s))), interpolation=cv2.INTER_AREA)
    im = Image.new("L", box, 255)
    im.paste(Image.fromarray(g), ((box[0] - g.shape[1]) // 2, (box[1] - g.shape[0]) // 2))
    return im


def cp_of(name):
    m = {g["glyph"]: g for g in json.loads((OUT / "mapping.json").read_text())["glyphs"]}
    return chr(int(m[name]["pua"][0][2:], 16)) if name in m else None


def mastered():
    out = {}
    for p in sorted(MAST.glob("*.json")):
        d = json.loads(p.read_text())
        if d.get("status") == "mastered":
            out[d["name"]] = d
    return out


def paginate(rows, per, stem, title, sub):
    files = []
    for i in range(0, len(rows), per):
        chunk = rows[i:i + per]
        W = max(r.width for r in chunk)
        H = 70 + sum(r.height for r in chunk)
        im = Image.new("L", (W, H), 255)
        d = ImageDraw.Draw(im)
        d.text((14, 10), f"{title} ({i // per + 1}/{-(-len(rows) // per)})", font=BIG, fill=0)
        d.text((14, 42), sub, font=SMALL, fill=60)
        y = 70
        for r in chunk:
            im.paste(r, (0, y))
            y += r.height
        fn = SH / f"{stem}_{i // per + 1:02d}.png"
        im.save(fn, optimize=True)
        files.append(fn.name)
    return files


def sheet_master_vs_crops(ms):
    cps = {n: cp_of(n) for n in ms}
    F = font("VoynichWorkshop", 120)
    rows = []
    for n, d in sorted(ms.items()):
        z = np.load(MAST / f"{n}.npz")
        row = Image.new("L", (1500, 250), 255)
        dr = ImageDraw.Draw(row)
        dr.line([0, 0, 1500, 0], fill=200)
        soft = d["iou_mean"] < 0.45
        if cps[n] and not soft:
            row.paste(glyph_img(F, cps[n], (170, 200)), (8, 22))
        else:
            row.paste(crop_tile((z["M"] * 255).astype(np.uint8), (170, 200)), (8, 22))
            dr.text((8, 226), "soft master: NOT USED", font=SMALL, fill=0)
        # agreement map + completeness overlay
        P = z["P"].astype(np.float32)
        M, M0 = z["M"], z["M0"]
        ys, xs = np.nonzero(P > 0.05)
        y0, y1, x0, x1 = max(0, ys.min() - 6), ys.max() + 6, max(0, xs.min() - 6), xs.max() + 6
        rgb = np.dstack([255 - P * 200] * 3).astype(np.uint8)
        cnt, _ = cv2.findContours(M0.astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(rgb, cnt, -1, (40, 40, 200), 1)
        add = M & ~M0
        rgb[add] = (0, 170, 0)
        for e in d["completeness"]["extra_strokes_flagged"]:
            bx = e["box"]
            cv2.rectangle(rgb, (bx[0] - 2, bx[1] - 2), (bx[2] + 2, bx[3] + 2), (220, 0, 0), 1)
        sub = rgb[y0:y1, x0:x1]
        s = min(170 / sub.shape[1], 200 / sub.shape[0])
        sub = cv2.resize(sub, (int(sub.shape[1] * s), int(sub.shape[0] * s)), interpolation=cv2.INTER_NEAREST)
        row.paste(Image.fromarray(cv2.cvtColor(sub, cv2.COLOR_RGB2GRAY) if False else sub).convert("L"), (190, 22))
        for i, c in enumerate(z["top"][:12]):
            row.paste(crop_tile(c, (88, 96)), (380 + (i % 6) * 92, 22 + (i // 6) * 100))
        cpl = d["completeness"]
        txt = [f"{n}   {d['n_used']} crops used of {d['n_clean']} clean / {d['n_candidates']}",
               f"hands used {d['hands_used']}",
               f"IoU mean {d['iou_mean']} min {d['iou_min']}; IoU with v2 {d['iou_with_v2']}",
               f"completeness: coverage {cpl['coverage_before']} -> {cpl['coverage_after']}",
               f"missing strokes fixed {len(cpl['missing_strokes_fixed'])}, extra flagged {len(cpl['extra_strokes_flagged'])}, "
               f"removed {len(cpl['extra_components_removed'])}",
               f"flags in candidates: {d['flags']}"]
        for i, t in enumerate(txt):
            dr.text((940, 24 + i * 22), t[:80], font=SMALL, fill=0)
        dr.text((8, 4), "v3 outline", font=SMALL, fill=90)
        dr.text((190, 4), "crop agreement (dark = all crops), blue = majority, green = added by fix", font=SMALL, fill=90)
        dr.text((380, 232), "12 best real crops (all hands)", font=SMALL, fill=90)
        rows.append(row.convert("L"))
    return paginate(rows, 8, "master_vs_crops", "v3 masters vs their best crops",
                    "Left: the font outline. Middle: mean of the registered crops with the completeness check. Right: the 12 best crops.")


def sheet_hands(ms):
    names = sorted(n for n, d in ms.items() if d.get("hands") and cp_of(n))
    Fs = {slug: font(slug, 110) for slug, _ in FAMS}
    rows = []
    for n in names:
        d = ms[n]
        z = np.load(MAST / f"{n}.npz")
        row = Image.new("L", (1240, 300), 255)
        dr = ImageDraw.Draw(row)
        dr.line([0, 0, 1240, 0], fill=200)
        dr.text((8, 6), n, font=BIG, fill=0)
        ch = cp_of(n)
        for j, (slug, lab) in enumerate(FAMS):
            x = 8 + j * 205
            h = None if slug == "VoynichWorkshop" else slug[-1]
            hi = d["hands"].get(h) if h else None
            own = (h is None) or (hi and hi["status"] == "own master")
            g = glyph_img(Fs[slug], ch, (190, 180), fill=0 if own else 170)
            row.paste(g, (x, 40))
            if h is None:
                t = f"unified: {d['n_used']} crops"
            elif own:
                t = f"{lab}: {hi['n_used']} crops, IoU {hi['iou_with_unified']}"
            else:
                t = f"{lab}: fallback ({hi['n_clean'] if hi else 0} clean)"
            dr.text((x, 226), t, font=SMALL, fill=0 if own else 120)
            if h and own and f"top_h{h}" in z.files:
                for i, c in enumerate(z[f"top_h{h}"][:3]):
                    row.paste(crop_tile(c, (60, 50)), (x + i * 63, 246))
        rows.append(row)
    return paginate(rows, 7, "hand_comparison", "Per-scribe masters side by side",
                    "Black = the hand's own master (>= 8 clean crops); grey = fallback to the unified master. Under each: 3 of the hand's best crops.")


def sheet_v2_v3():
    mp = json.loads((OUT / "mapping.json").read_text())["glyphs"]
    F2, F3 = v2font(96), font("VoynichWorkshop", 96)
    rows = []
    rowimg = None
    tiles = []
    for g in mp:
        cp = chr(int(g["pua"][0][2:], 16))
        t = Image.new("L", (300, 200), 255)
        dr = ImageDraw.Draw(t)
        dr.rectangle([2, 2, 297, 197], outline=215)
        try:
            t.paste(glyph_img(F2, cp, (140, 150), fill=150), (6, 6))
        except Exception:
            pass
        t.paste(glyph_img(F3, cp, (140, 150), fill=0), (152, 6))
        dr.text((8, 158), f"{g['glyph']} {g['pua'][0]}", font=SMALL, fill=0)
        dr.text((8, 176), (g["source_v3"] or "")[:40], font=SMALL, fill=90)
        tiles.append(t)
    per_row = 4
    for i in range(0, len(tiles), per_row):
        r = Image.new("L", (1200, 200), 255)
        for j, t in enumerate(tiles[i:i + per_row]):
            r.paste(t, (j * 300, 0))
        rows.append(r)
    return paginate(rows, 8, "v2_vs_v3", "Font v2 (grey, left) vs v3 (black, right)", "Every glyph; under each pair: the v3 shape source.")


def flagged_list(ms):
    mp = json.loads((OUT / "mapping.json").read_text())["glyphs"]
    out = []
    for n, d in sorted(ms.items()):
        c = d["completeness"]
        why = []
        if c["coverage_before"] < 0.95:
            why.append(f"completeness coverage {c['coverage_before']} before fix")
        if c["missing_strokes_fixed"]:
            why.append(f"{len(c['missing_strokes_fixed'])} missing stroke(s) added by the fix")
        if c["extra_strokes_flagged"]:
            why.append(f"{len(c['extra_strokes_flagged'])} weakly supported stroke(s)")
        if c["extra_components_removed"]:
            why.append(f"{len(c['extra_components_removed'])} unsupported component(s) removed")
        if d["iou_mean"] < 0.45:
            why.append(f"soft master (crops agree weakly, IoU {d['iou_mean']}): NOT used, v2 shape kept or glyph left out")
        elif d["iou_mean"] < 0.5:
            why.append(f"soft master (crops agree weakly, IoU {d['iou_mean']})")
        if d.get("iou_with_v2") is not None and d["iou_with_v2"] < 0.5:
            why.append(f"differs from v2 (IoU {d['iou_with_v2']})")
        for h, hi in (d.get("hands") or {}).items():
            if hi.get("status") == "own master":
                hc = hi["completeness"]
                if hc["coverage_before"] < 0.95 or hc["extra_strokes_flagged"]:
                    why.append(f"hand {h} master: coverage {hc['coverage_before']}, {len(hc['extra_strokes_flagged'])} weak stroke(s)")
        if why:
            out.append(dict(glyph=n, kind="v3 master", reasons=why))
    for g in mp:
        src = g["source_v3"]
        if g["glyph"] in ms:
            continue
        if src.startswith("placeholder"):
            out.append(dict(glyph=g["glyph"], kind="untraced placeholder", reasons=["no usable crop: placeholder box with the code number"]))
        elif "v2 shape" in src:
            why = ["single crop or few crops: no completeness check possible (kept from v2, eye check)"]
            if g.get("status_v2") == "poor":
                why.append("v2 status poor")
            out.append(dict(glyph=g["glyph"], kind="v2 shape kept", reasons=why))
    K.dump(OUT / "flagged.json", dict(note="glyphs Owner should eye; reasons from the completeness check (scripts95/951) and the "
                                           "shape source; local-model flags are added by scripts95/954", flagged=out))
    # sheet: the flagged v3 masters + the kept v2 shapes, compact
    F3 = font("VoynichWorkshop", 80)
    tiles = []
    for f in out:
        cp = cp_of(f["glyph"])
        if cp is None:
            continue
        t = Image.new("L", (300, 190), 255)
        dr = ImageDraw.Draw(t)
        dr.rectangle([2, 2, 297, 187], outline=215)
        t.paste(glyph_img(F3, cp, (120, 120)), (6, 6))
        dr.text((132, 10), f["glyph"], font=LAB, fill=0)
        dr.text((132, 32), f["kind"], font=SMALL, fill=90)
        y = 130
        for r in f["reasons"][:3]:
            dr.text((8, y), r[:44], font=SMALL, fill=(0))
            y += 17
        tiles.append(t)
    rows = []
    for i in range(0, len(tiles), 4):
        r = Image.new("L", (1200, 190), 255)
        for j, t in enumerate(tiles[i:i + 4]):
            r.paste(t, (j * 300, 0))
        rows.append(r)
    return paginate(rows, 10, "flagged", "Glyphs flagged for an eye check", "Reasons under each glyph; full list in flagged.json."), out


def specimen():
    mp = json.loads((OUT / "mapping.json").read_text())["glyphs"]
    W = 1600
    parts = []

    def block(title, h):
        im = Image.new("L", (W, h), 255)
        ImageDraw.Draw(im).text((16, 8), title, font=BIG, fill=0)
        return im
    F = font("VoynichWorkshop", 64)
    # alphabet + ligatures, typed EVA under each
    base = [g for g in mp if g["kind"] in ("base", "ligature", "mark")]
    b = block("Alphabet and benches (typed EVA under each glyph)", 70 + 130 * (-(-len(base) // 16)))
    d = ImageDraw.Draw(b)
    for i, g in enumerate(base):
        x, y = 16 + (i % 16) * 98, 50 + (i // 16) * 130
        cp = chr(int(g["pua"][0][2:], 16))
        b.paste(glyph_img(F, cp, (94, 96)), (x, y))
        d.text((x + 30, y + 100), (g["eva_input"] or "")[:6], font=LAB, fill=60)
    parts.append(b)
    alts = [g for g in mp if g["kind"] == "variant"]
    b = block("Alternates (stylistic sets ss01 flat bar, ss02 hook, ss03 mixed p, ss04 paragraph gallows; f57v composite)", 210)
    d = ImageDraw.Draw(b)
    for i, g in enumerate(alts):
        x = 16 + i * 128
        b.paste(glyph_img(F, chr(int(g["pua"][0][2:], 16)), (124, 120)), (x, 50))
        d.text((x, 176), g["glyph"][:16], font=SMALL, fill=60)
    parts.append(b)
    odd = [g for g in mp if g["kind"] == "odd"]
    b = block("ZL odd glyphs @nnn (attested >= 2 in ZL: black; one-offs (extended set): grey; placeholders = untraced)",
              60 + 110 * (-(-len(odd) // 18)))
    d = ImageDraw.Draw(b)
    for i, g in enumerate(odd):
        x, y = 16 + (i % 18) * 87, 46 + (i // 18) * 110
        b.paste(glyph_img(F, chr(int(g["pua"][0][2:], 16)), (84, 84), fill=0 if g.get("set") == "attested" else 130), (x, y))
        d.text((x + 10, y + 86), g["eva_input"], font=SMALL, fill=60)
    parts.append(b)
    # passage in all six families
    for slug, lab in FAMS:
        Fp = font(slug, 46)
        b = block(f"{lab}: f1r lines 1-5 and f54r line 11 (typed EVA, ligatures automatic)", 60 + 76 * len(PASSAGE))
        d = ImageDraw.Draw(b)
        for i, (lid, t) in enumerate(PASSAGE):
            d.text((16, 66 + i * 76), lid, font=LAB, fill=100)
            d.text((110, 100 + i * 76), t.replace(" ", "."), font=Fp, fill=0, anchor="ls")
        parts.append(b)
    H = sum(p.height for p in parts)
    im = Image.new("L", (W, H + 80), 255)
    ImageDraw.Draw(im).text((16, 16), "Voynich Workshop font v3 - specimen (OFL 1.1; traced from Beinecke MS 408 open-access images)", font=BIG, fill=0)
    y = 70
    for p in parts:
        im.paste(p, (0, y))
        y += p.height
    im.save(SH / "specimen.png", optimize=True)
    return "specimen.png"


PRIOR_ART = """| Font | Author | Coverage | Encoding | Licence (as stated) | Source |
|---|---|---|---|---|---|
| EVA Hand 1 (EVA1.TTF, Type 1) | Gabriel Landini, 1998 | basic EVA letters + a 'splat' glyph; rare glyphs not stated | EVA ASCII / high ASCII | "free, but not public domain"; unmodified redistribution only, not in commercial packages | readme: as.up.krakow.pl/jvs/library/0-1-2007-08-28/EVA1.txt; listed at luc.devroye.org/fonts-30407.html |
| Voynich-EVAHandA / CurrierHandA (1997 package) | Landini | Hand A in EVA and Currier alphabets | EVA / Currier ASCII | same package terms (unverified) | luc.devroye.org/fonts-30407.html |
| Eva TTF (2025 update) and v101 TTF | Landini; Glen Claston (v101) | not stated | EVA / v101 ASCII | snippet only: "permitted for display on this web site, or for private use" (unverified; voynich.nu refused automated fetches) | voynich.nu/roadmap.html, voynich.nu/transcr.html |
| Voynich (fontlibrary.org) | after Claston's Voynich 101, UTF-8 update by W. Porquet | v101 | v101 | "Public Domain" (search snippet; page unreadable) | fontlibrary.org/en/font/voynich |
| Voynich Unicode / Voynich EVA / Voynich V101 / Fairfax EVA HD / Fairfax V101 HD | Rebecca Bettencourt, Kreative Software (mapping dated 2019-06-20) | superset of EVA and v101 | plane-15 PUA U+FF400-FF51F; EVA/V101 builds also at U+0020-00FF, U+F020-F0FF | no licence file in the repository | github.com/kreativekorp/voynich-unicode |
| Voynich Font (Regular / Etched / Hollow) | Megami Studios, 2008 | ~220 decorative glyphs (not a transcription font) | unknown | "Freeware, commercial use requires donation" | fontspace.com/voynich-font-f7143 |

No Unicode (L2), CSUR or UCSUR allocation for the Voynich script was found; the Kreative Korp plane-15 range is the only
published PUA mapping. None of these fonts states that its outlines were traced from the manuscript images; none
offers OpenType ligatures from typed EVA, stylistic alternates, per-scribe forms, or an open licence that allows
modification (Landini's terms forbid modified redistribution)."""


def readme(files, flagged):
    br = json.loads((OUT / "build_report.json").read_text())
    mp = json.loads((OUT / "mapping.json").read_text())["glyphs"]
    sp = json.loads((OUT / "spacing.json").read_text())
    fb = json.loads((OUT / "fallbacks.json").read_text())
    kinds = {}
    for g in mp:
        kinds.setdefault(g["kind"], []).append(g)
    traced = sum(1 for g in mp if not g["source_v3"].startswith("placeholder"))
    L = ["# Voynich Workshop font v3", "",
         "Owner (verbatim): [project hypothesis, see Research Questions in the ledger]", "",
         "Six installable families with the same glyph set, encoding, vertical metrics, EVA input rules and kerning (switch the font and the "
         "text stays the same):", "",
         "| Family | Folder | Own masters | Fallbacks |", "|---|---|---|---|"]
    for slug, v in br["families"].items():
        L.append(f"| {v['family']} | `fonts/{slug}/` ({slug}.otf / .ttf / .woff2; `_dashboard.ttf` adds the round-22 cluster glyphs) | "
                 f"{'all-hands masters' if not v['hand'] else v['n_own']} | {'-' if not v['hand'] else v['n_fallback']} |")
    L += ["", "Hand 4 has no aligned text page in the round-22 set (its pages are zodiac / astronomical rings and labels), so "
          "'Voynich Workshop Hand 4' is the unified font under another name, kept so the six families are complete; every glyph in it is a "
          "fallback. Hand fonts list their fallbacks in `fallbacks.json` and in the font's name-table description.", "",
          f"Licence: SIL Open Font License 1.1 (`OFL.txt`), no Reserved Font Name. Provenance: every traced outline comes from the Beinecke Rare "
          f"Book & Manuscript Library's open-access images of MS 408 (Yale's open access policy: \"Open access digital images may be used by "
          f"anyone for any purpose\", guides.library.yale.edu/openaccess; the Beinecke asks that it be cited as the source). No outline from "
          f"any other font was used. Please credit: Beinecke Rare Book & Manuscript Library, Yale University, MS 408.", "",
          "## Typing", "",
          "Type EVA (Zandbergen-Landini) and the glyphs appear: `daiin.chol` -> d a i i n, a word space, the ch bench, o, l. The benches "
          "`ch sh cth ckh cph cfh` and the odd-glyph codes `@nnn;` form ligatures automatically (features `rlig` and `liga`); `qo` stays q + o; "
          "`.` and `-` are word spaces, `,` a half space; `!`, `%`, `{`, `}` are zero-width (IVTFF markup). `c'h` also gives sh.", "",
          "Stylistic sets (alternates kept to the side): ss01 flat-bar gallows (p f t), ss02 hook gallows (p f t), ss03 mixed p "
          "(median of all p forms), ss04 paragraph (roofed) gallows; `salt` offers every alternate of a glyph. Each alternate also has its "
          "own code point (below).", "",
          f"Metrics: units per em 1000, x-height 400 (ink height of the 'o' master), gallows ascender median {br['metrics']['ascender_gallows_median']}, "
          f"line ascent {br['metrics']['hhea_ascent']} / descent {br['metrics']['hhea_descent']}. Sidebearings {sp['sidebearing_units']} units "
          f"and word space {sp['space_units']} units from the measured ink gaps (median gap inside a word {sp['median_inner_gap_xh']} x-height, "
          f"between words {sp['median_word_gap_xh']}; round 81 measured 0.083 and 0.966 piece widths), {len(sp['kerning'])} kerning pairs "
          f"(pairs with >= 40 measured gaps whose median differs from the overall median; gallows excluded).", "",
          "## Glyphs", "",
          f"{len(mp)} glyphs: {len(kinds.get('base', []))} base letters, {len(kinds.get('ligature', []))} bench ligatures, 1 plume mark, "
          f"{len(kinds.get('odd', []))} ZL odd-glyph codes ({sum(1 for g in kinds.get('odd', []) if g.get('set') == 'attested')} attested at least twice "
          f"in ZL, {sum(1 for g in kinds.get('odd', []) if g.get('set') == 'extended')} one-offs = the extended set), "
          f"{len(kinds.get('variant', []))} alternates; {traced} traced, {len(mp) - traced} numbered placeholder boxes (untraced codes).", "",
          "Code points: base letters at their ASCII position and at U+E200+ASCII; plume `'` and U+E227; ligatures U+E301-E306; ZL odd glyph "
          "@nnn at U+E400+nnn (the number is the EVA code); alternates U+E500-E50B. Where Kreative Korp's 'Voynich Unicode' mapping has the "
          "same character (lowercase EVA letters, the apostrophe, @130-@255) its plane-15 code point is a second cmap entry, so text encoded for "
          "that font also displays (code point numbers only; no outlines taken).", "",
          "| glyph | kind | typed EVA | code points | Kreative Korp | v3 source | alternates |", "|---|---|---|---|---|---|---|"]
    for g in mp:
        L.append(f"| {g['glyph']} | {g['kind']}{' (' + g['set'] + ')' if g.get('set') and g['kind'] == 'odd' else ''} | "
                 f"`{g.get('eva_input') or ''}` | {' '.join(g['pua'])} | {g.get('kreativekorp_pua') or ''} | {g['source_v3']} | "
                 f"{', '.join(f'{k}: {v}' for k, v in (g.get('alternates') or {}).items())} |")
    L += ["", "## Review sheets", "", "Specimen: `sheets/specimen.png` (alphabet, alternates, odd glyphs, f1r lines 1-5 and f54r line 11 in all "
          "six families). Per glyph: `sheets/master_vs_crops_*.png`; per scribe: `sheets/hand_comparison_*.png`; v2 vs v3: `sheets/v2_vs_v3_*.png`; "
          f"glyphs to eye: `sheets/flagged_*.png` ({len(flagged)} entries, `flagged.json`); local vision-model second opinion: "
          "`local_model_review.json`, `sheets/local_model_flagged.png`.", "",
          "## Prior art (checked 2026-11-22; used for coverage and encoding comparison only)", "", PRIOR_ART, "",
          "Built by `scripts95/951_masters.py`, `952_build_fonts.py`, `953_sheets.py`, `954_local_review.py`; report "
          "`scripts95/REPORT95_FONT_V3.md`."]
    (OUT / "README.md").write_text("\n".join(L) + "\n")


def main():
    SH.mkdir(parents=True, exist_ok=True)
    ms = mastered()
    files = dict(master_vs_crops=sheet_master_vs_crops(ms), hand_comparison=sheet_hands(ms), v2_vs_v3=sheet_v2_v3())
    files["flagged"], fl = flagged_list(ms)
    files["specimen"] = specimen()
    K.dump(SH / "index.json", files)
    readme(files, fl)
    print(files, len(fl), "flagged")


if __name__ == "__main__":
    main()
