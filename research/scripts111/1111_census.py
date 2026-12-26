#!/usr/bin/env python3
"""Round 111 C1 census: every bench (and comparison glyph) on the round-22 aligned pages, the mark above it.

python3 scripts111/1111_census.py run      per page -> results111/work/census/<page>.pkl (resumable; pages whose
                                            stroketrace v2 trace is not finished yet are skipped and done on a re-run)
python3 scripts111/1111_census.py collect  -> results111/work/census_all.pkl, results111/census_summary.json
Rule: lib111.extract (PREREG C1 + deviations D1 local band top, D2 comp_top 1.5 xh). Log: scripts111/logs/census.log
"""
import collections
import json
import pickle
import sys

import numpy as np
import cv2
from PIL import Image

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib111 as L  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
OUT = L.WORK / "census"
NCMP = 400


def plan():
    recs, ref = L.records()
    zm = L.linemap()
    rng = np.random.default_rng(L.SEED)
    byline = collections.defaultdict(list)
    for r in recs:
        byline[(r["page"], r["line"])].append(r)
    sel, drop = [], collections.Counter()
    cmp_pool = collections.defaultdict(list)
    for i, r in enumerate(recs):
        u = r["unit"]
        if u in L.BENCH or u in L.BENCH_G or u == "@150":
            mode = "bench" if (u in L.BENCH or u == "@150") else "detached"
        elif u in L.COMPARE_X or u in L.COMPARE_G:
            cmp_pool[u].append(i)
            continue
        else:
            continue
        lc = L.line_check(r["page"], r["line"], r["cy"], zm)
        if lc != "ok":
            drop[(u, lc)] += 1
            continue
        sel.append((i, mode))
    for u, idx in cmp_pool.items():
        ok = [i for i in idx if L.line_check(recs[i]["page"], recs[i]["line"], recs[i]["cy"], zm) == "ok"]
        pick = sorted(rng.choice(len(ok), min(NCMP, len(ok)), replace=False))
        for j in pick:
            sel.append((ok[j], "gallows" if u in L.COMPARE_G else "bench"))
    return recs, ref, byline, sel, drop


def rgb_frame(page, th, ty, shape):
    import glob
    f = glob.glob(str(L.MAIN / "library" / "manuscripts" / "voynich" / "source" / f"*-{page}.jpg"))[0]
    rgb = np.asarray(Image.open(f).convert("RGB"))
    c, s = np.cos(th), np.sin(th)
    M = np.array([[c, s, 0.0], [-s, c, ty]], np.float32)
    return cv2.warpAffine(rgb, M, (shape[1], shape[0]), flags=cv2.INTER_LINEAR, borderValue=(255, 255, 255)), rgb.shape


def word_info(ref_line, uidx):
    k = 0
    for wi, w in enumerate(ref_line):
        if k + len(w) > uidx:
            j = uidx - k
            return dict(word="".join(w), wi=wi, nw=len(ref_line), j=j, wlen=len(w),
                        prev=w[j - 1] if j > 0 else "#", next=w[j + 1] if j + 1 < len(w) else "#")
        k += len(w)
    return None


