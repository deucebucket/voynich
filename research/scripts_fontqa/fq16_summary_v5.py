#!/usr/bin/env python3
"""Font v5 step 6: the v5 tables (results_fontqa/v5/summary.md, summary.json).

Per family:
  complete    held-out (test half by page) PASS of the glyphs with enough clean instances to score: coverage >= 0.98,
              no missing segment, no gap (unclosed loop / broken join), spurious <= 5%, centreline shape agrees;
              the same rule applied to the untouched v3 and v4 outlines for comparison;
  beautiful   the beauty gates (fq11 BEAUTY): pen width ratio, width CV, blob area, curvature wiggles, knots per
              x-height, loops kept; for v3 / v4 outlines only the width and blob gates can be measured (they have no
              centrelines);
  provisional glyphs with too few clean instances (EYE): drawn from the v4 shape, beauty-checked, waiting for instance
              verification (results_fontqa/v5/verify_queue);
  rhythm      ink bottom of the glyphs that sit on the baseline (a c e i n o r s lig_ch) and ink top of the x-height
              glyphs (a c e o lig_ch) in the built fonts, v3 / v4 / v5: median and range (font units; x-height 400).
"""
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fq_common as K  # noqa: E402
import fq11_v5glyphs as G5  # noqa: E402

BASE_G = ["a", "c", "e", "i", "n", "o", "r", "s", "lig_ch"]
XH_G = ["a", "c", "e", "o", "lig_ch"]


def outline_beauty_ok(b):
    if not b or b.get("width_ratio") is None:
        return False
    lo, hi = G5.BEAUTY["width_ratio"]
    return lo <= b["width_ratio"] <= hi and b["blob_area"] <= G5.BEAUTY["blob_area"] and (b["width_cv"] or 0) <= G5.BEAUTY["width_cv"]


