#!/usr/bin/env python3
"""Round 90 gates, tests and verdict (prereg 'Validation', 'Real rings and tests', 'Decision rule').
Reads results90/validation_{v,ctrl,rot,plant}.json and results90/real_rings.json (+ real_rings_merged.json
if present). Writes results90/tests.json and results90/rings.png.

    python3 scripts90/903_tests.py"""
import json, itertools
import numpy as np
import lib90 as V

R = V.RES


def load(name):
    f = R / name
    return json.load(open(f)) if f.exists() else None


def rotation_test(rows, key_hit, key_p):
    """O, E, exact Poisson-binomial upper p, and 20,000 rotation draws for sd/z."""
    if not rows:
        return dict(N=0)
    ps = np.array([r[key_p] for r in rows]); O = int(sum(bool(r[key_hit]) for r in rows))
    E = float(ps.sum())
    rng = np.random.default_rng(90903)
    draws = (rng.random((20000, len(ps))) < ps[None, :]).sum(1)
    sd = float(draws.std())
    return dict(N=len(rows), O=O, E=E, share=O / len(rows), base=E / len(rows), p=V.poisbin_upper(ps, O),
                null_sd=sd, z=(O - E) / sd if sd > 0 else None, ratio=O / E if E > 0 else None)


def page_signflip(rows, key_hit, key_p):
    by = {}
    for r in rows:
        by.setdefault(r["pg"], []).append(float(bool(r[key_hit])) - r[key_p])
    d = np.array([sum(v) for v in by.values()]); k = len(d)
    if k == 0:
        return None
    if k <= 20:
        S = ((np.arange(2 ** k)[:, None] >> np.arange(k)[None, :]) & 1) * 2 - 1
    else:
        S = np.random.default_rng(90904).choice([-1, 1], size=(100000, k))
    null = (S * d[None, :]).sum(1)
    return dict(pages=k, D=float(d.sum()), p=float(np.mean(null >= d.sum() - 1e-12)))


def binom_lower(k, n, p):
    from math import comb
    return float(sum(comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(0, k + 1)))


def acc(cases, key="d"):
    c = [x for x in cases if x.get(key) is not None]
    return float(np.mean([x[key] <= 1 for x in c])) if c else None


