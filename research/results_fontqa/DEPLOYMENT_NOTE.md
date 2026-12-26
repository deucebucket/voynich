# Font v4: deployment note for the coordinator

Nothing in this round was deployed. The live workshop was only read (GET `/api/manuscripts/voynich/font/info`).

## What is live now

- Workshop font record `font`, version 32, file `106a76eb...160.ttf`.
- That file is byte-identical to `results95/font_v3/fonts/VoynichWorkshop/VoynichWorkshop_dashboard.ttf` (font v3, unified family, dashboard build).

## What replaces it

| Live / v3 file | v4 file |
|---|---|
| `results95/font_v3/fonts/VoynichWorkshop/VoynichWorkshop_dashboard.ttf` | `results_fontqa/fonts_v4/VoynichWorkshop/VoynichWorkshop_dashboard.ttf` |
| `results95/font_v3/fonts/VoynichWorkshop-HandN/VoynichWorkshop-HandN_dashboard.ttf` | `results_fontqa/fonts_v4/VoynichWorkshop-HandN/VoynichWorkshop-HandN_dashboard.ttf` |
| `results114/fonts/VoynichWorkshopAlphabet-*.ttf` | `results_fontqa/fonts_v4/alphabets/VoynichWorkshopAlphabet-*.ttf` |

Every v4 file also has a `.woff2` next to it. Glyph names, code points, GSUB (ligatures, stylistic sets), GPOS kerning and vertical metrics are the same as v3. Only the outlines of the glyphs listed in `results_fontqa/fonts_v4/build_report.json` (`used: true`) changed. Family names are unchanged, so a client that selects by family name picks up v4 without a code change. The version string is `Version 4.000`.

## Suggested steps (not done here)

1. Upload `VoynichWorkshop_dashboard.ttf` (v4) as the next `font` version with the workshop's usual font publish step, the same way v32 was published. Do the same for the hand variants if the workshop serves them.
2. Check the Rate glyphs / Symbol Lab screens. Their per-glyph SVGs still come from `results95/font_v3/glyphs/`. They show v3 shapes until someone exports v4 SVGs; this round did not export any.
3. Keep v3 published as a fallback. v4 changes 9 to 15 glyph outlines per family (see the build report).

## Open items for the coordinator

- Blank slots `u`, `z` and `@211`-`@214` are still the numbered placeholder boxes. Fill them through the dashboard font voting system (#506), not by a side channel. Reasons per slot: CHANGELOG entry "font QA and font v4" and `results_fontqa/summary.md`.
- About 98 glyphs per family (the rare `@` codes and a few rare letters) have fewer than 6 clean located instances. They are graded EYE, and the metric cannot certify them.