def main():
    V = G5.VERSION
    rep = json.loads((K.OUT / f"fonts_v{V}" / "build_report.json").read_text())
    out = {}
    lines = ["# Font v5 summary", "",
             "Complete = held-out PASS against the glyph's own manuscript instances (scored glyphs only). Beautiful = all beauty gates. "
             "v3 / v4 are scored with the same rules (v3 / v4 beauty: width and blob gates only, the outlines have no centrelines).", "",
             "| family | pen (x-height) | nib | scored glyphs | v3 complete | v4 complete | v5 complete | v5 beautiful | v5 complete and beautiful | "
             "v3 width+blob ok | v4 width+blob ok | v5 width+blob ok | provisional (EYE) | provisional beautiful | v4 kept (self-fidelity) |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    detail = []
    for fam in G5.FAMILIES:
        gj = json.loads((G5.GLYPHS / f"{fam}.json").read_text())
        g = gj["glyphs"]
        br = rep["families"][fam]["glyphs"]
        nib = gj["nib"]
        scored = [n for n, x in g.items() if x.get("status") == "ok" and not x.get("eye")]
        eye = [n for n, x in g.items() if x.get("status") == "ok" and x.get("eye")]
        used = lambda n: br.get(n, {}).get("used")  # noqa: E731
        c5 = [n for n in scored if used(n) and (g[n].get("test") or {}).get("grade") == "PASS"]
        b5 = [n for n in scored if used(n) and g[n]["beauty"]["ok"]]
        cb5 = [n for n in c5 if n in b5]
        c3 = [n for n in scored if (g[n].get("outline_scores", {}).get("v3") or {}).get("grade") == "PASS"]
        c4 = [n for n in scored if (g[n].get("outline_scores", {}).get("v4") or {}).get("grade") == "PASS"]
        allg = [n for n, x in g.items() if x.get("status") == "ok"]
        wb3 = sum(outline_beauty_ok(g[n].get("v3_beauty")) for n in allg)
        wb4 = sum(outline_beauty_ok(g[n].get("v4_beauty")) for n in allg)
        wb5 = sum(1 for n in allg if used(n) and not ({"width_ratio", "width_cv", "blob"} & set(g[n]["beauty"]["fails"])))
        eb = [n for n in eye if used(n) and g[n]["beauty"]["ok"]]
        kept = [n for n, x in br.items() if not x.get("used") and str(x.get("decision", "")).startswith("eye")]
        # rhythm (built fonts)
        from fontTools.ttLib import TTFont
        rhythm = {}
        for tag, path in (("v3", K.BASE / "results95/font_v3/fonts" / fam / f"{fam}.ttf"), ("v4", K.OUT / "fonts_v4" / fam / f"{fam}.ttf"),
                          ("v5", K.OUT / "fonts_v5" / fam / f"{fam}.ttf")) + ((("v6", K.OUT / "fonts_v6" / fam / f"{fam}.ttf"),) if V == "6" else ()):
            gl = TTFont(str(path))["glyf"]
            for n in set(BASE_G + XH_G):
                gl[n].recalcBounds(gl)
            b = [gl[n].yMin for n in BASE_G]
            t = [gl[n].yMax for n in XH_G]
            rhythm[tag] = dict(bottom_median=float(np.median(b)), bottom_range=[min(b), max(b)],
                               xheight_top_median=float(np.median(t)), xheight_top_range=[min(t), max(t)])
        kept_fid = [n for n, x in br.items() if not x.get("used") and "self-fidelity" in str(x.get("decision", ""))]
        out[fam] = dict(nib=nib, scored=len(scored), complete_v3=len(c3), complete_v4=len(c4), complete_v5=len(c5), beautiful_v5=len(b5),
                        complete_and_beautiful_v5=len(cb5), width_blob_ok=dict(v3=wb3, v4=wb4, v5=wb5, of=len(allg)),
                        provisional=len(eye), provisional_beautiful=len(eb), kept_v4_by_eye=kept, kept_v4_self_fidelity=kept_fid,
                        not_complete=[n for n in scored if n not in c5], not_beautiful=[n for n in allg if used(n) and not g[n]["beauty"]["ok"]],
                        rhythm_font_units=rhythm)
        lines.append(f"| {fam} | {nib['w'] / 400:.3f} (hand {nib['hand']}) | {nib['phi_deg']} deg, {nib['contrast']} | {len(scored)} | {len(c3)} | {len(c4)} | "
                     f"{len(c5)} | {len(b5)} | {len(cb5)} | {wb3}/{len(allg)} | {wb4}/{len(allg)} | {wb5}/{len(allg)} | {len(eye)} | {len(eb)} | {len(kept_fid)} |")
        detail += [f"## {fam}", "",
                   f"- not complete (held-out FIX): {', '.join(out[fam]['not_complete']) or 'none'}",
                   f"- not beautiful (a beauty gate fails): {', '.join(out[fam]['not_beautiful']) or 'none'}",
                   f"- v4 outline kept by eye: {', '.join(kept) or 'none'}",
                   f"- v4 outline kept (restroke drifts from the v4 shape, self-fidelity < 0.90): {', '.join(kept_fid) or 'none'}",
                   "- baseline / x-height (built fonts, font units): " + "; ".join(
                       f"{t} bottom {r['bottom_median']:.0f} [{r['bottom_range'][0]}, {r['bottom_range'][1]}], x-height top "
                       f"{r['xheight_top_median']:.0f} [{r['xheight_top_range'][0]}, {r['xheight_top_range'][1]}]" for t, r in rhythm.items()), ""]
    od = K.OUT / f"v{V}"
    if V != "5":
        lines[0] = (f"# Font v{V} summary (the v{V} strokes are the v5 strokes except the fq21 composites / retries, drawn with the "
                    "calibrated pens; held-out scores were computed on the strokes, not the pen)")
        lines[4] = lines[4].replace("v5 ", f"v{V} ")
    K.dump(od / "summary.json", out)
    (od / "summary.md").write_text("\n".join(lines + [""] + detail) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
