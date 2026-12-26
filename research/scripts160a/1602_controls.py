"""Round 160a step 2: positive controls (plant grid), negative controls (NC-FLATWASH, NC-SHUFCOORD) and the render-fidelity gate.
  python3 scripts160a/1602_controls.py
Needs results160a/work/units_<page>.npz (1601_segment.py) and results160a/eyecheck_160a.json (V3).  Only eye-OK units are used.
Writes results160a/controls_160a.json.  No Voynich gradient statistic is computed here (all baselines are permuted or planted)."""
import sys, json, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from lib160a import *  # noqa
from multiprocessing import Pool
from scipy.stats import spearmanr

PC_SEEDS, PC_BASE, PC_B = 100, 161000, 2000
NC_SEEDS, NC_BASE, NC_B = 200, 162000, 2000
RF_RUNS, RF_SEED = 3, 163000
GRID = {"hue": [0.25, 0.5, 0.75, 1.0], "dark": [3.0, 6.0, 9.0, 12.0]}
GATE = {"hue": 0.75, "dark": 9.0}
# test -> (plant kind, predictor); planted sign for direction +1 (greening / darkening) and -1 (bluing / lightening)
PLANT = {"T1": ("hue", "hops"), "T2": ("dark", "hops"), "T3": ("hue", "height"), "T4": ("dark", "height")}
SIGN = {("hue", +1): -1, ("hue", -1): +1, ("dark", +1): +1, ("dark", -1): -1}
DIRNAME = {("hue", +1): "greening", ("hue", -1): "bluing", ("dark", +1): "darkening", ("dark", -1): "lightening"}

D = None
Q = None


def init():
    global D, Q
    eye = json.load(open(R160 / "eyecheck_160a.json"))
    D = load_all(eye["scores"])
    Q = {pr: qscale(D, pr) for pr in ("hops", "height")}


def permuted_px(rng):
    """Baseline: each unit's water-pixel array permuted among the units of its page."""
    out = {}
    for p in PAGES:
        pxs = [u["px"] for u in D[p]]
        out[p] = [pxs[i] for i in rng.permutation(len(pxs))]
    return out


def vals_from(cols):
    return {m: {p: [c[m] for c in cols[p]] for p in PAGES} for m in ("hue", "darkness")}


def pc_run(args):
    t, size, direction, s = args
    kind, pr = PLANT[t]
    base = permuted_px(np.random.default_rng(PC_BASE + s))
    cols = {p: [shifted_colour(base[p][i], Q[pr][p][i], kind, size, direction) for i in range(len(D[p]))] for p in PAGES}
    res = family(D, np.random.default_rng((PC_BASE + s, 7)), PC_B, vals=vals_from(cols))
    r = res[t]
    det = bool(r["p_holm"] < 0.05 and r["stat"] is not None and np.sign(r["stat"]) == SIGN[(kind, direction)])
    other = {k: bool(v["p_holm"] < 0.05) for k, v in res.items() if k != t}
    return dict(t=t, size=size, direction=direction, seed=s, det=det, stat=r["stat"], p_holm=r["p_holm"], other_sig=other)


def nc_run(args):
    kind, s = args
    rng = np.random.default_rng(NC_BASE + s)
    if kind == "flatwash":
        cols = {}
        for p in PAGES:
            if not D[p]:
                cols[p] = []
                continue
            pool = np.concatenate([u["px"] for u in D[p]], 1)
            cols[p] = []
            for u in D[p]:
                idx = rng.integers(0, pool.shape[1], u["px"].shape[1])
                b = pool[:, idx]
                cols[p].append(colour_A(b[0], b[1], b[2]))
        res = family(D, rng, NC_B, vals=vals_from(cols))
    else:
        preds = {"hops": {}, "height": {}}
        for p in PAGES:
            perm = rng.permutation(len(D[p]))
            for k in preds:
                preds[k][p] = [D[p][i].get(k) for i in perm]
        res = family(D, rng, NC_B, preds=preds)
    return dict(kind=kind, seed=s, sig={t: bool(v["p_holm"] < 0.05) for t, v in res.items()},
                stat={t: v["stat"] for t, v in res.items()})


