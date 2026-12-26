# data116: glyph segments from the ink (round 116)

Made by `scripts116/1165_segment.py` (segmentation, frozen weights from `results116/frozen.json`) and `scripts116/1169_reconcile.py` (alignment to the transcriptions, done afterwards). The preregistration is `scripts116/PREREG116_INK_SEGMENTATION.md`, and the report is `scripts116/REPORT116_INK_SEGMENTATION.md`.

This is geometry only. Nothing here is a reading. Segment types come from font v3 template matching, and their by-eye accuracy is low (see the report). Use the segment positions and treat the types as machine guesses.

Round 115's files (`data115/`) are not changed.

## Files

| File | Content |
|---|---|
| `ink_glyphs/ink_glyphs.jsonl.gz` | One record per mapped line: `{line, page, p, trace, segs: [...]}` (schema below) |
| `ink_reading/pages/<page>.json` | The text layer `ink116` ("Ink segmentation (machine, unconfirmed)"), in round 115's page schema: `lines[{n, text, box, glyphs[{t, conf, box, zl, f}]}]`. Boxes are page fractions. `{"t": " "}` marks an ink gap of at least 0.2 p. |
| `atlas/index.json`, `atlas/inst/<key>.json` | Atlas instances from the segments, in round 115's schema (version `116.1`). See the column notes below. |
| `missed_symbols.json` | "Possibly missed symbols": segments that no ZL, RF1b or v101 unit aligns to, with confidence ≥ 0.5 and width ≤ 1.2 p. These are candidates, not corrections. Their by-eye precision is in `results116/missed_eval.json`. |

**Atlas columns in round 116.** In `inst/<key>.json`:
- `hyg` and `out` are null;
- `cl` is 1 when conf ≥ 0.7, which is not a cleanliness verdict;
- `wi` is the aligned ZL word index;
- `word` is the aligned ZL word.

## Segment schema (`segs[]`)

| Field | Meaning |
|---|---|
| `k` | Index along the line, left to right |
| `x0`, `x1` | Ink-trimmed x extent in the line-map frame (round 17 deskew; `theta`/`ty` per page in `data112/lines108.json`) |
| `t` | Type: best font v3 template, with variants folded (`f_flatbar` → `f`, `lig_ch` → `ch`, `at165` → `@165`) |
| `top3` | The three best template types |
| `conf` | `ptype` × √(left cut confidence × right cut confidence) |
| `ptype` | Softmax (β = 12) of the template correlation over types |
| `cut` | Confidence of the left and right cuts (sigmoid of the negative cut cost; 1 at a line end) |
| `poly` | Convex hull of the segment's own ink, in page pixels (at most 24 points) |
| `zl`, `rf`, `v101` | The unit each transcription aligns to this segment, from three independent monotone DP alignments; `-` = none |
| `zl_word` | The aligned ZL word |
