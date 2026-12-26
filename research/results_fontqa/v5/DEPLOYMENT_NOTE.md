# Font v5: deployment note for the coordinator

Nothing in this round was deployed. The live workshop was not contacted (no read, no write); the verification queue
was written to disk only.

## What replaces what

| Live / v4 file | v5 file |
|---|---|
| `results95/font_v3/fonts/VoynichWorkshop/VoynichWorkshop_dashboard.ttf` (live font record v32) | `results_fontqa/fonts_v5/VoynichWorkshop/VoynichWorkshop_dashboard.ttf` |
| `results_fontqa/fonts_v4/VoynichWorkshop-HandN/VoynichWorkshop-HandN_dashboard.ttf` | `results_fontqa/fonts_v5/VoynichWorkshop-HandN/VoynichWorkshop-HandN_dashboard.ttf` |
| `results_fontqa/fonts_v4/alphabets/VoynichWorkshopAlphabet-*.ttf` | `results_fontqa/fonts_v5/alphabets/VoynichWorkshopAlphabet-*.ttf` |

Every v5 file has a `.woff2` next to it. Glyph names, code points, GSUB (ligatures, stylistic sets), GPOS kerning and
vertical metrics are the same as v3 / v4. Advance widths are unchanged (the strokes keep their horizontal centre), so
text set in v5 has the same line length as v4; each glyph's ink bottom and top follow the v3 glyph (the page-measured
baseline and x-height). Only outlines changed; the per-glyph decision is in
`results_fontqa/fonts_v5/build_report.json`. Family names are unchanged; the version string is `Version 5.000`.

v5 is lighter than v3 / v4 on purpose: the stroke width is the scribes' pen measured from the manuscript
(`results_fontqa/v5/pen.json`, about 0.13-0.21 x-height by hand), where v3 / v4 drew about 0.26 x-height.

## Suggested steps (not done here)

1. Look at the line comparison sheets first (`results_fontqa/v5/lines/lines_*.jpg`): manuscript line against v3, v4 and
   v5 through the Manuscript ink filter.
2. Upload `VoynichWorkshop_dashboard.ttf` (v5) as the next `font` version with the workshop's usual font publish
   step, the same way v32 was published; the hand variants likewise if the workshop serves them.
3. The Rate glyphs / Symbol Lab screens still draw per-glyph SVGs from `results95/font_v3/glyphs/`; they show v3
   shapes until v5 SVGs are exported (not done in this round).
4. The verification queue (`results_fontqa/v5/verify_queue/font_candidates_v5.json`) is in the vote-pack record
   format of `scripts95/955_vote_pack.py`. Publishing it is a separate, deliberate step (that script's `publish`
   stage with the workshop token); it was not run here. Owner verdicts go in the `verdict` column of
   `queue.csv` or come back as votes; a glyph is retraced only from instances confirmed there.
5. Keep v4 (and v3) published as fallbacks.

## Weight: read this before choosing v5 or v4

The v5 pen is the full width at half maximum of the ink across the stroke in the CLAHE 2.5 view. On the line
comparison sheets (the manuscript line and the same text in v3, v4 and v5, all through the Manuscript ink filter with
the photograph's blur) v5 reads lighter than the page, and v3 / v4 read lighter than the page too, on an
uncalibrated ink-area measure (`results_fontqa/v5/lines/lines.json`). The filter darkens the soft edge of a stroke;
the stroke's raw width at a quarter of its height is about 0.19 x-height (`pen_controls.json`, `photo_psf`). If the
owner wants the page look rather than the pen, the same strokes can be rebuilt with a heavier pen:
`FQ_PEN_SCALE=1.4 FQ_ASSEMBLE=1 python3 scripts_fontqa/fq11_v5glyphs.py` then `FQ_PEN_SCALE=1.4 python3
scripts_fontqa/fq13_build_v5.py` (about 0.19 x-height for the pooled pen); the strokes and choices do not change.

## Open items

- Provisional glyphs (too few clean instances to score; mostly rare @ codes): drawn from their v4 shape with the v5
  pen, listed as `provisional` in the build report, waiting for the verification queue.
- Blank slots u, z, w, @211-@214 are still the numbered placeholder boxes (no confirmed instance).
- Hand 4 uses the pooled pen (only 36 clean Hand 4 instances were measurable; below the 200 needed for a hand's own
  pen).