def rf_page(args):
    """Render fidelity: plant greening w=0.75 + darkening D=9 along hops on the real (unpermuted) image in Lab,
    back to RGB (stochastic rounding, seed RF_SEED+run), reclassify, remeasure; compare with the shortcut."""
    run, page = args
    us = D[page]
    if not us:
        return []
    rng = np.random.default_rng((RF_SEED + run, PAGES.index(page)))
    net = lib66.load_net(page)
    rgb = P.load_rgb(lib66.image_for(page)).copy()
    r = classify_page(page, rgb)
    full_units = {u["id"]: u for u in units_from(net, r)}
    lab = r["lab"].copy(); field = r["field"]
    w, Dd = GATE["hue"], GATE["dark"]
    short = {}
    for i, u in enumerate(us):
        q = Q["hops"][page][i]
        fu = full_units[u["id"]]
        wm = fu["wmask"]
        hue, dL, C = r["hue"][wm], r["dL"][wm], r["C"][wm]
        h2 = hue - w * q * (hue - GREEN_REF); L2 = dL - Dd * q
        fl = field[wm]
        lab[wm] = np.stack([fl[:, 0] + L2, fl[:, 1] + C * np.cos(np.radians(h2)), fl[:, 2] + C * np.sin(np.radians(h2))], -1)
        px = np.stack([hue, dL, C]).astype(np.float32)
        short[u["id"]] = sim_colour_A(px, w * q * (px[0] - GREEN_REF), Dd * q)
    changed = np.any(np.abs(lab - r["lab"]) > 1e-6, -1)
    rgbf = cv2.cvtColor(lab.astype(np.float32), cv2.COLOR_Lab2RGB) * 255
    small = np.clip(np.floor(rgbf + rng.random(rgbf.shape)), 0, 255).astype(np.uint8)
    up = cv2.resize(small, (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_NEAREST)
    upm = cv2.resize(changed.astype(np.uint8), (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_NEAREST).astype(bool)
    rgb[upm] = up[upm]
    r2 = classify_page(page, rgb)
    full2 = {u["id"]: u for u in units_from(net, r2)}
    rows = []
    for u in us:
        f, s = full2[u["id"]], short[u["id"]]
        rows.append(dict(page=page, id=u["id"], short_hue=s["hue"], short_dark=s["darkness"],
                         full_hue=f["hue"], full_dark=f["darkness"], orig_hue=u["hue"], orig_dark=u["darkness"]))
    return rows


def rate(xs):
    return float(np.mean(xs)) if xs else float("nan")


def main():
    t0 = time.time()
    init()
    n_units = sum(len(v) for v in D.values())
    print("eye-OK units", n_units, flush=True)
    with Pool(14, initializer=init) as pool:
        # render fidelity first (slowest per task; also cheap to fail fast on)
        rf = pool.map(rf_page, [(k, p) for k in range(RF_RUNS) for p in PAGES], chunksize=1)
        rf_runs = []
        for k in range(RF_RUNS):
            rows = [x for rr in rf[k * len(PAGES):(k + 1) * len(PAGES)] for x in rr]
            out = dict(run=k, n_units=len(rows))
            for m in ("hue", "dark"):
                pr = [(x[f"short_{m}"], x[f"full_{m}"]) for x in rows if x[f"short_{m}"] is not None and x[f"full_{m}"] is not None]
                out[m] = dict(n=len(pr), spearman=float(spearmanr(*zip(*pr)).correlation),
                              median_abs_diff=float(np.median([abs(a - b) for a, b in pr])))
            out["pass"] = bool(out["hue"]["spearman"] >= 0.9 and out["dark"]["spearman"] >= 0.9)
            rf_runs.append(out)
            print("render", out, flush=True)
        render = dict(runs=rf_runs, pass_=all(r["pass"] for r in rf_runs), rows_run0=[x for rr in rf[:len(PAGES)] for x in rr])
        print(f"render done {time.time() - t0:.0f}s", flush=True)

        jobs = [(t, size, d, s) for t in PLANT for size in GRID[PLANT[t][0]] for d in (+1, -1) for s in range(PC_SEEDS)]
        pc = pool.map(pc_run, jobs, chunksize=20)
        print(f"positive done {time.time() - t0:.0f}s", flush=True)
        nc = pool.map(nc_run, [(k, s) for k in ("flatwash", "shufcoord") for s in range(NC_SEEDS)], chunksize=10)
        print(f"negative done {time.time() - t0:.0f}s", flush=True)

    positive = {}
    gate_pos = {}
    for t, (kind, pr) in PLANT.items():
        positive[t] = {}
        for d in (+1, -1):
            name = DIRNAME[(kind, d)]
            positive[t][name] = {}
            for size in GRID[kind]:
                rs = [x for x in pc if x["t"] == t and x["size"] == size and x["direction"] == d]
                positive[t][name][str(size)] = dict(n=len(rs), detection=rate([x["det"] for x in rs]),
                                                    median_stat=float(np.median([x["stat"] for x in rs if x["stat"] is not None])),
                                                    other_tests_sig_rate={o: rate([x["other_sig"][o] for x in rs]) for o in PLANT if o != t})
        dets = {DIRNAME[(kind, d)]: positive[t][DIRNAME[(kind, d)]][str(GATE[kind])]["detection"] for d in (+1, -1)}
        gate_pos[t] = dict(gate_size=GATE[kind], detection=dets, pass_=bool(all(v >= 0.80 for v in dets.values())))
    negative = {}
    for k in ("flatwash", "shufcoord"):
        rs = [x for x in nc if x["kind"] == k]
        per = {t: rate([x["sig"][t] for x in rs]) for t in PLANT}
        anyr = rate([any(x["sig"].values()) for x in rs])
        negative[k] = dict(n=len(rs), fpr=per, fpr_any=anyr, pass_=bool(all(v <= 0.10 for v in per.values()) and anyr <= 0.10))
    out = dict(prereg="scripts160a/PREREG160A_R24B_POOL_LEVEL_REPAIR.md + PREREG160A_ADDENDUM_A.md",
               n_eye_ok_units=n_units,
               settings=dict(PC_SEEDS=PC_SEEDS, PC_BASE=PC_BASE, PC_B=PC_B, NC_SEEDS=NC_SEEDS, NC_BASE=NC_BASE, NC_B=NC_B,
                             RF_RUNS=RF_RUNS, RF_SEED=RF_SEED, GRID=GRID, GATE=GATE,
                             render_note="the plant is deterministic; runs differ by stochastic rounding of the recoloured Lab->RGB values"),
               render_fidelity=render, positive=positive, positive_gate=gate_pos, negative=negative,
               gates=dict(render=render["pass_"], negative=all(v["pass_"] for v in negative.values()),
                          positive={t: v["pass_"] for t, v in gate_pos.items()}),
               runtime_s=time.time() - t0)
    json.dump(out, open(R160 / "controls_160a.json", "w"), indent=1, default=float)
    print(json.dumps(dict(gates=out["gates"], positive_gate=gate_pos, negative=negative), indent=1, default=float))
    print(f"total {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
