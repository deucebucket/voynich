#!/usr/bin/env python3
"""Round 111 controls (a2) and (b1): synthetic marks over real unmarked benches, traced by stroketrace v2.

python3 scripts111/1114_synth.py   -> results111/work/synth.pkl (features + rasters per set)
Sets (PREREG C2): a2 = bar / plume / loop, 100 each; b1 = 300 plumes with every spread x 1.5; b1u = 300 plumes, spread x 1.
Substrate: hand-1 ZL ch benches with no mark found by the census (page RGB in the deskewed frame), seeded.
Marks: stroketrace v2 quill model (synth2.nib_widths, synth2.ink_layer). Each tile is traced by v2 (shipped config,
tile-level probability) and the census rule (lib111.extract) is applied with the known box and band top.
"""
import json
import math
import pickle
import sys

import numpy as np
import cv2

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib111 as L  # noqa: E402

CEN = __import__("importlib").import_module("1111_census")


def substrates(n, rng):
    rows = pickle.load(open(L.WORK / "census_all.pkl", "rb"))     # own census output
    c = [r for r in rows if r["unit"] == "ch" and r["hand"] == "1" and not r["present"] and r["page"] not in L.DEV_PAGES
         and 1.3 <= (r["box"][2] - r["box"][0]) / r["xh"] <= 3.0]
    idx = rng.choice(len(c), n, replace=len(c) < n)
    return [c[i] for i in idx]


def page_rgb(page, cache):
    if page not in cache:
        cache.clear()
        D = np.load(L.MAIN / "results17" / "cache" / "dark" / f"{page}.npz")
        cache[page] = CEN.rgb_frame(page, float(D["theta"]), float(D["ty"]), D["d"].shape)[0]
    return cache[page]


def polyline(p0, ang, length, bend, n=40):
    """Curve from p0, initial direction ang (rad, y up), total turning bend (rad)."""
    t = np.linspace(0, 1, n)
    a = ang + bend * t
    ds = length / (n - 1)
    x = p0[0] + np.r_[0, np.cumsum(np.cos(a[:-1]) * ds)]
    y = p0[1] - np.r_[0, np.cumsum(np.sin(a[:-1]) * ds)]
    return np.c_[x, y]


def mark_pts(kind, box, T, xh, rng, k=1.0):
    x0, _, x1, _ = box
    cx = 0.5 * (x0 + x1)
    if kind == "bar":
        L_ = 1.0 * xh * math.exp(rng.normal(0, 0.25 * k))
        ang = math.radians(rng.normal(0, 10 * k))
        c = np.array([cx + rng.normal(0, 0.1 * k) * xh, T - (0.3 + rng.normal(0, 0.1 * k)) * xh])
        p0 = c - 0.5 * L_ * np.array([math.cos(ang), -math.sin(ang)])
        return polyline(p0, ang, L_, rng.normal(0, 0.1 * k))
    if kind == "plume":
        u = rng.uniform(0.6, 0.9)
        L_ = 0.8 * xh * math.exp(rng.normal(0, 0.25 * k))
        ang = math.radians(180 - rng.normal(60, 12 * k))           # rising, leaning left
        gap = abs(rng.normal(0, 0.08 * k)) * xh
        return polyline(np.array([x0 + u * (x1 - x0), T - gap]), ang, L_, -rng.normal(0.5, 0.3 * k))
    if kind == "loop":
        d = 0.4 * xh * math.exp(rng.normal(0, 0.2 * k))
        cy = T - (0.35 + rng.normal(0, 0.1 * k)) * xh - d / 2
        t = np.linspace(0, 2 * math.pi, 40)
        ex = 1 + rng.normal(0, 0.1 * k)
        return np.c_[cx + rng.normal(0, 0.1 * k) * xh + 0.5 * d * ex * np.cos(t), cy + 0.5 * d * np.sin(t)]
    raise ValueError(kind)


