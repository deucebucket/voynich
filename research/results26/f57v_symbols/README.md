# f57v rare ring symbols: visual comparison (issue #181)

Descriptive only. Numbers are crop-and-skeleton distances; nothing here assigns a meaning to any symbol.

## What was done

- Source: `library/manuscripts/voynich/source/0114-f57v.jpg` (3028x3769), `0119-f66r.jpg`. Transcription: `ZL3b-n.txt` lines `<f57v.3>`, `<f57v.4>`, `<f57v.5>`, `<f66r.24>`, `<f66r.38>`.
- The rings were unwrapped to straight strips (polar remap around a fitted centre, centre (1726, 1463) px, found by maximising ring-line straightness). The strip has the outer edge up and reads left to right, so every crop is already deskewed and upright. `rotation_cw_deg` in `positions.json` is how far the glyph is tilted clockwise on the original page (angle + 90).
- Ring numbering matched against the page: ring 3 (`f57v.3`) is the symbols-only ring, ring 4 (`f57v.4`) the next text ring in, ring 5 (`f57v.5`) the innermost text+symbol ring. Which ring is "3" rests on the ring order in the transcription and the visible symbol sequence matching `o l d r v x k m f @169 v t r @170 @171 y c @172`.
- Ink segmentation by local-background subtraction, dashed ring lines removed per column, then hand-checked assignment of ink groups to sequence positions (tables in `scripts26/f57v_symbols_extract.py`). Fused neighbours were split by the lowest-ink column, with two hand-set cuts (R3 `@171|y`, R4 `d|r|v`).

Scripts: `scripts26/f57v_symbols_extract.py` (positions, crops), `scripts26/f57v_symbols_analyse.py` (sheets, consistency, decomposition, overlays). Rerun with `python3 scripts26/f57v_symbols_extract.py && python3 scripts26/f57v_symbols_analyse.py` (about 5 minutes; the decomposition dominates).

## Occurrences found

| symbol | f57v.3 ring | other places |
|---|---|---|
| all 18 sequence positions | 4 of 4 repeats each (72 crops) | |
| @169 | 4 (position 10) | f66r.24 (1, margin column, very small and blurred: 26x22 px) |
| @170 | 4 (position 14) | f57v.5 (1) |
| @171 | 4 (position 15) | f57v.5 (1) |
| @172 | 4 (position 18) | f57v.4 (1), f66r.38 (1) |

Findings to flag:

- The ring-3 sequence has **18** symbols, not 17 (`o l d r v x k m f @169 v t r @170 @171 y c @172`), so 18 x 4 = 72. `v` and `r` occur twice in the sequence (positions 5/11 and 4/13).
- Repeats 1-2 write `f` at position 9, repeats 3-4 write `p` in the transcription; they are treated as the same slot.
- The f57v.5 `@171` crop is 175x112 px against about 110x100 for the ring-3 `@171`; it is wider and flatter, and its left hook may be a separate stroke. It was located by position in the line (`...x.l.r.@171;,ar`), not by shape. The ring-5 `@170` is a zig-zag stroke plus a dot, like the ring-3 `@170` in repeats 3-4.
- Weak crops: ring-3 position 18/17 faint (`c` in repeats 1-3 is nearly invisible: 31x23, 18x28 and 120x86 px of mostly paper), `@170` in repeats 1-2, `v` in repeat 2 at position 11 (a cross-shaped stroke, not a ^), and the R4 `c`/`@172` that wrap past the strip seam.

## Pictures

- `sheet.png`: 18 rows x 4 repeats, split into two blocks side by side, plus a block of the other occurrences next to ring-3 repeats of the same symbol. Each crop is scaled to fit its cell (so relative size is lost; the pixel size is printed under each crop) with its own contrast stretch.
- `sheet_phone.png`: same content as one tall portrait column with large cells.
- `overlays.png`: top-3 decomposition candidates per rare symbol (red = target skeleton, blue/green = member skeletons).
- `positions.json`: for each crop `id`, ring line, repeat, sequence index, code, `strip_bbox` (unwrapped strip px), `page_bbox` (axis-aligned hull on the original page, full-res px), `page_center`, `angle_deg` around the ring centre and `rotation_cw_deg`. For f66r the glyphs are upright (rotation 0, page px).
- `crops.npz`: the gray and mask crops used.

## Consistency of the 4 repeats