def main():
    out = {}
    v = load("validation_v.json"); ctrl = load("validation_ctrl.json"); rot = load("validation_rot.json")
    plant = load("validation_plant.json"); real = load("real_rings.json"); merged = load("real_rings_merged.json")
    vc = v["cases"]
    locked = [c for c in vc if c["locked"]]
    out["V1"] = dict(n=len(vc), within1=acc(vc), exact=float(np.mean([c["d"] == 0 for c in vc])),
                     gap_only=acc(vc, "d_gap"), crowd_only=acc(vc, "d_crowd"), disc_only=acc(vc, "d_disc"),
                     mark_only=acc(vc, "d_mark"),
                     gap_cases=acc([c for c in vc if not c["truth"]["crowd"]]),
                     crowd_cases=acc([c for c in vc if c["truth"]["crowd"]]), gate=0.80)
    out["V1"]["pass"] = out["V1"]["within1"] >= 0.80
    out["V2"] = dict(stable_share=float(np.mean([c["stable"] for c in vc])),
                     valid_share=float(np.mean([bool(c["valid"]) for c in vc])),
                     n_agree_mean=float(np.mean([c["n_agree"] for c in vc])))
    out["V3"] = dict(locked=len(locked), lock_rate=len(locked) / len(vc), locked_within1=acc(locked),
                     stable_within1=acc([c for c in vc if c["stable"]]), gate_acc=0.90, gate_rate=0.40)
    out["V3"]["pass"] = bool(locked) and out["V3"]["locked_within1"] >= 0.90 and out["V3"]["lock_rate"] >= 0.40
    out["controls"] = {}
    for kind in sorted({c["kind"] for c in ctrl["cases"]}):
        cs = [c for c in ctrl["cases"] if c["kind"] == kind]; lk = [c for c in cs if c["locked"]]
        out["controls"][kind] = dict(n=len(cs), within1=acc(cs), locked=len(lk), locked_within1=acc(lk),
                                     flag_below_70=(acc(cs) or 0) < 0.70)
    rc = rot["cases"]
    out["rotation_invariance"] = dict(n=len(rc), same=float(np.mean([c["s0"] == c["s1"] for c in rc])), gate=0.95)
    out["rotation_invariance"]["pass"] = out["rotation_invariance"]["same"] >= 0.95
    # opener controls
    real_rows = real["rings"]
    real_locked = [r for r in real_rows if r["locked"]]
    K = max(30, len(real_locked))
    pl = [c for c in plant["cases"] if c["locked"]]
    out["plant_set"] = dict(n=len(plant["cases"]), locked=len(pl), within1=acc(plant["cases"]),
                            locked_within1=acc(pl),
                            true_start_otok_share=float(np.mean([c["true_otok"] for c in plant["cases"]])))

    def ctrl_rate(pool):
        if not pool:
            return None
        hits = []
        for s in range(30):
            rng = np.random.default_rng(90910 + s)
            draw = [pool[i] for i in rng.integers(0, len(pool), K)]
            hits.append(rotation_test(draw, "start_otok", "p_otok")["p"] < 0.05)
        return float(np.mean(hits))
    out["opener_positive"] = dict(K=K, detect_rate=ctrl_rate(pl), gate=0.80)
    out["opener_positive"]["pass"] = (out["opener_positive"]["detect_rate"] or 0) >= 0.80
    out["opener_negative"] = dict(K=K, false_rate=ctrl_rate(locked), gate=0.10)
    out["opener_negative"]["pass"] = out["opener_negative"]["false_rate"] is not None and out["opener_negative"]["false_rate"] <= 0.10
    instrument_ok = out["V1"]["pass"] and out["V3"]["pass"] and out["opener_positive"]["pass"]
    # ---- real rings
    zod = lambda pg: pg.startswith(("f70v", "f71", "f72", "f73"))
    rings_u = {}
    import common90 as C
    for rr in C.eligible(C.ring_lines()):
        rings_u[rr["ln"]] = rr["u"]
    for r in real_rows:
        uu = rings_u[r["ln"]]; n = len(uu)
        r["p_otok"] = float(np.mean([V.G.f_otok(x) for x in uu])); r["p_o"] = float(np.mean([V.G.f_o(x) for x in uu]))
        r["start_otok"] = bool(V.G.f_otok(uu[r["start"]])); r["start_o"] = bool(V.G.f_o(uu[r["start"]]))
        r["zl_otok"] = bool(V.G.f_otok(uu[0]))
        r["zl_agree"] = r["start"] == 0; r["p_agree"] = 1.0 / n
        r["zl_agree1"] = V.cyc_dist(r["start"], 0, n) <= 1; r["p_agree1"] = min(1.0, 3.0 / n)
        for cue in ("gap", "crowd", "disc", "mark"):
            s = r[f"start_{cue}"]
            r[f"{cue}_otok"] = bool(V.G.f_otok(uu[s])) if s is not None else None
        r["zodiac"] = zod(r["pg"])
    L = [r for r in real_rows if r["locked"]]
    out["real"] = dict(eligible=79, assigned=len(real_rows), not_assigned=real["not_assigned"],
                       stable=sum(r["stable"] for r in real_rows), valid=sum(bool(r["valid"]) for r in real_rows),
                       locked=len(L), n_agree_hist=np.bincount([r["n_agree"] for r in real_rows], minlength=11).tolist())
    H = {}
    H["H1_otok"] = rotation_test(L, "start_otok", "p_otok")
    H["H2_o"] = rotation_test(L, "start_o", "p_o")
    H["H5_zl_agree"] = rotation_test(L, "zl_agree", "p_agree")
    adj = V.holm([H[k]["p"] if H[k].get("N") else 1.0 for k in ("H1_otok", "H2_o", "H5_zl_agree")])
    for k, a in zip(("H1_otok", "H2_o", "H5_zl_agree"), adj):
        H[k]["holm"] = a
    H["H3_zodiac"] = rotation_test([r for r in L if r["zodiac"]], "start_otok", "p_otok")
    H["H4_other"] = rotation_test([r for r in L if not r["zodiac"]], "start_otok", "p_otok")
    adj2 = V.holm([H[k]["p"] if H[k].get("N") else 1.0 for k in ("H3_zodiac", "H4_other")])
    H["H3_zodiac"]["holm"], H["H4_other"]["holm"] = adj2
    out["tests"] = H
    out["context"] = dict(
        zl_order_locked=rotation_test(L, "zl_otok", "p_otok"),
        zl_agree_within1=rotation_test(L, "zl_agree1", "p_agree1"),
        page_signflip_H1=page_signflip(L, "start_otok", "p_otok"),
        all_rings_image_start=rotation_test(real_rows, "start_otok", "p_otok"),
        all_rings_zl_agree=rotation_test(real_rows, "zl_agree", "p_agree"),
        single_cue={cue: rotation_test([r for r in L if r[f"{cue}_otok"] is not None], f"{cue}_otok", "p_otok")
                    for cue in ("gap", "crowd", "disc", "mark")})
    f71 = [r for r in real_rows if r["pg"] == "f71r"]
    out["context"]["f71r"] = [dict(ln=r["ln"], band=r["band"], start=r["start"], start_word=r["start_word"],
                                   n=r["n"], locked=r["locked"], n_agree=r["n_agree"]) for r in f71]
    if merged:
        ML = [r for r in merged["rings"] if r["locked"]]
        out["context"]["merged_uncertain"] = dict(locked=len(ML))
    # calibration (descriptive)
    def cal(rows):
        es = [r["empty_share"] if "empty_share" in r else r["calib"]["empty_share"] for r in rows]
        dr = [r["drawing_runs"] if "drawing_runs" in r else r["calib"]["drawing_runs"] for r in rows]
        gq = []
        for r in rows:
            if "gap_runs" in r and r["gap_runs"]:
                gq.append(float(np.median(np.array(r["gap_runs"]) * r["bin_px"])))
            elif "calib" in r and r["calib"]["gap_q"]:
                gq.append(r["calib"]["gap_q"][1])
        q = lambda x: [float(np.percentile(x, p)) for p in (10, 50, 90)] if len(x) else None
        return dict(empty_share=q(es), drawing_runs=q(dr), median_gap_px=q(gq))
    out["calibration"] = dict(synthetic=cal(vc), real=cal(real_rows))
    # ---- verdict
    t1 = H["H1_otok"]; t5 = H["H5_zl_agree"]
    if not instrument_ok:
        verdict = "INSTRUMENT FAILED"
    elif len(L) < 30:
        verdict = "UNTESTABLE FROM THESE IMAGES"
    elif t1["holm"] < 0.05 and t1["share"] >= 0.45 and t5["holm"] < 0.05:
        verdict = "MARKED START"
    elif t1["holm"] < 0.05:
        verdict = "OPENER AT IMAGE START, START NOT ZL'S"
    elif t1["p"] >= 0.05 and t1["share"] <= 0.40 and binom_lower(t1["O"], t1["N"], 0.57) < 0.05:
        verdict = "TRANSCRIBER ARTEFACT"
    else:
        verdict = "INCONCLUSIVE"
    out["instrument_ok"] = instrument_ok
    out["verdict"] = verdict
    out["per_ring"] = [dict(ln=r["ln"], band=r["band"], n=r["n"], zodiac=r["zodiac"], start=r["start"],
                            start_word=r["start_word"], zl_word=r["words"][0], start_otok=r["start_otok"],
                            zl_otok=r["zl_otok"], p_otok=r["p_otok"], n_agree=r["n_agree"], valid=r["valid"],
                            locked=r["locked"], start_gap=r["start_gap"], start_crowd=r["start_crowd"]) for r in real_rows]
    json.dump(out, open(R / "tests.json", "w"), indent=1, default=float)
    figure(out, vc, real_rows)
    print(json.dumps({k: out[k] for k in ("V1", "V3", "rotation_invariance", "opener_positive", "opener_negative",
                                          "real", "verdict")}, indent=1, default=float))
    print(json.dumps(out["tests"], indent=1, default=float))


