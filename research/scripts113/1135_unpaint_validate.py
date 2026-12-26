"""Round 113 step 5: unpaint validation U1 (synthetic washes over known ink, blind) and U2 (no change on unpainted pages).

python3 scripts113/1135_unpaint_validate.py u1 [--n 240]   -> results113/unpaint_u1.json (+ per-crop rows, resumable)
python3 scripts113/1135_unpaint_validate.py u2              -> results113/unpaint_u2.json
Seed 113. Dev pages f2r, f75r, f68r excluded from every sample.

U1 score: centreline F at 3 px (skeleton of the re-extracted ink vs skeleton of the truth ink; precision = share of
predicted centreline within 3 px of truth, recall = share of truth centreline within 3 px of the prediction), with
pixels marked 'hidden' removed from the prediction (they count as misses). Primary: inside the wash (wash mask
dilated 3 px). Also reported: whole crop; the washed image with no unpainting; round 24's ink-only method.
"""
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib113 as L  # noqa: E402
import numpy as np  # noqa: E402
import cv2  # noqa: E402

SEED = 113
DEV = {"f2r", "f75r", "f68r"}
TARGET_F = 0.793
GROUPS = ["green", "blue", "red_brown", "yellow_ochre"]


def ink_rule(rgb):
    """The truth / re-extraction ink rule: dark marks of lib113 that are ink-coloured (not chromatic paint)."""
    r = L.classify(rgb)
    ink = r["dark"] & ((r["cls"] == L.P24.INK) | (r["C"] < L.P24.CFG["ink_chroma_max"]))
    H, W = rgb.shape[:2]
    return cv2.resize(ink.astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST) > 0


def skel(m):
    from tools.stroketrace import skeleton as S
    return S.thin(m.astype(bool)).astype(bool) if m.any() else m.astype(bool)


def cl_f(truth, pred, region=None, tau=3.0):
    ts, ps = skel(truth), skel(pred)
    if region is not None:
        ts, ps = ts & region, ps & region
    if not ts.any():
        return None
    dt_t = cv2.distanceTransform((~ts).astype(np.uint8), cv2.DIST_L2, 5)
    dt_p = cv2.distanceTransform((~ps).astype(np.uint8), cv2.DIST_L2, 5) if ps.any() else np.full(ts.shape, 1e9, np.float32)
    rec = float((dt_p[ts] <= tau).mean())
    prec = float((dt_t[ps] <= tau).mean()) if ps.any() else 0.0
    f = 2 * prec * rec / (prec + rec) if prec + rec > 0 else 0.0
    return dict(p=round(prec, 4), r=round(rec, 4), f=round(f, 4), n_truth=int(ts.sum()), n_pred=int(ps.sum()))


def palette(rng):
    """Real paint colours per group, sampled from painted pages (data24 shares >= 5 %), dev pages excluded."""
    pm = json.loads((L.BASE / "data24/paint_map.json").read_text())["pages"]
    painted = sorted(p for p, v in pm.items() if v["paint_share_total"] >= 0.05 and p not in DEV)
    pick = [painted[i] for i in rng.choice(len(painted), min(16, len(painted)), replace=False)]
    paths = dict(L.pages())
    pal = {g: [] for g in GROUPS}
    code = {"green": L.P24.GREEN, "blue": L.P24.BLUE, "red_brown": L.P24.RED, "yellow_ochre": L.P24.YELLOW}
    for p in pick:
        if p not in paths:
            continue
        rgb = L.load_rgb(paths[p])
        r = L.classify(rgb)
        sm = r["small"]
        for g in GROUPS:
            m = r["cls"] == code[g]
            if m.sum() > 500:
                px = sm[m]
                pal[g].append(px[rng.choice(len(px), 300, replace=False)])
    return {g: np.concatenate(v) if v else None for g, v in pal.items()}, pick