def run():
    recs, ref, byline, sel, drop = plan()
    pm = L.page_meta()
    bypage = collections.defaultdict(list)
    for i, mode in sel:
        bypage[recs[i]["page"]].append((i, mode))
    OUT.mkdir(parents=True, exist_ok=True)
    L.log("census", f"start: {len(sel)} records on {len(bypage)} pages; dropped by line check {sum(drop.values())}")
    done = waiting = 0
    for page in sorted(bypage):
        of = OUT / f"{page}.pkl"
        if of.exists():
            done += 1
            continue
        S = L.load_strokes(page)
        if S is None:
            waiting += 1
            L.log("census", f"{page}: trace not finished, waiting")
            continue
        D = np.load(L.MAIN / "results17" / "cache" / "dark" / f"{page}.npz")["d"]
        RGB, pshape = rgb_frame(page, S["theta"], S["ty"], D.shape)
        rows = []
        for i, mode in bypage[page]:
            r = recs[i]
            xh = float(r["xh"])
            T = L.local_top(byline[(page, r["line"])], r["box"], xh, r["cy"])
            mk = L.extract(S, r["box"], r["cy"], xh, mode=mode, T=T)
            x0, y0, x1, y1 = r["box"]
            X0, X1 = int(max(0, x0 - 1.0 * xh)), int(min(D.shape[1], x1 + 1.0 * xh))
            Y0, Y1 = int(max(0, T - 2.0 * xh)), int(min(D.shape[0], T + 1.4 * xh))
            crop = cv2.cvtColor(RGB[Y0:Y1, X0:X1], cv2.COLOR_RGB2GRAY)
            sc = 72.0 / max(crop.shape[0], 1)
            crop = cv2.resize(crop, (max(1, int(crop.shape[1] * sc)), 72), interpolation=cv2.INTER_AREA)
            corners = L.to_page(np.array([[X0, Y0], [X1, Y0], [X0, Y1], [X1, Y1]], float), S["theta"], S["ty"])
            pb = [float(corners[:, 0].min()), float(corners[:, 1].min()), float(corners[:, 0].max()), float(corners[:, 1].max())]
            row = dict(i=i, page=page, line=r["line"], unit=r["unit"], uidx=r["uidx"], box=list(map(float, r["box"])),
                       xh=xh, T=float(T), mode=mode, hand=pm.get(page, ("?",))[0], section=pm.get(page, ("?", "?"))[1],
                       present=mk["present"], total=mk["total"], n_excl=mk["n_excl"], crop=crop,
                       crop_box=[X0, Y0, X1, Y1], page_bbox=pb, page_wh=[pshape[1], pshape[0]],
                       winfo=word_info(ref.get((page, r["line"]), []), r["uidx"]))
            if mk["present"]:
                f, disc, pos = L.mark_features(mk, r["box"], xh)
                row.update(feat=f, disc=disc, pos=pos, raster=L.raster(mk, r["box"], xh).astype(np.float32),
                           pieces=[dict(P=p["P"].astype(np.float32), W=p["W"].astype(np.float32), attached=p["attached"])
                                   for p in mk["pieces"]])
            rows.append(row)
        pickle.dump(rows, open(of, "wb"))
        done += 1
        L.log("census", f"{page}: {len(rows)} records, marks {sum(r['present'] for r in rows)}  [{done}/{len(bypage)}]")
    L.log("census", f"pass end: done {done}, waiting {waiting}")
    print("done", done, "waiting", waiting)
    return waiting


def wilson(k, n, z=1.96):
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 4), round(c + h, 4)]


def collect():
    recs, ref, byline, sel, drop = plan()
    rows = []
    for f in sorted(OUT.glob("*.pkl")):
        rows += pickle.load(open(f, "rb"))   # this round's own checkpoint files
    pickle.dump(rows, open(L.WORK / "census_all.pkl", "wb"))
    by = collections.defaultdict(lambda: [0, 0])
    byh = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        by[r["unit"]][0] += r["present"]
        by[r["unit"]][1] += 1
        byh[f"{r['unit']}|hand{r['hand']}"][0] += r["present"]
        byh[f"{r['unit']}|hand{r['hand']}"][1] += 1
    summ = dict(n_records=len(rows), n_pages=len({r["page"] for r in rows}),
                dropped_by_line_check={f"{u}|{w}": n for (u, w), n in sorted(drop.items())},
                mark_rate={u: dict(marks=k, n=n, rate=round(k / n, 4), wilson95=wilson(k, n)) for u, (k, n) in sorted(by.items())},
                mark_rate_by_hand={u: dict(marks=k, n=n, rate=round(k / n, 4)) for u, (k, n) in sorted(byh.items())},
                position_sh={p: sum(1 for r in rows if r["unit"] == "sh" and r.get("pos") == p) for p in ("left", "centre", "right")},
                attached_sh=sum(1 for r in rows if r["unit"] == "sh" and r.get("disc", {}).get("attached")),
                rule=L.RULE, deviations=["D1 local band top from neighbouring x-height boxes", "D2 comp_top 2.2 -> 1.5 xh"])
    L.dump(L.RES / "census_summary.json", summ)
    print(json.dumps(summ["mark_rate"], indent=1))


if __name__ == "__main__":
    a = sys.argv[1:] or ["run"]
    if a[0] == "run":
        run()
    elif a[0] == "collect":
        collect()
