#!/usr/bin/env python3
"""Round 55: controls, confirmatory tests C1-C6, Holm, verdict, figures.
Inputs: results55/strokes.json, ghost_pc.json, ghost_real.json.  Output: results55/verdict.json, results55/fig_*.png
"""
import json, pathlib
import numpy as np
from scipy.stats import binomtest
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = pathlib.Path(__file__).resolve().parent.parent / "results55"
SEED = 20261121
NB = 2000

S = json.load(open(R / "strokes.json"))
pages = [p for p in S["pages"] if p["page"] != "f116v" and "orig" in p]
F = next(p for p in S["pages"] if p["page"] == "f116v")
seg = F["orig"]["segments"]


def col(cond, key, sub="stroke"):
    return np.array([p[cond][sub][key] if p[cond].get(sub) and p[cond][sub].get(key) is not None else np.nan
                     for p in pages], float)


out = {"n_pages": len(pages), "controls": {}, "tests": {}, "descriptive": {}}

# ---------------- T1
M = {}
for key in ("M1_width_cv", "M2_end_taper", "M3_edge_spread_px", "M4_dark_cv"):
    M[key] = {c: col(c, key) for c in ("orig", "sim_trace", "sim_transfer")}
    M[key]["f116v"] = F["orig"]["stroke"][key]
    M[key]["f116v_sim_trace"] = F["sim_trace"]["stroke"][key]
    M[key]["f116v_sim_transfer"] = F["sim_transfer"]["stroke"][key]
pc1 = float(np.nanmean(M["M1_width_cv"]["sim_trace"] < M["M1_width_cv"]["orig"]))
pc3 = float(np.nanmean(M["M3_edge_spread_px"]["sim_transfer"] > M["M3_edge_spread_px"]["orig"]))
pc2 = float(np.nanmean(M["M2_end_taper"]["sim_trace"] < M["M2_end_taper"]["orig"]))
t1_pass = pc1 >= 0.9 and pc3 >= 0.9
out["controls"]["T1"] = {"share_pages_sim_trace_lower_M1": pc1, "share_pages_sim_transfer_higher_M3": pc3,
                         "share_pages_sim_trace_lower_M2 (descriptive)": pc2, "pass": t1_pass}

rng = np.random.default_rng(SEED)
segvals = {"M1_width_cv": np.array(seg["cv_w"]), "M2_end_taper": np.array(seg["taper"]),
           "M3_edge_spread_px": np.array(seg["spread"])}
spec = {"C1": ("M1_width_cv", "sim_trace", "lower"), "C2": ("M2_end_taper", "sim_trace", "higher"),
        "C3": ("M3_edge_spread_px", "sim_transfer", "higher")}
for cname, (key, ref, side) in spec.items():
    v = M[key]["orig"]
    v = v[~np.isnan(v)]
    sim = np.nanmean(M[key][ref])
    D = M[key]["f116v"]
    V = float(v.mean())
    pi = (V - sim) / (D - sim) if abs(D - sim) > 1e-9 else float("nan")
    sv = segvals[key]
    vb = np.array([rng.choice(v, len(v)).mean() for _ in range(NB)])
    db = np.array([np.median(rng.choice(sv, len(sv))) for _ in range(NB)])
    p = float(np.mean(vb >= db)) if side == "lower" else float(np.mean(vb <= db))
    out["tests"][cname] = {"metric": key, "h_press_side": side + " than f116v", "voynich_mean_of_pages": V,
                           "voynich_page_sd": float(v.std(ddof=1)), "voynich_pages_n": int(len(v)),
                           "reference": ref, "reference_mean": float(sim), "f116v": float(D),
                           "f116v_n_units": int(len(sv)), "f116v_boot_sd": float(db.std()),
                           "position_index_pi": float(pi), "p_raw": max(p, 1.0 / NB), "informative": t1_pass}
out["descriptive"]["M4_dark_cv"] = {"voynich_mean": float(np.nanmean(M["M4_dark_cv"]["orig"])),
                                     "sim_trace_mean": float(np.nanmean(M["M4_dark_cv"]["sim_trace"])),
                                     "f116v": M["M4_dark_cv"]["f116v"]}
out["descriptive"]["f116v_own_sims"] = {k: {"orig": M[k]["f116v"], "sim_trace": M[k]["f116v_sim_trace"],
                                            "sim_transfer": M[k]["f116v_sim_transfer"]} for k in M}
