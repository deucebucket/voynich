#!/usr/bin/env python3
"""Round 61 step 3 (PREREG61 section 2): can stroke order at a crossing be read at this resolution?
Measures stem width, ink darkness and vellum noise on the round-17 darkness maps around the f/p crops, then validates
the preregistered overlap-darkness classifier on synthetic crossings with known order (page resolution and 4x),
opaque-ish and purely transmissive ink.  Writes results61/crossings.json.  CPU only."""
import json, sys
from pathlib import Path
import numpy as np, cv2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib61 as L

SEED = 6107; N = 400; F = 8


def measure_real():
    """stem width (page px), stroke darkness and background noise (0..1) from f/p crops in the darkness maps."""
    meta = json.load(open(L.BASE / "results61/crops_meta.json"))["items"]
    g28 = {r["id"]: r for r in json.load(open(L.BASE / "results28/gallows_meta.json"))["records"]}
    geo = L.lines22()
    rng = np.random.default_rng(SEED)
    ids = [it["id"] for it in meta if it["group"] == "gallows" and it["unit"] in ("f", "p") and it["status"] == "ok"]
    widths, inks, noise, stems_dark = [], [], [], []
    for i in rng.choice(ids, size=min(120, len(ids)), replace=False):
        r = g28[int(i)]; d = L.EF.dark(r["page"]).astype(np.float32) / 255.0
        x0, y0, x1, y1 = r["crop_box"]
        sub = d[y0:y1, x0:x1]
        if sub.size == 0: continue
        th = max(0.12, 0.45 * np.percentile(sub, 99))
        ink = sub > th
        if ink.sum() < 20: continue
        dt = cv2.distanceTransform(ink.astype(np.uint8), cv2.DIST_L2, 3)
        sk = L.S27.zhang_suen(ink)
        if sk.sum(): widths.append(2 * float(np.median(dt[sk])))
        inks.append(float(np.median(sub[sk]))) if sk.sum() else None
        bg = sub[cv2.dilate(ink.astype(np.uint8), np.ones((7, 7), np.uint8)) == 0]
        if bg.size > 30: noise.append(float(bg.std()))
    return dict(n=len(widths), stroke_width_px=float(np.median(widths)), ink_darkness_median=float(np.median(inks)),
                ink_darkness_sd=float(np.std(inks)), background_sd=float(np.median(noise)))


def render(rng, w_page, noise_sd, scale, opaque=True):
    """one crossing.  scale = page-pixel multiplier of the output (1 = page resolution, 4 = 4x).  returns img, geometry, truth"""
    S = 48 * scale; Fh = F                      # hi-res factor relative to the output
    H = S * Fh
    th1 = rng.uniform(0, np.pi); th2 = th1 + np.deg2rad(rng.uniform(30, 90)) * rng.choice([-1, 1])
    c = np.array([H / 2, H / 2]) + rng.uniform(-2, 2, 2) * Fh
    wid = w_page * scale * Fh
    def stroke(th):
        m = np.zeros((H, H), np.uint8); d = np.array([np.cos(th), np.sin(th)]) * H * 0.4
        p0, p1 = c - d, c + d
        cv2.line(m, tuple(int(v) for v in p0), tuple(int(v) for v in p1), 1, max(1, int(round(wid))), cv2.LINE_AA)
        return m.astype(np.float32)
    A, Bm = stroke(th1), stroke(th2)
    LA, LB = np.clip(rng.normal(0.55, 0.12, 2), 0.2, 0.95)
    top = rng.integers(2)                         # 0: A on top, 1: B on top
    alpha = rng.uniform(0.6, 1.0) if opaque else 0.0
    trans = 1 - (1 - LA * A) * (1 - LB * Bm)
    img = trans.copy()
    ov = (A > 0) & (Bm > 0)
    Lt = LA if top == 0 else LB
    img[ov] = alpha * Lt + (1 - alpha) * trans[ov]
    small = cv2.resize(img, (S, S), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 0.7 * scale) + rng.normal(0, noise_sd, small.shape)
    geo = dict(c=c / Fh, d1=(np.cos(th1), np.sin(th1)), d2=(np.cos(th2), np.sin(th2)), w=w_page * scale / 2)
    return small, geo, int(top)


