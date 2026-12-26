> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration: does [Hudd mark] + [rotated EVA d] reproduce @165? (exploratory, issues #181, #183)

Written 2026-11-21, before any composite score was computed. Committed on branch `exp/165-composite` before the run script exists.

## Status: exploratory

the project owner chose the pair (Hudd 93 + the Voynich 8) **by eye, after looking at both**. Whatever the numbers, this can only say whether the composite is closer than chance under one fixed shape metric; it cannot confirm the idea. Every output file carries `"exploratory": true`.

## The hypothesis (the project owner)

[project hypothesis, see Research Questions in the ledger]

So: under a trade-book hypothesis, @165 (f54r line 11, single example) could be a merchant mark (Hudd 93, a B with a feathered arrow) merged with the Voynich 8 (EVA `d`) turned at an angle. See `PROVENANCE_165.md`.

## Inputs (fixed)

- **Target:** corrected @165, `results30/v2/glyphs/at165.svg` (foreign tail from line 10 removed, PR #358), rendered as in `tools/glyphs/pair_hudd.py` for v2 glyphs (`svg_mask(..., 1000)`).
- **Marks:** the 488 Hudd marks, `data31/merchant_marks/marks/*.svg`, `svg_mask(..., 300)` as round 45.
- **The 8:** v2 `d` master, `results30/v2/glyphs/d.svg` (registered median of 50 of 300 crops), rendered at 1000.
- **Metric:** round-45 combined shape + structure distance D (`scripts45/451_shape_test.py`: Hu moments + symmetric skeleton chamfer + 6-part structure descriptor), with the same calibration constants as `pair_hudd.py` (v1 glyphs x Latin/Greek letters). Two modes as `pair_hudd.py`: **clean** and **fast-hand** (`fasthand()`: 4x upsample, closing, Zhang-Suen skeleton, spurs < 8% of height pruned, one pen width), applied to composite and target alike.

## Composite search (fixed)

For a mark M (cropped to its ink box, longest side L):

- `d` cropped to its ink box, scaled so that its **unrotated** longest side is s x L, s in {0.50, 0.75, 1.00, 1.25, 1.50};
- rotated by theta in {0, 5, ..., 355} degrees about its box centre;
- its box centre placed at M's box centre + (dx, dy) x L, dx, dy in {-0.75, -0.50, -0.25, 0, 0.25, 0.50, 0.75} (7 x 7);
- composite = pixel union; then the whole composite in the 8 round-45 orientations (4 rotations x mirror).

That is 72 x 5 x 49 x 8 = 141,120 composites per mark. Scoring is two-stage, the same for every mark, letter, glyph and target:

1. **Proxy (all 141,120):** the round-45 chamfer term computed from component skeletons (M's skeleton points united with the transformed `d` skeleton points, in the composite's own 48-grid normalisation, against the target's skeleton and distance map). Vectorised; no raster per composite.
2. **Exact:** the 20 best proxy composites per mark are rasterised (pixel union, oriented) and scored with the full round-45 D, clean and fast-hand separately. A mark's composite score = minimum exact D over its 20 candidates (per mode).

If the run time makes this grid impossible on 2 CPU threads, any change is recorded as a deviation before results are read.

## Statistics

- **Primary:** Hudd 93's composite score and its **rank among the 488 marks** (clean and fast-hand). Reference: the single-mark ranks already published (29 clean, 115 fast-hand).
- **Null (a), letters instead of marks:** the same composite search with each of the 830 null-script letters (37 scripts, `null_pool()` as round 45) in place of the mark. `p_a` = (1 + number of letters whose composite score <= Hudd 93's) / (1 + 830). Also the distribution of the best score over marks vs over letters.
- **Null (b), another Voynich glyph instead of d:** 30 glyphs drawn at random (seed 20261121, without replacement) from the traced v2 glyphs (status good / fair / poor, not alias, not derived `c`/`h`, not `d`, not `@165`, not `f57v_l_over_d`). For each glyph g the full 488-mark search with g in place of d. Reported: D(Hudd 93 + g) and Hudd 93's rank with g; `p_b` = (1 + number of g with D(93+g) <= D(93+d)) / (1 + 30); mean, sd, z, ratio; and the best score over all marks with g vs with d.
- **Null (c), is @165 special?** The same search (marks + d) against the other single-example traced v2 glyphs (`source_crops.n_crops == 1`, not alias): @131, @136, @137, @145, @147, @153, @154, @155, @156, @161, @163, @166, @174, @181, @185, @186, @188, @189, @200, @203, @204, @244 (22 targets). Reported per target: best composite score over 488 marks, best single-mark score (round-45, 8 orientations, no d), the gain (single - composite), and Hudd 93's composite rank. @165's position among the 23 targets on best composite score, on gain, and on Hudd 93's rank (mean, sd, z of the 22 others).
- **Positive control:** 30 plants (seeds 1..30): a random Hudd mark + `d` with continuous (off-grid) parameters (theta uniform 0-360, s uniform 0.5-1.5, dx, dy uniform -0.75..0.75), a random orientation of 8, then a mild affine warp of the whole raster (scale 0.92, shear +-0.1, as the `pair_hudd.py` positive control). The search runs with the plant as target. **Pass: the planted mark is in the top 5 of 488 in >= 24 of 30 plants (80%)**, per mode. A mode whose control fails is reported as uninformative.

## Reading rule (fixed now)

The composite is "closer than chance (exploratory)" only if, in **both** modes: the positive control passes; Hudd 93 ranks in the top 5% of marks (rank <= 24); `p_a` < 0.05; and `p_b` < 0.05. Null (c) is reported as context: if Hudd 93 + d reaches a similar rank for most other single-example glyphs, or @165 is not better reproduced than the others, the result is called non-specific. Anything else: "not closer than chance". No meaning is assigned to @165 either way.

## Outputs

`tools/glyphs/composite_165.py`; `results30/canon/composite_165/` (`composite_165.json`, per-search tables, `best_93_d_vs_165.png`: the best Hudd 93 + d composite in each mode next to @165, plus the best composite of any mark).

## Implementation notes (added 2026-11-22, after timing tests on planted composites only, before any search against @165 or any null was run)

- **Pen:** the added glyph is drawn with the base's pen: its skeleton is transformed (rotation, scale, offset) and dilated to the base's median stroke width. A plain raster scale of `d` would also scale its stroke (a 1.5x `d` drawn 1.5x as thick, a filled blob next to a thin mark), which is not what "merging" two signs into one drawing means. The proxy uses skeletons and is not affected.
- **Proxy sampling:** for the proxy only, skeleton points are subsampled evenly to at most 64 (target), 64 (base) and 32 (added glyph) points, weighted so that each component still counts by stroke length; distance maps use all points. Exact scoring is unchanged.
- **Raster:** the exact composite is drawn at 120 px per unit of the base's longest side, then normalised to the 48 grid by the round-45 `Shape`.
- Timing on 2 processes: about 0.7 s per base, about 3 min per 488-mark search, about 4 h for the 84 searches. The preregistered grid and top-20 are kept.

## Amendment 1 (2026-11-22, independent review 3, PR #379): every trace, and "is @165 special" as a pass condition

**Disclosure:** written while the run was going. At that point the primary result for the head + stem trace (Hudd 93 + d: rank 33 of 488 clean) and the first 8 positive-control plants (2 of 8 in the top 5, both modes) had been seen. Nothing else had been read: no fast-hand primary, no null.

1. **Every @165 trace.** The same composite search (marks + d, same grid, same two stages) is also run on the two other traces from `tools/glyphs/pair_hudd.py::at165_masks()`: **head + stem + foot** (the stem's landing on the `o` of line 12) and, for reference only, the **old trace with the partly erased diagonal** (`without_diagonal`, which gave the earlier single-mark rank 3; it contains part of the foreign stroke). The head + stem trace is the v2 svg (the primary above). For each trace: Hudd 93's composite rank (clean and fast-hand), null (a) `p_a`, and the null (c) positions. Null (b) (30 glyph searches) is run for head + stem only, for run-time reasons.
2. **@165 must be special (new pass condition, both modes, per trace):** among the 23 single-example targets (that trace + the 22 others of null c), the trace is at position <= 2 on best composite D (lower is better), **and** Hudd 93's composite rank for that trace is better than for at least 20 of the 22 others (position <= 3 of 23). The reading rule becomes: closer than chance (exploratory) only if the earlier four conditions **and** this one hold in both modes. For the reference trace (partial diagonal) the result is reported but cannot pass, because it contains foreign ink.
3. **The plain alternative (reported, not tested here):** v101 gives @165 the same code as the final glyph of `dam` on the same line, and @165 ends an ordinary word (`cho` + @165). Whether @165 is a variant of an ordinary final glyph is issue #376 (review 3, proposal 7). The write-up states this next to the result.

## Deviation 1 (2026-11-22): positive control stopped at 15 plants

The machine was shared (load average about 36 on 16 cores from other jobs) and one search took 9-11 minutes instead of 3-5. After 15 plants, 6 were in the top 5 in clean and 5 in fast-hand (the stop was decided on a hand count of 4 and 4 from the log; the final table gives 6 and 5, and the conclusion is the same: at most 21 and 20 of 30), so the gate (>= 24 of 30) could no longer be met in either mode, even if all 15 remaining plants were hits. The control was stopped there (`PC_N=15`) and is recorded as **failed in both modes**. By the reading rule above, the composite test is therefore **uninformative**. Null (a), (b), (c) and amendment 1 still run as preregistered and are reported as descriptive context only.

## Deviation 2 (2026-11-22): null (b) searched for Hudd 93 only

With the machine at load average 65-70 (other jobs), a 488-mark search took about 20 minutes, so 30 glyph searches would have taken about 10 hours. The preregistered statistic `p_b` needs only D(Hudd 93 + g), so each of the 30 glyphs is searched with Hudd 93 as the only base (same grid, same two stages). Hudd 93's rank with g, and the best of any mark with g, are **not** computed. One full search (g = `a`) had finished before the change; it is kept in `work/` but not used. Order of the remaining work: null (b), the amendment-1 traces, then null (c).
