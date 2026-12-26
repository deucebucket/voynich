> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 92 prereg, 2026-11-21: are some Voynich glyph types rotated or mirrored copies of each other?

Written and merged **before any round-92 Voynich distance is computed**. Deviations go in the report's "Deviations" section. Issues #181, #92.

No decipherment is claimed and no meanings are assigned. The result is a statement about shapes, measured against controls.

## The question (the project owner, verbatim)

> [project hypothesis, see Research Questions in the ledger]

Background: the f57v ring-3 position-9 sign (transcribed f) only looked like a new sign because ring text is written around a circle. Turned about 135-140 degrees it is the ordinary hooked f (round 26 `results26/f57v_symbols`; round 61 part B, where repeat 4 position 9 fits the pound sign best at 140 degrees). The question here is about the **glyph inventory**: are two distinct glyph types rotations or mirror images of each other, the way Latin b / d / p / q and n / u are?

- **H-twin:** the inventory holds rotation/mirror twin pairs, more than a script of the same size usually has.
- **H-none:** twin pairs occur at the rate of ordinary scripts (Latin has b/d/p/q, n/u, M/W), or not at all.

## Known before this file (disclosure)

- Pilot on positive controls only (Latin, no Voynich glyph), used to fix the rule below: in Liberation Sans lower case the rule finds b-d, b-p, b-q, d-p, p-q, n-u (d-q fails the nearest-neighbour test), plus i-j, m-s, s-w; in Noto Serif lower case all 7 expected pairs plus a-e and h-r; in Liberation Sans upper case M-W, A-V, J-L, A-R, D-O, F-L, P-Q (N-Z fails). So the rule also finds "twins" that Latin readers would not call twins. Null scripts are scored by the same rule, so this cost is the same on both sides.
- From earlier rounds: round 35 / round 30 v2 merged same-shape odd codes (aliases, left out here); round 30 doubles list c/o as similar unrotated. No rotation search over the inventory has been run before.

## Data