def classify(img, geo):
    """preregistered rule: L_X from the disc r=w/2 at c; L_A, L_B on centrelines at 1.5w..3.5w both sides."""
    c, w = np.asarray(geo["c"]), max(0.75, geo["w"])
    H, W = img.shape
    def samp(pts):
        v = []
        for x, y in pts:
            xi, yi = int(round(x)), int(round(y))
            if 0 <= xi < W and 0 <= yi < H: v.append(img[yi, xi])
        return np.array(v)
    def along(d):
        d = np.asarray(d); ts = np.concatenate([np.linspace(1.5 * w, 3.5 * w, 8), -np.linspace(1.5 * w, 3.5 * w, 8)])
        return samp([c + t * d for t in ts])
    a, b = along(geo["d1"]), along(geo["d2"])
    yy, xx = np.mgrid[0:H, 0:W]
    disc = (xx - c[0]) ** 2 + (yy - c[1]) ** 2 <= max(0.5, (w / 2)) ** 2
    if not disc.any(): disc[int(round(c[1])), int(round(c[0]))] = True
    LX = img[disc].mean(); LA, LB = a.mean(), b.mean()
    sig = np.sqrt(0.5 * (a.var() + b.var())) + 1e-6
    if abs(LA - LB) < 2 * sig or abs(abs(LX - LA) - abs(LX - LB)) < 2 * sig: return None
    return 0 if abs(LX - LA) < abs(LX - LB) else 1


def evaluate(w_page, noise, scale, opaque, seed):
    rng = np.random.default_rng(seed)
    calls = correct = 0
    for _ in range(N):
        img, geo, truth = render(rng, w_page, noise, scale, opaque)
        c = classify(img, geo)
        if c is None: continue
        calls += 1; correct += int(c == truth)
    return dict(n=N, call_rate=calls / N, accuracy_among_calls=(correct / calls) if calls else None, n_calls=calls)


def gallows_page_mask(r):
    """the round-30 crop_gallows component selection, kept in page coordinates: -> (darkness 0..1, ink mask, X0, Y0)"""
    d = L.EF.dark(r["page"]).astype(np.float32)
    x0, y0, x1, y1 = r["box"]; xh = r["xh"]; base_y = r["cy"] + xh / 2.0
    X0, X1 = max(0, int(x0 - 1.2 * xh)), min(d.shape[1], int(x1 + 1.2 * xh))
    Y0, Y1 = max(0, int(base_y - 4.8 * xh)), min(d.shape[0], int(base_y + 0.5 * xh))
    sub = d[Y0:Y1, X0:X1]
    if sub.size == 0: return None
    v = sub[sub > 0]; thr = max(0.30 * (np.percentile(v, 99) if v.size else 255), 25)
    ink = cv2.morphologyEx((sub > thr).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink, 8)
    bx0, by0, bx1, by1 = x0 - X0, y0 - Y0, x1 - X0, y1 - Y0
    best, bh = None, 0
    for i in range(1, n):
        cx0, cy0, w, h = st[i, :4]
        if cx0 > bx1 or cx0 + w < bx0 or cy0 > by1 or cy0 + h < by0: continue
        if h > bh: best, bh = i, h
    if best is None or bh < 1.3 * xh: return None
    return sub / 255.0, lab == best


