#!/usr/bin/env python3
"""Line images + ground truth for the Voynich recognizer.

Lines: the 1,241 running-text lines of the 90 pages that round 17 mapped one-to-one to the
transcription (results17/measure.json, modes strict + grid; the same set round 22 and round 24
use).  Image: the round-17 full-resolution deskewed pen-stroke darkness map of the page
(results17/cache/dark/<page>.npz, built from the library scans), rendered as dark ink on white
(255 - darkness, contrast x1.5), cropped to rows cy-1.3p .. cy+0.6p and columns x0-0.8p ..
x1+0.8p (p = line pitch).

Ground truth: ZL3b (first reading) and RF1b, encoded with common46.encode.
Writes var/round46/lines/<page>_<n>.png and .gt.txt (ZL label), results46/lines46.json.
"""
import json
import numpy as np
from PIL import Image
import common46 as C

TOP, BOT, SIDE, GAIN = 1.3, 0.6, 0.8, 1.5


def main():
    m = json.loads((C.R17 / "measure.json").read_text())
    ok = {p for p, v in m["pages"].items() if v["mode"] in ("strict", "grid")}
    zl, rf = C.raw_lines(C.ZL), C.raw_lines(C.RF)
    out_dir = C.VAR / "lines"
    out_dir.mkdir(parents=True, exist_ok=True)
    dark_cache, lines = {}, []
    for r in m["records"]:
        page = r["page"]
        if page not in ok:
            continue
        if page not in dark_cache:
            dark_cache.clear()
            dark_cache[page] = np.load(C.R17 / "cache" / "dark" / f"{page}.npz")["d"]
        d = dark_cache[page]
        g = r["geo"]
        cy, p = g["cy"] + g["r0"], g["p"]
        x0, x1 = g["x0"] + g["c0"], g["x1"] + g["c0"]
        r0, r1 = max(0, int(cy - TOP * p)), min(d.shape[0], int(cy + BOT * p))
        c0, c1 = max(0, int(x0 - SIDE * p)), min(d.shape[1], int(x1 + SIDE * p))
        crop = 255 - np.clip(d[r0:r1, c0:c1].astype(np.float32) * GAIN, 0, 255).astype(np.uint8)
        lid = r["line_id"].replace(":", ".")
        name = f"{page}_{lid.split('.')[1]}"
        Image.fromarray(crop).save(out_dir / f"{name}.png")
        zl_lab, zl_kinds, zl_q = C.encode(zl[lid][1])
        rf_lab, rf_kinds, rf_q = C.encode(rf[lid][1]) if lid in rf else (None, None, True)
        (out_dir / f"{name}.gt.txt").write_text(zl_lab)
        lines.append(dict(id=lid, name=name, page=page, hd=r["hd"], cu=r["cu"], se=r["se"],
                          zl=zl_lab, zl_kinds=zl_kinds, zl_q=zl_q, zl_raw=zl[lid][1],
                          rf=rf_lab, rf_kinds=rf_kinds, rf_q=rf_q, rf_raw=rf[lid][1] if lid in rf else None,
                          box=dict(r0=r0, r1=r1, c0=c0, c1=c1, cy=cy, p=p), w=c1 - c0, h=r1 - r0))
    alpha = {}
    for l in lines:
        for c in l["zl"]:
            alpha[c] = alpha.get(c, 0) + 1
    C.dump(C.RESULTS / "lines46.json", dict(
        params=dict(top=TOP, bot=BOT, side=SIDE, gain=GAIN, pages=len({l["page"] for l in lines})),
        n_lines=len(lines), n_zl_q=sum(l["zl_q"] for l in lines), n_rf_missing=sum(l["rf"] is None for l in lines),
        zl_alphabet={C.unit_name(k): v for k, v in sorted(alpha.items(), key=lambda kv: -kv[1])},
        lines=lines))
    print(len(lines), "lines", len({l["page"] for l in lines}), "pages", "zl ?:", sum(l["zl_q"] for l in lines))


if __name__ == "__main__":
    main()