- **Masters:** `results30/v2/glyphs/*.svg` with `results30/v2/glyph_table.json` (state of origin/main at this commit). Left out: status `untraced` (placeholders), `alias` (draw another glyph's shape) and the f57v composite. Each glyph is labelled by tier: **multi** (master from at least 20 registered crops), **single** (one crop, or a v1 pick), **derived** (c, h).
- **Core inventory (primary, n = 27):** EVA a c d e f g h i k l m n o p q r s t v x y + ch sh cth ckh cph cfh, as v2 draws them.
- **Extended inventory (secondary):** every traced v2 glyph (base, ligatures, gallows variants, plume, odd @-codes). Gallows variant families {p, p_flatbar, p_hook, p_mixed}, {f, f_flatbar, f_hook}, {t, t_flatbar, t_hook} are not scored as pairs among themselves and are not competitors of each other.
- **Real crops (crop-level check):** round-22 aligned records (`results30/work/aligned.json`), cropped from the round-17 darkness pages exactly as `tools/glyphs/eva_canon.py crop_rec` (gallows k t p f taken whole, others by box). Per glyph with at least 15 records: up to 200 random records (seed 20261121), each scored with `eva_canon.quality` **without** the shape term (contrast, stray ink, cut ink only, so the selection does not pull crops towards the master), top 20 kept. Ink = darkness > 0.4, components under 5% of the ink dropped.
- **f57v ring signs:** `results26/f57v_symbols/crops.npz` and `positions.json` (strip crops, upright along the ring; `rotation_cw_deg` = tilt on the page).
- **Text:** corpus 10b `voynich_running` (`scripts10/lib10.py`), compounds split into the drawn glyphs (qo -> q o, pch -> p ch, tch, fch, dch, sch likewise, as `tools/glyphs/eva_font.SPLIT`).

## 1. Shape distance

Round-45 combined shape + structure distance D (`scripts45/451_shape_test.py` Shape / DB / Metric / descriptor), with the round-45 calibration constants computed exactly as `tools/glyphs/pair_hudd.py` does (v1 glyphs x Latin/Greek letter pool). D = 1 is a typical random letter pair; lower is more similar.

Two renderings, both reported:
- **clean:** the mask as drawn;
- **fast-hand:** `pair_hudd.fasthand` (4x upsample, closing, Zhang-Suen skeleton, spurs under 8% of the height pruned, one uniform pen), applied to every shape of every inventory, controls included.

## 2. Transforms

144 transforms: no mirror or left-right mirror, then counter-clockwise rotation by 0, 5, ..., 355 degrees (mirror + rotation covers reflection across any axis; mirror + 180 = top-bottom flip). The source mask is cropped, fitted into 160 px and padded to its diagonal before rotation, then normalised by the round-45 Shape. For a pair (A, B) and transform t:

Dsym(A, B, t) = 0.5 x [D(t(A), B) + D(t^-1(B), A)].  D_id = Dsym at the identity.

## 3. Twin rule (fixed here)

Allowed transforms: every mirror transform, and pure rotations at least 25 degrees from upright (smaller turns are slant, not a different glyph). D_best = minimum of Dsym over allowed transforms, t* its transform. The pair is a **rotation/mirror twin** if all three hold:

1. **much lower than identity:** D_best <= 0.70 x D_id;
2. **lower than all other glyphs:** D_best < the identity distance of A to every other glyph and of B to every other glyph (other = not A, not B, not in A's or B's variant family);
3. **close in absolute terms:** D_best <= the 10th percentile of all identity pair distances of the same inventory (scale-free, so a noisy handwritten inventory is judged against its own spread).

## 4. Controls (gates before any Voynich number is quoted)

- **G1 positive control, Latin (must pass):** Latin lower case in the 6 round-27 letter fonts (each font its own inventory of 26). Expected pairs: b-d, b-p, b-q, d-p, d-q, p-q, n-u. Gate: mean recall over 6 fonts x 7 pairs >= 0.70, and upper-case M-W found in at least 4 of the 6 fonts. Gothic textura typefaces (data45: UnifrakturMaguntia, Grenze, Texturina) are reported (recall of the same 7 pairs), not gated: blackletter b, d, p, q are deliberately not symmetric.
- **G2 positive control, Voynich handwriting (must pass):** for each core glyph with real crops, one random clean crop (seed 20261121) is rotated by a seeded random angle in 40-320 degrees, mirrored with probability 0.5, and added to the core inventory as an extra glyph. Pass for that glyph if the rule calls (master, rotated crop) a twin with the right mirror flag and an angle within 10 degrees of the inverse of the applied transform. Gate: at least 70% of glyphs pass (clean). Fast-hand reported.
- **Nulls, 37 scripts:** the round-27/45 null pool (37 scripts, the first 36 letters a free font covers; `scripts27/271_shape_sheet.py SCRIPT_RANGES`), same rule, same renderings. For the size-matched comparison each script is subsampled to the core size (27 letters; 30 seeded subsamples; scripts with fewer than 27 letters used whole and flagged) and the mean twin count per script is the null value. Latin lower case fonts are reported next to it.
- **Random-rotation baselines:** (a) search inflation: per inventory, the median over all pairs of D_best / D_id (how much the 136-transform search lowers any pair); (b) single-random-transform baseline: the rule with the search replaced by one random allowed transform per pair, 30 seeds, twin count mean and sd (what any rotation gives without searching).
- **Shuffle control for the text part:** see section 6.

## 5. Readouts and verdict

- **R1 (primary):** number of twin pairs in the core inventory (clean), against the 37 per-script null values (size-matched). Verdict wording: "more twins than ordinary scripts" if above the 90th percentile of the null values, "fewer" if below the 10th, otherwise "about as many as an ordinary script". Fast-hand reported as robustness.
- **R2 (per pair):** every twin pair with its transform, ratio and distances, in plain words (e.g. "b is d mirrored left-right"). A pair is **confirmed** only if it passes at master level **and** at crop level (section 7) in the clean rendering; **robust** if it also passes both in fast-hand. Pairs that involve single-crop or derived glyphs, or glyphs without crops, are "candidate, not crop-checked".
- **R3 (secondary):** extended inventory twin list, and its count against null inventories of the same size made by pooling the letters of randomly drawn null scripts (30 draws), flagged as secondary (pooled scripts are not one writing system).
- Images: every twin pair (master, the transformed partner, overlay) in `results92/twins.png`.

## 6. Text behaviour of twin pairs

For each twin pair whose glyphs both occur at least 50 times in the text (glyphs from section "Text" above), against all pairs of core glyphs with at least 50 occurrences:
- **position profile:** shares of word-initial, medial, final and single-glyph-word occurrences; JS divergence between the two glyphs;
- **context:** distribution of the left neighbour and of the right neighbour (word boundary is a symbol); JS divergence, left and right;
- **swap rate:** share of word types containing A in which replacing one A by B gives a word type that exists in the corpus (and B -> A), averaged over both directions;
- **line position:** share of occurrences in line-initial and line-final words.

Readout per twin pair: percentile of its value among all eligible core pairs. "Behave alike" if position JS is below the 20th percentile **and** swap rate above the 80th; "complementary positions" if position JS is above the 80th percentile; otherwise "no distinct pattern". Descriptive only (no p-values); the percentile against all pairs is the control. The same readout on Latin b/d/p/q and n/u in Bede (letters, same code) is reported as a reference.

## 7. Crop-level check

For core glyphs with real crops (section "Data"): the crop-median tensor Dc(A, t, B) = median over the 20 x 20 crop pairs of D(t(a_i), b_j) (within-glyph pairs exclude i = j), symmetrised as in section 2, and the same twin rule (section 3) applied with the crop-median identity distances as the inventory spread. Also reported per pair: twin index TI = Dc_best(A, B) / mean(Dc_id(A, A), Dc_id(B, B)) (1 = the transformed partner is as close as two crops of the same glyph).

## 8. f57v ring signs (kept apart from inventory twins)

For each of the 77 ring crops: best match among the core masters over all 144 transforms, in the strip frame (upright along the ring) and in the page frame (strip crop turned by its `rotation_cw_deg`). Listed separately:
- ring signs whose page appearance matches a text glyph only after a turn (expected for every ring sign because of ring writing); with the turn found vs the turn the ring geometry predicts;
- ring signs whose best match **in the strip frame** still needs an allowed transform (better than identity by the ratio in rule 1): these are the only ring cases that could be inventory twins, and are reported as ring-only.

## 9. Limits stated in advance

- Masters of single-crop glyphs carry one scribe's stroke on one day; their twin calls are candidates only.
- The metric is chamfer + Hu + topology; Hu moments are rotation-invariant, so the transform signal comes mostly from the chamfer term.
- A twin in shape is not a claim that the scribe derived one glyph from the other, nor that the two share a value.

## Outputs

`results92/metric.json`, `results92/controls.json` (G1, G2, baselines), `results92/twins.json` (core, extended; clean, fast-hand; all pairs), `results92/nulls.json`, `results92/crops.json`, `results92/text.json`, `results92/ring.json`, `results92/twins.png`. Scripts `scripts92/920_*.py` onward, `scripts92/lib92.py`. Report `scripts92/REPORT92_ROTATED_TWINS.md`.
