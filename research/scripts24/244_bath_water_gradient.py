"""Round 24b: does bath water get worse downstream?  Preregistered in PREREG24b_BATH_WATER_GRADIENT.md.
Data: biological-section pages (f75r-f84v).  Reuses paintlib24 classes/thresholds.  CPU only, 4 workers."""
import sys, json, pathlib, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import paintlib24 as P
import numpy as np, cv2
from multiprocessing import Pool
from scipy.stats import rankdata

BASE = P.BASE
OUT = BASE / "results24"
EX = OUT / "bath_examples"
MIN_AREA_FRAC = 0.002       # preregistered
SENS_AREA_FRAC = 0.0005     # exploratory sensitivity only (deviation section of the report)
CLOSE_PX = 1           # half-res px; effectively plain connected components, as preregistered (a 15 px closing was tried first and merged pools with pipes; it changed no region counts at 1 vs 5 px)
NPERM = 10000
SEED = 24020
HUE_GREEN_MAX = P.CFG["hue_green"][1]   # 205
SHIFT_DEG = 40.0


def pages_biological():
    seen = []
    for l in open(BASE / "data/eva_words.jsonl"):
        d = json.loads(l)
        if d["section"] == "biological" and d["page_id"] not in seen:
            seen.append(d["page_id"])
    return seen


def image_for(folio):
    c = sorted(P.SRC.glob(f"*-{folio}.jpg"))
    assert len(c) == 1, (folio, c)
    return c[0]


