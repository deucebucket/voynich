# Font v6: deployment note for the coordinator

Nothing was deployed and nothing was written to the live workshop (see "Verification queue" below for why).

## What replaces what

| Live / v5 file | v6 file |
|---|---|
| `results95/font_v3/fonts/VoynichWorkshop/VoynichWorkshop_dashboard.ttf` (live font record v32) | `results_fontqa/fonts_v6/VoynichWorkshop/VoynichWorkshop_dashboard.ttf` |
| `results_fontqa/fonts_v5/VoynichWorkshop-HandN/VoynichWorkshop-HandN_dashboard.ttf` | `results_fontqa/fonts_v6/VoynichWorkshop-HandN/VoynichWorkshop-HandN_dashboard.ttf` |
| `results_fontqa/fonts_v5/alphabets/VoynichWorkshopAlphabet-*.ttf` | `results_fontqa/fonts_v6/alphabets/VoynichWorkshopAlphabet-*.ttf` |

Every file has a `.woff2` next to it. Glyph names, code points, GSUB / GPOS, advance widths and vertical metrics are
unchanged from v3-v5; version string `Version 6.000`; per-glyph decisions and pen factors in
`results_fontqa/fonts_v6/build_report.json`.

## Weight (pen calibration, `results_fontqa/v6/pen_calibration.png`, `.json`)

The pen is scaled per family so a set line reads as heavy as the manuscript line through the Manuscript ink filter
(ink area in the line's x-height band, the font laid with the photograph's blur and noise). Calibration lines and
held-out lines are split per hand. The positive control (the v5 font set at a known heavier pen as a pseudo-manuscript)
recovers the pen within 0.3% (scale 1.5 -> 1.497, 2.0 -> 1.993). The scale is capped where the family's core looped
letters (a d o q y g l ch) start to fill in.

| family | v5 pen (x-height) | calibrated | loop cap | v6 pen | held-out lines in the 0.85-1.0 band |
|---|---|---|---|---|---|
| VoynichWorkshop | 0.170 | x1.23 | x2.00 | 0.208 | 4/18 |
| VoynichWorkshop-Hand1 | 0.130 | x2.70 | x1.80 | 0.234 | 2/4 |
| VoynichWorkshop-Hand2 | 0.166 | x1.67 | x1.80 | 0.277 | 2/4 |
| VoynichWorkshop-Hand3 | 0.205 | x0.90 | x1.60 | 0.184 | 2/4 |
| VoynichWorkshop-Hand4 | 0.170 | x0.90 | x2.00 | 0.153 | 0/2 |
| VoynichWorkshop-Hand5 | 0.168 | x1.28 | x1.60 | 0.215 | 1/4 |

Hand 3 and Hand 4 calibrate at the lowest scale tested (0.9): their pages read as heavy as or heavier than the manuscript
already at the v5 pen. Hand 1 is capped by its loops (calibrated x2.70; at that weight g and the gallows loops fill).
Only a minority of held-out lines land inside the 0.85-1.0 band: the manuscript's own line-to-line spread at one pen
(0.5-1.4 on the same measure) is wider than the band, so no single pen per hand can put most lines inside it.
Individual glyphs whose loops would fill at the family pen are drawn with the largest lighter pen that keeps them
open (`pen_factor` in the build report).

Line sheet ratios (`results_fontqa/v6/lines/lines_*.jpg`, the ratio is printed on every font row):

| family | line: v3 / v5 / v6 |
|---|---|
| VoynichWorkshop | f32r:3 v3 0.88 / v5 0.66 / v6 0.73; f55r:10 v3 0.84 / v5 0.63 / v6 0.69; f111r:54 v3 1.15 / v5 0.85 / v6 0.90; f69r:2 v3 1.36 / v5 0.96 / v6 1.10; f48r:8 v3 1.11 / v5 0.83 / v6 0.91 |
| VoynichWorkshop-Hand1 | f32r:3 v3 0.93 / v5 0.59 / v6 0.77; f2v:3 v3 0.89 / v5 0.57 / v6 0.74; f47r:1 v3 0.31 / v5 0.21 / v6 0.27 |
| VoynichWorkshop-Hand2 | f55r:10 v3 0.81 / v5 0.61 / v6 0.74; f39r:4 v3 1.21 / v5 0.89 / v6 1.14; f39r:6 v3 1.17 / v5 0.85 / v6 1.15 |
| VoynichWorkshop-Hand3 | f111r:54 v3 1.15 / v5 0.89 / v6 0.80; f94r:8 v3 0.78 / v5 0.58 / v6 0.55; f112r:6 v3 1.20 / v5 0.96 / v6 0.90 |
| VoynichWorkshop-Hand4 | f69r:2 v3 1.38 / v5 0.95 / v6 0.89; f69r:4 v3 1.16 / v5 0.81 / v6 0.75; f69r:3 v3 1.33 / v5 0.96 / v6 0.89 |
| VoynichWorkshop-Hand5 | f48r:8 v3 0.97 / v5 0.80 / v6 0.89; f48r:7 v3 0.81 / v5 0.66 / v6 0.73; f48r:6 v3 0.95 / v5 0.79 / v6 0.89 |

## Verification queue (not published: needs the owner or coordinator)

The coordinator asked for the 232-candidate queue to be published into the live workshop as a vote task. This pass
did not do that: the instructions for this font work said not to write to the live service, and a later agent message
cannot lift that. Everything is ready for a one-command, ADD-only publish:

- `python3 scripts_fontqa/fq22_publish_queue.py` (dry run, default): writes `results_fontqa/v6/queue_publish_dryrun.json`,
  188 records (141 candidate crops, 47 "needs location" cards for glyphs with transcription loci but no box), task
  "Font: confirm rare glyph instances", keys `v5verify:<glyph>:<rank>`.
- `python3 scripts_fontqa/fq22_publish_queue.py --publish`: for each record GET first, skip any key that already exists,
  PUT the new record (vote-pack route of `scripts95/955_vote_pack.py`, token `var/workshop-sync.token`), then GET every key
  back and log the count (`results_fontqa/v6/queue_publish_log.json`). Nothing is edited or deleted.
- Owner how-to: `results_fontqa/v6/VERIFY_HOWTO.md`.
- Retrace: `python3 scripts_fontqa/fq23_retrace_confirmed.py [--votes] [--rebuild]` retraces every glyph with >= 6
  confirmed instances (verdicts from `queue.csv` and, with `--votes`, the workshop votes, read-only) and rebuilds the
  fonts. Tested on simulated verdicts (`results_fontqa/v6/retrace_confirmed_dryrun.json`: 7 confirmed j instances ->
  retraced, no checkpoint written).

## Suggested steps (not done here)

1. Look at `results_fontqa/v6/lines/lines_*.jpg` (manuscript | v3 | v5 | v6) and the v3 | v5 | v6 sheets.
2. Publish the queue (above) if the owner agrees.
3. Upload `VoynichWorkshop_dashboard.ttf` (v6) as the next `font` version with the workshop's usual publish step.
4. Keep v5 and v4 as fallbacks.