def voynich_crossings():
    meta = json.load(open(L.BASE / "results61/crops_meta.json"))["items"]
    g28 = {r["id"]: r for r in json.load(open(L.BASE / "results28/gallows_meta.json"))["records"]}
    geo = L.lines22()
    rows = []
    for it in meta:
        if it["group"] != "gallows" or it["unit"] not in ("f", "p") or it["status"] != "ok": continue
        r = dict(g28[it["id"]]); r["cy"], r["xh"] = geo[r["line"]]
        got = gallows_page_mask(r)
        if got is None: continue
        dk, m = got
        stems = L.find_stems(m)
        if len(stems) != 1: continue
        s = stems[0]; w = s["w"]; r0, r1 = s["top"], s["bot"]
        H = r1 - r0 + 1
        cand = []
        for y in range(r0, int(r1 - 0.4 * H)):
            x = s["a"] + s["b"] * y
            L_ = m[y, max(0, int(x - w - 4)):max(0, int(x - w - 1))].any()
            R_ = m[y, int(x + w + 1):int(x + w + 4)].any()
            cand.append(y if (L_ and R_) else None)
        groups, cur = [], []
        for y in cand:
            if y is None:
                if cur: groups.append(cur); cur = []
            else: cur.append(y)
        if cur: groups.append(cur)
        for g in groups:
            y = int(np.mean(g)); x = s["a"] + s["b"] * y
            # crossing stroke direction: centroids of ink just left and right of the stem band, within 4w
            yy, xx = np.nonzero(m[max(0, y - int(3 * w)):y + int(3 * w) + 1, :])
            yy = yy + max(0, y - int(3 * w))
            lft = (xx < x - w - 1) & (xx > x - 4 * w - 2); rgt = (xx > x + w + 1) & (xx < x + 4 * w + 2)
            if lft.sum() < 2 or rgt.sum() < 2: continue
            pl = np.array([xx[lft].mean(), yy[lft].mean()]); pr = np.array([xx[rgt].mean(), yy[rgt].mean()])
            d2 = (pr - pl) / (np.linalg.norm(pr - pl) + 1e-9)
            d1 = np.array([s["b"], 1.0]) / np.hypot(s["b"], 1.0)
            if abs(float(d1 @ d2)) > 0.9: continue
            c = classify(dk, dict(c=(x, y), d1=d1, d2=d2, w=w))
            rows.append(dict(id=it["id"], unit=it["unit"], hand=it["hand"], style=it.get("style"), y_frac=round((y - r0) / H, 3),
                             call=("stem_on_top" if c == 0 else "crossing_stroke_on_top" if c == 1 else "undecided")))
    from collections import Counter
    def summ(sub):
        c = Counter(x["call"] for x in sub); n = c["stem_on_top"] + c["crossing_stroke_on_top"]
        k = c["stem_on_top"]
        if n:
            from math import sqrt
            p = k / n; z = 1.96; den = 1 + z * z / n; cen = (p + z * z / (2 * n)) / den; hw = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
            ci = [round(cen - hw, 3), round(cen + hw, 3)]
        else: ci = None
        return dict(n_crossings=len(sub), stem_on_top=k, crossing_stroke_on_top=c["crossing_stroke_on_top"], undecided=c["undecided"],
                    share_stem_on_top_among_calls=(k / n if n else None), wilson95=ci, n_crops=len({x["id"] for x in sub}))
    out = dict(all=summ(rows), f=summ([x for x in rows if x["unit"] == "f"]), p=summ([x for x in rows if x["unit"] == "p"]),
               flat=summ([x for x in rows if x["style"] in ("flat", "both")]), hook=summ([x for x in rows if x["style"] in ("hook", "both")]))
    for h in ("1", "2", "3", "5"): out["hand" + h] = summ([x for x in rows if x["hand"] == h])
    return out, rows


def main():
    real = measure_real()
    w, nz = real["stroke_width_px"], real["background_sd"]
    out = dict(note="PREREG61 section 2; synthetic geometry known exactly (an optimistic setting: real crossings also need the crossing found)",
               measured=real, synthetic={})
    for scale in (1, 4):
        for opaque in (True, False):
            k = "%s_%dx" % ("opaque" if opaque else "transmissive", scale)
            out["synthetic"][k] = evaluate(w, nz, scale, opaque, SEED + scale * 10 + opaque)
            print(k, out["synthetic"][k], flush=True)
    s = out["synthetic"]["opaque_1x"]
    out["synthetic_pass_page_resolution"] = bool(s["accuracy_among_calls"] is not None and s["accuracy_among_calls"] >= 0.80 and s["call_rate"] >= 0.30)
    out["f116v_real_check"] = ("not done (looked at by eye on the three note lines): the f116v Latin notes have fewer than 8 t crossbars that cross a stem (the crossbars sit on top of the stem); "
                               "the '+' signs and x's that do cross have no known stroke order, so they cannot validate the method")
    out["result"] = ("validated at page resolution on synthetic crossings; see Voynich application" if out["synthetic_pass_page_resolution"]
                     else "not measurable at this resolution (synthetic validation failed at page resolution)")
    if out["synthetic_pass_page_resolution"]:
        out["voynich"], rows = voynich_crossings()
        out["voynich_rows"] = rows
        print(json.dumps(out["voynich"]["all"]))
    json.dump(out, open(L.OUT / "crossings.json", "w"), indent=1)
    print(out["result"])


if __name__ == "__main__":
    main()
