> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 45: Voynich glyph shapes vs Gothic letterforms, abbreviation signs, neumes, masons' and merchants' marks (issue #123)

Preregistration: `scripts45/PREREG45_SCRIPT_SHAPES.md` (committed before any distance was computed; five dated deviations are listed at its end, including one that changed the query set after the first look at the contact sheet). Scripts: `450_build_refsets.py` (reference sets), `451_shape_test.py` (all tests), `452_merge_symbollab.py` (Symbol Lab merge). Numbers: `results45/set_tests.json`, `coherent_null.json`, `controls.json`, `pairs.json`, `marks_per_glyph.json`, `per_glyph_masons_all.csv`, `per_glyph_merchants_all.csv`, `asc_desc.json`; contact sheet `results45/nearest.png`.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

## Verdict

1. **No reference set is closer to the Voynich glyphs than the letters of unrelated scripts.** Primary family (15 set tests, complexity-matched, combined shape + stroke-structure distance, Holm): no set has a Holm p below 1.000 (smallest raw p 0.42); the set-level z is positive (farther than null) for 14 of 15 sets and within +/-0.5 of zero for the two sets that contain the Cappelli signs (`cappelli_abbrev_signs` z +0.4, `abbrev_all` z -0.2, raw p 0.65 and 0.42). Gothic typefaces (textura, Fraktur) are farther than the null (z +6.8, +6.8; all 315 glyphs z +8.9), square neumes too (z +6.2), the adiastematic neumes slightly (z +2.1). Masons' marks (all 1,136, z +12.6; the 169 Romanesque/Byzantine/Roman ones, z +10.1) and Hudd merchants' marks (z +14.4; pre-1450 subset z +11.3) are farther than the null in 8 orientations, and so are Rziha's 14 grids, Cistercian numerals and the later pigpen/square-and-compasses set.
2. **That "farther" is partly a property of the test, so read it as "no match", not as "anti-match".** The null pool mixes 35 scripts, which is more diverse than any one coherent set. The null-as-set calibration shows it: of 35 scripts tested as the set, none reached p < 0.05 and 16 of 35 had p of 0.99 or more. The exploratory coherent-script comparison (random 20-subsets of the set against the same of each real script; 35 scripts had a font here) puts the sets in a more neutral place: Gothic typefaces rank 8th to 13th of 36 (median or slightly better than an average alphabet), the abbreviation signs 2nd to 8th (Cappelli plus Unicode forms together are 2nd of 36, closer than 34 of the 35 real scripts; the smallest attainable p is 1/36 and it cannot survive Holm, so it is a hint, not a result), the adiastematic neumes 5th, square neumes 27th, masons' marks 25th-28th, Rziha grids, Hudd marks, Cistercian and pigpen 35th-36th (farther than typical alphabets). Nothing is "closer than a typical script" with any force.
3. **Orientation does not rescue the masons' marks.** Searching 8 orientations lowers the best distance for every set, and lowers it by about the same for the null (masons_all 0.438 to 0.396, null 0.396 to 0.340; gothic_all 0.513 to 0.413, null 0.438 to 0.360). Per glyph, the best Rziha mark has chance probability < 0.05 for 6 of 83 shapes (4.15 expected; the null glyphs themselves score 4.4%); Hudd marks 9 of 83; the pre-1450 Rziha subset 1 of 83. The strongest single hit among the 83 is `@176` vs Rziha `t67.08` (Pompeii/Samothrace, Roman, upright) with chance 0.014, across 83 shapes x 5 mark sets; it does not survive a multiplicity count. The f57v d part's best Rziha mark is `t59.17` (Hambacher Schloss, Pfalz, Romanesque, orientation m90), D 0.29, chance 0.15; Rziha Taf. 58 no. 6 (`t58.06`, Gelnhausen) is rank 76 of 1,136 for it (D 0.66, chance 0.18): not closer than null.
4. **Specific pairings: 17 of 19 not closer than null.** Closer at p < 0.05, uncorrected: gallows t vs p-forms with bars (rank 1 of 8, p 0.028; the nearest is the Unicode ꝑ), ÷ vs the Voynich glyph at170 (p 0.021; a bar with two dots is a trivially simple shape, and this is the best of 83 Voynich shapes), and t_hook vs Cistercian 99 upright (p 0.045; with 8 orientations p 0.084). Nineteen pairs were tested; one to two hits at 0.05 are expected by chance, and none passes a Bonferroni threshold of 0.0026. y vs ꝰ is rank 2 of 13 (p 0.28), not closer.
5. **The controls pass, with one weak spot.** Documented-derivation control: Latin lowercase a-z (3 fonts) retrieves the same letter in the textura set at 61.5% (chance 1.9%) and is far below the null (z -6.2, p < 0.001); Fraktur letters retrieve the same textura letter at 23.6% (z -6.0). Latin p, q, r retrieve the bar/hook forms (ꝑ ꝓ, ꝗ ꝙ, ꝛ ꝝ) 7 of 9 times (1.4 expected). Planting 30 warped Voynich shapes is detected for the textura set, square neumes, merchants' marks and Cistercian (p 0.002), **but not for masons_all (p 0.60): among 1,136 marks x 8 orientations the test cannot see 30 planted shapes.** So the masons_all "not closer" verdict is the weakest of the sets (the pre-1450 subset and the grid set, 169 and 14, were not planted; the first has the same problem at lower degree). The f116v internal reference was not done (no glyph extraction exists), lodge seals could not be built (below).
6. **Gregorian / Gothic, in the project owner's sense.** The sets that match the impression best are the hand-drawn Cappelli signs and the Unicode abbreviation forms (zero distance to the null, rank 2 of 36 among coherent sets), not Gothic typefaces or neumes. The sign classes that sit closest per glyph are the p-forms (ꝑ) for the t gallows and the con/us signs (ꝯ, ꝰ) for several round glyphs. This is a statement about 2-D outline similarity; it neither says the Voynich scribe used abbreviation signs nor that the glyphs mean anything.

## What was done

**Reference sets** (counts and dates in `data45/index.json`; per-sign source, licence and pre-1450 flag in `data45/<set>/index.json`; the new sets are also in `data32/symbollab_sets.json` for the Symbol Lab, 778 new items):

| Set | Signs | Source and licence | pre-1450 flag |
|---|---|---|---|
| gothic_textura_fonts | 158 | UnifrakturMaguntia, Texturina, Grenze Gotisch; SIL OFL 1.1 (Google Fonts) | partly: modern typefaces modelled on Gothic hands, not facsimiles |
| gothic_fraktur_fonts | 157 | Pirata One, UnifrakturCook, Fruktur; SIL OFL 1.1 | partly: Fraktur is 16th c. and later |
| cappelli_abbrev_signs | 52 | cut from the hand-drawn sign lists in the introduction (pp. XXVI-XXXV) of Cappelli, Lexicon abbreviaturarum (Leipzig, J. J. Weber, **1901 German-language edition**; Internet Archive `lexiconabbreviat00capp`; public domain). The earlier data32 note cites the 1912 edition; the scan used here is the 1901 one | partly: drawn 1901 after medieval MSS "especially Gothic" per Cappelli; individual forms undated. Glosses are OCR (unreliable) |
| neumes_square_greciliae | 90 | Gregorio 6.2.0 Greciliae font (Caeciliae adaptation); SIL OFL 1.1 | partly: sign classes of square notation (12th c. on), 20th-c. outlines |
| neumes_adiastematic | 294 | Gregorio `gregall` (drawn from St Gallen and Einsiedeln MSS via e-codices) and `grelaon` (Laon); SIL OFL 1.1 | yes (10th-11th c.) |
| freemasonic_later | 27 | pigpen (26) + square and compasses, drawn by the builder (CC0) | **no, LATER (17th-18th c.)**: only because the project owner asked for masonic signs; speculative Freemasonry is not operative medieval masonry |
| existing: abbrev_unicode 13, cistercian 36, masons_all 1,136 / pre-1450 (Romanesque, Byzantine, Roman) 169 / grids 14, merchants_all 488 / pre-1450 241 | | data32, data31 | as flagged there; Rziha's Gothic plates stay "unverified", not pre-1450 |

Not built, with reasons. **Lodge seals** (Strasbourg/Regensburg lodge books, the 1459 Regensburg Steinmetzordnung): five Wikimedia Commons searches (Steinmetz Bruderschaft Siegel; Steinmetzordnung 1459 Regensburg; Bauhuette Siegel Strassburg; Steinmetzzeichen Zunftsiegel; masons lodge seal medieval) returned only journal volumes and unrelated finds, and I found no verifiable public-domain image of a pre-1500 lodge seal; none is included and no claim is made about seals. **Cursiva and bastarda**: no freely licensed face found, so "Gothic" here means textura and Fraktur typefaces plus Cappelli's drawn signs. **Gothic (Hufnagel) neumes**: no free font. **f116v**: no glyph extraction. **Hand-vectorised plates of a medieval Gothic alphabet** would be the stronger reference and were not made.

**Queries**: 60 traced Voynich glyphs (status good, fair, poor, derived, composite, alias) from `results30/glyphs` plus 23 parts from `results30/parts` = 83 shapes. The 70 `untraced` glyphs are placeholder boxes with the @-code number drawn in them; they were wrongly included in the first run (153 queries; its outputs are in `results45/first_run_with_placeholders/`) and excluded after the contact sheet showed boxes matching boxes (prereg deviation 5). Robustness: the 120 round-22 class prototypes give the same pattern (all sets z > 0 except abbrev_unicode z +1.5; `results45/set_tests.json`, key `V22`).

**Metric and test**: round-27 shape distance (Hu + skeleton chamfer, medians from Voynich vs Latin/Greek letters) plus a stroke-structure descriptor (components, holes, end points, junction clusters, skeleton length, aspect), combined 50/50. Set statistic: mean over queries of the minimum distance to the set. Null: 1,140 letters of 35 scripts, same orientation mode. Test: label permutation (2,000), plain and complexity-matched (skeleton length quintile x hole x junction strata). Primary = matched, combined; 8 orientations for the mark/grid/Cistercian/pigpen sets, upright for the letter, abbreviation and neume sets; Holm over 15.

## Primary table (83 queries, matched null, combined distance)

| Set | mode | T | null mean ± sd | z | p | Holm p | coherent rank /36 | coherent z |
|---|---|---|---|---|---|---|---|---|
| gothic_textura_fonts | up | 0.559 | 0.491 ± 0.010 | +6.8 | 1.000 | 1.000 | 13 | -0.3 |
| gothic_fraktur_fonts | up | 0.546 | 0.473 ± 0.011 | +6.8 | 1.000 | 1.000 | 8 | -0.4 |
| gothic_all | up | 0.513 | 0.438 ± 0.009 | +8.9 | 1.000 | 1.000 | 8 | -0.4 |
| cappelli_abbrev_signs | up | 0.561 | 0.556 ± 0.014 | +0.4 | 0.651 | 1.000 | 5 | -0.5 |
| abbrev_unicode (13) | up | 0.706 | 0.667 ± 0.023 | +1.7 | 0.949 | 1.000 | 8 | -0.4 |
| abbrev_all (65) | up | 0.531 | 0.533 ± 0.013 | -0.2 | 0.420 | 1.000 | 2 | -0.6 |
| neumes_square_greciliae | up | 0.630 | 0.551 ± 0.013 | +6.2 | 1.000 | 1.000 | 27 | 0.0 |
| neumes_adiastematic | up | 0.479 | 0.462 ± 0.008 | +2.1 | 0.977 | 1.000 | 5 | -0.4 |
| masons_all (1,136) | e8 | 0.396 | 0.340 ± 0.004 | +12.6 | 1.000 | 1.000 | 25 | 0.0 |
| masons_pre1450 (169) | e8 | 0.499 | 0.413 ± 0.009 | +10.1 | 1.000 | 1.000 | 28 | 0.0 |
| masons_grids (14) | e8 | 1.037 | 0.783 ± 0.038 | +6.7 | 1.000 | 1.000 | 35 | +2.2 |
| merchants_all (488) | e8 | 0.564 | 0.435 ± 0.009 | +14.4 | 1.000 | 1.000 | 35 | +1.6 |
| merchants_pre1450 (241) | e8 | 0.616 | 0.487 ± 0.011 | +11.3 | 1.000 | 1.000 | 35 | +1.9 |
| cistercian (36) | e8 | 0.835 | 0.556 ± 0.019 | +14.5 | 1.000 | 1.000 | 35 | +1.2 |
| freemasonic_later (27) | e8 | 0.804 | 0.538 ± 0.017 | +15.7 | 1.000 | 1.000 | 35 | +1.1 |

Lower D is closer; D = 1 is a typical random Voynich-letter pair. "Coherent rank" is the exploratory comparison (random 20-subsets of the set against the same for each real script; rank 1 = closest of the 36 sets = the set plus 35 scripts; `coherent_null.json` names the field `rank_among_38`, a leftover from the planned 37 scripts, read it as out of 36). Shape-only and structure-only versions are in `set_tests.json`: shape-only z is near zero for abbrev_all (-0.8 upright, -1.6 with 8 orientations, p 0.05), merchants_all (+0.1), abbrev_unicode (-0.2), merchants_pre1450 (-0.2); the merchants' marks lose on structure (they have rings, shields and many components), z +13 to +16.

## Per-glyph masons' marks (the project owner's request: every shape vs all 1,136 marks + 14 grids, 8 orientations)

Full tables: `per_glyph_masons_all.csv`, `per_glyph_merchants_all.csv`, `marks_per_glyph.json` (all five mark sets, also upright). Chance = fraction of complexity-matched null-script glyphs (same stratum as the query, scored against the same marks in 8 orientations) with an equal or better best match. Shapes with chance < 0.05:

| Query | best Rziha mark | orientation | D | chance | place and period (as printed on the plate) |
|---|---|---|---|---|---|
| g:at176 | t67.08 | r0 | 0.19 | 0.014 | Pompeji; Samothrake, Roman |
| g:p_mixed | t48.07 | r0 | 0.17 | 0.016 | Münster zu Ulm, Gothic (not dated) |
| g:at134 (poor trace) | t35.13 | m180 | 0.21 | 0.021 | Stiftskirche zu Stuttgart, Gothic |
| g:at180 | t27.17 | r180 | 0.23 | 0.034 | Moritzburg, Halle, Gothic |
| g:at206 / g:at243 (same glyph, alias) | t35.10 | m0 | 0.23 | 0.040 | Stiftskirche zu Stuttgart, Gothic |

Among Hudd marks: `@135` vs Hudd 161 (m180, D 0.26, chance 0.005), p_mixed vs Hudd 161 (m0, 0.016), `@176` vs 300, `@206`/`@243` vs 134, `lig_cth` vs 398, `@152` vs 336, `lig_ckh` vs 313, `@180` vs 330. Count with chance < 0.05: Rziha 6 of 83 (expected 4.15), Hudd 9 of 83 (4.15; the Hudd test is anticonservative in one respect: the shape-only z is about 0 for the set, and these glyphs are mostly the plain-stroke ones that fit rings-and-staffs), Rziha pre-1450 1, Rziha grids 1 (`lig_sh` vs Schlüssel I, chance 0.021, the grids being large frames). Nothing here is corrected for 83 queries x 5 sets; the matched-null cells have only 17 to 194 null glyphs, so the smallest attainable chance for some shapes is 1/18. Because the chance is estimated from the same 8-orientation min, "more orientations, more chance matches" is already in the null.

## Specific pairings (19 tested; "closer" = chance < 0.05, uncorrected)

| Pair | mode | D to target | rank of target in its set | best in set (D) | chance (this pair / best of set) | verdict |
|---|---|---|---|---|---|---|
| y vs ꝰ (-us) | up | 0.566 | 2 of 13 (best ꝯ 0.486) | ꝯ | 0.28 / 0.46 | not closer |
| EVA 4 head (part) vs q-forms (4 Cappelli q signs + ꝗ ꝙ) | up | 0.889 | 1 of 6 | Cappelli XXXIV_00 | 0.88 | not closer |
| p_flatbar vs p-forms with bars (4 Cappelli + ꝑ ꝓ) | up | 0.660 | 1 of 8 | Cappelli XXXIII_04 | 0.50 | not closer |
| gallows k / p / f vs p-forms | up | 0.568 / 0.465 / 0.241 | 1 of 8 each | ꝑ, ꝑ, Cappelli XXXIII_07 | 0.13 / 0.14 / 0.11 | not closer |
| gallows **t** vs p-forms | up | 0.382 | 1 of 8 | ꝑ | **0.028** | closer (uncorrected) |
| lig_ckh / lig_cth vs p-forms | up | 0.520 / 1.177 | 1 of 8 | Cappelli XXXIII_04 | 0.21 / 0.67 | not closer |
| plume, lig_sh vs er-hook signs (23 Cappelli signs whose OCR gloss has "er") | up | 0.605 / 0.683 | 1 of 23 | Cappelli XXVII_03 / XXXV_01 | 0.58 / 0.77 | not closer |
| f57v d part vs Rziha Taf. 58 no. 6 (`t58.06`) | e8 | 0.659 | 76 of 1,136 | `t59.17` m90 (0.295) | 0.18 / 0.15 | not closer |
| @196 vs Hudd 211 | e8 | 1.737 | 248 of 488 | Hudd 260 (0.443) | 0.98 / 0.30 | not closer |
| @132 vs Hudd 211 | e8 | 1.253 | 159 of 488 | Hudd 472 (0.497) | 0.33 / 0.56 | not closer |
| f_flatbar vs Hudd 161 | e8 | 0.937 | 36 of 488 | Hudd 421 (0.416) | 0.68 / 0.14 | not closer |
| t_hook vs Cistercian 99 (9 + 90 on one stem) | e8 / up | 0.635 | 1 of 37 | 99 itself | 0.084 / 0.045 | not closer / closer (uncorrected) |
| ÷ (est) vs the Voynich glyphs, reversed | up | nearest at170 0.932 | | at170, then y_tail, at169 | 0.021 | closer (uncorrected) |

Notes: "p-forms", "q-forms" and "er-hook" groups are lists of Cappelli crops chosen by OCR gloss (printed in `pairs.json`, `groups`), so the groups are coarse. Rziha Taf. 58 no. 6 is the sixth mark on the plate in reading order (`t58.06`); the plate numbers were not OCR-readable. ÷ is a bar with two dots: any set of Voynich shapes will contain something near it, and the chance row says the nearest Voynich glyph is a little nearer than random scripts' nearest, on one comparison. One to two uncorrected hits are expected from 19 tests; none passes Bonferroni (0.0026).

## Controls

| Control | Result |
|---|---|
| Latin a-z (3 fonts) -> textura set, same-letter top-1 | 48 of 78 = 61.5%; chance 1.9%; set test z -6.2, p < 0.001 |
| Fraktur letters -> textura set, same-letter top-1 | 37 of 157 = 23.6%; chance 1.9%; z -6.0, p < 0.001 |
| Latin p, q, r -> abbreviation signs (ꝑ ꝓ / ꝗ ꝙ / ꝛ ꝝ), top-1 in family | 7 of 9; 1.4 expected |
| Planting 30 warped Voynich shapes | textura p 0.002; square neumes 0.002; merchants (rotated 90) 0.002; Cistercian (rotated) 0.002; **masons_all 0.60: not detected** |
| Null scripts as the set (35 scripts, 500 permutations) | 0 of 35 with p < 0.05 (expected about 2): the pooled null is conservative against coherent sets (see verdict 2) |
| Ascender/descender (descriptive; not in the distance) | Voynich base glyphs (n = 21): 29% with an ascender, 14% with a descender; textura Latin lowercase (n = 78): 10% and 27% |

Because the masons planting control failed, **the masons_all verdict is not interpretable beyond "no sign that the set is much closer than chance"**; the other sets' verdicts are interpretable at the power the controls show.

## Limits

- Modern outlines stand in for medieval letters in the Gothic and neume sets; Cappelli signs are 1901 drawings and OCR glosses are unreliable; Rziha and Hudd marks are automatic cuts from scans (misses, merged parts); Voynich glyphs are traces (the `fair` and `poor` ones carry trace error, and `at134` is `poor`).
- No cursiva, bastarda, Hufnagel, or real manuscript lodge seal; the Gothic result is for textura and Fraktur typefaces and Cappelli's signs.
- 40 px normalisation drops stroke weight; thin line marks (masons, merchants) and heavy pen strokes are compared by skeleton and moments only.
- The pooled null is more diverse than a single alphabet (calibration above); the coherent-script comparison is exploratory and cannot pass Holm.
- Per-glyph and pair chances are estimated from small matched cells (17 to 194 null glyphs) and are not multiplicity-corrected; the rank of the target is reported next to every pair.
- 35 of the round-27 37 scripts had a covering font here. Counts of "closer" hits are against expectation under chance and none is confirmed.
- A shape match is not evidence of contact, derivation or meaning, and its absence does not rule out any of them; no meanings are assigned.
