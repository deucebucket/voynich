#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Issue #84: is MS 408 a mirror-written master?  (Owner: [project hypothesis, see Research Questions in the ledger])

Per page, at full resolution: shading axis of the text strokes, taper of near-horizontal strokes, and margin
raggedness left vs right.  Controls: (1) every measurement repeated on the left-right MIRRORED image of 24
pages (must come out mirrored: this is the 'detects a mirror' positive control), (2) the same mirrored image
blurred (sigma 2 px, a crude transfer), (3) f116v, whose writing is mostly Latin-script marginalia written
directly, and its mirror.  Output: results16/mirror_master.json
"""
import sys, json, pathlib, multiprocessing as mp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, cv2
from PIL import Image
from ghost16 import config as C, pages, prep, lines as Ln, mirror as Mi, pipeline as PL

Image.MAX_IMAGE_PIXELS = None
N_CONTROL = 24


def measure(gray, tag):
    P = prep.prep_from_gray(cv2.resize(gray, None, fx=C.SCALE, fy=C.SCALE, interpolation=cv2.INTER_AREA))
    d, ink = Mi.text_ink_fullres(gray, P)
    S = Mi.ridge_samples(d, ink)
    det = Ln.detect_lines(P)
    mg = None
    if det and det["n"] >= 6:
        mg = Mi.margins(det, Ln.line_map(P, det)[1])
    return {"tag": tag, "shading": Mi.shading_axis(S), "taper": Mi.taper(S), "margins": mg,
            "n_lines": det["n"] if det else 0}


def work(item):
    label, control = item
    gray = np.asarray(Image.open(PL.page_table()[label]).convert("L"), dtype=np.float32)
    out = {"page": label, "direct": measure(gray, "direct")}
    if control:
        flip = np.ascontiguousarray(gray[:, ::-1])
        out["mirrored"] = measure(flip, "mirrored")
        out["mirrored_blurred"] = measure(cv2.GaussianBlur(flip, (0, 0), 2.0), "mirrored_blurred")
    return out


def circ(vals):
    """Axial mean and sd (deg) of angles defined modulo 180."""
    z = np.exp(2j * np.deg2rad(np.asarray(vals, float)))
    R = abs(z.mean())
    return float(np.rad2deg(np.angle(z.mean()) / 2) % 180), float(np.rad2deg(np.sqrt(-2 * np.log(max(R, 1e-9))) / 2))


def axdiff(a, b):
    d = abs(a - b) % 180
    return min(d, 180 - d)


if __name__ == "__main__":
    sp = pages.simple_pages()
    T = pages.transcription()
    text_pages = [l for l in sp if l in T and sum(x["line_type"] == "paragraph" for x in T[l]) >= 6 and l != "f116v"]
    rng = np.random.default_rng(C.SEED)
    ctrl = set(text_pages[i] for i in rng.choice(len(text_pages), N_CONTROL, replace=False))
    items = [(l, l in ctrl) for l in text_pages] + [("f116v", True)]
    res = {}
    with mp.Pool(C.N_WORKERS) as pool:
        for r in pool.imap_unordered(work, items):
            res[r["page"]] = r
            s = r["direct"]["shading"]
            print(r["page"], None if not s else (round(s["theta_thick"], 1), round(s["relative_amplitude"], 3)),
                  flush=True)
    main = [res[l] for l in text_pages]
    sh = [r["direct"]["shading"] for r in main if r["direct"]["shading"]]
    th_mean, th_sd = circ([s["theta_thick"] for s in sh])
    tp = [r["direct"]["taper"] for r in main if r["direct"]["taper"]]
    mg = [r["direct"]["margins"] for r in main if r["direct"]["margins"]]
    lr = np.array([m["log_ratio_right_over_left"] for m in mg])
    c = [res[l] for l in ctrl]
    pc_sh = [(r["direct"]["shading"]["theta_thick"], r["mirrored"]["shading"]["theta_thick"],
              r["mirrored_blurred"]["shading"]["theta_thick"]) for r in c
             if r["direct"]["shading"] and r["mirrored"]["shading"] and r["mirrored_blurred"]["shading"]]
    pc_mg = [(r["direct"]["margins"]["log_ratio_right_over_left"], r["mirrored"]["margins"]["log_ratio_right_over_left"])
             for r in c if r["direct"]["margins"] and r["mirrored"]["margins"]]
    pc_tp = [(r["direct"]["taper"]["width_slope_mean"], r["mirrored"]["taper"]["width_slope_mean"])
             for r in c if r["direct"]["taper"] and r["mirrored"]["taper"]]
    lat = res["f116v"]
    out = {
        "n_text_pages": len(main),
        "shading_axis": {
            "n_pages": len(sh), "theta_thick_mean_deg": th_mean, "theta_thick_sd_across_pages_deg": th_sd,
            "mirror_image_would_be_deg": (180 - th_mean) % 180,
            "separation_from_own_mirror_deg": axdiff(th_mean, (180 - th_mean) % 180),
            "median_relative_amplitude": float(np.median([s["relative_amplitude"] for s in sh])),
            "median_boot_sd_deg": float(np.median([s["boot_sd_deg"] for s in sh])),
            "percentiles_deg_5_25_50_75_95": [float(x) for x in np.percentile([s["theta_thick"] for s in sh], [5, 25, 50, 75, 95])],
        },
        "taper": {"n_pages": len(tp),
                  "mean_width_slope": float(np.mean([t["width_slope_mean"] for t in tp])),
                  "sd_across_pages": float(np.std([t["width_slope_mean"] for t in tp])),
                  "share_pages_thinner_to_right": float(np.mean([t["width_slope_mean"] < 0 for t in tp])),
                  "mean_dark_slope": float(np.mean([t["dark_slope_mean"] for t in tp])),
                  "share_pages_lighter_to_right": float(np.mean([t["dark_slope_mean"] < 0 for t in tp]))},
        "margins": {"n_pages": len(mg), "median_mad_left_px": float(np.median([m["mad_left_px"] for m in mg])),
                    "median_mad_right_px": float(np.median([m["mad_right_px"] for m in mg])),
                    "share_pages_left_straighter": float((lr > 0).mean()),
                    "mean_log_ratio": float(lr.mean()), "se_log_ratio": float(lr.std(ddof=1) / np.sqrt(len(lr))),
                    "z": float(lr.mean() / (lr.std(ddof=1) / np.sqrt(len(lr)))),
                    "mean_share_lines_short_at_left": float(np.mean([m["share_lines_short_at_left"] for m in mg])),
                    "mean_share_lines_short_at_right": float(np.mean([m["share_lines_short_at_right"] for m in mg]))},
        "positive_control_mirrored_pages": {
            "n": len(pc_sh),
            "shading_median_error_vs_180_minus_direct_deg": float(np.median([axdiff(m, (180 - d) % 180) for d, m, _ in pc_sh])),
            "shading_blurred_median_error_deg": float(np.median([axdiff(b, (180 - d) % 180) for d, _, b in pc_sh])),
            "shading_share_classified_mirrored": float(np.mean([axdiff(m, (180 - th_mean) % 180) < axdiff(m, th_mean) for _, m, _ in pc_sh])),
            "shading_blurred_share_classified_mirrored": float(np.mean([axdiff(b, (180 - th_mean) % 180) < axdiff(b, th_mean) for _, _, b in pc_sh])),
            "margins_n": len(pc_mg),
            "margins_share_sign_flipped": float(np.mean([np.sign(a) == -np.sign(b) for a, b in pc_mg if a != 0])),
            "margins_mirrored_share_left_straighter": float(np.mean([b > 0 for _, b in pc_mg])),
            "taper_n": len(pc_tp),
            "taper_direct_mean": float(np.mean([a for a, _ in pc_tp])), "taper_mirrored_mean": float(np.mean([b for _, b in pc_tp])),
        },
        "latin_control_f116v": {k: lat[k] for k in ("direct", "mirrored", "mirrored_blurred")},
        "pages": res,
    }
    ls = lat["direct"]["shading"]
    if ls:
        out["latin_vs_main"] = {
            "latin_theta_thick": ls["theta_thick"], "latin_boot_sd": ls["boot_sd_deg"],
            "main_minus_latin_deg": axdiff(th_mean, ls["theta_thick"]),
            "main_minus_mirrored_latin_deg": axdiff(th_mean, (180 - ls["theta_thick"]) % 180)}
    (C.RESULTS / "mirror_master.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "pages"}, indent=1))
