#!/usr/bin/env python3
"""Round 92 step 1 (PREREG92 sections 1-5): Latin / Gothic positive controls (G1), rotated-crop recovery (G2), Voynich v2
masters (core + extended, clean + fast-hand), 37 null scripts (size-matched), pooled-script nulls for the extended set,
random-rotation baselines.  Writes results92/controls.json, twins.json, nulls.json, tensors.npz.  CPU, 2 processes."""
import json, os, sys, time
from multiprocessing import Pool
from pathlib import Path
import cv2, numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib92 as L

T0 = time.time()
def log(*a): print("[%5.0fs]" % (time.time() - T0), *a, flush=True)
SEED = 20261121
CORE = ["a", "c", "d", "e", "f", "g", "h", "i", "k", "l", "m", "n", "o", "p", "q", "r", "s", "t", "v", "x", "y",
        "lig_ch", "lig_sh", "lig_cth", "lig_ckh", "lig_cph", "lig_cfh"]
EXPECTED_LOWER = [("b", "d"), ("b", "p"), ("b", "q"), ("d", "p"), ("d", "q"), ("p", "q"), ("n", "u")]
RENDER = ("clean", "fast_hand")


def srcs_for(masks_or_srcs, fast, already_src=True):
    out = []
    for s in masks_or_srcs:
        out.append(L.fast_src(s) if fast else s)
    return out


def job(args):
    name, srcs, fast = args
    ss = [L.fast_src(s) if fast else s for s in srcs]
    return name, fast, L.tensor(ss)


def summarize(rows, tw, info):
    rat = np.array([r["ratio"] for r in rows]) if rows else np.array([np.nan])
    return dict(n_pairs=len(rows), n_twins=len(tw), abs_thr=info.get("q_abs"), search_inflation_median_ratio=float(np.nanmedian(rat)),
                twins=[dict(a=r["a"], b=r["b"], transform=r["transform"], words=L.describe_transform(r["mirror"], r["angle"]),
                            ratio=round(r["ratio"], 3), D_identity=round(r["D_identity"], 3), D_best=round(r["D_best"], 3),
                            nn_a=round(r["nn_a"], 3), nn_b=round(r["nn_b"], 3)) for r in tw])


def random_baseline(Tn, names, family=None, seeds=30):
    Ds = L.sym(Tn); c = []
    for s in range(seeds):
        _, tw, _ = L.twins(Tn, names, family, rng=np.random.default_rng(SEED + s), Ds=Ds); c.append(len(tw))
    return dict(mean=float(np.mean(c)), sd=float(np.std(c)), seeds=seeds)