def blob(rng, H, W, cover):
    n = rng.normal(size=(H // 16 + 2, W // 16 + 2)).astype(np.float32)
    n = cv2.resize(cv2.GaussianBlur(n, (0, 0), 1.5), (W, H), interpolation=cv2.INTER_CUBIC)
    t = np.quantile(n, 1 - cover)
    return n > t


def wash(rng, crop, pal):
    H, W = crop.shape[:2]
    g = GROUPS[rng.integers(len(GROUPS))]
    while pal[g] is None:
        g = GROUPS[rng.integers(len(GROUPS))]
    col = pal[g][rng.integers(len(pal[g]))].astype(np.float32)
    cover = rng.uniform(0.3, 0.8)
    alpha = rng.uniform(0.25, 0.85)
    m = blob(rng, H, W, cover)
    tex = cv2.GaussianBlur(rng.normal(size=(H, W)).astype(np.float32), (0, 0), 1.2)
    a = np.clip(alpha * (1 + 0.15 * tex / max(tex.std(), 1e-6)), 0, 1)
    rim_w = int(rng.integers(2, 6))
    er = cv2.erode(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * rim_w + 1,) * 2)) > 0
    rim = m & ~er
    a = np.where(rim, np.minimum(1.0, a + 0.25), a)
    a = cv2.GaussianBlur(np.where(m, a, 0).astype(np.float32), (0, 0), 0.8)
    vel = np.percentile(crop.reshape(-1, 3), 90, axis=0).astype(np.float32)
    filt = np.clip(col / np.maximum(vel, 1), 0, 1.2)           # subtractive (multiplicative) transparent wash
    out = crop.astype(np.float32) * (1 - a[..., None] + a[..., None] * filt[None, None, :])
    return np.clip(out, 0, 255).astype(np.uint8), m, dict(group=g, alpha=round(float(alpha), 3), cover=round(float(cover), 3), rim=rim_w)


def r24_inkonly(rgb):
    P = L.P24
    r = P.classify(rgb, dict(P.CFG, border_erode_px=0))
    R = P.paint_region(r["cls"])
    G = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    out, _ = P.ink_only_gray(G, R, r["cls"], r["gray"])
    return np.stack([out] * 3, -1)


def u1(n):
    import unpaint113 as U
    rng = np.random.default_rng(SEED)
    out_rows = L.RES / "unpaint_u1_rows.jsonl"
    L.RES.mkdir(parents=True, exist_ok=True)
    done = {}
    if out_rows.exists():
        for line in out_rows.read_text().splitlines():
            d = json.loads(line)
            done[d["k"]] = d
    pm = json.loads((L.BASE / "data24/paint_map.json").read_text())["pages"]
    clean = sorted(p for p, v in pm.items() if v["paint_share_total"] < 0.01 and p not in DEV)
    paths = dict(L.pages())
    clean = [p for p in clean if p in paths]
    pages = [clean[i] for i in rng.choice(len(clean), 30, replace=False)]
    pal, pal_pages = palette(rng)
    per = int(np.ceil(n / len(pages)))
    k = 0
    with out_rows.open("a") as fo:
        for p in pages:
            rgb = L.load_rgb(paths[p])
            H, W = rgb.shape[:2]
            got, tries = 0, 0
            while got < per and tries < 200 and k < n:
                tries += 1
                y, x = int(rng.integers(0, H - 512)), int(rng.integers(0, W - 512))
                crop = np.ascontiguousarray(rgb[y:y + 512, x:x + 512])
                if np.mean(cv2.cvtColor(crop, cv2.COLOR_RGB2GRAY) < 70) > 0.01:
                    continue                                  # off the page / backdrop
                truth = ink_rule(crop)
                if not (0.02 <= truth.mean() <= 0.25):
                    continue
                washed, wm, meta = wash(rng, crop, pal)
                key = f"{p}:{y}:{x}"
                got += 1
                k += 1
                if key in done:
                    continue
                t0 = time.time()
                res = U.unpaint(washed)
                pred = ink_rule(res["inkonly"]) & ~res["hidden"]
                region = cv2.dilate(wm.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
                raw = ink_rule(washed)
                b24 = ink_rule(r24_inkonly(washed))
                row = dict(k=key, page=p, **meta, truth_frac=round(float(truth.mean()), 4),
                           hidden_frac_of_wash=round(float((res["hidden"] & wm).sum() / max(1, wm.sum())), 4),
                           unpaint=dict(wash=cl_f(truth, pred, region), crop=cl_f(truth, pred)),
                           no_unpaint=dict(wash=cl_f(truth, raw, region), crop=cl_f(truth, raw)),
                           round24=dict(wash=cl_f(truth, b24, region), crop=cl_f(truth, b24)),
                           seconds=round(time.time() - t0, 1))
                fo.write(json.dumps(row) + "\n")
                fo.flush()
                print(f"{time.strftime('%H:%M:%S')} u1 {k}/{n} {key} F {row['unpaint']['wash']['f'] if row['unpaint']['wash'] else None}", flush=True)
                if k <= 6:
                    from PIL import Image
                    ex = L.RES / "unpaint_examples"
                    ex.mkdir(exist_ok=True)
                    Image.fromarray(np.concatenate([crop, washed, res["inkonly"]], 1)).save(ex / f"u1_{k:02d}.jpg", quality=85)
    rows = [json.loads(l) for l in out_rows.read_text().splitlines()]
    summarise(rows, pages, pal_pages)


def _agg(rows, meth, scope):
    v = [r[meth][scope] for r in rows if r[meth][scope]]
    if not v:
        return None
    P = np.array([x["p"] for x in v])
    R = np.array([x["r"] for x in v])
    F = np.array([x["f"] for x in v])
    rng = np.random.default_rng(SEED)
    bs = [F[rng.integers(0, len(F), len(F))].mean() for _ in range(2000)]
    return dict(n=len(v), mean_f=round(float(F.mean()), 4), ci95=[round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)],
                mean_p=round(float(P.mean()), 4), mean_r=round(float(R.mean()), 4))


