#!/usr/bin/env python3
"""Font v6 step 1: calibrate each hand's pen so a set line reads as heavy as the manuscript line.

The v5 pen is the stroke's FWHM; through the workshop Manuscript ink filter the page reads heavier (the filter darkens
a stroke's soft edge).  Here the pen is scaled per hand until the line comparison's ink-area ratio (font row /
manuscript line, fq12_lines.line_measure / font_row: pixels darker than the manuscript line's Otsu level inside the
line's x-height core band, both through the filter, the font laid as ink with the photograph's blur) reaches the
target band.

  lines      per hand the LINES lines with the highest clean share among lines with >= 25 located glyphs on a page
             with an image; ranked, then split alternately into a calibration half and a held-out half (the unified
             family: the union of the hands' lines, the same split).
  curve      the v5 family font is set on each line (hb-view, GSUB as in the workshop) and laid as ink with the page's own
             photographic noise (the paper's grey-level spread; without it the positive control read a line about 20%
             heavier than the same pen); a heavier pen is simulated by
             growing the set ink by (s - 1) x pen / 2 px (Euclidean distance on the binary ink, i.e. a round pen added
             around the strokes), then laid as ink, blurred, filtered and measured; s = 0.9 .. 3.0 in steps of 0.15.
  choice     s* = the scale where the median calibration-line ratio reaches TARGET (linear interpolation), capped
             at S_MAX; the held-out lines' ratio at s* is reported (fraction inside BAND).  The rebuilt v6 fonts are
             measured again on all lines by fq12 (the real check).
  control    positive control (argument 'caps'): a pseudo-manuscript line = the v5 font set at a known scale (1.5, 2.0)
             laid as ink with the line's own ink / paper colours, blur and photographic noise; the curve must recover the
             scale (recovered / true within 10%).
  loop cap   (argument 'caps') the largest scale at which none of the family's core looped letters (a d o q y g l ch)
             loses a loop; the scale used = min(calibrated, loop cap): as heavy as the page, never so heavy that the
             letters' loops fill in (the clots of v4).
-> results_fontqa/v6/pen_calibration.json, pen_calibration.png
"""
import collections
import os
import json
import pathlib
import sys

import numpy as np
import cv2

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fq_common as K  # noqa: E402
import fq12_lines as L  # noqa: E402
import fq11_v5glyphs as G5  # noqa: E402

OUT = K.OUT / "v6"
LINES = 8
SCALES = np.round(np.arange(0.9, 3.01, 0.15), 2)
TARGET = 0.925
BAND = (0.85, 1.0)
S_MAX = 3.0
UP = L.UP


def pick_lines():
    idx = K.image_index()
    lines = collections.defaultdict(list)
    for r in K.iter_glyph_instances():
        lines[r["line"]].append(r)
    by_hand = collections.defaultdict(list)
    for l, rs in lines.items():
        if len(rs) < 25 or rs[0]["page"] not in idx:
            continue
        by_hand[str(rs[0]["hand"])].append((sum(r["clean"] for r in rs) / len(rs), l))
    out = {}
    for h in "12345":
        ranked = [l for _, l in sorted(by_hand[h], reverse=True)[:LINES]]
        out[h] = dict(cal=ranked[0::2], held=ranked[1::2])
    return out, lines


def curve_for(fam, st, scales=None):
    """ratios (font core-band ink / manuscript core-band ink) for the family's v5 font on one line, pen grown to each
    scale; also the arrays needed for the control."""
    scales = SCALES if scales is None else scales
    ttf = K.OUT / "fonts_v5" / fam / f"{fam}.ttf"
    px = int(round(UP * st["xh"] / 0.4))
    cov = L.shaped(ttf, st["text"], px)
    b = cov >= 0.5
    dt_bg = cv2.distanceTransform((~b).astype(np.uint8), cv2.DIST_L2, 5)
    pen_px = G5.nib_for(fam)["w"] * px / 1000.0
    base = L.baseline_row(ttf, px)
    out = []
    for s in scales:
        m = (dt_bg <= (s - 1) * pen_px / 2) if s > 1 else b
        _, a = L.font_row(m.astype(np.float32), st, base, noise=st["noise"], seed=7)
        out.append(a / max(st["area_core"], 1.0))
    return np.array(out), (b, dt_bg, pen_px, base)


CACHE = K.WORK / "v6_calibration"          # one JSON per line (restartable; not in git)


