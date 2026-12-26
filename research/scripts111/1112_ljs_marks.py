#!/usr/bin/env python3
"""Round 111 control (a1)/(b2): real abbreviation marks from LJS 174 f. 76v (Prague 1401-1404, bastarda).

python3 scripts111/1112_ljs_marks.py trace TIF   stroketrace v2 (shipped v2.3 config) on the text column
                                                 (master x 1403-2665, y 524-3672, as data101/bastarda_ljs174)
python3 scripts111/1112_ljs_marks.py marks       rows, x-height, candidate marks (same piece rule, lib111.extract,
                                                 host span = the mark's x range +- 0.3 xh) -> work/ljs_marks.pkl,
                                                 results111/controls/ljs_candidates.png (ids for the blind labeler)
Image: Penn Libraries OPenn, public domain. Nothing here is compared with Voynich for meaning.
"""
import json
import pickle
import sys

import numpy as np
import cv2
from PIL import Image

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib111 as L  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
COL = (1403, 524, 2665, 3672)
# DEVIATION D3 (control data): f. 76v alone gave too few non-bar marks; f. 77r (OPenn 0331_0164, same hand, two
# columns) added, as the prereg allows.
SOURCES = {"76v": ("0331_0163.tif", (1403, 524, 2665, 3672)),
           "77r_a": ("0331_0164.tif", (366, 560, 1548, 4650)),
           "77r_b": ("0331_0164.tif", (1659, 560, 2860, 4650)),
           # DEVIATION D4: still fewer than 2 eye forms with >= 15 members; f. 76r (0162, main hand only, the
           # small-hand notes at the foot excluded) and f. 77v (0165) added. Labeler labels the new candidates only.
           "76r_a": ("0331_0162.tif", (363, 600, 1533, 3850)),
           "76r_b": ("0331_0162.tif", (1659, 600, 2877, 3850)),
           "77v_a": ("0331_0165.tif", (1379, 560, 2588, 3950)),
           "77v_b": ("0331_0165.tif", (2704, 560, 3883, 3950))}
W = L.WORK / "ljs"


def trace(srcdir, tag):
    tif, col = SOURCES[tag]
    tif = __import__("os").path.join(srcdir, tif)
    from stroketrace import enhance
    from stroketrace.v2 import trace2, cli2
    rgb = np.asarray(Image.open(tif).convert("RGB"))[col[1]:col[3], col[0]:col[2]].copy()
    cfg, _ = cli2.final_cfg()
    model = json.loads((__import__("pathlib").Path(enhance.__file__).with_name("fusion_model.json")).read_text())
    p1, _ = enhance.page_probability(rgb, 6.0, model=model)
    r = trace2.trace_image(rgb, cfg=cfg, probs={"v1": p1}, keep_maps=True)
    W.mkdir(parents=True, exist_ok=True)
    st = [dict(pts=s["pts"].tolist(), w=s["w"].tolist(), comp=s["comp"], closed=s["closed"], id=f"s{i}")
          for i, s in enumerate(r["strokes"])]
    pickle.dump(dict(strokes=st, mask=r["mask"].astype(np.uint8)), open(W / f"trace_{tag}.pkl", "wb"))
    cv2.imwrite(str(W / f"col_{tag}.png"), cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
    print("strokes", len(st))


def load(tag):
    d = pickle.load(open(W / f"trace_{tag}.pkl", "rb"))   # own intermediate
    out = []
    for s in d["strokes"]:
        P, Wd = L.resample(s["pts"], s["w"])
        out.append(dict(P=P, W=Wd, comp=s["comp"], closed=s["closed"], id=s["id"],
                        bb=(P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), P[:, 1].max())))
    ct = {}
    for s in out:
        ct[s["comp"]] = min(ct.get(s["comp"], 1e9), s["bb"][1])
    return dict(strokes=out, comp_top=ct), d["mask"]


def rows_xh(mask):
    """Line rows: peaks of the smoothed row ink profile at least 0.7 pitch apart (pitch from the profile's
    autocorrelation); band = rows with profile >= 50 % of the peak; x-height = median band height."""
    prof = mask.sum(1).astype(np.float64)
    prof = np.convolve(prof, np.exp(-0.5 * (np.arange(-30, 31) / 8.0) ** 2), "same")
    z = prof - prof.mean()
    ac = np.correlate(z, z, "full")[len(z) - 1:]
    lag = int(np.argmax(ac[40:200]) + 40)
    order = np.argsort(-prof)
    pk = []
    for y in order:
        if prof[y] < 0.3 * prof.max():
            break
        if all(abs(y - q) >= 0.7 * lag for q in pk):
            pk.append(int(y))
    fine = np.convolve(mask.sum(1).astype(np.float64), np.exp(-0.5 * (np.arange(-6, 7) / 2.0) ** 2), "same")
    rows = []
    for y in sorted(pk):
        y = int(np.argmax(fine[max(0, y - 10):y + 11]) + max(0, y - 10))
        a = y
        while a > 0 and fine[a] >= 0.5 * fine[y]:
            a -= 1
        b = y
        while b < len(fine) - 1 and fine[b] >= 0.5 * fine[y]:
            b += 1
        rows.append(dict(cy=float(y), top=float(a), bot=float(b)))
    xh = float(np.median([r["bot"] - r["top"] for r in rows]))
    return rows, xh, lag