def summarise(rows, pages, pal_pages):
    out = dict(n=len(rows), target_f=TARGET_F, pages=pages, palette_pages=pal_pages)
    for meth in ("unpaint", "no_unpaint", "round24"):
        out[meth] = {sc: _agg(rows, meth, sc) for sc in ("wash", "crop")}
    bins = [(0.25, 0.45), (0.45, 0.65), (0.65, 0.86)]
    out["by_opacity"] = {f"{a}-{b}": {m: _agg([r for r in rows if a <= r["alpha"] < b], m, "wash") for m in ("unpaint", "no_unpaint", "round24")} for a, b in bins}
    out["by_colour"] = {g: {m: _agg([r for r in rows if r["group"] == g], m, "wash") for m in ("unpaint", "no_unpaint", "round24")} for g in GROUPS}
    out["mean_hidden_frac_of_wash"] = round(float(np.mean([r["hidden_frac_of_wash"] for r in rows])), 4)
    u = out["unpaint"]["wash"]
    out["U1_pass"] = bool(u and u["mean_f"] >= TARGET_F)
    L.atomic_json(out, L.RES / "unpaint_u1.json")
    print(json.dumps({k: out[k] for k in ("n", "unpaint", "no_unpaint", "round24", "U1_pass")}, indent=1))


def u2():
    import unpaint113 as U
    rng = np.random.default_rng(SEED + 1)
    pm = json.loads((L.BASE / "data24/paint_map.json").read_text())["pages"]
    paths = dict(L.pages())
    clean = sorted(p for p, v in pm.items() if v["paint_share_total"] < 0.01 and p not in DEV and p in paths)
    pages = [clean[i] for i in rng.choice(len(clean), min(30, len(clean)), replace=False)]
    rows = []
    for p in pages:
        rgb = L.load_rgb(paths[p])
        res = U.unpaint(rgb)
        r = L.classify(rgb)
        H, W = rgb.shape[:2]
        mask = cv2.resize(r["mask"].astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST) > 0
        same = (np.abs(res["inkonly"].astype(np.int16) - rgb.astype(np.int16)).max(-1) <= 2) & mask
        frac = float(same.sum() / max(1, mask.sum()))
        rows.append(dict(page=p, unchanged=round(frac, 5), paint_share_data24=pm[p]["paint_share_total"]))
        print(f"{time.strftime('%H:%M:%S')} u2 {p} unchanged {frac:.4f}", flush=True)
    out = dict(pages=rows, n=len(rows), min_unchanged=min(r["unchanged"] for r in rows),
               mean_unchanged=round(float(np.mean([r["unchanged"] for r in rows])), 5),
               n_pass=sum(r["unchanged"] >= 0.99 for r in rows))
    out["U2_pass"] = out["n_pass"] == len(rows)
    L.atomic_json(out, L.RES / "unpaint_u2.json")
    print(json.dumps({k: v for k, v in out.items() if k != "pages"}))


if __name__ == "__main__":
    which = sys.argv[1]
    n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 240
    u1(n) if which == "u1" else u2()