def figure(out, vc, real_rows):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
    # (a) synthetic recovery by cue
    names = ["combined", "gap", "crowd", "disc", "mark"]
    vals = [out["V1"]["within1"], out["V1"]["gap_only"], out["V1"]["crowd_only"], out["V1"]["disc_only"],
            out["V1"]["mark_only"] or 0]
    ax[0].bar(names, vals, color="#4a6fa5")
    ax[0].axhline(0.8, color="#b03a2e", ls="--", lw=1); ax[0].text(4.4, 0.81, "gate 0.80", ha="right", fontsize=8, color="#b03a2e")
    ax[0].bar(["locked"], [out["V3"]["locked_within1"] or 0], color="#2e7d32")
    ax[0].set_ylim(0, 1); ax[0].set_ylabel("start within 1 word")
    ax[0].set_title(f"(a) synthetic rings (n={out['V1']['n']}; locked {out['V3']['locked']})", fontsize=10)
    # (b) stability of real rings
    h = out["real"]["n_agree_hist"]
    ax[1].bar(range(len(h)), h, color=["#999"] * 8 + ["#2e7d32"] * 3)
    ax[1].set_xlabel("perturbed runs (of 10) giving the base start"); ax[1].set_ylabel("real rings")
    ax[1].set_title(f"(b) real rings: {out['real']['stable']} stable, {out['real']['locked']} locked of {out['real']['assigned']}", fontsize=10)
    # (c) O vs E
    H = out["tests"]; C = out["context"]
    labels, O, E = [], [], []
    for lab, t in [("image start\nlocked", H["H1_otok"]), ("ZL start\nlocked", C["zl_order_locked"]),
                   ("image start\nall rings", C["all_rings_image_start"])]:
        if t.get("N"):
            labels.append(lab + f"\n(N={t['N']})"); O.append(t["O"]); E.append(t["E"])
    x = np.arange(len(labels))
    ax[2].bar(x - 0.2, O, 0.4, label="observed ot/ok", color="#4a6fa5")
    ax[2].bar(x + 0.2, E, 0.4, label="rotation null E", color="#bbb")
    ax[2].set_xticks(x); ax[2].set_xticklabels(labels, fontsize=8); ax[2].legend(fontsize=8)
    ax[2].set_title("(c) ot/ok openers vs cyclic-rotation null", fontsize=10)
    fig.suptitle(f"Round 90 ring starts: verdict {out['verdict']}", fontsize=11)
    fig.tight_layout(); fig.savefig(R / "rings.png", dpi=110)


if __name__ == "__main__":
    main()
