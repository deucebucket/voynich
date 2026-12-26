# data112: glyph-instance hygiene table (round 112)

Made by `scripts112/1120_align.py` → `1121_metrics.py` → `1122_classify.py`. The preregistration is `scripts112/PREREG112_GLYPH_HYGIENE.md`, and the report is `scripts112/REPORT112_GLYPH_HYGIENE.md`.

This is geometry only. Nothing here is a reading.

## Files

| File | Content |
|---|---|
| `glyph_instances.jsonl.gz` | One JSON object per ZL glyph unit on every mapped line (schema below) |
| `clean_pool.json` | `pool[eva][hand]` = the clean instances (id, page, line, box_frame, box_page, conf), best first |
| `r22_crosswalk.json` | For the font: every round-22 aligned record matched to the best-overlapping round-112 instance on the same line (`records: [{page, line, box, unit, id, iou, primary, clean}]`). Use a crop only if `clean` and `iou >= 0.3`. |
| `pages/<page>.json` | The workshop body for `PUT /api/manuscripts/voynich/glyph-instances/<page>` (page fractions) |
| `lines108.json` | Input: copy of round 108's `results108/lines108.json` @ 8da036dd (5,745 lines on the corrected line map) |

## Instance schema

| Field | Meaning |
|---|---|
| `id` | `<page>.<line>.<k>` (for example `f43v.10.17`) |
| `page` | Page id |
| `line` | ZL line, as `f43v:10` |
| `k` | 0-based index along the line's ZL label in round 46's unit alphabet. Word spaces count. `ch sh cth ckh cph cfh` are one unit, `qo` is `q` + `o`. |
| `eva` | EVA unit: `ch`, `@165`, `?` |
| `word` | ZL word |
| `word_index`, `word_pos` | Position of the word in the line, and of the unit in the word |
| `hand`, `section`, `currier` | From the ZL-derived `data/eva_words.jsonl` |
| `trace` | `v2` or `v1`: which stroketrace run gave the ink |
| `box_frame` | Glyph window `[x0, y0, x1, y1]` in the line-map frame. This is the round-17 deskewed darkness frame, with per-page `theta`/`ty` in `data96v2/line_zl`. On pages with a round-17 cache it is the same frame as the round-22 boxes. |
| `box_page` | The same window in page pixels (axis-aligned) |
| `box_frac` | The same window as page fractions |
| `hull_page` | Own-ink convex hull in page pixels, at most 24 points |
| `strokes` | Ids of the stroketrace strokes that hold the own ink (the page file of the named `trace`) |
| `post` | CTC posterior of the unit at its aligned frames |
| `primary` | One of CLEAN, INTRUSION, MERGED, FRAGMENT, DRAWING, SPLIT, DAMAGED, AMBIGUOUS. Priority: AMBIGUOUS > INTRUSION > DRAWING > SPLIT > DAMAGED > FRAGMENT > MERGED > CLEAN. |
| `labels` | `{CLASS: confidence}`, every label set |
| `conf` | Confidence of the primary label |
| `clean` | True only when no label is set |
| `clean_conf` | Product of (1 − c) over the labels |
| `metrics` | The raw measurements behind the labels, in pitches |