Method: each crop's ink mask is thinned (Zhang-Suen) to a skeleton; two crops are compared with a symmetric mean nearest-skeleton distance in px (chamfer), after centroid alignment and a small shift search (+-10 px, step 2). No size normalisation, so the distance also reflects size differences. Baseline: the same distance between crops of different letters (v/v and r/r position pairs excluded). Null: 1000 random sets of 4 crops from the 72 (z of the symbol's mean pairwise distance); overall null: 1000 shuffles of the 18 position labels over the 72 crops.

| pos | symbol | within (px) | vs other letters (px) | ratio | random-4 null mean +- sd | z | 1-NN same letter |
|---|---|---|---|---|---|---|---|
| 1 | o | 1.94 | 5.89 | 0.329 | 6.8 +- 1.72 | -2.82 | 1.0 |
| 2 | l | 3.3 | 5.8 | 0.569 | 6.77 +- 1.72 | -2.02 | 0.25 |
| 3 | d | 2.89 | 5.92 | 0.488 | 6.81 +- 1.73 | -2.27 | 0.5 |
| 4 | r | 3.39 | 6.15 | 0.551 | 6.91 +- 1.79 | -1.96 | 0.75 |
| 5 | v | 2.7 | 6.76 | 0.399 | 6.73 +- 1.71 | -2.36 | 1.0 |
| 6 | x | 2.66 | 6.12 | 0.435 | 6.79 +- 1.73 | -2.39 | 1.0 |
| 7 | k | 4.04 | 7.24 | 0.559 | 6.72 +- 1.75 | -1.53 | 1.0 |
| 8 | m | 3.0 | 6.54 | 0.459 | 6.75 +- 1.72 | -2.18 | 1.0 |
| 9 | f | 5.07 | 8.14 | 0.623 | 6.76 +- 1.68 | -1.0 | 0.75 |
| 10 | @169 | 4.31 | 7.11 | 0.606 | 6.76 +- 1.67 | -1.47 | 0.75 |
| 11 | v | 3.45 | 6.59 | 0.524 | 6.83 +- 1.74 | -1.95 | 0.5 |
| 12 | t | 4.8 | 6.41 | 0.748 | 6.88 +- 1.73 | -1.21 | 0.0 |
| 13 | r | 4.16 | 6.75 | 0.617 | 6.78 +- 1.69 | -1.55 | 0.5 |
| 14 | @170 | 5.86 | 7.51 | 0.78 | 6.88 +- 1.77 | -0.58 | 0.5 |
| 15 | @171 | 5.27 | 12.13 | 0.434 | 6.78 +- 1.79 | -0.84 | 1.0 |
| 16 | y | 2.29 | 6.23 | 0.367 | 6.8 +- 1.77 | -2.55 | 0.5 |
| 17 | c | 5.34 | 7.28 | 0.734 | 6.78 +- 1.76 | -0.81 | 0.25 |
| 18 | @172 | 3.59 | 6.33 | 0.567 | 6.72 +- 1.72 | -1.82 | 0.75 |

Overall: mean within-symbol distance 3.78 px vs 6.94 px between different letters (ratio 0.545); label-shuffle null 6.78 +- 0.17 (1000 shuffles), z = -17.7. Leave-one-out nearest neighbour is the same letter for 66.7% of the 72 crops. Position 5 `v` vs position 11 `v`: 4.18 px mean; position 4 `r` vs position 13 `r`: 4.02 px (about the same as within-position repeats, so the two `v` slots and two `r` slots are mutually as similar as repeats). `@171` has a high between-letter distance (12.13 px) mostly because it is about twice the size of the other glyphs; its within distance (5.27) is not small. Note `@169`, `@170`, `c`, `t` are the least repeatable (ratio >= 0.6), mostly from faint ink and ring-line remnants.

## Decomposition (descriptive)

For each target (`@169 @170 @171 @172 v x m`; each of its 4 repeats) all candidates built from the medoid skeleton of the other 15 letters were scored: single members (15), ordered stacked pairs, vertical (A over B) and horizontal (A left of B), each uniformly scaled so the stack matches the target's extent (210 + 210), and overlays of unordered pairs (105): 540 candidates. Score = symmetric chamfer in px, mean over the target's 4 repeats; lower = closer. "z(best)" compares the best candidate with the mean and sd of all 540 candidate scores for that target (the selection is over 540 candidates, so a z around -2 is what a best-of-540 search gives on noise). The control column repeats the identical search for 8 common ring letters (`o l d k f t y c`); the best-candidate scores of the controls average 2.87 +- 0.82 px, and "z vs controls" locates each rare symbol's best score in that distribution (positive = worse fit than the controls get).

