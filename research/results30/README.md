# Round 30: a Voynich symbol font for EVA text (traced from the manuscript)

**Project request:** draw the symbols as a real symbol font (the manuscript's own shapes, not transliteration letters) so they can be displayed, with every glyph separate and usable for layering on the dashboard. [project hypothesis, see Research Questions in the ledger]

**What this is.** `voynich_eva.ttf` (and `.woff2`) works like Webdings: type EVA text and it shows the manuscript's own glyph shapes. `fachys.ykal.ar` displays as the f1r opening words. Every shape is traced from the page images; nothing is drawn by hand and no third-party EVA font outline was used or consulted. Each glyph is also a separate SVG (`glyphs/`), and glyphs are cut into stroke parts (`parts/`) that can be layered and recombined.

**No meaning is assigned to any glyph.** EVA letters are only names for shapes.

![comparison](f1r_line1_rendered.png)

## Files

| File | Content |
|---|---|
| `voynich_eva.ttf`, `voynich_eva.woff2` | the font (130 glyphs + fallbacks; 32 KB / 10 KB) |
| `voynich_eva_workshop.ttf` | the same font plus the 120 round-22 cluster glyphs at U+E000..U+E077, for the dashboard (one font per manuscript there; its automatic-transcription layer uses those code points) |
| `glyph_table.json` | every glyph: code point, what to type, status, crop counts, source |
| `glyphs/<name>.svg`, `glyphs/index.json` (= `manifest.json`) | one SVG per glyph, common frame (below) |
| `parts/<name>.svg`, `parts/index.json` (= `manifest.json`) | component parts with anchor points and the glyphs they occur in |
| `specimen.png` | every glyph with its EVA code, code point and status (phone width) |
| `f1r_line1_rendered.png` | f1r lines 1-3 and the f57v ring sequence: page image above, the same EVA typed in the font below |
| `work/proto_info.json`, `work/features.fea` | prototype statistics per unit; the OpenType ligature rules |

Rebuild: `python3 tools/glyphs/eva_font.py` (stages `align protos build render`, about 5 minutes on CPU; the large intermediates `work/aligned.json`, `work/protos.npz`, `work/examples.npz` are not committed and are rebuilt by the first two stages).

## How the shapes were made

1. **Alignment.** The round-22 image glyph pieces of the 90 mapped pages (`results22/transcription_auto.json`) are aligned to corpus-10b units of the same lines with the round-22 many-to-many aligner (`tools/glyphs/align.py`, the same training as `scripts22/223` and `scripts28/281`). A unit that gets one or two image pieces of its own (1:1 or 2:1) gives a crop: the union box, re-cut at full resolution from the round-17 darkness maps. 27,683 crops.
2. **Common canvas.** Each crop is scaled so its line's x-height is 40 px and placed by the line centre; only ink inside its own box is kept. Gallows (k t p f) are taken whole: the tallest ink component meeting the box plus pen-lifted loops above it (the aligned box often held only the stem, or the gallows plus its neighbour). `q` keeps only the narrow crops (most q crops are joined to their o).
3. **Prototype.** (Most letters; see Quality pass for the single-crop glyphs.) Crops are aligned to a running template by cross-correlation (shift at most 0.8 x-height across, 0.45 down), the best-matching half (at most 150) is kept, and the pixel-wise **median** is the prototype. With 8 crops or fewer, or for the gallows variants (whose defining stroke a median blurs away), the **medoid** (the single crop most like the others) is used instead.
4. **Outline.** Prototype -> 4x upsample, blur, threshold, small closing/opening -> contours (OpenCV) -> TrueType quadratic outlines (trace vertices as off-curve points: a smooth spline through the trace). Metrics: the `o` prototype sets the baseline (its ink bottom) and the x-height (400 units of 1000); line ascent 1250, descent 300 (tall paragraph-opener variants rise above the line). Gallows variants are set with their legs on the baseline.
5. **Other sources** for shapes the aligned text lacks: the f57v ring crops of round 26 (`v`, `x`, `@169`-`@172`, the ring `l`); the f49v left-margin column (boxes placed by eye on `0098-f49v.jpg`: `@140` x2, `@164`, `@192` x2); round-28 gallows crops with the round-28 eye labels and the f66r margin column for the variants.

**Licence.** The outlines are traced from public-domain page images of Beinecke MS 408; the font and SVGs are released CC0. No existing EVA font's outlines were copied or consulted.

## How to type

- EVA letters as in ZL / IVTFF: `a`-`z`; `.` and space are word spaces, `,` a narrow (uncertain) space; `!` `%` `{` `}` render as nothing.
- Bench and ligature units are automatic OpenType ligatures (`rlig` and `liga`, so they stay on even where `liga` is switched off): `ch`, `sh`, `cth`, `ckh`, `cph`, `cfh`. ZL's `c'h` also gives `sh`.
- `'` (the ZL plume) is a zero-width mark drawn over the letter before it (`c'y`).
- ZL odd glyphs: type the code with its semicolon, `@140;`, and the ligature replaces the five characters with the glyph. If a code has no glyph its digits show as plain seven-segment figures. Every odd glyph is also at U+E400 + its number.
- Variants and the f57v composite have only PUA code points (U+E500..U+E507); type them by code point (HTML `&#xE500;`, Python `""`).
- `qo`, `pch`, `tch`, `kch`, `fch`, `dch`, `sch` are NOT ligatures: in the manuscript these are two glyphs side by side (q then o; a gallows then the ch bench), so the font draws them as two glyphs. Only the bench gallows (`cth ckh cph cfh`, gallows drawn through the bench) are one combined shape.
- In CSS: `@font-face { font-family: "Voynich EVA"; src: url(voynich_eva.woff2) format("woff2"); }` then `font-family: "Voynich EVA"`.

## Status counts

130 glyphs: 27 base (26 letters + the plume), 6 ligatures, 89 ZL odd-glyph codes (every code in ZL3b), 8 variants/composites.
- traced: good 15 (median of at least 20 crops, mean match >= 0.75), fair 34, poor 4, derived 2 (`c`, `h`: halves of the ch prototype), composite 1, alias 4 (drawn with a same-shape group member, see below);
- untraced 70: `b j u w z` and 65 of the 89 odd-glyph codes. These have a placeholder (a box with the code number, or a diagonal for a letter) so text containing them still displays and the gap is visible.

**Still weak (red on the specimen):** `@169`, `@170` (thin, faint strokes in every f57v ring repeat; the trace stays in pieces), `@134` (the bench around it is cut off), `t_hook` (picked from crops labelled by round 28's automatic feature, not validated for t; looks like k).

## Quality pass (follow-up to the project owner's Symbol Lab review)

the project owner saw broken, chunky glyphs in the Symbol Lab. Glyphs whose median was blurred or fragmented now use ONE full-resolution crop instead of a median: candidates (best-matching aligned crops, round-28 eye-labelled gallows, f57v ring repeats, f49v margin) are cut with generous margins (5 x-heights above the baseline, so paragraph-opener tops are no longer cut), shown as numbered sheets (`work/candidates/*.png`, not committed), and the best one is picked by eye. The pick is cleaned (threshold, specks and separate neighbour-line pieces dropped, pen gaps under (0.15 x-height)^2 filled, edge smoothed) and traced with the same smooth outlines. Picks, with their exact source crop, are in `glyph_picks.json`; `tools/glyphs/eva_font.py` reproduces them.

- **Re-traced from one picked crop:** `f`, `g`, `cph`, `cfh`, `p_flatbar`, `p_hook`, `f_flatbar`, `f_hook`, `t_flatbar`, `t_hook`, `@140`, `@164`, `@169`, `@170`, `@171`, `@172`, `@192`. Improved: f, g, cph, cfh (no blur), all six variants (the defining stroke is visible, tall tops no longer cut), @171 (stem kept), @164, @140, @192 (smooth edges). Not improved: @169, @170.
- **Newly traced ZL odd glyphs (12)** from page images: `@134 @135 @138 @148 @150 @152 @176 @180 @194 @196 @243 @245`. The ZL line was found with an automatic line detector, a window around the expected position was read against the ZL text, and the glyph boxed by eye. These are readings: the box is where the ZL code should be, given its neighbours. Benches are kept with their bench where the odd glyph is drawn inside one (`@148`, `@176`, `@194`).
- **Still placeholders (70 codes at the quality pass; 65 after the round-35 corrections below, which traced @132 and aliased @216, @133, @206, @187):** 54 were looked for but could not be located or isolated with confidence: @130, @131, @132, @133, @136, @137, @139, @145, @146, @147, @149, @151, @153, @154, @155, @156, @159, @161, @162, @163, @165, @166, @167, @168, @174, @175, @177, @178, @185, @186, @187, @188, @189, @190, @191, @193, @195, @199, @200, @201, @203, @206, @207, @208, @209, @210, @216, @241, @242, @244, @246, @252, @253, @254. The line detector was often off by a line on pages with drawings; others are joined to their neighbours, faint, red, or are parts of a split or bridged gallows (`@132`, `@133`). 16 occur only on foldout or multi-panel images with no single-page scan here: @179, @181, @182, @183, @184, @197, @204, @211, @212, @213, @214, @231, @232, @233, @234, @240.

## Corrections from the round-35 same-shape audit (results35/README.md, PR #209)

- **@196 was wrong.** Its earlier source box (0069-f35r.jpg, y 740-815) was the t of "taiin" on f35r.3, two lines below the real one. The real @196 is the right-hand piece of a split, stretched bench gallows whose left piece is @132 (f8r.14, f8v.1, f35r.1, f42r.1). Both pieces are now traced from f8r.14, the clearest copy: @196 = bench, faint tall stem, loop turning right, stub of the connecting bar; @132 = bench, tall stem, loop turning left, start of the bar. They are drawn at 3/4 scale so the tall stems fit the frame. RF1b reads ZL's @196 as @133, so @133 now uses the same shape.
- **cth and ckh were identical** (the median blurred the loop difference). Both are now one crop picked by eye: cth shows two loops (t), ckh one loop (k).
- **Same-shape groups** (`alias_group` in `glyphs/index.json` and `glyph_table.json`, with `alias_group_members`): G1a @132 = @216; G1b @133 = @196; G4 @243 = @192 = @206, close to @244; G5 @138 = @187; G6 @252 = @253; G7 @166 = @201; G8 @174 = @175 = @210. A member with no crop of its own is drawn with its group's traced shape (status `alias`, `alias_of`): @216 (from @132), @133 (from @196), @206 (from @243), @187 (from @138). @244 is only "close", so it keeps its placeholder; G6, G7 and G8 have no traced member yet.

## Limits

- The prototypes are medians of 90 pages of mostly hand-1/hand-2 text; a glyph shows the typical stroke, not any one scribe's. Strokes come out slightly thicker than a single pen stroke.
- The aligner is right about two times in three on these pages (round 22: 0.567 held-out error); taking the best-matching half of each unit's crops removes most wrong pairings, but rare units with few crops (f, g, cfh, the variants) are less safe.
- 70 odd-glyph codes are untraced (see Quality pass). Their ZL loci are listed below so they can be cropped later. `b` and `j` had one aligned crop each, both with neighbouring glyphs; they remain placeholders.
- The f57v composite (U+E507) follows the project owner's decomposition (#181): the ring `l` (loop with a crossing tail) stacked on `d`. It is assembled from the two traced shapes, not traced as one drawing, and which ZL code (if any) it is was not settled here.
- The gallows variants show one real crop each, picked by eye. They illustrate the round-28 categories; they are not evidence that the variants are distinct letters (that is round 28's question).

## Glyph SVGs and parts (for the dashboard Symbol Lab)

All SVGs share one frame: `viewBox="0 0 1600 1800"`, baseline at y = 1500, x-height 400 units above it, horizontal canvas centre at x = 800 (font units, y down). Glyph and part SVGs can be stacked without moving them: the parts of one glyph, layered, rebuild it. `index.json` lists for each glyph the code, EVA, code point, status, bbox, source and crop counts; for each part the glyph it was cut from, the glyphs it occurs in, a description, and anchors (first anchor = where the part attached to the rest of its glyph, i.e. the centre of the cut; second = baseline centre), in viewBox units.

Parts: gallows_stem_pair, k_top_loop, t_top_two_loops, gallows_single_stem, f_top_loop, p_top_two_loops, left_hook, left_flat_bar, ch_bench, bench_under_gallows, c_shape, minim, o_loop, d_top_loop, d_bottom_loop, d_cut_bottom ("the 8 with the bottom cut off"), four_head, y_tail, y_bowl, plume, loop_with_tail, f57v_d_part, f57v_composite. They are cut by fixed region rules (row fractions of the glyph's ink box, left of the stem, halves), not by a stroke model; a cut can leave a stub of the neighbouring stroke.

In the manifests, `source` is the SVG's repo path and `provenance` says what the shape was made from.

## Dashboard

`tools/workshop_sync` (branch `the workshop source`) uploads `voynich_eva_workshop.ttf` as the Voynich manuscript font and marks the `eva` text layer `font: true`, so the EVA layer is drawn in Voynich glyphs (the round-22 `auto` layer still renders: its code points are in the same file). It also posts `glyphs/` and `parts/` as two Symbol Lab sets. `dashboard_eva_layer.png`: f1r with the EVA layer side by side, as served.

## Tables

### Base letters (type the EVA letter)

| type | glyph | code point | status | made from |
|---|---|---|---|---|
| `a` | a | U+0061 | good | median of the best 150 of 800 aligned main-text crops |
| `b` | b | U+0062 | untraced | placeholder (box with a diagonal): no usable crop |
| `c` | c | U+0063 | derived | derived: left half of the ch prototype |
| `d` | d | U+0064 | good | median of the best 150 of 800 aligned main-text crops |
| `e` | e | U+0065 | good | median of the best 150 of 800 aligned main-text crops |
| `f` | f | U+0066 | fair | one crop picked by eye: one of 12 candidate crops, picked by eye (results30/work/candidates/f.png #7) |
| `g` | g | U+0067 | fair | one crop picked by eye: one of 12 candidate crops, picked by eye (results30/work/candidates/g.png #3) |
| `h` | h | U+0068 | derived | derived: right half of the ch prototype |
| `i` | i | U+0069 | good | median of the best 150 of 800 aligned main-text crops |
| `j` | j | U+006A | untraced | placeholder (box with a diagonal): no usable crop |
| `k` | k | U+006B | good | median of the best 150 of 788 aligned main-text crops |
| `l` | l | U+006C | good | median of the best 150 of 800 aligned main-text crops |
| `m` | m | U+006D | good | median of the best 82 of 164 aligned main-text crops |
| `n` | n | U+006E | good | median of the best 150 of 800 aligned main-text crops |
| `o` | o | U+006F | good | median of the best 150 of 800 aligned main-text crops |
| `p` | p | U+0070 | fair | median of 14 of 28 eye-labelled two-loop p crops (round 28) |
| `q` | q | U+0071 | good | median of the best 81 of 162 aligned main-text crops |
| `r` | r | U+0072 | good | median of the best 150 of 800 aligned main-text crops |
| `s` | s | U+0073 | good | median of the best 150 of 502 aligned main-text crops |
| `t` | t | U+0074 | good | median of the best 150 of 786 aligned main-text crops |
| `u` | u | U+0075 | untraced | placeholder (box with a diagonal): no usable crop |
| `v` | v | U+0076 | fair | medoid of 8 f57v ring crops (round 26) |
| `w` | w | U+0077 | untraced | placeholder (box with a diagonal): no usable crop |
| `x` | x | U+0078 | fair | medoid of 4 f57v ring crops (round 26) |
| `y` | y | U+0079 | good | median of the best 150 of 800 aligned main-text crops |
| `z` | z | U+007A | untraced | placeholder (box with a diagonal): no usable crop |
| `'` | plume | U+0027 | fair | the ink above the x-height band in 699 sh crops, aligned on its own; zero-width mark drawn over the letter before it |

### Ligatures (type the EVA letters; also at their own PUA code point)

| type | glyph | code point | status | made from |
|---|---|---|---|---|
| `ch` | lig_ch | U+E301 | good | median of the best 150 of 800 aligned main-text crops |
| `sh` | lig_sh | U+E302 | fair | median of the best 150 of 800 aligned main-text crops (bench); the plume aligned separately (see plume) |
| `cth` | lig_cth | U+E303 | fair | one crop picked by eye: one of 12 candidate crops, picked by eye so the loops show (t: two loops, k: one) (results30/work/candidates/cth.png #3) |
| `ckh` | lig_ckh | U+E304 | fair | one crop picked by eye: one of 12 candidate crops, picked by eye so the loops show (t: two loops, k: one) (results30/work/candidates/ckh.png #8) |
| `cph` | lig_cph | U+E305 | fair | one crop picked by eye: one of 12 candidate crops, picked by eye (results30/work/candidates/cph.png #7) |
| `cfh` | lig_cfh | U+E306 | fair | one crop picked by eye: one of 12 candidate crops, picked by eye (results30/work/candidates/cfh.png #6) |

### ZL odd glyphs: the Private Use Area table (type the ZL code with its semicolon, e.g. `@140;`)

Code point = U+E400 + the code number. Loci are ZL lines (number of occurrences in ZL3b in brackets). Group = round-35 same-shape group.

| type | code point | status | group | ZL loci | traced from |
|---|---|---|---|---|---|
| `@130;` | U+E482 | untraced |  | f1r.19 (1) | - |
| `@131;` | U+E483 | untraced |  | f5r.2 (1) | - |
| `@132;` | U+E484 | fair | G1a | f100r.12, f100v.14, f102r2.16, f30v.1, f35r.1 ... (10) | page image 0017-f8r.jpg, f8r.14: the left-hand piece of the split bench gallows (bench, tall stem, loop turning left, the start of the long bar) |
| `@133;` | U+E485 | alias | G1b | f100v.14, f101r.3, f102r2.16, f30v.1, f68r2.7 ... (11) | alias: drawn with the traced shape of @196 (same-shape group G1b, round 35, PR #209) |
| `@134;` | U+E486 | poor (partial: the bench around it is cut off at the crop edge) |  | f9r.6 (1) | page image 0019-f9r.jpg box [1185, 955, 1262, 1058] (f9r.6 c@134;h: drawn inside its c...h bench); line found by an automatic line detector + the ZL line text, glyph boxed by eye |
| `@135;` | U+E487 | fair |  | f10r.11, f10r.12 (2) | page image 0021-f10r.jpg box [448, 1375, 470, 1430] (f10r.12 line-initial); line found by an automatic line detector + the ZL line text, glyph boxed by eye |
| `@136;` | U+E488 | untraced |  | f22r.7, f46r.11 (2) | - |
| `@137;` | U+E489 | untraced |  | f14r.8 (1) | - |
| `@138;` | U+E48A | fair | G5 | f101v.23, f15v.2, f26r.2 (3) | page image 0030-f15v.jpg box [868, 745, 898, 805] (f15v.2 line-initial); line found by an automatic line detector + the ZL line text, glyph boxed by eye |
| `@139;` | U+E48B | untraced |  | f18r.3 (1) | - |
| `@140;` | U+E48C | fair |  | f18v.2, f49v.11, f49v.27, f49v.41 (4) | one of 2 candidate crops, picked by eye (results30/work/candidates/at140.png #0) |
| `@145;` | U+E491 | untraced |  | f105r.17, f24r.7 (2) | - |
| `@146;` | U+E492 | untraced |  | f24v.1, f84r.27 (2) | - |
| `@147;` | U+E493 | untraced |  | f25v.6 (1) | - |
| `@148;` | U+E494 | fair |  | f11r.5, f27r.5 (2) | page image 0053-f27r.jpg box [1125, 822, 1275, 912] (f27r.5 c@148;har: inside its bench); line found by an automatic line detector + the ZL line text, glyph boxed by eye |
| `@149;` | U+E495 | untraced |  | f31r.1 (1) | - |
| `@150;` | U+E496 | fair |  | f32r.12, f68v2.6 (2) | page image 0063-f32r.jpg box [775, 1415, 825, 1455] (f32r.12); line found by an automatic line detector + the ZL line text, glyph boxed by eye |
| `@151;` | U+E497 | untraced |  | f36r.1 (1) | - |
| `@152;` | U+E498 | fair |  | f11v.3, f36r.3, f82v.24 (3) | page image 0071-f36r.jpg box [1003, 640, 1050, 690] (f36r.3); line found by an automatic line detector + the ZL line text, glyph boxed by eye |
| `@153;` | U+E499 | untraced |  | f38v.7 (1) | - |
| `@154;` | U+E49A | untraced |  | f17r.4, f40r.10 (2) | - |
| `@155;` | U+E49B | untraced |  | f42r.1 (1) | - |
| `@156;` | U+E49C | untraced |  | f42v.1 (1) | - |
| `@159;` | U+E49F | untraced |  | f47r.1 (1) | - |
| `@161;` | U+E4A1 | untraced |  | f47r.8 (1) | - |
| `@162;` | U+E4A2 | untraced |  | f115r.22, f22r.7, f48r.1, f70v2.1 (4) | - |
| `@163;` | U+E4A3 | untraced |  | f4r.2 (1) | - |
| `@164;` | U+E4A4 | fair |  | f49v.29, f67r2.3 (2) | one of 1 candidate crops, picked by eye (results30/work/candidates/at164.png #0) |
| `@165;` | U+E4A5 | untraced |  | f54r.11 (1) | - |
| `@166;` | U+E4A6 | untraced | G7 | f55r.6, f78v.10 (2) | - |
| `@167;` | U+E4A7 | untraced |  | f56r.1, f68r1.30, f68r2.7 (3) | - |
| `@168;` | U+E4A8 | untraced |  | f100r.12, f56r.1 (2) | - |
| `@169;` | U+E4A9 | poor (faint thin strokes in every ring repeat; the trace stays in pieces) |  | f57v.3, f66r.24 (5) | one of 6 candidate crops, picked by eye (results30/work/candidates/at169.png #1) |
| `@170;` | U+E4AA | poor (thin broken strokes in every ring repeat; the trace stays in pieces) |  | f57v.3, f57v.5 (5) | one of 6 candidate crops, picked by eye (results30/work/candidates/at170.png #4) |
| `@171;` | U+E4AB | fair |  | f57v.3, f57v.5 (5) | one of 6 candidate crops, picked by eye (results30/work/candidates/at171.png #0) |
| `@172;` | U+E4AC | fair |  | f57v.3, f57v.4, f66r.38 (6) | one of 8 candidate crops, picked by eye (results30/work/candidates/at172.png #0) |
| `@174;` | U+E4AE | untraced | G8 | f76r.50 (1) | - |
| `@175;` | U+E4AF | untraced | G8 | f111r.20, f111r.24, f112v.14, f52r.7, f76v.20 ... (7) | - |
| `@176;` | U+E4B0 | fair |  | f26v.3, f78r.28, f78r.7 (3) | page image 0052-f26v.jpg box [1725, 595, 1800, 690] (f26v.3 c@176;hdy: inside its bench); line found by an automatic line detector + the ZL line text, glyph boxed by eye |
| `@177;` | U+E4B1 | untraced |  | f78v.1 (1) | - |
| `@178;` | U+E4B2 | untraced |  | f69r.3, f85r1.9 (2) | - |
| `@179;` | U+E4B3 | untraced |  | f86v6.1 (1) | - |
| `@180;` | U+E4B4 | fair |  | f87v.1 (1) | page image 0160-f87v.jpg box [782, 385, 860, 522] (f87v.1 paragraph opener; long top bar cut); line found by an automatic line detector + the ZL line text, glyph boxed by eye |
| `@181;` | U+E4B5 | untraced |  | f90v2.1 (1) | - |
| `@182;` | U+E4B6 | untraced |  | f90v1.7 (1) | - |
| `@183;` | U+E4B7 | untraced |  | f101r.3 (1) | - |
| `@184;` | U+E4B8 | untraced |  | f101r.7 (1) | - |
| `@185;` | U+E4B9 | untraced |  | f112r.1, f86v6.10 (2) | - |
| `@186;` | U+E4BA | untraced |  | f113r.1 (1) | - |
| `@187;` | U+E4BB | alias | G5 | f113v.15 (1) | alias: drawn with the traced shape of @138 (same-shape group G5, round 35, PR #209) |
| `@188;` | U+E4BC | untraced |  | f114r.1 (1) | - |
| `@189;` | U+E4BD | untraced |  | f114v.18 (1) | - |
| `@190;` | U+E4BE | untraced |  | f44r.6 (1) | - |
| `@191;` | U+E4BF | untraced |  | f42r.19, f47r.7, f58v.3 (4) | - |
| `@192;` | U+E4C0 | fair | G4 | f1r.19, f49v.21, f49v.35, f72r3.6 (4) | one of 2 candidate crops, picked by eye (results30/work/candidates/at192.png #1) |
| `@193;` | U+E4C1 | untraced |  | f55r.10 (1) | - |
| `@194;` | U+E4C2 | fair |  | f1r.17, f55v.8 (2) | page image 0110-f55v.jpg box [2035, 2535, 2082, 2605] (f55v.8); line found by an automatic line detector + the ZL line text, glyph boxed by eye |
| `@195;` | U+E4C3 | untraced |  | f66r.42 (1) | - |
| `@196;` | U+E4C4 | fair | G1b | f35r.1, f42r.1, f68r1.30, f8r.14, f8v.1 (5) | page image 0017-f8r.jpg, f8r.14: the right-hand piece of the split bench gallows (bench, tall stem, loop turning right, stub of the bar from the left piece). Round 35 (PR #209): the earlier @196 box was the t of 'taiin' on f35r.3 |
| `@197;` | U+E4C5 | untraced |  | f70v2.21, f89r1.20 (2) | - |
| `@199;` | U+E4C7 | untraced |  | f105r.1 (1) | - |
| `@200;` | U+E4C8 | untraced |  | f20v.11 (1) | - |
| `@201;` | U+E4C9 | untraced | G7 | f45r.9 (1) | - |
| `@203;` | U+E4CB | untraced |  | f22r.8 (1) | - |
| `@204;` | U+E4CC | untraced |  | f68r3.1, f69v.1, f69v.2 (3) | - |
| `@206;` | U+E4CE | alias | G4 | f104v.39, f113v.15, f78r.40 (4) | alias: drawn with the traced shape of @243 (same-shape group G4, round 35, PR #209) |
| `@207;` | U+E4CF | untraced |  | f80r.11 (1) | - |
| `@208;` | U+E4D0 | untraced |  | f104v.23, f83r.30 (2) | - |
| `@209;` | U+E4D1 | untraced |  | f1v.9 (1) | - |
| `@210;` | U+E4D2 | untraced | G8 | f58r.4 (1) | - |
| `@211;` | U+E4D3 | untraced |  | f72r2.32 (1) | - |
| `@212;` | U+E4D4 | untraced |  | f72r3.26 (1) | - |
| `@213;` | U+E4D5 | untraced |  | fRos.33 (1) | - |
| `@214;` | U+E4D6 | untraced |  | fRos.134 (1) | - |
| `@216;` | U+E4D8 | alias | G1a | f8v.1 (1) | alias: drawn with the traced shape of @132 (same-shape group G1a, round 35, PR #209) |
| `@231;` | U+E4E7 | untraced |  | f68r2.31 (1) | - |
| `@232;` | U+E4E8 | untraced |  | f68r2.31 (1) | - |
| `@233;` | U+E4E9 | untraced |  | f68r2.31 (1) | - |
| `@234;` | U+E4EA | untraced |  | f68r2.31 (1) | - |
| `@240;` | U+E4F0 | untraced |  | f69v.3 (2) | - |
| `@241;` | U+E4F1 | untraced |  | f19r.2 (1) | - |
| `@242;` | U+E4F2 | untraced |  | f19r.2 (1) | - |
| `@243;` | U+E4F3 | fair | G4 | f19r.5, f20r.5, f49v.46 (3) | page image 0039-f20r.jpg box [1930, 915, 1970, 980] (f20r.5 line-final); line found by an automatic line detector + the ZL line text, glyph boxed by eye |
| `@244;` | U+E4F4 | untraced | G4 | f20v.9 (1) | - |
| `@245;` | U+E4F5 | fair |  | f42v.2 (1) | page image 0084-f42v.jpg box [1860, 720, 1900, 805] (f42v.2 c@245;hy); line found by an automatic line detector + the ZL line text, glyph boxed by eye |
| `@246;` | U+E4F6 | untraced |  | f102v1.12, f18r.3, f45r.8, f58v.3, f6v.1 (5) | - |
| `@252;` | U+E4FC | untraced | G6 | f1r.7 (1) | - |
| `@253;` | U+E4FD | untraced | G6 | f1r.11 (1) | - |
| `@254;` | U+E4FE | untraced |  | f1r.1 (1) | - |

### Gallows variants and composites (PUA only)

| glyph | code point | status | what it is | made from |
|---|---|---|---|---|
| p_flatbar | U+E500 | fair | p (one leg) with a straight flat bar on the left instead of the left loop | one of 12 candidate crops, picked by eye (results30/work/candidates/p_flatbar.png #0) |
| p_hook | U+E501 | fair | p (one leg) with an open hook descending to the left instead of the left loop | one of 12 candidate crops, picked by eye (results30/work/candidates/p_hook.png #6) |
| f_flatbar | U+E502 | fair | f (one leg) with a straight flat bar on the left | one of 12 candidate crops, picked by eye (results30/work/candidates/f_flatbar.png #2) |
| f_hook | U+E503 | fair | f (one leg) with an open hook on the left | one of 11 candidate crops, picked by eye (results30/work/candidates/f_hook.png #0) |
| t_flatbar | U+E504 | fair | t (two legs) with a flat bar instead of the upper-left loop | one of 12 candidate crops, picked by eye (results30/work/candidates/t_flatbar.png #0) |
| t_hook | U+E505 | poor (picked from crops labelled by the round-28 automatic feature, which was not validated for t; looks like k) | t (two legs) with an open hook instead of the upper-left loop | one of 12 candidate crops, picked by eye (results30/work/candidates/t_hook.png #6) |
| p_mixed | U+E506 | fair | median of ALL aligned p crops (loop, hook, bar and plain left elements mixed); the base 'p' uses the eye-verified two-loop crops instead | aligned main-text crops, results22 + corpus 10b (139 available) |
| f57v_l_over_d | U+E507 | composite | The project owner's decomposition of the f57v composite: the ring's loop-with-tail 'l' stacked on 'd' (the '8'), stems crossing; built from parts, not traced as one glyph | built from parts: the f57v ring 'l' (round-26 crops, medoid) placed over the 'd' prototype |

PUA ranges used: U+E301-E306 ligatures, U+E482-E4FE odd glyphs, U+E500-E507 variants. U+E000-E077 are deliberately left free (round-22 cluster font; merged into `voynich_eva_workshop.ttf`).
