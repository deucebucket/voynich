#!/usr/bin/env python3
"""Round 110 T3: is @165 an ordinary glyph variant? (prereg scripts110/PREREG110_FOLLOWUPS.md, T3; #376)

Queries: the four @165 traces of tools/glyphs/pair_hudd.py::at165_masks() (corrected head+stem = PR #358 trace,
primary) and the v2 svg. Classes: font v3 crops (scripts95/951_masters.py crops -> results95/work/crops/*.pkl),
clean as font v3; per class held-out floor(n/3) (<= 30) and members (<= 60), seed 110500. Metric: round 45's
combined distance D with pair_hudd's calibration, clean and fast-hand, fixed orientation.
Per class X: member LOO scores s_i = median D(c_i, other members); query s_q = median D(q, members);
TI = s_q / median(s_i); inside if s_q <= 95th percentile of s_i. Non-members (<= 10 crops of each other class).
Order: controls (held-out accuracy, planted-descender m, singletons) -> results110/t3_controls.json, then @165.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, time, pickle, pathlib, importlib.util, collections
import numpy as np
import cv2

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE / "tools" / "glyphs"))
sys.path.insert(0, str(BASE / "tools"))
sys.path.insert(0, str(BASE / "scripts95"))
_spec = importlib.util.spec_from_file_location("ph", BASE / "tools" / "glyphs" / "pair_hudd.py")
P = importlib.util.module_from_spec(_spec)
sys.modules["ph"] = P
_spec.loader.exec_module(P)
_spec = importlib.util.spec_from_file_location("m951", BASE / "scripts95" / "951_masters.py")
M951 = importlib.util.module_from_spec(_spec)
sys.modules["m951"] = M951
_spec.loader.exec_module(M951)
K = M951.K
E = M951.E
T, S = P.T, P.S
RES = BASE / "results110"
CROPS = BASE / "results95" / "work" / "crops"
SEED = 110500
CAND = ["m", "d", "l", "r", "y", "g", "n", "s"]
EXCLUDE = {"f_flatbar", "f_hook", "p_flatbar", "p_hook", "t_flatbar", "t_hook"}   # sub-variants of f/p/t, not classes
MIN_MEMBERS = 10
SINGLE_EX = ["at131", "at136", "at137", "at145", "at147", "at153", "at154", "at155", "at156", "at161", "at163", "at166", "at174",
             "at181", "at185", "at186", "at188", "at189", "at200", "at203", "at204", "at244"]
V2 = BASE / "results30" / "v2" / "glyphs"


def log(*a):
    print("[%5.0fs]" % (time.time() - T0), *a, flush=True)


def clean_crops(name):
    # the pickles are this round's own local intermediates (scripts95/951_masters.py crops), not external data
    items = pickle.load(open(CROPS / f"{name}.pkl", "rb"))
    ref = M951.v2_ref(name)
    ref_sk = K.thin(ref) if ref is not None else None
    ref_far = K.dil(ref, 6) if ref is not None else None
    out = []
    for pk, meta, fl in items:
        c = K.unpack(pk)
        m = E.clean_patch(c, xh_canvas=K.XH)
        if (m > 0.5).sum() < 30:
            continue
        s, parts, dx, dy = M951.score_crop(m, c, fl, ref, ref_sk, ref_far)
        clean = not (fl.get("clipped") or fl.get("interline") or fl.get("boxcut")) and \
            (parts["coverage"] is None or parts["coverage"] >= 0.6)
        if clean:
            out.append((m > 0.5, meta))
    return out


def plant_descender(mask):
    m = mask.astype(np.uint8).copy()
    ys, xs = np.nonzero(m)
    x0, x1 = xs.min(), xs.max()
    reg = xs >= x0 + 2 * (x1 - x0) / 3
    yb = ys[reg].max()
    xb = int(round(xs[reg][ys[reg] == yb].mean()))
    dt = cv2.distanceTransform(m, cv2.DIST_L2, 3)
    sk = S.zhang_suen(m > 0)
    pen = max(2, int(round(2 * np.median(dt[sk > 0])))) if sk.any() else 4
    cv2.line(m, (xb, int(yb)), (xb, int(yb + K.XH)), 1, thickness=pen)
    return m > 0


def main():
    global T0
    T0 = time.time()
    # ---- metric calibration exactly as pair_hudd (v1 queries x letter pool)
    Q = T.load_queries(); Lp = S.letter_pool(); Ldb = T.DB([p["shape"] for p in Lp])
    Qsh = [P.Shape(q["mask"]) for q in Q]; Qd = [T.descriptor(s) for s in Qsh]
    hus, chs, dds = [], [], []
    for s, d in zip(Qsh, Qd):
        h, c, dd = Ldb.raw(s, d); hus.append(h); chs.append(c); dds.append(dd)
    hus, chs, dds = np.array(hus), np.array(chs), np.array(dds)
    s_k = np.median(dds.reshape(-1, 6), axis=0); s_k[s_k == 0] = dds.reshape(-1, 6).mean(0)[s_k == 0] + 1e-6
    m_str = float(np.median((dds / s_k).mean(-1)))
    Mt = T.Metric(float(np.median(hus)), float(np.median(chs)), s_k.astype(np.float32), m_str)
    log("metric calibrated")
    # ---- classes
    rng = np.random.default_rng(SEED)
    names = sorted(p.stem for p in CROPS.glob("*.pkl") if p.stem not in EXCLUDE and not p.stem.startswith("para_"))
    classes = {}
    for nm in names:
        cc = clean_crops(nm)
        idx = rng.permutation(len(cc)).tolist()
        nh = min(30, len(cc) // 3)
        held, mem = [cc[i] for i in idx[:nh]], [cc[i] for i in idx[nh:nh + 60]]
        if len(mem) >= MIN_MEMBERS:
            classes[nm] = {"members": mem, "held": held, "n_clean": len(cc)}
    log("classes", {k: (v["n_clean"], len(v["members"]), len(v["held"])) for k, v in classes.items()})
    # ---- queries: @165 traces and singletons
    a165 = P.at165_masks()
    queries = {f"at165_{k}": a165[k] for k in ("corrected_head_stem", "corrected_head_stem_foot", "without_diagonal", "with_diagonal")}
    queries["at165_v2_svg"] = T.svg_mask(V2 / "at165.svg", 1000)
    singles = {s: T.svg_mask(V2 / f"{s}.svg", 1000) for s in SINGLE_EX if (V2 / f"{s}.svg").exists()}
    out_c, out_q = {"classes": {k: {"n_clean": v["n_clean"], "n_members": len(v["members"]), "n_held": len(v["held"])}
                                for k, v in classes.items()}, "modes": {}}, {"modes": {}}
    for fast in (False, True):
        mode = "fast_hand" if fast else "clean"
        sh = lambda m: P.to_shape(m, fast)  # noqa: E731
        mem_sh = {k: [sh(m) for m, _ in v["members"]] for k, v in classes.items()}
        dbs = {k: T.DB(v) for k, v in mem_sh.items()}

        def dists(q):
            d = T.descriptor(q)
            return {k: Mt.combine(*db.raw(q, d))[2] for k, db in dbs.items()}
        # member LOO scores
        loo = {}
        for k, shs in mem_sh.items():
            sc = []
            for i, q in enumerate(shs):
                d = Mt.combine(*dbs[k].raw(q, T.descriptor(q)))[2]
                sc.append(float(np.median(np.delete(d, i))))
            loo[k] = np.array(sc)
        med = {k: float(np.median(v)) for k, v in loo.items()}
        p95 = {k: float(np.percentile(v, 95)) for k, v in loo.items()}

        def profile(q):
            dd = dists(q)
            sq = {k: float(np.median(v)) for k, v in dd.items()}
            ti = {k: sq[k] / med[k] for k in sq}
            return {"s_q": sq, "TI": ti, "inside": {k: sq[k] <= p95[k] for k in sq},
                    "pct_members": {k: float((loo[k] < sq[k]).mean()) for k in sq},
                    "nearest": min(ti, key=ti.get)}
        # non-members per class (<= 10 members of every other class)
        nonmem = {}
        for k in classes:
            vals = []
            for k2, shs in mem_sh.items():
                if k2 == k:
                    continue
                for q in shs[:10]:
                    vals.append(float(np.median(Mt.combine(*dbs[k].raw(q, T.descriptor(q)))[2])))
            nonmem[k] = np.array(vals)
        auc = {k: float((nonmem[k][:, None] > loo[k][None, :]).mean() + 0.5 * (nonmem[k][:, None] == loo[k][None, :]).mean())
               for k in classes}
        log(mode, "members and non-members scored")
        # ---- controls
        held_rows = []
        for k, v in classes.items():
            for m, meta in v["held"]:
                pr = profile(sh(m))
                held_rows.append({"cls": k, "nearest": pr["nearest"], "inside_own": pr["inside"][k]})
        acc = float(np.mean([r["nearest"] == r["cls"] for r in held_rows]))
        chance = 1.0 / len(classes)
        inside_own = float(np.mean([r["inside_own"] for r in held_rows]))
        planted = []
        for m, meta in classes["m"]["held"]:
            pr = profile(sh(plant_descender(m)))
            planted.append({"inside_m": pr["inside"]["m"], "nearest": pr["nearest"], "TI_m": pr["TI"]["m"],
                            "pct_m": pr["pct_members"]["m"]})
        unplanted_m = [r for r in held_rows if r["cls"] == "m"]
        sing = {s: profile(sh(mk)) for s, mk in singles.items()}
        sing_inside_any = float(np.mean([any(p["inside"][c] for c in CAND if c in classes) for p in sing.values()]))
        g_pos = float(np.mean([p["inside_m"] for p in planted])) >= 0.8
        g_acc = acc >= 3 * chance
        out_c["modes"][mode] = {
            "member_median": med, "member_p95": p95, "auc_member_vs_nonmember": auc,
            "heldout": {"accuracy_nearest": acc, "chance": chance, "inside_own_rate": inside_own, "n": len(held_rows),
                        "per_class_acc": {k: float(np.mean([r["nearest"] == k for r in held_rows if r["cls"] == k])) for k in classes}},
            "planted_descender_m": {"n": len(planted), "inside_m_share": float(np.mean([p["inside_m"] for p in planted])),
                                    "nearest_m_share": float(np.mean([p["nearest"] == "m" for p in planted])),
                                    "nearest": dict(collections.Counter(p["nearest"] for p in planted)),
                                    "median_TI_m": float(np.median([p["TI_m"] for p in planted])), "rows": planted},
            "unplanted_heldout_m": {"n": len(unplanted_m), "inside_m_share": float(np.mean([r["inside_own"] for r in unplanted_m])),
                                    "nearest_m_share": float(np.mean([r["nearest"] == "m" for r in unplanted_m]))},
            "singletons": {"inside_any_candidate_share": sing_inside_any,
                           "inside_share_per_candidate": {c: float(np.mean([p["inside"][c] for p in sing.values()])) for c in CAND if c in classes},
                           "nearest": {s: p["nearest"] for s, p in sing.items()},
                           "TI_m": {s: p["TI"]["m"] for s, p in sing.items()}},
            "G3_pos": g_pos, "G3_acc": g_acc, "nonspecific_inside": sing_inside_any > 0.5}
        log(mode, "controls: acc %.3f (chance %.3f) inside_own %.3f planted inside m %.2f nearest m %.2f singletons inside-any %.2f" % (
            acc, chance, inside_own, out_c["modes"][mode]["planted_descender_m"]["inside_m_share"],
            out_c["modes"][mode]["planted_descender_m"]["nearest_m_share"], sing_inside_any))
        G_mode = (mode, nonmem, profile, loo)
        out_q["modes"][mode] = {"_g": G_mode}
    json.dump(out_c, open(RES / "t3_controls.json", "w"), indent=1, default=float)
    log("controls written")
    # ---- @165 (after the controls are on disk)
    for mode in ("clean", "fast_hand"):
        _, nonmem, profile, loo = out_q["modes"][mode].pop("_g")
        fast = mode == "fast_hand"
        cm = out_c["modes"][mode]
        rows = {}
        for qn, qm in queries.items():
            pr = profile(P.to_shape(qm, fast))
            pr["pct_nonmembers"] = {k: float((nonmem[k] < pr["s_q"][k]).mean()) for k in pr["s_q"]}
            inside_c = [c for c in CAND if c in pr["inside"] and pr["inside"][c]]
            if inside_c and pr["nearest"] in inside_c:
                v = f"ordinary-glyph variant of {pr['nearest']}"
            elif inside_c:
                v = f"inside {', '.join(inside_c)} but nearer {pr['nearest']}"
            else:
                v = "outlier (not an ordinary variant of any candidate)"
            if v.startswith("outlier") and not cm["G3_pos"]:
                v += " [inconclusive for m: planted-descender gate failed]"
            if inside_c and cm["nonspecific_inside"]:
                v += " [non-specific: most singletons are also inside a candidate class]"
            if not cm["G3_acc"]:
                v += " [nearest-class statements inconclusive: held-out accuracy gate failed]"
            pr["verdict"] = v
            pr["candidate_rank_by_TI"] = sorted(pr["TI"], key=pr["TI"].get)[:6]
            rows[qn] = pr
            log(mode, qn, v, "| TI m %.2f d %.2f l %.2f r %.2f y %.2f n %.2f | pct_m %.2f | nearest %s" % tuple(
                [pr["TI"].get(c, float("nan")) for c in ("m", "d", "l", "r", "y", "n")] + [pr["pct_members"]["m"], pr["nearest"]]))
        out_q["modes"][mode] = rows
    a = out_q["modes"]["clean"]["at165_corrected_head_stem"]["verdict"]
    b = out_q["modes"]["fast_hand"]["at165_corrected_head_stem"]["verdict"]
    out_q["headline"] = a if a == b else f"mode dependent (clean: {a}; fast-hand: {b})"
    out_q["seconds"] = time.time() - T0
    json.dump(out_q, open(RES / "t3_at165.json", "w"), indent=1, default=float)
    log("HEADLINE", out_q["headline"])


if __name__ == "__main__":
    main()