def line_job(args):
    l, fams, sigma = args
    cv2.setNumThreads(1)
    cf = CACHE / (l.replace(":", "_") + ".json")
    if cf.exists():
        return l, json.loads(cf.read_text())
    _, lines = pick_lines_cached()
    st = L.line_measure(lines[l], sigma)
    st.pop("crop"), st.pop("raw")
    res = {}
    for fam in fams:
        r, (b, dt_bg, pen_px, base) = curve_for(fam, st)
        res[fam] = r.tolist()
        if False:                                    # the control runs in control_and_caps (argument 'caps')
            ctl = {}
            for s0 in (1.5, 2.0):
                m0 = dt_bg <= (s0 - 1) * pen_px / 2
                _, a0 = L.font_row(m0.astype(np.float32), st, base, noise=st["noise"], seed=int(s0 * 10))
                st0 = dict(st, area_core=a0)
                rr, _ = curve_for(fam, st0)
                rec = solve(SCALES, rr, 1.0)
                ctl[str(s0)] = dict(line=l, recovered=round(rec, 3), rel_error=round(abs(rec - s0) / s0, 3),
                                    ok=bool(abs(rec - s0) / s0 <= 0.10))
            res["_control"] = ctl
    print(l, {f: np.round(np.array(v)[[1, 5, 10]], 3).tolist() for f, v in res.items() if not f.startswith("_")}, flush=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    cf.write_text(json.dumps(dict(res, _scales=SCALES.tolist())))
    return l, {k: v for k, v in res.items()}


_PL = {}


def pick_lines_cached():
    if not _PL:
        _PL["v"] = pick_lines()
    return _PL["v"]


CONTROL_LINE = {}


def solve(scales, ratios, target):
    if ratios[-1] < target:
        return float(S_MAX)
    if ratios[0] >= target:
        return float(scales[0])
    return float(np.interp(target, ratios, scales))


def main():
    import multiprocessing as mp
    OUT.mkdir(parents=True, exist_ok=True)
    sigma = json.loads((K.OUT / "v5" / "pen_controls.json").read_text())["photo_psf"]["sigma_px"]
    picks, lines = pick_lines_cached()
    sets = {}
    for fam in G5.FAMILIES:
        hand = fam.split("Hand")[-1] if "Hand" in fam else None
        cal = picks[hand]["cal"] if hand else sum((picks[h]["cal"] for h in "12345"), [])
        held = picks[hand]["held"] if hand else sum((picks[h]["held"] for h in "12345"), [])
        sets[fam] = (cal, held)
    CONTROL_LINE["line"] = sets[G5.FAMILIES[0]][1][0]
    need = {}
    for fam, (cal, held) in sets.items():
        for l in cal + held:
            need.setdefault(l, []).append(fam)
    jobs = sorted(((l, fams, sigma) for l, fams in need.items()), key=lambda j: lines[j[0]][0]["page"])
    curves = {fam: {} for fam in G5.FAMILIES}
    control = {}
    with mp.Pool(min(4, int(os.environ.get("FQ_WORKERS", 3)))) as pool:
        for l, res in pool.imap_unordered(line_job, jobs):
            for fam, v in res.items():
                if fam == "_scales":
                    continue
                if fam == "_control":
                    control = v
                else:
                    curves[fam][l] = np.array(v)
    res = dict(target=TARGET, band=BAND, scales=SCALES.tolist(), measure="x-height core band (fq12_lines.line_measure)",
               families={}, control=control)
    plot = {}
    for fam, (cal, held) in sets.items():
        C = np.array([curves[fam][l] for l in cal])
        med = np.median(C, 0)
        s_star = solve(SCALES, med, TARGET)
        held_at = {l: round(float(np.interp(s_star, SCALES, curves[fam][l])), 3) for l in held}
        inside = sum(BAND[0] <= v <= BAND[1] for v in held_at.values())
        nib = G5.nib_for(fam)
        res["families"][fam] = dict(cal_lines=cal, held_lines=held, scale=round(s_star, 3), pen_v5_xh=round(nib["w"] / 400, 4),
                                    pen_v6_xh=round(nib["w"] * s_star / 400, 4),
                                    cal_median_at_scale=round(float(np.interp(s_star, SCALES, med)), 3),
                                    held_out_at_scale=held_at, held_inside_band=f"{inside}/{len(held)}", capped=bool(s_star >= S_MAX),
                                    curves={l: np.round(v, 4).tolist() for l, v in curves[fam].items()})
        plot[fam] = (curves[fam], cal, held, s_star)
        print("==", fam, "scale", round(s_star, 3), "pen", round(nib["w"] * s_star / 400, 3), "held in band", f"{inside}/{len(held)}", flush=True)
    K.dump(OUT / "pen_calibration.json", res)
    draw(plot, res)


CORE_LOOPS = ("a", "d", "o", "q", "y", "g", "l", "lig_ch")


def loop_cap(fam, scales=(1.2, 1.4, 1.6, 1.8, 2.0, 2.2, 2.4, 2.6, 2.8, 3.0)):
    """the largest pen scale at which none of the family's core looped letters (CORE_LOOPS) loses a loop (counted as
    enclosed background regions of the drawn glyph, v5 strokes, this family's nib scaled)."""
    from stroketrace.glyphtrace import loop_holes
    gj = json.loads((G5.OUT / "glyphs" / f"{fam}.json").read_text())["glyphs"]
    nib = G5.nib_for(fam)

    def n_holes(st, sc):
        nb = dict(nib, w=nib["w"] * sc, w_thin=nib["w_thin"] * sc, w_thick=nib["w_thick"] * sc)
        m, _ = G5.draw_fu(st, nb)
        n, _ = cv2.connectedComponents(loop_holes(m, min_area=4.0).astype(np.uint8), connectivity=4)
        return n - 1
    st = {n: [dict(pts=np.asarray(x["pts"], float)) for x in gj[n]["strokes"]] for n in CORE_LOOPS if n in gj and gj[n].get("strokes")}
    base = {n: n_holes(v, 1.0) for n, v in st.items()}
    cap, lost = 1.0, []
    for sc in scales:
        lost = [n for n, v in st.items() if n_holes(v, sc) < base[n]]
        if lost:
            break
        cap = sc
    return cap, lost


def control_and_caps():
    """the positive control (on the unified family's first held-out line) and the loop caps, added to the json."""
    res = json.loads((OUT / "pen_calibration.json").read_text())
    sigma = json.loads((K.OUT / "v5" / "pen_controls.json").read_text())["photo_psf"]["sigma_px"]
    _, lines = pick_lines_cached()
    fam = G5.FAMILIES[0]
    l = res["families"][fam]["held_lines"][0]
    st = L.line_measure(lines[l], sigma)
    _, (b, dt_bg, pen_px, base) = curve_for(fam, st, scales=[1.0])
    ctl = {}
    for s0 in (1.5, 2.0):
        m0 = dt_bg <= (s0 - 1) * pen_px / 2
        _, a0 = L.font_row(m0.astype(np.float32), st, base, noise=st["noise"], seed=int(s0 * 10))
        rr, _ = curve_for(fam, dict(st, area_core=a0))
        rec = solve(SCALES, rr, 1.0)
        ctl[str(s0)] = dict(line=l, recovered=round(rec, 3), rel_error=round(abs(rec - s0) / s0, 3), ok=bool(abs(rec - s0) / s0 <= 0.10))
        print("control", s0, ctl[str(s0)], flush=True)
    res["control"] = ctl
    for f in G5.FAMILIES:
        cap, lost = loop_cap(f)
        fr = res["families"][f]
        fr.update(loop_cap=cap, loop_cap_first_lost=lost, scale_used=round(min(fr["scale"], cap), 3),
                  pen_used_xh=round(fr["pen_v5_xh"] * min(fr["scale"], cap), 4))
        fr["held_out_at_scale_used"] = {k: round(float(np.interp(fr["scale_used"], SCALES, fr["curves"][k])), 3) for k in fr["held_lines"]}
        fr["held_inside_band_at_scale_used"] = f"{sum(BAND[0] <= v <= BAND[1] for v in fr['held_out_at_scale_used'].values())}/{len(fr['held_lines'])}"
        print(f, "cal", fr["scale"], "loop cap", cap, lost, "used", fr["scale_used"], flush=True)
    K.dump(OUT / "pen_calibration.json", res)
    plot = {f: ({k: np.array(v) for k, v in r["curves"].items()}, r["cal_lines"], r["held_lines"], r["scale_used"])
            for f, r in res["families"].items()}
    draw(plot, res)


def draw(plot, res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 3, figsize=(15, 8.5), sharex=True, sharey=True)
    for ax, (fam, (curves, cal, held, s_star)) in zip(axes.ravel(), plot.items()):
        ax.axhspan(*BAND, color="#d8ecd8", zorder=0)
        for l in cal:
            ax.plot(SCALES, curves[l], color="#4a6fa5", lw=1, alpha=0.7)
        for l in held:
            ax.plot(SCALES, curves[l], color="#c0603a", lw=1, ls="--", alpha=0.8)
        ax.plot(SCALES, np.median([curves[l] for l in cal], 0), color="#1d3557", lw=2.5)
        f = res["families"][fam]
        ax.axvline(f["scale"], color="black", lw=1, ls=":")
        if "loop_cap" in f:
            ax.axvline(f["loop_cap"], color="#b22222", lw=1, ls="--")
            ax.axvline(f["scale_used"], color="black", lw=1.5)
            ax.set_title(f"{fam}\ncalibrated x{f['scale']:.2f}, loop cap x{f['loop_cap']:.2f}, used x{f['scale_used']:.2f} = pen "
                         f"{f['pen_used_xh']:.3f} x-height; held-out in band {f['held_inside_band_at_scale_used']}", fontsize=8)
        else:
            ax.set_title(f"{fam}\npen {f['pen_v5_xh']:.3f} -> {f['pen_v6_xh']:.3f} x-height (x{s_star:.2f}); held-out in band "
                         f"{f['held_inside_band']}", fontsize=9)
        ax.grid(alpha=0.3)
    for ax in axes[-1]:
        ax.set_xlabel("pen scale (x v5 FWHM pen)")
    for ax in axes[:, 0]:
        ax.set_ylabel("ink area, font line / manuscript line")
    fig.suptitle("Pen calibration through the Manuscript ink filter: blue = calibration lines (thick = median), orange dashed = "
                 "held-out lines, green band = target; dotted = calibrated scale, red dashed = loop cap, solid = scale used", fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / "pen_calibration.png", dpi=110)


if __name__ == "__main__":
    if sys.argv[1:] == ["caps"]:
        control_and_caps()
    else:
        main()
        control_and_caps()