out["descriptive"]["median_seg_width_px"] = float(np.nanmedian(col("orig", "median_seg_width_px")))

# ---------------- T2
ax_o = np.array([p["orig"]["axis"]["theta_thick"] if p["orig"]["axis"] else np.nan for p in pages])
ax_m = np.array([p["mirrored"]["axis"]["theta_thick"] if p["mirrored"]["axis"] else np.nan for p in pages])
sl_o = np.array([p["orig"]["slant_deg"] if p["orig"]["slant_deg"] is not None else np.nan for p in pages])
sl_m = np.array([p["mirrored"]["slant_deg"] if p["mirrored"]["slant_deg"] is not None else np.nan for p in pages])
f_ax, f_sl = F["orig"]["axis"]["theta_thick"], F["orig"]["slant_deg"]
fm_ax, fm_sl = F["mirrored"]["axis"]["theta_thick"], F["mirrored"]["slant_deg"]
okp = ~np.isnan(ax_o) & ~np.isnan(ax_m)
oks = ~np.isnan(sl_o) & ~np.isnan(sl_m)
pc_ax_pages = float(np.mean((ax_m[okp] > 0) & (ax_m[okp] < 90)))
pc_sl_pages = float(np.mean(np.sign(sl_m[oks]) != np.sign(sl_o[oks])))
f_mir_ok = (0 < fm_ax < 90) and (np.sign(fm_sl) != np.sign(f_sl))
t2_ax_pass = f_mir_ok and pc_ax_pages >= 0.9
t2_sl_pass = f_mir_ok and pc_sl_pages >= 0.9
out["controls"]["T2"] = {"f116v_axis": f_ax, "f116v_slant": f_sl, "f116v_mirrored_axis": fm_ax,
                         "f116v_mirrored_slant": fm_sl, "f116v_mirror_flagged_both": bool(f_mir_ok),
                         "mirrored_pages_axis_mirrored_share": pc_ax_pages,
                         "mirrored_pages_slant_sign_flipped_share": pc_sl_pages,
                         "pass_axis": bool(t2_ax_pass), "pass_slant": bool(t2_sl_pass)}
k_ax = int(np.sum((ax_o[okp] > 0) & (ax_o[okp] < 90)))
n_ax = int(okp.sum())
k_sl = int(np.sum(np.sign(sl_o[oks]) != np.sign(f_sl)))
n_sl = int(oks.sum())


def axmean(a):
    z = np.exp(2j * np.deg2rad(a))
    return float(np.rad2deg(np.angle(z.mean()) / 2) % 180)


out["tests"]["C4"] = {"metric": "shading axis in (0,90) = mirrored", "k_mirrored": k_ax, "n": n_ax,
                      "axial_mean_axis": axmean(ax_o[okp]), "axial_mean_axis_mirrored_images": axmean(ax_m[okp]),
                      "p_raw": float(binomtest(k_ax, n_ax, 0.5, alternative="greater").pvalue),
                      "informative": bool(t2_ax_pass)}
out["tests"]["C5"] = {"metric": "slant sign opposite to f116v = mirrored", "k_mirrored": k_sl, "n": n_sl,
                      "median_slant": float(np.median(sl_o[oks])), "median_slant_mirrored_images": float(np.median(sl_m[oks])),
                      "share_pages_right_leaning": float(np.mean(sl_o[oks] > 0)),
                      "p_raw": float(binomtest(k_sl, n_sl, 0.5, alternative="greater").pvalue),
                      "informative": bool(t2_sl_pass)}

# ---------------- T3
G = json.load(open(R / "ghost_pc.json"))
out["controls"]["T3"] = {"summary": G["summary"], "pass": G["pass"], "window": G["window"]}
gr = R / "ghost_real.json"
if gr.exists():
    GR = json.load(open(gr))
    out["tests"]["C6"] = {"metric": "facing-page mirrored offset, z > 3 vs 12 decoys",
                          "detected": GR["detected"], "n_hosts": GR["n_hosts"], "share": GR["share_detected"],
                          "decoy_share": GR["decoy_share"], "median_z": GR["median_z"],
                          "detected_pairs": GR["detected_pairs"],
                          "p_raw": GR["fisher_p_one_sided"], "informative": bool(G["pass"])}