def marks():
    cands = []
    for tag in SOURCES:
        if (W / f"trace_{tag}.pkl").exists():
            cands += marks_one(tag, len(cands))
    pickle.dump(dict(cands=cands), open(W / "ljs_marks.pkl", "wb"))
    sheet(cands)
    print("candidates", len(cands))


def marks_one(tag, start):
    S, mask = load(tag)
    rows, xh, lag = rows_xh(mask)
    cands, seen = [], set()
    bycomp = {}
    for q in S["strokes"]:
        bycomp.setdefault(q["comp"], []).append(q)
    cpts = {c: np.vstack([q["P"] for q in v]) for c, v in bycomp.items()}
    for li, r in enumerate(rows):
        T = r["top"]
        for s in S["strokes"]:
            P = s["P"]
            # detached candidate components lying above the band and below the line above's band
            if S["comp_top"][s["comp"]] < T - L.RULE["comp_top"] * xh or s["comp"] in seen:
                continue
            Q = cpts[s["comp"]]
            prev_bot = rows[li - 1]["bot"] if li else -1e9
            ext = Q.max(0) - Q.min(0)
            if (Q[:, 1].max() > T + 0.25 * xh or Q[:, 1].min() < T - L.RULE["comp_top"] * xh or Q[:, 1].max() < T - 1.3 * xh
                    or Q[:, 1].min() < prev_bot - 0.1 * xh or ext[0] > 3.5 * xh or ext[1] > 1.4 * xh):
                continue
            seen.add(s["comp"])
            box = [float(Q[:, 0].min() - 0.3 * xh), T, float(Q[:, 0].max() + 0.3 * xh), T + xh]
            mk = L.extract(S, box, T + xh / 2, xh, mode="bench", T=T)
            mk["pieces"] = [p for p in mk["pieces"] if p["comp"] == s["comp"]]
            if not mk["pieces"] or sum(p["L"] for p in mk["pieces"]) < L.RULE["min_total"] * xh:
                continue
            f, disc, pos = L.mark_features(mk, box, xh)
            cands.append(dict(id=f"ljs{start + len(cands):03d}", src=tag, line=li, box=box, T=T, xh=xh, feat=f, disc=disc, pos=pos,
                              raster=L.raster(mk, box, xh), pieces=[dict(P=p["P"], W=p["W"]) for p in mk["pieces"]]))
    print(tag, "rows", len(rows), "xh", xh, "pitch", lag, "candidates", len(cands))
    return cands


def sheet(cands, cols=8):
    imgs = {t: cv2.imread(str(W / f"col_{t}.png")) for t in SOURCES if (W / f"col_{t}.png").exists()}
    tiles = []
    for c in cands:
        col, xh = imgs[c["src"]], c["xh"]
        x0, _, x1, _ = c["box"]
        cx = 0.5 * (x0 + x1)
        X0, X1 = int(max(0, cx - 2.2 * xh)), int(min(col.shape[1], cx + 2.2 * xh))
        Y0, Y1 = int(max(0, c["T"] - 2.0 * xh)), int(min(col.shape[0], c["T"] + 1.3 * xh))
        t = col[Y0:Y1, X0:X1].copy()
        P = np.vstack([p["P"] for p in c["pieces"]])
        a, b = P.min(0), P.max(0)
        cv2.rectangle(t, (int(a[0] - X0 - 4), int(a[1] - Y0 - 4)), (int(b[0] - X0 + 4), int(b[1] - Y0 + 4)), (0, 0, 255), 1)
        t = cv2.resize(t, (176, 132))
        t = cv2.copyMakeBorder(t, 16, 2, 2, 2, cv2.BORDER_CONSTANT, value=(255, 255, 255))
        cv2.putText(t, c["id"], (3, 12), 0, 0.42, (0, 0, 0), 1)
        tiles.append(t)
    out = L.RES / "controls"
    out.mkdir(parents=True, exist_ok=True)
    per = cols * 6
    for k in range(0, len(tiles), per):
        part = tiles[k:k + per]
        part += [np.full_like(tiles[0], 255)] * ((-len(part)) % cols)
        rows = [np.hstack(part[i:i + cols]) for i in range(0, len(part), cols)]
        cv2.imwrite(str(out / f"ljs_candidates_{k // per + 1}.png"), np.vstack(rows))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "trace":
        trace(a[1], a[2])
    elif a[0] == "marks":
        marks()