| target | rank-1 | rank-2 | rank-3 | best single | all-candidate mean +- sd | z(best) | z vs control bests |
|---|---|---|---|---|---|---|---|
| @169 | stack-h k+m (4.08) | stack-h k+f (4.09) | stack-h k+t (4.13) | 5.21 | 5.72 +- 0.9 | -1.83 | 1.47 |
| @170 | stack-h y+r (4.16) | stack-h y+x (4.25) | stack-h v+r (4.27) | 5.46 | 6.07 +- 0.93 | -2.06 | 1.57 |
| @171 | stack-h k+@172 (5.4) | stack-h k+@170 (5.51) | stack-h k+v (5.52) | 10.09 | 9.66 +- 2.0 | -2.13 | 3.09 |
| @172 | stack-h @170+f (2.73) | stack-h @170+c (2.75) | stack-v @169+o (2.76) | 3.75 | 4.39 +- 1.18 | -1.41 | -0.17 |
| v | overlay y+c (2.49) | stack-h f+t (2.54) | stack-h m+t (2.6) | 2.62 | 4.88 +- 1.39 | -1.72 | -0.47 |
| x | stack-v @172+v (2.65) | stack-v o+v (2.93) | stack-v l+v (2.94) | 3.77 | 5.07 +- 1.08 | -2.24 | -0.27 |
| m | overlay k+t (3.67) | overlay r+k (3.77) | overlay d+k (3.83) | 4.33 | 5.58 +- 1.02 | -1.87 | 0.97 |

Control best candidates: `o` c+@169 (1.74, stack-v), `l` o+v (2.42), `d` l+r (2.16), `k` t+y (3.37), `f` m+@169 (4.40), `t` o+k (3.32), `y` o+v (2.25), `c` @172+y (3.32). Every control symbol also finds some pair of other members that fits about as well as the rare symbols' best pairs.

The owner's specific observation for `@171` (an `l`-like loop-with-tail sign stacked with the `8`, EVA `d`): `d` and `l` are in the pool, but note that the `l` in ring 3 is the slashed-x glyph, not a loop-with-tail. Scores of the `l`/`d` composites for `@171`: stack-h d+l 7.83 px (rank 120 of 540), stack-h l+d 8.53 (rank 171), stack-v l+d 12.34 (rank 499), stack-v d+l 12.96 (rank 529), overlay l+d 13.01 (rank 531). So by this skeleton measure the `l`/`d` combination is mid-pack to poor for `@171`. The overlays in `overlays.png` also show where the measure is blind: the stem-and-loop top of `@171` is matched by the stem of `k` while the right-hand loop-and-blob is matched by a small piece of `@172`/`@170`/`v`, which does not say the symbol is made of those.

## Limits

- Ink: faint and uneven (R2-R4 are lighter than R1; position 17/18 `c`, `@170` and `@169` are partly at the noise level). The ink threshold is a fixed offset from the local background; skeletons of faint glyphs break into pieces, and ring-line remnants and neighbouring tails can be included in a crop (visible in `sheet.png`).
- Rotation and unwrap: the unwrap uses a single fitted centre; the rings are not perfectly concentric (line position drifts by about +-10 px around the ring), so glyphs are slightly sheared or tilted relative to each other. The f66r margin crops are not unwrapped.
- Size: glyph crops are 20-120 px; the f66r `@169` is 26x22 px and a blob, so it is not comparable. A one-pixel skeleton distance is large for small glyphs. The sheets rescale each crop to the cell, so size differences are only in the printed px.
- The distance has no size normalisation and a shift tolerance of 10 px, which is generous for the small symbols, so scores for small glyphs (`v`, `@172`) look good against any candidate. Composites built from horizontally stacked pairs get extra freedom; the control search shows the same freedom produces good fits for common symbols.
- Assignment of ink groups to sequence slots follows the transcription order; faint repeats (2-4) were assigned by position, not by shape. Position 11 `v` in repeat 2 is a cross-shaped stroke and may be a different reading than the transcription.
- `f66r` `@169`/`@172` windows were chosen by eye from the margin column in the transcription order (`...f @169 x`, `... c @172 x t o`).
- Nothing here establishes that any symbol is a composite, only how well simple skeleton compositions fit.