# ---------------- Holm and verdict
fam = [(k, v["p_raw"]) for k, v in out["tests"].items() if v.get("informative")]
fam.sort(key=lambda t: t[1])
m = len(fam)
run = 0.0
for i, (k, p) in enumerate(fam):
    run = max(run, min(1.0, (m - i) * p))
    out["tests"][k]["p_holm"] = run
for k, v in out["tests"].items():
    ok = v.get("informative") and v.get("p_holm", 1) < 0.05
    if k in spec:
        ok = ok and v["position_index_pi"] < 0.5
    v["passes_for_h_press"] = bool(ok)
duct = any(out["tests"][k]["passes_for_h_press"] for k in ("C1", "C2", "C3"))
mirr = any(out["tests"].get(k, {}).get("passes_for_h_press", False) for k in ("C4", "C5", "C6"))
all_inf_fail = all(not v["passes_for_h_press"] for v in out["tests"].values() if v.get("informative"))
if duct and mirr:
    verdict = "H-press supported"
elif all_inf_fail and t1_pass and G["pass"]:
    verdict = "H-press not supported on the image evidence"
else:
    verdict = "partial / inconclusive"
out["verdict"] = verdict
json.dump(out, open(R / "verdict.json", "w"), indent=1)
print(json.dumps({k: v for k, v in out.items()}, indent=1, default=str)[:6000])

# ---------------- figures
fig, axs = plt.subplots(1, 3, figsize=(13, 4.2))
for a, (key, ref, lab) in zip(axs, [("M1_width_cv", "sim_trace", "M1 width CV along stroke"),
                                    ("M2_end_taper", "sim_trace", "M2 end width / median width"),
                                    ("M3_edge_spread_px", "sim_transfer", "M3 edge spread (px)")]):
    data = [M[key]["orig"][~np.isnan(M[key]["orig"])], M[key]["sim_trace"][~np.isnan(M[key]["sim_trace"])]]
    labels = ["Voynich\n(48 pages)", "simulated\ntracing"]
    if key == "M3_edge_spread_px":
        data.append(M[key]["sim_transfer"][~np.isnan(M[key]["sim_transfer"])])
        labels.append("simulated\ntransfer")
    a.boxplot(data, tick_labels=labels, widths=0.5)
    a.axhline(M[key]["f116v"], color="C3", ls="--", label="f116v (direct Latin hand)")
    a.set_title(lab, fontsize=10)
    a.legend(fontsize=8, loc="best")
fig.suptitle("Round 55 T1: stroke evenness, taper and edge spread")
fig.tight_layout()
fig.savefig(R / "fig_t1_ductus.png", dpi=110)

fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
axs[0].scatter(ax_o, sl_o, s=14, label="Voynich pages")
axs[0].scatter(ax_m, sl_m, s=14, marker="x", label="same pages mirrored")
axs[0].scatter([f_ax], [f_sl], s=60, c="C3", marker="*", label="f116v")
axs[0].scatter([fm_ax], [fm_sl], s=60, c="C3", marker="P", label="f116v mirrored")
axs[0].axvline(90, color="grey", lw=0.8)
axs[0].axhline(0, color="grey", lw=0.8)
axs[0].set_xlabel("thick-stroke axis (deg; >90 = backslash-thick, ordinary right hand)")
axs[0].set_ylabel("slant (deg; >0 leans right)")
axs[0].legend(fontsize=8)
axs[0].set_title("T2 mirror cues")
lv = G["levels"]
det = [G["summary"][str(c)]["detected"] for c in lv]
axs[1].plot([100 * c for c in lv], det, "o-", label="planted ghost detected (z>3)")
axs[1].axhline(0.9, color="grey", ls=":", lw=0.8)
if gr.exists():
    axs[1].axhline(GR["share_detected"], color="C3", ls="--", label="real facing pages detected")
    axs[1].axhline(GR["decoy_share"], color="C2", ls="--", label="decoy pairs detected")
axs[1].set_xlabel("planted ghost contrast (%)")
axs[1].set_ylabel("share detected")
axs[1].legend(fontsize=8)
axs[1].set_title("T3 offset ghost: control and real pairs")
fig.tight_layout()
fig.savefig(R / "fig_t2_t3.png", dpi=110)