def extract(folio):
    r = P.classify(P.load_rgb(image_for(folio)))
    cls, mask, hue, lab = r["cls"], r["mask"], r["hue"], r["lab"]
    H, W = cls.shape
    water = ((cls == P.GREEN) | (cls == P.BLUE)).astype(np.uint8)
    closed = cv2.morphologyEx(water, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (CLOSE_PX, CLOSE_PX)))
    n, lab_cc, st, cen = cv2.connectedComponentsWithStats(closed, 8)
    rows = np.flatnonzero(mask.any(1)); y0, y1 = rows[0], rows[-1]
    marea = int(mask.sum())
    outside = ~mask
    edge = cv2.dilate(outside.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    regs = []
    for k in range(1, n):
        reg = lab_cc == k
        if reg.sum() < SENS_AREA_FRAC * marea:
            continue
        if (reg & edge).any():
            continue
        wp = reg & (water > 0)
        if wp.sum() < 30:
            continue
        yy = np.nonzero(wp)[0]
        regs.append(dict(hue=hue[wp].astype(np.float32), L=lab[..., 0][wp].astype(np.float32),
                         y=float((yy.mean() - y0) / (y1 - y0)), x=float(np.nonzero(wp)[1].mean()), area=int(reg.sum()),
                         cy=float(yy.mean()), cx=float(np.nonzero(wp)[1].mean())))
    return folio, dict(regs=regs, shape=(H, W), n_comp=int(n - 1), marea=marea, ybox=(int(y0), int(y1)))


def values(regs, hue_shift=None):
    y, g, d, hu = [], [], [], []
    for i, r in enumerate(regs):
        h = r["hue"] if hue_shift is None else np.clip(r["hue"] - hue_shift[i], 100.5, 299.5)
        ng = int((h < HUE_GREEN_MAX).sum()); nb = len(h) - ng
        y.append(r["y"]); g.append((ng - nb) / len(h)); d.append(1 - float(r["L"].mean()) / 100.0); hu.append(float(h.mean()))
    return np.array(y), np.array(g), np.array(d), np.array(hu)


def rho(y, v):
    ry, rv = rankdata(y), rankdata(v)
    if ry.std() == 0 or rv.std() == 0:
        return 0.0
    return float(np.corrcoef(ry, rv)[0, 1])


def pooled_test(pages, which, rng, nperm=NPERM, sign=1.0):
    """pages: list of (y, v) with len>=4.  Returns observed pooled mean, null mean/sd, one-sided p (>=), per-page rhos."""
    obs = [rho(y, sign * v) for y, v in pages]
    if not pages:
        return None
    nulls = np.zeros(nperm)
    for y, v in pages:
        ry = rankdata(y); ry = (ry - ry.mean()) / ry.std()
        rv = rankdata(sign * v)
        n = len(v)
        idx = np.argsort(rng.random((nperm, n)), axis=1)
        perm = rv[idx]
        perm = (perm - perm.mean(1, keepdims=True)) / np.maximum(perm.std(1, keepdims=True), 1e-12)
        nulls += (perm * ry).mean(1)
    nulls /= len(pages)
    o = float(np.mean(obs))
    p = float((1 + (nulls >= o - 1e-12).sum()) / (nperm + 1))
    return dict(observed=o, null_mean=float(nulls.mean()), null_sd=float(nulls.std()), z=float((o - nulls.mean()) / nulls.std()), p=p,
                per_page=obs, null=nulls)


def _control_run(args):
    seed, rho_plant, data, shift = args
    rng = np.random.default_rng(seed)
    pages = []
    for f, d in data.items():
        regs = d["regs"]
        if len(regs) < 4:
            continue
        y = np.array([r["y"] for r in regs]); zy = (y - y.mean()) / max(y.std(), 1e-9)
        t = rho_plant * zy + np.sqrt(1 - rho_plant ** 2) * rng.standard_normal(len(regs))
        yv, gv, _, _ = values(regs, hue_shift=shift * t)    # lower hue (greener) with higher t: shift subtracts hue
        pages.append((yv, gv))
    res = pooled_test(pages, "greener", rng, nperm=NPERM)
    return res["observed"], res["p"]


def main():
    t0 = time.time()
    OUT.mkdir(exist_ok=True); EX.mkdir(exist_ok=True)
    folios = pages_biological()
    with Pool(4) as pool:
        data = dict(pool.map(extract, folios))
    print("extracted", {f: len(d["regs"]) for f, d in data.items()}, round(time.time() - t0))

    def analyse(data, tag):
        ctrl = {}
        with Pool(4) as pool:
            for shift in (20.0, 60.0):
                for name, rp, base in (("planted_0.3", 0.3, 1000), ("no_plant", 0.0, 5000)):
                    out = pool.map(_control_run, [(base + i, rp, data, shift) for i in range(100)])
                    ps = np.array([o[1] for o in out]); ms = np.array([o[0] for o in out])
                    ctrl[f"{name}_shift{int(shift)}deg"] = dict(detect_rate_p_lt_0_01=float((ps < 0.01).mean()), mean_pooled=float(ms.mean()), sd_pooled=float(ms.std()))
        for sh in (20, 60):
            ctrl[f"pass_shift{sh}deg"] = bool(ctrl[f"planted_0.3_shift{sh}deg"]["detect_rate_p_lt_0_01"] >= 0.8 and ctrl[f"no_plant_shift{sh}deg"]["detect_rate_p_lt_0_01"] < 0.05)
        print(tag, "control", ctrl, round(time.time() - t0), flush=True)
        rng = np.random.default_rng(SEED)
        per_page = {}; pg_green = []; pg_dark = []; pg_hue_b = []; pg_hue_g = []
        for f, d in data.items():
            regs = d["regs"]; n = len(regs)
            y, g, dk, hu = values(regs)
            row = dict(n_regions=n, skipped=n < 4,
                       regions=[dict(rank_from_top=int(i + 1), y=round(float(y[o]), 3), green_minus_blue=round(float(g[o]), 3), darkness=round(float(dk[o]), 3),
                                     mean_hue=round(float(hu[o]), 1), area_px_halfres=regs[o]["area"]) for i, o in enumerate(np.argsort(y))])
            if n >= 4:
                row.update(rho_greener=rho(y, g), rho_darkness=rho(y, dk), rho_hue_greener=rho(y, -hu))
                pg_green.append((y, g)); pg_dark.append((y, dk))
                cb = g < 0; cg = g >= 0
                if cb.sum() >= 4: pg_hue_b.append((y[cb], hu[cb])); row["rho_hue_greener_blue_regions"] = rho(y[cb], -hu[cb])
                if cg.sum() >= 4: pg_hue_g.append((y[cg], hu[cg])); row["rho_hue_greener_green_regions"] = rho(y[cg], -hu[cg])
            per_page[f] = row
        res = {}; nulls = None
        for name, pgs, sign in (("greener_downstream", pg_green, 1.0), ("darkness_downstream", pg_dark, 1.0),
                                ("hue_greener_blue_regions", pg_hue_b, -1.0), ("hue_greener_green_regions", pg_hue_g, -1.0)):
            r = pooled_test(pgs, name, rng, sign=sign) if pgs else None
            if r:
                if name == "greener_downstream": nulls = r["null"]
                r.pop("null"); r["n_pages"] = len(pgs)
            res[name] = r
        return dict(positive_control=ctrl, pooled=res, per_page=per_page), nulls

    def filt(data, frac):
        return {f: dict(d, regs=[r for r in d["regs"] if r["area"] >= frac * d["marea"]]) for f, d in data.items()}

    primary, nulls = analyse(filt(data, MIN_AREA_FRAC), "primary")
    sens, _ = analyse(filt(data, SENS_AREA_FRAC), "sensitivity")
    data_p = filt(data, MIN_AREA_FRAC)
    per_page, res, ctrl = primary["per_page"], primary["pooled"], primary["positive_control"]
    out = dict(prereg="scripts24/PREREG24b_BATH_WATER_GRADIENT.md", primary=primary, sensitivity_area_0_05pct=sens,
               settings=dict(min_area_frac=MIN_AREA_FRAC, sens_area_frac=SENS_AREA_FRAC, close_px_halfres=CLOSE_PX, nperm=NPERM, seed=SEED,
                             plant_shifts_deg=[20, 60], pages=folios, image_files={f: image_for(f).name for f in folios}))
    json.dump(out, open(OUT / "bath_water_gradient.json", "w"), indent=1)
    print(json.dumps(dict(primary=dict(control=ctrl, pooled=res), sens=dict(control=sens["positive_control"], pooled=sens["pooled"])), indent=1))
    data = data_p

    # ---- figure ----
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    fs = [f for f in per_page if not per_page[f]["skipped"]]
    ax[0].barh(range(len(fs)), [per_page[f]["rho_greener"] for f in fs], color="#2a7a4b", label="greener")
    ax[0].barh([i + 0.35 for i in range(len(fs))], [per_page[f]["rho_darkness"] for f in fs], height=0.3, color="#555", label="darkness")
    ax[0].set_yticks(range(len(fs))); ax[0].set_yticklabels(fs); ax[0].axvline(0, c="k", lw=.5)
    ax[0].set_xlabel("Spearman rho (height, down = larger)"); ax[0].legend(); ax[0].set_title("per page")
    ax[1].hist(nulls, bins=60, color="#bbb"); ax[1].axvline(res["greener_downstream"]["observed"], c="#2a7a4b", lw=2)
    ax[1].set_xlabel("pooled mean rho, within-page permutation null"); ax[1].set_title("pooled greener-downstream (green line = observed)")
    fig.tight_layout(); fig.savefig(OUT / "bath_water_gradient.png", dpi=90)

    # ---- annotated examples ----
    ex = sorted((f for f in fs), key=lambda f: -per_page[f]["n_regions"])[:4]
    for f in ex:
        r = P.classify(P.load_rgb(image_for(f)))
        img = r["small"].copy()
        for i, o in enumerate(np.argsort([q["y"] for q in data[f]["regs"]])):
            q = data[f]["regs"][o]; reg = per_page[f]["regions"][i]
            cx, cy = int(q["cx"]), int(q["cy"])
            cv2.circle(img, (cx, cy), 14, (255, 255, 255), -1)
            cv2.putText(img, str(i + 1), (cx - 9, cy + 7), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200, 0, 0), 2)
            cv2.putText(img, f"g-b {reg['green_minus_blue']:+.2f} dk {reg['darkness']:.2f}", (cx + 18, cy + 6), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 4)
            cv2.putText(img, f"g-b {reg['green_minus_blue']:+.2f} dk {reg['darkness']:.2f}", (cx + 18, cy + 6), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        s = 520 / img.shape[1]
        img = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(EX / f"{f}.png"), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    print("done", round(time.time() - t0))


if __name__ == "__main__":
    main()
