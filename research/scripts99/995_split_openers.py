#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 99 exploratory add-on (coordinator relay of Owner, after the prereg draft): split bench-gallows paragraph openers
({c@132;h} ... {c@133;h}, and the @216/@196 spellings; round 35 groups G1a/G1b) cut WHOLE from the page images, for the
GUM (U+1F749) named case.  Boxes chosen by eye on `results35/locations.json` windows (full-resolution page px) and cover
both pieces, their raised stems, loops and bar, and the letters between them (the construction "as a whole").
Ink = dark and unsaturated (red/blue paint dropped); components touching the box edge that lie mostly outside the line
band are removed.  Writes data99/split_openers/{png,index.json,sheet.png}.  Shapes only; no meaning is assigned."""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import images_dir  # noqa: E402  (portability: no hard-coded paths)
import json
from pathlib import Path
import numpy as np, cv2

BASE = Path(__file__).resolve().parent.parent
SRC = images_dir()   # not in git (data policy)
if (BASE / "library/manuscripts/voynich/source").exists(): SRC = BASE / "library/manuscripts/voynich/source"
OUT = BASE / "data99/split_openers"; (OUT / "png").mkdir(parents=True, exist_ok=True)
# locus, image, box (x0,y0,x1,y1), ZL reading of the construction, bottom cut (drop components whose top is below this y)
ITEMS = [
 ("f30v.1", "0060-f30v.jpg", (725, 440, 902, 640), "{c@132;h}s{c@133;h}", 618),
 ("f35r.1", "0069-f35r.jpg", (476, 363, 964, 655), "{c@132;h}oo ... {c@196;h}", None),
 ("f8r.14", "0017-f8r.jpg", (345, 2230, 625, 2405), "{c@132;h}o ... {c@196;h}", None),
 ("f8v.1", "0018-f8v.jpg", (488, 340, 790, 560), "{c@216;h}od ... {c@196;h}", None),
 ("f100v.14", "0178-100v-and-101r.jpg", (860, 2335, 1062, 2515), "{c@132;h}dee{c@133;h}y", None),
 ("f102r2.16", "0180-101v-part-and-102r.jpg", (5530, 2060, 5825, 2226), "{c@132;h}ol ... {c@133;h}", None),
 ("f80r.34", "0145-f80r.jpg", (280, 898, 410, 978), "{c@132;h}{c@133;h}ey", None),
 ("f86v6.13", "0157-86v-part-part-of-85-86-foldout.jpg", (390, 1110, 655, 1205), "{c@132;h}ol{c@133;h}y", None),
 ("f95v1.1", "0172-f95v.jpg", (570, 395, 910, 520), "{c@132;h}olteedy ... {c@133;h}", None),
 ("f99v.37", "0176-f99v.jpg", (685, 2445, 950, 2595), "{c@132;}eol ... {c@133;h}", None),
]


# by eye on sheet.png after the cut (before any distance): usable = both pieces, stems, loops and bar in one mask
QUALITY = {"f30v.1": "usable", "f100v.14": "usable", "f102r2.16": "usable", "f99v.37": "usable",
           "f35r.1": "partial (pale stems broken, blue wash noise)", "f8r.14": "partial (pale stems broken)",
           "f8v.1": "partial (pale stems broken)", "f95v1.1": "partial (bench line broken)",
           "f80r.34": "partial (box holds the dark bar and bench line only)", "f86v6.13": "partial (neighbouring line inside box)"}


def ink(crop):
    g = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY).astype(np.float32)
    bg = cv2.medianBlur(cv2.GaussianBlur(g, (0, 0), 3).astype(np.uint8), 51).astype(np.float32) + 1
    dark = np.clip(1 - g / bg, 0, 1)
    d8 = (dark * 255 / max(dark.max(), 1e-6)).astype(np.uint8)
    t, m = cv2.threshold(d8, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    m = np.maximum(m, ((dark > 0.13) * 255).astype(np.uint8))   # faint pale-brown stems fall below Otsu: fixed floor
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    m = (m > 0) & (hsv[:, :, 1] < 115)                     # paint (red, blue, green) is saturated; ink is brown-grey
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    big = st[1:, cv2.CC_STAT_AREA].max() if n > 1 else 0
    keep = np.zeros_like(m, bool)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= max(40, 0.03 * big): keep |= lab == i
    return keep


def main():
    rows, tiles = [], []
    for loc, img, (x0, y0, x1, y1), zl, cut in ITEMS:
        im = cv2.imread(str(SRC / img))
        crop = im[y0:y1, x0:x1]
        m = ink(crop)
        if cut is not None:
            n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
            for i in range(1, n):
                if st[i, cv2.CC_STAT_TOP] + y0 >= cut: m[lab == i] = False
        oid = "split_" + loc.replace(".", "_")
        cv2.imwrite(str(OUT / "png" / (oid + ".png")), np.where(m, 0, 255).astype(np.uint8))
        rows.append(dict(id=oid, locus=loc, image="library/manuscripts/voynich/source/" + img, box=[x0, y0, x1, y1], zl=zl,
                         quality=QUALITY[loc], note="whole construction incl. letters between the two pieces" if "..." in zl or "dee" in zl or "ol" in zl else "compact opener"))
        t = cv2.resize(np.where(m, 0, 255).astype(np.uint8), (240, int(240 * m.shape[0] / m.shape[1])))
        c = cv2.resize(crop, (240, t.shape[0]))
        tiles.append(np.vstack([c, cv2.cvtColor(t, cv2.COLOR_GRAY2BGR)]))
    h = max(t.shape[0] for t in tiles)
    sheet = np.hstack([np.vstack([t, np.full((h - t.shape[0], 240, 3), 255, np.uint8)]) for t in tiles])
    cv2.imwrite(str(OUT / "sheet.png"), sheet)
    json.dump(dict(note=__doc__.strip(), items=rows), open(OUT / "index.json", "w"), indent=1)
    print(len(rows))


if __name__ == "__main__":
    main()
