#!/usr/bin/env python3
"""Round 35 step 5: duplicates in the Symbol Lab Voynich set (results30/glyphs): traced glyphs
filed under different codes that look the same.

Every traced glyph SVG (status not 'untraced'; the untraced ones are numbered placeholder boxes) is
rasterised (ImageMagick), size-normalised like the crops, and compared with the same rank-averaged
skeleton-chamfer + HOG distance as scripts35/353.  The closest pairs are put on a sheet
(results35/lab_pairs.png) for the eye check; the eye verdicts are in results35/eye_lab.json.
Writes results35/lab_duplicates.json.
"""
import json
import subprocess

import numpy as np
from PIL import Image, ImageDraw

import common35 as C
import importlib.util

spec = importlib.util.spec_from_file_location("c353", C.BASE / "scripts35" / "353_cluster.py")
c353 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c353)
G = C.BASE / "results30" / "glyphs"
WORK = C.R35 / "work" / "lab"
N_PAIRS = 30


def raster(name, f):
    out = WORK / f"{name}.png"
    if not out.exists():
        subprocess.run(["magick", "-background", "white", "-density", "48", str(G / f), "-flatten", str(out)],
                       check=True, capture_output=True)
    a = np.asarray(Image.open(out).convert("L"), np.float32)
    return a < 128


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    items = [x for x in json.loads((G / "index.json").read_text())["items"] if x["status"] != "untraced"]
    names = [x["name"] for x in items]
    masks = [raster(x["name"].replace("@", "at"), x["file"]) for x in items]
    norm = np.array([C.normalise(m) for m in masks], np.float32)
    R, ch, hg = c353.distances(norm)
    n = len(names)
    pairs = sorted(((R[i, j], i, j) for i in range(n) for j in range(i + 1, n)))[:N_PAIRS]
    # sheet
    tw, th = 300, 170
    im = Image.new("RGB", (2 * tw, 40 + len(pairs) * th), "white")
    d = ImageDraw.Draw(im)
    d.text((8, 8), "Symbol Lab: closest pairs (rank-averaged chamfer + HOG)", fill="black", font=c353.font(18))
    for k, (r, i, j) in enumerate(pairs):
        y = 40 + k * th
        for c, q in enumerate((i, j)):
            t = Image.fromarray((255 - norm[q] * 255).astype(np.uint8)).resize((130, 130))
            im.paste(t, (c * 150 + 10, y))
        d.text((310, y + 20), f"#{k} {names[i]}  vs  {names[j]}", fill="black", font=c353.font(17))
        d.text((310, y + 50), f"dist {r:.3f}  chamfer {ch[i, j]:.2f}", fill=(80, 80, 80), font=c353.font(15))
    im.save(C.R35 / "work" / "lab_pairs.png")
    eye_f = C.R35 / "eye_lab.json"
    eye = json.loads(eye_f.read_text()) if eye_f.exists() else {}
    status = {x["name"]: x["status"] for x in items}
    prov = {x["name"]: x.get("provenance") for x in items}
    rows = []
    for k, (r, i, j) in enumerate(pairs):
        key = f"{names[i]}|{names[j]}"
        rows.append(dict(rank=k, a=names[i], b=names[j], dist=round(float(r), 3), chamfer=round(float(ch[i, j]), 2),
                         status=[status[names[i]], status[names[j]]], provenance=[prov[names[i]], prov[names[j]]],
                         eye=eye.get("pairs", {}).get(key)))
    C.dump(C.R35 / "lab_duplicates.json", dict(
        note="Symbol Lab Voynich set (results30/glyphs, traced glyphs only): closest pairs; eye verdicts from results35/eye_lab.json. scripts35/355_lab_duplicates.py",
        n_glyphs=n, glyphs=names, closest_pairs=rows, duplicates=eye.get("duplicates", []), eye_notes=eye.get("notes", "")))
    for r in rows:
        print(r["rank"], r["a"], r["b"], r["dist"], r["chamfer"])
    # round-30 traced odd glyphs: is the source box on the same spot as this round's box?
    r30 = {}
    for code, v in json.loads((C.BASE / "results30" / "work" / "img_candidates.json").read_text()).items():
        r30[code] = v[0]
    for code, v in json.loads((C.BASE / "results30" / "glyph_picks.json").read_text())["picks"].items():
        if code.startswith("@") and v["record"].get("kind") == "image":
            r30[code] = v["record"]
    occ = json.loads((C.R35 / "occurrences.json").read_text())["occurrences"]
    loc = json.loads(C.LOC.read_text()) if C.LOC.exists() else {}
    traced = {x["name"] for x in items}
    chk = []
    for code, rec in sorted(r30.items(), key=lambda x: int(x[0][1:])):
        locus = rec["locus"].split()[0]
        mine = [(o["id"], loc[o["id"]]) for o in occ if o["code"] == code and o["locus"] == locus and o["id"] in loc
                and loc[o["id"]]["conf"] != "none"]
        best = None
        for oid, L in mine:
            a, b = rec["box"], L["box"]
            ix = max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
            frac = ix / max(1, (a[2] - a[0]) * (a[3] - a[1]))
            if L["img"] == rec["img"] and (best is None or frac > best[1]):
                best = (oid, frac, b, L["conf"])
        chk.append(dict(code=code, in_lab=code in traced, r30_img=rec["img"], r30_box=rec["box"], locus=locus,
                        r35_id=best[0] if best else None, r35_box=best[2] if best else None,
                        r35_conf=best[3] if best else None,
                        overlap_of_r30_box=round(best[1], 2) if best else None,
                        verdict=("same spot" if best and best[1] >= 0.25 else "partly overlapping" if best and best[1] > 0 else "different spot" if best else
                                 "not located this round")))
    out = json.loads((C.R35 / "lab_duplicates.json").read_text())
    out["round30_trace_check"] = chk
    C.dump(C.R35 / "lab_duplicates.json", out)
    for c in chk:
        print(c["code"], c["locus"], c["verdict"], c["overlap_of_r30_box"])


if __name__ == "__main__":
    main()