def main():
    L.metric(); log("metric")
    res = dict(meta=dict(prereg="scripts92/PREREG92_ROTATED_TWINS.md", transforms=L.NT, step_deg=L.STEP, min_rot=L.MIN_ROT, ratio=L.RATIO, q_abs=L.Q_ABS))
    jobs = []
    # ---------------- positive controls
    lat = L.latin_sets(); got = L.gothic_sets(); log("latin", len(lat), "gothic", len(got))
    for k, (n, s) in list(lat.items()) + list(got.items()):
        for f in (False, True): jobs.append((k, s, f))
    # ---------------- null scripts
    nul = L.null_scripts(); log("null scripts", len(nul), sum(len(v[0]) for v in nul.values()))
    for k, (n, s) in nul.items():
        for f in (False, True): jobs.append(("null:" + k, s, f))
    # ---------------- voynich extended (core is a subset)
    vm = L.voynich_masters(); vnames = [g["name"] for g in vm]; vsrc = [L.prep(g["mask"]) for g in vm]
    log("voynich traced glyphs", len(vm))
    names_of = {k: v[0] for k, v in list(lat.items()) + list(got.items())}
    names_of.update({"null:" + k: v[0] for k, v in nul.items()})
    TN = {}
    with Pool(2) as p:
        for name, fast, Tn in p.imap_unordered(job, jobs + [("voynich", vsrc, False), ("voynich", vsrc, True)]):
            TN[(name, fast)] = Tn; log("tensor", name, "fast" if fast else "clean", Tn.shape)
    np.savez_compressed(L.OUT / "tensors.npz", **{("%s|%s" % (k, "fast" if f else "clean")).replace(":", "_"): v for (k, f), v in TN.items()},
                        voynich_names=np.array(vnames))
    # ---------------- G1
    g1 = {}
    for fast in (False, True):
        tag = RENDER[fast]; out = {}
        for k in list(lat) + list(got):
            rows, tw, info = L.twins(TN[(k, fast)], names_of[k])
            found = {(r["a"], r["b"]) for r in tw} | {(r["b"], r["a"]) for r in tw}
            exp = EXPECTED_LOWER if "lower" in k else [("M", "W"), ("N", "Z")]
            out[k] = dict(summarize(rows, tw, info), expected_found={"%s-%s" % e: e in found for e in exp})
        low = [v for k, v in out.items() if k.startswith("latin_lower")]
        up = [v for k, v in out.items() if k.startswith("latin_upper")]
        recall = float(np.mean([x for v in low for x in v["expected_found"].values()]))
        mw = int(sum(v["expected_found"]["M-W"] for v in up))
        goth = float(np.mean([x for k, v in out.items() if k.startswith("gothic_lower") for x in v["expected_found"].values()]))
        g1[tag] = dict(latin_lower_recall=recall, latin_upper_MW_fonts=mw, n_fonts=len(low), gate_pass=bool(recall >= 0.70 and mw >= 4),
                       gothic_lower_recall_reported=goth, inventories=out)
        log("G1", tag, recall, mw, goth)
    res["G1"] = g1
    # ---------------- Voynich masters
    fam = L.FAMILIES
    tier = {g["name"]: g["tier"] for g in vm}
    core_idx = [vnames.index(c) for c in CORE]
    vt = {}
    for fast in (False, True):
        tag = RENDER[fast]; Tn = TN[("voynich", fast)]
        Tc = Tn[np.ix_(core_idx, range(L.NT), core_idx)]
        rows_c, tw_c, info_c = L.twins(Tc, CORE, fam)
        rows_e, tw_e, info_e = L.twins(Tn, vnames, fam)
        vt[tag] = dict(core=dict(summarize(rows_c, tw_c, info_c), random_transform_baseline=random_baseline(Tc, CORE, fam), all_pairs=rows_c),
                       extended=dict(summarize(rows_e, tw_e, info_e), n_glyphs=len(vnames), random_transform_baseline=random_baseline(Tn, vnames, fam), all_pairs=rows_e))
        log("voynich", tag, "core twins", len(tw_c), "extended twins", len(tw_e))
    res["voynich"] = vt; res["tiers"] = tier
    # ---------------- G2: rotated real crop recovery (core glyphs with crops)
    z = np.load(L.OUT / "crops.npz"); rng = np.random.default_rng(SEED)
    g2 = {}
    for fast in (False, True):
        tag = RENDER[fast]
        csrc = [L.fast_src(vsrc[i]) if fast else vsrc[i] for i in core_idx]
        allsh = [L.shapes_all_transforms(s) for s in csrc]; up = [s[0] for s in allsh]
        Tc = TN[("voynich", fast)][np.ix_(core_idx, range(L.NT), core_idx)]
        rng = np.random.default_rng(SEED); per = {}
        for g in CORE:
            key = g.replace("lig_", "")
            if key not in z.files: continue
            cr = z[key]; i = int(rng.integers(len(cr))); ang = int(rng.integers(40, 321)); mir = int(rng.random() < 0.5)
            src = L.prep(cr[i])
            img = src[:, ::-1] if mir else src
            Rm = cv2.getRotationMatrix2D((img.shape[1] / 2 - 0.5, img.shape[0] / 2 - 0.5), ang, 1.0)
            ext = cv2.warpAffine(np.ascontiguousarray(img), Rm, img.shape[::-1], flags=cv2.INTER_LINEAR, borderValue=0)
            ext = L.prep(ext > 110)
            if fast: ext = L.fast_src(ext)
            esh = L.shapes_all_transforms(ext)
            n = len(CORE); A = np.zeros((n + 1, L.NT, n + 1), np.float32)
            A[:n, :, :n] = Tc; A[:n, :, n] = L.cross(allsh, [esh[0]])[:, :, 0]; A[n, :, :n] = L.cross([esh], up)[0]
            rows, tw, _ = L.twins(A, CORE + ["X*"], fam)
            r = next(r for r in rows if r["b"] == "X*" and r["a"] == g)
            dang = min(abs(r["angle"] - ang), 360 - abs(r["angle"] - ang))
            ok = bool(r["twin"] and r["mirror"] == mir and dang <= 10)
            per[g] = dict(applied=dict(mirror=mir, angle=ang), found=dict(mirror=r["mirror"], angle=r["angle"]), twin=r["twin"],
                          ratio=round(r["ratio"], 3), pass_ratio=r["pass_ratio"], pass_nn=r["pass_nn"], pass_abs=r["pass_abs"], recovered=ok)
        rate = float(np.mean([v["recovered"] for v in per.values()]))
        g2[tag] = dict(recovery=rate, n=len(per), gate_pass=bool(rate >= 0.70), per_glyph=per)
        log("G2", tag, rate, len(per))
    res["G2"] = g2
    # ---------------- nulls: size-matched (core size), 30 subsamples per script
    nc = len(CORE); nl = {}
    for fast in (False, True):
        tag = RENDER[fast]; per = {}
        for k in nul:
            Tn = TN[("null:" + k, fast)]; nm = names_of["null:" + k]; m = len(nm)
            if m <= nc:
                rows, tw, info = L.twins(Tn, nm); per[k] = dict(n_letters=m, flagged_small=m < nc, mean_twins=float(len(tw)), sd=0.0,
                                                             full=summarize(rows, tw, info), random_transform_baseline=random_baseline(Tn, nm, seeds=10))
                continue
            cnt = []
            for s in range(30):
                idx = sorted(np.random.default_rng(SEED + s).choice(m, nc, replace=False))
                _, tw, _ = L.twins(Tn[np.ix_(idx, range(L.NT), idx)], [nm[i] for i in idx]); cnt.append(len(tw))
            rows, tw, info = L.twins(Tn, nm)
            per[k] = dict(n_letters=m, flagged_small=False, mean_twins=float(np.mean(cnt)), sd=float(np.std(cnt)), full=summarize(rows, tw, info),
                          random_transform_baseline=random_baseline(Tn, nm, seeds=10))
        vals = np.array([v["mean_twins"] for v in per.values()])
        vc = vt[tag]["core"]["n_twins"]
        nl[tag] = dict(per_script=per, null_values=vals.tolist(), null_mean=float(vals.mean()), null_sd=float(vals.std()),
                       p10=float(np.quantile(vals, .1)), p90=float(np.quantile(vals, .9)), voynich_core=vc,
                       voynich_percentile=float((vals < vc).mean() + 0.5 * (vals == vc).mean()),
                       z=float((vc - vals.mean()) / (vals.std() + 1e-9)), ratio=float(vc / (vals.mean() + 1e-9)),
                       verdict=("more twins than ordinary scripts" if vc > np.quantile(vals, .9) else "fewer twins than ordinary scripts" if vc < np.quantile(vals, .1)
                                else "about as many as an ordinary script"),
                       latin_lower_reference={k: g1[tag]["inventories"][k]["n_twins"] for k in g1[tag]["inventories"] if k.startswith("latin_lower")})
        log("nulls", tag, nl[tag]["null_mean"], nl[tag]["p90"], "voynich", vc, nl[tag]["verdict"])
    # ---------------- pooled-script nulls for the extended inventory (clean only, secondary)
    ne = len(vnames); pool_cnt = []
    keys = list(nul)
    for s in range(30):
        r = np.random.default_rng(SEED + 100 + s); chosen = []
        order = r.permutation(len(keys))
        letters = []
        for j in order:
            for i in range(len(names_of["null:" + keys[j]])): letters.append((keys[j], i))
            if len(letters) >= ne: break
        sel = [letters[i] for i in sorted(r.choice(len(letters), ne, replace=False))]
        srcs = [nul[k][1][i] for k, i in sel]; nm = ["%s:%s" % (k, nul[k][0][i]) for k, i in sel]
        pool_cnt.append((srcs, nm))
    with Pool(2) as p:
        tens = p.map(job, [("pool%d" % i, s, False) for i, (s, _) in enumerate(pool_cnt)])
    pc = []
    for (name, _, Tn), (_, nm) in zip(tens, pool_cnt):
        _, tw, _ = L.twins(Tn, nm); pc.append(len(tw))
    pc = np.array(pc); ve = vt["clean"]["extended"]["n_twins"]
    nl["extended_pooled_clean"] = dict(n=ne, counts=pc.tolist(), mean=float(pc.mean()), sd=float(pc.std()), voynich_extended=ve,
                                       percentile=float((pc < ve).mean() + 0.5 * (pc == ve).mean()), z=float((ve - pc.mean()) / (pc.std() + 1e-9)),
                                       note="secondary: pooled letters of randomly drawn null scripts (not one writing system)")
    log("pooled", pc.mean(), pc.std(), "voynich ext", ve)
    res["nulls"] = {k: (v if k == "extended_pooled_clean" else {kk: vv for kk, vv in v.items() if kk != "per_script"}) for k, v in nl.items()}
    (L.OUT / "nulls.json").write_text(json.dumps(nl, indent=1, default=float))
    (L.OUT / "controls.json").write_text(json.dumps(dict(G1=res["G1"], G2=res["G2"]), indent=1, default=float))
    (L.OUT / "twins.json").write_text(json.dumps(dict(meta=res["meta"], tiers=tier, voynich=vt, nulls_summary=res["nulls"]), indent=1, default=float))
    log("done")


if __name__ == "__main__":
    main()
