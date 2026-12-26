> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 45 preregistration: Voynich glyph shapes vs Gothic letterforms, abbreviation signs, neumes, masons' and merchants' marks (issue #123)

Written and committed before any Voynich-to-reference distance was computed. Reference sets were built first (`scripts45/450_build_refsets.py`, data only). Describes shapes only: no meanings, no decipherment.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

Dated additions to this prereg (2026-11-21, before measuring): masons' marks, merchants' marks and 8-orientation tests were added at the coordinator's request after the reference-set build and before the first distance was computed. They are in the primary family below, not exploratory.

## Question

Do Voynich glyph shapes sit closer to (a) Gothic book-hand letters, (b) Latin scribal abbreviation signs (Cappelli), (c) chant neumes, (d) Rziha masons' marks and lodge grids, (e) Hudd's Bristol merchants' marks, than to the letters of 37 unrelated scripts, once complexity is matched?

## Query shapes

Primary: every non-empty glyph SVG of `results30/glyphs/` (125 of 130; b j u w z are empty, untraced) plus the 23 part SVGs of `results30/parts/` (group "V30", about 148 shapes, rasterised in their 1600x3100 frame and cropped to the ink box). Robustness: the 120 round-22 class prototypes (`results22/prototypes`), reported separately, not in the primary family. Status of each glyph (good / fair / poor / derived) is carried into the tables; `poor` glyphs are flagged.

## Reference sets (all in `data45/` or `data32/`, `data31/`)

| Set | Glyphs | Source | pre-1450 |
|---|---|---|---|
| gothic_textura_fonts | 158 | UnifrakturMaguntia, Texturina, Grenze Gotisch (OFL) | partly (typefaces modelled on Gothic hands, not facsimiles) |
| gothic_fraktur_fonts | 157 | Pirata One, UnifrakturCook, Fruktur (OFL) | partly; Fraktur forms are 16th c. |
| cappelli_abbrev_signs | 52 | hand-drawn signs cut from Cappelli, Lexicon abbreviaturarum (1901 German-language edition, Internet Archive lexiconabbreviat00capp), intro pp. XXVI-XXXV | partly (drawn 1901 after medieval MSS, esp. Gothic) |
| abbrev_unicode | 13 | data32 scribal_abbreviation (12) + tironian et | yes (sign classes) |
| neumes_square_greciliae | 90 | Gregorio Greciliae font (OFL) | partly (square notation 12th c.+, 20th-c. outlines) |
| neumes_adiastematic | 294 | Gregorio gregall (St Gall, Einsiedeln) and grelaon (Laon), 10th-11th c. | yes |
| masons_all / masons_pre1450 / masons_grids | 1136 / 169 / 14 | data32 masons_marks (Rziha 1881/83); pre1450 = Rziha's Romanesque, Byzantine, Roman plates; Gothic plates are `unverified` and not in the subset | as flagged |
| merchants_all / merchants_pre1450 | 488 / 241 | data31 Hudd 1911; pre1450 = year < 1450 from the entry | as flagged |
| cistercian | 36 | data32 | yes |
| freemasonic_later | 27 | pigpen (26) + square and compasses, drawn by the builder | **no: 17th-18th c., labelled later** |

Not built: **lodge seals** (Strasbourg/Regensburg lodge books, 1459 Regensburg Steinmetzordnung). Searches of Wikimedia Commons (queries: Steinmetz Bruderschaft Siegel, Steinmetzordnung 1459 Regensburg, Bauhuette Siegel Strassburg, Steinmetzzeichen Zunftsiegel, masons lodge seal medieval) and the Internet Archive found no verifiable public-domain image of a pre-1500 lodge seal, so none is included. Rziha's Taf. 68 grids (19th-c. reconstruction of lodge geometry) are the only lodge-level objects. Cursiva and bastarda: no free face found; the Gothic sets are textura and Fraktur only. Gothic (Hufnagel) neumes: no free font. f116v (Latin script in the same codex): no glyph extraction exists; not done.

## Metric (round-27 definitions, imported not reimplemented)

`scripts27/271_shape_sheet.py`: ink mask, bbox crop, 40 px fit in a 48 px frame, `D_shape = 0.5 (D_hu / m_hu + D_chamfer / m_ch)` with m_* the medians over Voynich-vs-null-letter pairs (so D=1 is a typical random pair). Added here, **stroke-structure descriptor** from the same normalised mask and Zhang-Suen skeleton: connected components, holes, skeleton end points, junction clusters, skeleton length / FIT, log aspect ratio. `D_str` = mean over the 6 dims of |difference| / (median absolute difference over Voynich-vs-null pairs). Combined `D = 0.5 (D_shape + D_str)`. Ascender/descender are NOT in the descriptor: mark, grid and Cappelli sets have no baseline. A descriptive table of ascender/descender classes (Voynich glyphs vs Gothic Latin letters, from font and frame geometry) is given separately. "Ligature joins" are covered by components and junction clusters.

Orientations: each reference glyph in 8 orientations (4 rotations x mirror). Two modes: **upright** (orientation 0) and **8-orientation** (per glyph min over the 8). The null gets exactly the same treatment in each mode.

## Null and tests

Null pool: letters (non-numeral code points) of the 37 scripts of round 27 (`script_pool(cap=36)`, about 1,100 glyphs; each in the same mode). Statistic for a set R: `T(R)` = mean over query shapes of the minimum D to any glyph of R. Test: label permutation of R-glyphs versus null-pool glyphs (B = 2,000, one-sided, `p = (1 + #{T_perm <= T_obs}) / (B + 1)`), reported as mean, null mean, sd, z, ratio. Two versions: **plain** (one stratum) and **complexity-matched** (labels permuted within strata of skeleton length, pooled quintiles x has-hole x has-junction, so R keeps its own complexity profile). **Primary = complexity-matched, combined D**; mode primary = 8-orientation for mark/seal/grid/cistercian/pigpen sets and upright for letter, abbreviation and neume sets. Holm correction across the 15 primary set tests. Everything else (shape-only, structure-only, plain, the other orientation mode) is secondary and labelled so; no secondary result can rescue a failed primary.

A set "matches" if its primary Holm-adjusted p < 0.05.

## Per-glyph masons' test (the project owner's request)

For every query shape: best mark among all 1,136 Rziha marks + 14 grids over 8 orientations (id, orientation, place, period text, D) and a chance probability = fraction of complexity-matched null-script glyphs (same stratum as the query) whose best D to the same marks over 8 orientations is <= the query's. Reported: how many of the ~148 shapes have p < 0.05 against 5% expected, and the same fraction for null glyphs scored against the other null glyphs' strata (false-positive calibration). Same table for Hudd marks and for the pre-1450 subsets.

## Specific pairings (each reported as closer / not closer than null)

Chance for a pair = fraction of complexity-matched null-script glyphs u with D(u, target) <= D(v, target) (pair p) and the best-of-set version (fraction with best D to the whole target set <= v's best). Also the rank of the target among all members of its set for v. Pairs: y vs ꝰ (-us); the EVA 4 glyph (parts `four_head`, glyph `at` codes if any) vs q-forms (Cappelli q signs and ꝗ ꝙ); gallows (k, t, p, f, lig_ckh, lig_cth) and p_flatbar vs p-forms with bars (ꝑ ꝓ and Cappelli p signs); plume and lig_sh vs superscript curl / er-hook (Cappelli signs whose OCR gloss contains "er"); ÷ (est) vs the Voynich glyphs (reverse direction: rank of the nearest Voynich glyph to ÷); f57v_d_part vs Rziha Taf. 58 no. 6 (id `rziha.t58.06`; index on the plate in reading order, the plate has no OCR'd printed numbers); at196 and at132 vs Hudd 211; f_flatbar vs Hudd 161; t_hook vs Cistercian 99 (composite of cistercian.9 and cistercian.90 on one stem). Pairs are the project's and the project owner's proposals, not derived from this data; no multiplicity correction is claimed for them (the number tested is stated).

## Controls (must pass before any Voynich number is quoted)

1. **Documented-derivation positive control**: Gothic textualis letterforms descend from Caroline minuscule (and Fraktur from textura). Latin lowercase a-z (three fonts) must retrieve the same letter in the textura set above chance (1/26) and have T below the null; Fraktur letters (UnifrakturCook) must retrieve the same letter in the textura set. Latin p, q, r must retrieve ꝑ/ꝓ, ꝗ/ꝙ, ꝛ among the 13 abbreviation signs more often than chance (these signs are letter + stroke; documented in Cappelli).
2. **Planting**: random Voynich shapes warped (rotation 6 deg, scale 0.9, shear as in round 27) are added to a set (up to 30); the test must reach p < 0.01. For orientation sets the planted shape is also rotated 90 deg and must be recovered.
3. **Null-as-set calibration**: each of the 37 null scripts used as R against the pool of the other 36 (500 permutations): false-positive rate at p < 0.05 should be near 5%.
4. **Negative control**: neume and Fraktur sets are not expected to match masons' geometry; reported, not required.
If a control fails, the affected set verdict is reported as not interpretable.

## Limits stated in advance

Font-derived sets are modern outlines; Cappelli signs are 1901 drawings; Rziha and Hudd marks are automatic cuts from scans; Voynich glyph SVGs are traces (many `fair`); 40 px normalisation removes stroke weight; geometric sets (lines, circles, crosses) match generic shapes easily, which the complexity stratification only partly removes. A shape match is not evidence of contact, derivation or meaning.

## Deviations (dated 2026-11-21, after a 200-permutation debugging run and before the full run; nothing below changes the primary family)

1. The debugging run showed the null-as-set calibration is conservative: of 37 null scripts used as R, about a third have p = 1.0 and none p < 0.05. The pooled-label permutation draws pseudo-sets that mix many scripts, which is more diverse than any single coherent set, so it gives a coherent set (one script, one font family, one mark corpus) a handicap. The primary test stays as registered, but its verdict "no match" cannot be read as "closer than any alphabet would be". Added, **exploratory and labelled so**: a coherent-script comparison (`coherent_null.json`): T over 300 random 20-subsets of R against the same statistic for each of the 37 real scripts; reported as the rank of R among the 38 sets and z over the 37 scripts. With 37 scripts the smallest attainable p is 1/38, so it cannot pass Holm and is used only to describe where each set sits relative to real alphabets.
2. Permutation count: B = 2,000 for the primary family, 400 for secondary variants, 500 for calibration (as registered for the primary family; the others were not registered).
3. The debugging run found 153 query shapes (130 glyph SVG files minus those with no ink, plus 23 parts), not "about 148".
4. Null pool actually built: 1,140 glyphs from 35 scripts (the round-27 builder finds a covering font for 35 of its 37 script ranges on this machine), not 37. The query count 153 includes all 130 glyph SVG files (the five small files b j u w z still hold a path and were not dropped).
5. **Placeholders excluded.** The first look at `nearest.png` showed that the 70 glyphs with status `untraced` in `results30/glyph_table.json` are not traced shapes: their SVG is a framed box with the @-code number in it (and b, j, u, w, z likewise). They were queries in the debugging run and the first full run; they are removed (a placeholder box matches boxes and digits, not Voynich writing). Queries are now the 60 traced glyphs (status good, fair, poor, derived, composite, alias) plus 23 parts = 83. The first full run's numbers (153 queries) are kept in `results45/first_run_with_placeholders/` for transparency; every number in the report is from the 83-query run. This changes the query set, not the tests, the nulls or the family.
