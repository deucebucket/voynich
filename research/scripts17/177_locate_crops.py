#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Stage 7: find the folio of Owner's crops (docs/ideas/img/*.png) by multi-scale template
matching against every page image at half resolution.  The hooked crop is known to be f20v
(controller read), so it doubles as a check of the matcher.  Writes results17/located_crops.json."""
import sys, json, pathlib, multiprocessing as mp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import cv2
from gallows17 import config as C
from ghost16 import pages as gpages, prep as gprep

CROPS = ["crossed-gallows-crop-1.png", "hooked-gallows-bracket-crop-1.png", "tall-ascender-flag-crop-1.png", "extended-gallows-crop-1.png"]
SCALES = [0.35, 0.42, 0.5, 0.6, 0.72, 0.86, 1.0, 1.2, 1.45, 1.75, 2.1]     # crop px -> half-resolution page px
TPL = None


def norm(g):
    g = cv2.GaussianBlur(g.astype(np.float32), (0, 0), 1.0)
    bg = cv2.GaussianBlur(g, (0, 0), 15)
    return g - bg                                              # local contrast: ink pattern, not parchment tone


def init():
    global TPL
    TPL = {}
    for name in CROPS:
        f = C.BASE / "docs" / "ideas" / "img" / name
        if f.exists():
            TPL[name] = cv2.imread(str(f), cv2.IMREAD_GRAYSCALE)


def job(item):
    order, label, path = item
    page = norm(gprep.load_gray(path, scale=0.5))
    out = {}
    for name, t in TPL.items():
        best = (-1, None)
        for s in SCALES:
            tt = cv2.resize(t, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
            if tt.shape[0] < 12 or tt.shape[1] < 12 or tt.shape[0] >= page.shape[0] or tt.shape[1] >= page.shape[1]:
                continue
            r = cv2.matchTemplate(page, norm(tt), cv2.TM_CCOEFF_NORMED)
            _, mx, _, loc = cv2.minMaxLoc(r)
            if mx > best[0]:
                best = (float(mx), dict(scale=s, x=int(loc[0] * 2), y=int(loc[1] * 2), w=int(tt.shape[1] * 2), h=int(tt.shape[0] * 2)))
        out[name] = best
    return label, str(path.name), out


def main():
    init()
    items = [(o, l, p) for o, l, p in gpages.inventory() if 3 <= o <= 206]
    with mp.Pool(C.N_WORKERS, initializer=init) as pool:
        res = pool.map(job, items, chunksize=4)
    out = {}
    for name in TPL:
        sc = sorted(((r[2][name][0], r[0], r[1], r[2][name][1]) for r in res if r[2][name][1]), reverse=True)
        vals = np.array([s[0] for s in sc])
        top = sc[0]
        out[name] = dict(best_page=top[1], file=top[2], score=top[0], box_full_res=top[3],
                         margin_over_second=float(top[0] - sc[1][0]), z_over_other_pages=float((top[0] - vals[1:].mean()) / (vals[1:].std() + 1e-9)),
                         runners_up=[dict(page=s[1], score=round(s[0], 3)) for s in sc[1:4]],
                         confident=bool(top[0] >= 0.6 and top[0] - sc[1][0] >= 0.1))
    out["missing"] = [n for n in CROPS if n not in TPL]
    (C.RESULTS / "located_crops.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