def make(kind, r, rng, cache, k=1.0):
    from stroketrace.v2 import synth2
    xh = r["xh"]
    x0, y0, x1, y1 = r["box"]
    T = r["T"]
    X0, Y0 = int(x0 - 1.5 * xh), int(T - 2.2 * xh)
    X1, Y1 = int(x1 + 1.5 * xh), int(T + 1.6 * xh)
    rgb = page_rgb(r["page"], cache)[max(0, Y0):Y1, max(0, X0):X1].astype(np.float32)
    box = [x0 - X0, y0 - Y0, x1 - X0, y1 - Y0]
    Tl = T - Y0
    P = mark_pts(kind, box, Tl, xh, rng, k)
    nib, ratio = math.radians(rng.uniform(20, 50)), rng.uniform(0.35, 0.7)
    base = 0.16 * xh * math.exp(rng.normal(0, 0.15))
    w = np.maximum(synth2.nib_widths(P, base, nib, ratio), 1.2)
    Tm, _ = synth2.ink_layer([dict(pts=P, w=w, cls="text", dir="forward")], rgb.shape[:2], rng, opacity_rng=(0.75, 0.95))
    ink = np.array([70, 55, 45], np.float32) * rng.uniform(0.8, 1.2)
    img = rgb * Tm[..., None] + ink * (1 - Tm[..., None])
    img = cv2.GaussianBlur(img, (0, 0), 0.5)
    return np.clip(img, 0, 255).astype(np.uint8), box, Tl


def trace_tile(img, cfg, model):
    from stroketrace import enhance
    from stroketrace.v2 import trace2
    p1, _ = enhance.page_probability(img, 6.0, model=model)
    r = trace2.trace_image(img, cfg=cfg, probs={"v1": p1})
    out = []
    for i, s in enumerate(r["strokes"]):
        P, W = L.resample(s["pts"], s["w"])
        out.append(dict(P=P, W=W, comp=s["comp"], closed=bool(s["closed"]), id=f"s{i}",
                        bb=(P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), P[:, 1].max())))
    ct = {}
    for s in out:
        ct[s["comp"]] = min(ct.get(s["comp"], 1e9), s["bb"][1])
    return dict(strokes=out, comp_top=ct)


def main():
    from stroketrace import enhance
    from stroketrace.v2 import cli2
    cfg, _ = cli2.final_cfg()
    model = json.loads((__import__("pathlib").Path(enhance.__file__).with_name("fusion_model.json")).read_text())
    rng = np.random.default_rng(L.SEED + 111)
    plan = [("a2", "bar", 100, 1.0), ("a2", "plume", 100, 1.0), ("a2", "loop", 100, 1.0),
            ("b1", "plume", 300, 1.5), ("b1u", "plume", 300, 1.0)]
    subs = substrates(sum(p[2] for p in plan), rng)
    subs.sort(key=lambda r: r["page"])
    order = rng.permutation(len(subs))
    jobs, j = [], 0
    for s, kind, n, k in plan:
        for _ in range(n):
            jobs.append((s, kind, k, subs[order[j]]))
            j += 1
    jobs.sort(key=lambda t: t[3]["page"])
    out = {"a2": [], "b1": [], "b1u": []}
    cache = {}
    for n_done, (s, kind, k, r) in enumerate(jobs):
        img, box, Tl = make(kind, r, rng, cache, k)
        S = trace_tile(img, cfg, model)
        mk = L.extract(S, box, Tl + r["xh"] / 2, r["xh"], T=Tl)
        rec = dict(set=s, kind=kind, page=r["page"], present=mk["present"])
        if mk["present"]:
            f, disc, pos = L.mark_features(mk, box, r["xh"])
            rec.update(feat=f, disc=disc, pos=pos, raster=L.raster(mk, box, r["xh"]))
        if n_done < 24:
            ex = L.WORK / "synth_examples"
            ex.mkdir(parents=True, exist_ok=True)
            cv2.imwrite(str(ex / f"{n_done:02d}_{kind}.png"), cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
        out[s].append(rec)
        if n_done % 50 == 0:
            L.log("synth", f"{n_done}/{len(jobs)}")
    pickle.dump(out, open(L.WORK / "synth.pkl", "wb"))
    L.log("synth", "done " + json.dumps({k: [len(v), sum(x["present"] for x in v)] for k, v in out.items()}))
    print({k: (len(v), sum(x["present"] for x in v)) for k, v in out.items()})


if __name__ == "__main__":
    main()
