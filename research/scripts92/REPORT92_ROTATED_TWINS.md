> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 92: are some Voynich glyph types rotated or mirrored copies of each other?

Preregistered in `scripts92/PREREG92_ROTATED_TWINS.md` (PR #360, merged before any Voynich distance was computed). Issues #181, #92. No decipherment is claimed and no meanings are assigned.

## Verdict

**No rotation/mirror twin pair is confirmed in the glyph inventory, and the method failed to show it could find one in this handwriting.**

- **Handwriting positive control failed (G2):** a real crop of a known glyph, turned and possibly mirrored, then put back into the inventory, was called a twin of its own glyph with the right turn for only 2 of 23 glyphs (gate 70%). The search found the right mirror and angle (within 10 degrees) for 7 of 23. The font positive control passed in the clean rendering (Latin b/d/p/q and n/u found 81%, M/W in 4 of 6 fonts) and failed in fast-hand (57%, 2 of 6).
- **Raw master-level count (not interpretable because G2 failed):** the 27-glyph core inventory has 16 twin pairs (clean) against a mean of 6.0 in 35 null scripts subsampled to 27 letters (90th percentile 11.0; Voynich at the 94th percentile, z +2.4). In fast-hand the count falls to 8 against 6.2 (80th percentile, z +0.4): about as many as an ordinary script. The six Latin lower-case fonts have 6-15 (clean).
- **Crop level:** no master-level pair passes the same rule on real crops (clean). For every master-level twin, the turned partner's crops are further from the glyph's crops than two crops of the same glyph are from each other (twin index 1.04-1.33; 1 = as close as the same glyph).
- **Text:** the master-level pairs with at least 50 occurrences split into 3 "complementary positions" (c/n, k/m, m/ch: one mostly word-initial/medial, the other word-final) and 6 with no distinct pattern; none "behave alike". About 2 of 9 complementary pairs are expected by the 80th-percentile rule, so this is not notable.
- **f57v ring signs (kept apart):** once the ring turn is removed, the sign the project owner pointed to (ring 3, repeat 4, position 9, transcribed p in repeats 3-4) is nearest the ordinary EVA **p** master, which fits "it only looked new because the ring is written around a circle". But the metric is weak on the small ring crops (it names a ring letter's own glyph upright in only 9 of 77 crops), and the four rare ring codes (@169-@172) are flagged as possible rotations of text glyphs about as often as ordinary ring letters (12 of 21 vs 28 of 56). No ring sign is shown to be a rotated text glyph beyond what ordinary letters show.

## The question (the project owner, verbatim)

> [project hypothesis, see Research Questions in the ledger]

Background: the f57v ring-3 position-9 sign looked like a new sign only because ring text runs around a circle (round 26; round 61 part B found the 140-degree turn). This round asks the same of the whole inventory: are two distinct glyph types turned or mirrored versions of each other, as Latin b / d / p / q and n / u are?

## Method (as preregistered)

- **Distance:** round-45 combined shape + structure distance (`scripts45/451_shape_test.py`), calibrated as `tools/glyphs/pair_hudd.py` (`results92/metric.json`). Clean and fast-hand renderings (fast-hand = `pair_hudd.fasthand`: skeleton, spurs pruned, one pen).
- **Transforms:** 144 = (no mirror, left-right mirror) x counter-clockwise turns 0-355 in 5-degree steps; symmetric Dsym(A, B, t) = mean of D(t(A), B) and D(t^-1(B), A).
- **Twin rule:** over all mirrors and turns of at least 25 degrees: D_best <= 0.70 x D_identity; D_best below each glyph's identity distance to every other glyph (gallows variant families excluded); D_best within the 10th percentile of the inventory's identity distances.
- **Inventories:** core = v2 EVA a c d e f g h i k l m n o p q r s t v x y + ch sh cth ckh cph cfh (27); extended = every traced v2 glyph (80; aliases, untraced placeholders and the f57v composite left out). Tiers (v2 glyph table): multi-crop masters a d e i k l m n o q r t y ch sh cth ckh (and plume, p_mixed); derived c, h; every other glyph single-crop.
- **Real crops:** round-22 aligned records cropped as `eva_canon.crop_rec`, chosen by contrast, stray ink and cut ink only, top 20 of up to 200 per glyph: 23 core glyphs (c, v, x, cfh have fewer than 15 records; h has 17 crops).

## Controls

### G1 Latin and Gothic letter fonts (positive control)

| rendering | Latin lower: recall of b-d, b-p, b-q, d-p, d-q, p-q, n-u (6 fonts) | Latin upper: M-W found | gate | Gothic textura lower recall (reported) |
|---|---|---|---|---|
| clean | **0.81** (34 of 42) | 4 of 6 fonts | **pass** | 0.62 |
| fast-hand | 0.57 | 2 of 6 | fail | 0.62 |

Twin pairs per Latin lower-case font (clean): Noto Sans 15, Noto Serif 9, Liberation Serif 6, Liberation Sans 9, Droid Sans 6, STIX Two 7. The rule also finds pairs Latin readers would not call twins (e.g. i-j, m-s, A-V, J-L; see prereg disclosure); null scripts are scored by the same rule.

### G2 rotated real crop (positive control for this handwriting)

| rendering | recovered (twin + right mirror + angle within 10 degrees) | right mirror + angle, whatever the rule says | gate (>= 70%) |
|---|---|---|---|
| clean | 2 of 23 (t, ch) | 7 of 23 | **fail** |
| fast-hand | 2 of 23 (d, ch) | 6 of 23 | **fail** |

Most failures are on the ratio test: turning a noisy crop back to upright lowers its distance to its own master by only 5-25%. This is the core reason the master-level numbers below are not interpretable: at the scale of one handwritten crop, the shape distance does not separate "same glyph turned" from "a different glyph" (`results92/controls.json`).

### Random-rotation baselines

| inventory | search inflation: median D_best / D_identity over all pairs | twins with one random allowed transform per pair (mean, sd over 30 seeds) |
|---|---|---|
| Voynich core, clean | 0.82 | 1.07 (0.81) |
| Voynich core, fast-hand | 0.82 | 0.70 (0.78) |
| Latin lower case (6 fonts, clean) | 0.82-0.83 | - |
| 35 null scripts (median, clean / fast) | 0.82 / 0.84 | 0.31 / 0.30 (mean) |
| Voynich crops (crop-median, clean / fast) | 0.92 / 0.94 | - |

The 136-transform search lowers any pair's distance by about 18% in every inventory alike; without a search almost nothing passes, so counts come from the search finding a specific transform, not from the search as such.

### Nulls: 35 scripts, size-matched to 27 letters (30 subsamples each)

| rendering | null mean (sd) | 10th / 90th percentile | Voynich core | percentile | z | ratio | prereg wording |
|---|---|---|---|---|---|---|---|
| clean | 6.02 (4.22) | 1.1 / 11.0 | 16 | 0.94 | +2.36 | 2.66 | "more twins than ordinary scripts" (raw; G2 failed) |
| fast-hand | 6.15 (4.41) | 2.0 / 10.7 | 8 | 0.80 | +0.42 | 1.30 | "about as many as an ordinary script" |

Highest null scripts (clean): Canadian syllabics 18.3, Cherokee 16.6, Phoenician 14.0, Syriac 11.7; lowest Gurmukhi 0.0, Devanagari 0.1. Scripts with 27 or fewer letters were used whole: Tamil 23, Hebrew 27, Gothic 27, Ogham 21, Phoenician 22, Kharoshthi 16.

**Extended (secondary):** 62 twin pairs among 80 traced glyphs (clean; fast-hand 55). Pooled-script null inventories of 80 letters (30 draws): 26.0 (sd 15.0); Voynich at the 97th percentile, z +2.4. Same G2 caveat; most extended pairs involve single-crop odd codes (one drawing each).

## Pairs

### Core, master level (clean): 16 pairs, none confirmed

"B is A ..." = transform A this way and it lies on B. Images: `results92/twins.png` (A | B | A transformed | overlay).

| A | B | B is A ... | ratio | D_id / D_best | tiers | crop level (clean) | fast-hand master |
|---|---|---|---|---|---|---|---|
| a | l | mirrored, rotated 70 | 0.44 | 0.60 / 0.26 | multi / multi | not twin (ratio 0.73, TI 1.04) | twin (mirror+60) |
| c | n | mirrored, rotated 280 | 0.50 | 0.46 / 0.23 | derived / multi | no c crops | twin (mirror+270) |
| c | y | rotated 260 | 0.46 | 0.41 / 0.19 | derived / multi | no c crops | twin (rot265) |
| g | v | mirrored, rotated 225 | 0.55 | 0.72 / 0.39 | single / single | no v crops | - |
| i | v | rotated 200 | 0.66 | 0.81 / 0.53 | multi / single | no v crops | - |
| k | m | mirrored, rotated 350 | 0.69 | 0.49 / 0.34 | multi / multi | not twin (ratio 0.90, TI 1.04) | - |
| k | ch | rotated 115 | 0.52 | 0.80 / 0.42 | multi / multi | not twin (ratio 0.67, fails nearest, TI 1.33) | twin (mirror+75) |
| l | ch | mirrored, rotated 85 | 0.38 | 0.93 / 0.35 | multi / multi | not twin (ratio 0.63, fails nearest, TI 1.29) | twin (mirror+90) |
| m | x | rotated 130 | 0.57 | 0.72 / 0.41 | multi / single | no x crops | - |
| m | ch | mirrored, rotated 265 | 0.46 | 0.81 / 0.37 | multi / multi | not twin (ratio 0.64, fails nearest, TI 1.22); **twin in fast-hand crops** (mirror+265, TI 1.18) | twin (mirror+280) |
| n | s | rotated 25 | 0.58 | 0.40 / 0.23 | multi / single | not twin (ratio 0.96) | - |
| n | v | mirrored, rotated 205 | 0.47 | 0.67 / 0.31 | multi / single | no v crops | - |
| n | y | mirrored, rotated 170 | 0.51 | 0.45 / 0.23 | multi / multi | not twin (ratio 0.92) | twin (mirror+175) |
| r | v | rotated 60 | 0.34 | 0.65 / 0.22 | multi / single | no v crops | - |
| s | v | rotated 75 | 0.34 | 0.68 / 0.23 | single / single | no v crops | - |
| x | ch | mirrored, rotated 65 | 0.49 | 1.00 / 0.49 | single / multi | no x crops | - |

Fast-hand adds n-q (mirrored, rotated 165), not in the clean list. Pairs found in both renderings with transforms within 15 degrees: a-l, c-n, c-y, l-ch, m-ch, n-y (k-ch is found in both but with a different transform: rot115 vs mirror+75).

**Crop level only** (clean): r-ch, ch = r rotated 110 (ratio 0.54, TI 1.16), not a master-level pair. Fast-hand crops: m-ch (above). Prereg: a pair is confirmed only if it passes at master level and at crop level in the clean rendering. **Confirmed: 0. Robust: 0.**

The v master was drawn from f57v ring crops (round 30 v2); its pairs (g-v, i-v, n-v, r-v, s-v) also have no text crops and are the weakest calls.

### Extended (secondary)

Full list in `results92/twins.json` (`voynich.clean.extended.twins`) and in the figure. Dominated by pairs among odd codes (@134 with @136, @145, @166, @174; @145 with @152, @164, @165; @136-@166 rot180; @171-@196 rot285, and others). Base-letter pairs beyond the core: f with @131, @132, @163, @181; d-@164; e-plume; q-@136; k-@191; i-@172; ckh/cph-@162; gallows variants with odd codes (t_hook with @135 and @174; p_flatbar with @152 and @180; p_mixed with @135 and @172; t_flatbar-@194). All single-crop candidates, not crop-checked.

## (a) Text behaviour of the master-level pairs

Corpus 10b running text, compounds split into drawn glyphs; percentiles among all 300 pairs of the 25 core glyphs with at least 50 occurrences. JS = position-profile divergence; swap = share of word types where swapping the glyph gives another existing word type.

| pair | position JS (pct) | left / right context pct | swap (pct) | reading | positions (initial / medial / final) |
|---|---|---|---|---|---|
| a - l | 0.37 (0.58) | 0.71 / 0.79 | 0.018 (0.31) | no distinct pattern | a .14/.85/.00; l .13/.30/.55 |
| c - n | 0.93 (0.95) | 0.91 / 0.87 | 0.000 (0.03) | complementary | c .55/.45/.01; n .00/.01/.99 |
| c - y | 0.71 (0.77) | 0.39 / 0.57 | 0.119 (0.71) | no distinct pattern | y .09/.03/.87 |
| k - m | 0.86 (0.89) | 0.64 / 0.74 | 0.018 (0.31) | complementary | k .13/.86/.01; m .00/.03/.96 |
| k - ch | 0.15 (0.38) | 0.55 / 0.18 | 0.124 (0.73) | no distinct pattern | ch .55/.45/.00 |
| l - ch | 0.39 (0.60) | 0.65 / 0.46 | 0.067 (0.55) | no distinct pattern | |
| m - ch | 0.90 (0.93) | 0.87 / 0.79 | 0.006 (0.19) | complementary | m in a line-final word 0.70 |
| n - s | 0.41 (0.61) | 0.88 / 0.21 | 0.037 (0.42) | no distinct pattern | s .39/.11/.36 |
| n - y | 0.06 (0.22) | 0.98 / 0.04 | 0.011 (0.25) | no distinct pattern | both word-final |
| r - ch (crop-level only) | (0.71) | | (0.43) | no distinct pattern | |

Pairs with v or x (too rare) and g are not eligible. Reference, Bede: b-d, b-p, b-q, d-p, d-q, p-q, n-u all read "no distinct pattern" (position JS percentiles 0.13-0.77, swap 0.11-0.88). So in Latin a real twin pair is not marked by text behaviour either; this readout would not separate twins from non-twins even if the shape part had worked (`results92/text.json`).

## (b) f57v ring signs (ring-only, separate from inventory twins)

`results92/ring.json`; 77 crops (ring 3 x 4 repeats, plus f57v.4, f57v.5, f66r).

- **Metric on ring crops:** in the strip frame (ring turn removed) the nearest upright core master is the transcribed glyph in only 9 of 77 crops clean (5 fast-hand). In the page frame, the turn that best brings a letter's own master onto the crop agrees with the ring-geometry turn within 20 degrees in 15 of 33 crops (median error 23 degrees). The ring crops are small and blurred (round 26); the metric is weak on them.
- **The project owner's case (ring 3, repeat 4, position 9; tilt on the page 85 degrees clockwise):** in the strip frame its nearest upright master is **p** (D 0.49 clean, 0.57 fast-hand); the transcription has p in repeats 3-4. Once the ring turn is taken out it reads as an ordinary p-type gallows, which fits "it only looked new because ring text runs around a circle". Repeats 1-3 at the same position are nearest ch, f, f (clean).
- **Ring signs whose page appearance matches a text glyph only after a turn:** all of them by construction (every ring sign is tilted by its position on the circle).
- **Ring-only rotation candidates** (strip frame still prefers a turned/mirrored master by ratio <= 0.70): 40 of 77 clean (39 fast-hand). Rare codes @169 3/5, @170 2/5, @171 2/5, @172 5/6 (12 of 21); ordinary letters 28 of 56 (l, r, o, m, f, t ...). The rare signs are flagged at the same rate as ordinary letters, so none is shown to be a rotated text glyph. @172 is nearest v (or v turned) in 3 of its 6 crops (strip frame), but the v master itself was drawn from these ring crops (circular).

## Deviations

1. **Null pool 35 scripts, not 37:** runic and malayalam had fewer than 8 renderable letters with the fonts on this machine (the round-45 README also reports 35).
2. `lib92.py` changed after the prereg merge without changing any number: (i) binds the live `t451` / `s271` modules (`pair_hudd` reloads them; the Shape class could not be pickled for the crop step); (ii) `fast_src` falls back to the clean shape if fast-hand leaves no ink; (iii) `cross()` added so the G2 augmented inventory reuses the core tensor; (iv) `twins()` takes an optional random generator for the single-random-transform baseline (prereg section 4b).
3. Bede for the text reference loaded from the corpus-10b file (`version="10b"`); same Bede text, the round-10 corpus file is not on this machine.
4. **Tier labels:** `results92/twins.json` `tiers` shows c and h as "multi" (the first code checked crop count before status); they are v2 "derived" and labelled so in this report. Code fixed; tiers enter no rule.
5. `results92/tensors.npz` (54 MB, all transform tensors) is not committed; rerun `scripts92/921_twins.py` (about 22 minutes, 2 processes).

## Limits

- G2 failed: on real handwriting this shape metric cannot reliably tell "same glyph, turned" from "another glyph", so a master-level twin call is a statement about two smoothed master drawings, not about the scribe's glyphs.
- Masters are thick filled outlines; the overlays in `twins.png` show how loose the fits are (D_best 0.19-0.53 against about 0.04-0.17 for Latin font twins).
- Crops are chosen by ink quality only; some are wrong or truncated (e crops are mostly the c-stroke, several g and h crops are neighbours), which raises within-glyph distances and makes twin index > 1 easier.
- Hu moments are rotation-invariant; the transform signal comes from chamfer, aspect and topology.
- A shape twin would not show that one glyph was derived from the other, nor that they share a value.

## Files

- Scripts: `scripts92/lib92.py`, `920_crops.py` (real crops), `921_twins.py` (G1, G2, masters, nulls, baselines; about 22 min), `922_croplevel.py` (crop-level check; about 6 min), `923_text.py`, `924_ring.py`, `925_figure.py`.
- Results: `results92/metric.json`, `controls.json`, `twins.json`, `nulls.json`, `crops.npz` + `crops_meta.json`, `crops.json`, `crop_median_tensor_{clean,fast_hand}.npy`, `text.json`, `ring.json`, `twins.png`, logs.
