> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 99 preregistration: Voynich glyph shapes vs alchemical signs (issues #183, #181, #123)

Written and merged **before any round-99 Voynich-to-reference distance is computed**. The reference sets were built first (data only, `scripts99/990_build_alchemical_dated.py`, `scripts99/991_unicode_set.py`). Deviations go in the report's "Deviations" section. Describes shapes only: no meanings are assigned to any Voynich glyph and nothing is deciphered.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

## What was seen by eye before this file (disclosure; not certified)

Coordinator and the project owner, by eye: tin/Jupiter ♃ and the medieval Jupiter "4" form resemble the Voynich q (EVA q is the 4-like glyph); the Unicode TIN ORE sign 🜩 (U+1F729) is a Jupiter 4 with a small attached circle, i.e. like "4o" = EVA qo; DISTILL 🝠 (U+1F760) is a hooked ^, like the f57v ring-3 "v" and the f1r red V marks; SUBLIMATION 🝞 / PRECIPITATE 🝟 look like a bar with a bump (bench-gallows-like: cth, ckh); DISSOLVE 🝡/🝢 like the hooked f; RETORT 🝭 like 8 / EVA d. Caveat known in advance: the Unicode alchemical block was compiled from 17th-18th c. sign tables (Valentini 1704, the 1755 *Oraculum* and similar), about 250-350 years after the vellum (radiocarbon 1404-1438). No Voynich distance has been computed for any of these pairs in this or an earlier round.

## Question

1. **Set level.** Are Voynich glyph shapes closer to alchemical signs than to the letters of unrelated scripts, given the same rotation/mirror freedom and matched complexity? Separately for (a) the Unicode alchemical signs, (b) alchemical signs from dated sources before 1450, (c) from dated sources after 1450.
2. **Named cases.** Is each pair proposed above closer than complexity-matched null letters are?

## Reference sets

| Set | Content | Source | Date |
|---|---|---|---|
| **U** `alchemical_unicode` | Unicode Alchemical Symbols block U+1F700-1F773 (116) + the 7 planet/metal signs ☉ ☽ ♀ ♂ ♃ ♄ ☿ (U+2609 263D 2640 2642 2643 2644 263F), which Unicode tells users to use for the metals (tin = ♃) = 123 | Noto Sans Symbols (SIL OFL 1.1) renderings already in `data32/alchemical` and `data32/planetary_zodiac` | sign forms: compiled from 17th-18th c. tables; per-sign date unverified |
| **Dpre** `alchemical_dated_pre1450` | 85 signs: Venice, Marc. gr. 299 sign lexicon (ff. 6-7), cut from Berthelot's 1887 photo-engraved Planches I-III | Berthelot, *Collection des anciens alchimistes grecs*, Introduction (Paris 1887), Internet Archive `collectiondesanc01bert`, public domain | MS end 10th / start 11th c. (Berthelot; he notes some signs on the plates were added in the 13th-15th c.; only the first, original sign of each row was cut) |
| **Dlater** `alchemical_dated_later` | 22 signs: Paris BnF gr. 2327 ff. 17r-17v, inline signs in running text (Berthelot Planches V-VI) | same | copied 1478 |

The build also cut 6 apparatus FIGURES (Berthelot figs. 15-17, 19, 37: drawings of stills and alembics, his own tracings, Marc. gr. 299, BnF gr. 2325 13th c., BnF gr. 2327). They are in the Symbol Lab sets but **not** in Dpre/Dlater for any test: they are pictures of vessels, not signs. No Latin pre-1450 sign table and no printed 17th-18th c. table could be cut (searches listed in `data99/alchemical_dated/README.md`); the 17th-18th c. tradition is represented by U only. The Greek lists label by their own conventions: in Marc. gr. 299 the Zeus/Jupiter sign is glossed *electrum* and the tin sign looks like the Hermes/Mercury sign; `sign` follows the source's gloss.

Symbola was not used: its licence (since v9, "free for personal use") does not allow redistribution of outputs as freely as OFL. Items flagged `partly` (date range straddling 1450) go to neither dated set and are listed only. The `jupiter_4form` schematic redraw in `data32/planetary_zodiac` is not a dated or Unicode form and is not in any set.

## Query shapes (Voynich)

- **Masters (primary group, n = 28):** the round-92 core inventory from `results30/v2` (EVA a c d e f g h i k l m n o p q r s t v x y + ch sh cth ckh cph cfh; c and h are `derived`) plus **qo as one unit**: the v2 q and o masters placed side by side as rendered by their common frame (q's ink columns, a gap of 0.15 x the o width, o's ink columns; vertical frame position kept).
- **Extended masters (secondary):** every traced v2 glyph (`lib92.voynich_masters()`), incl. gallows variants (p_flatbar, f_hook, ...), plume and odd @-codes.
- **Ring signs (primary group, n = 72):** the 72 ring-3 crops of f57v (18 positions x 4 repeats; `results26/f57v_symbols/crops.npz`, masks, strip frame).
- **f1r red marks (secondary group):** data56 clean traces `f1r_02`, `f1r_04` (red V with curled arms), `f1r_03` (red wavy stroke). `f1r_01` has no clean trace and is left out.

## Metric and freedom

Round-45 combined shape + structure distance D (`scripts45/451_shape_test.py` Shape/DB/Metric/descriptor) with the round-45 calibration constants as computed by `scripts92/lib92.metric()` (D = 1 is a typical random letter pair).

**Transforms are applied to the query**, never to the reference: mirror (left-right) or not, then rotation counter-clockwise by 0, 5, ..., 355 degrees (144 transforms, `lib92.TRANSFORMS`). References (alchemical signs and null letters) are upright. So every reference set and the null letters face exactly the same 144 versions of every query: equal freedom.

- **free mode (primary):** D_free(q, r) = min over the 144 transforms.
- **upright mode (secondary):** min over rotations -10..+10 degrees, no mirror (slant only).

Renderings: **clean** (primary) and **fast-hand** (`pair_hudd.fasthand`: closing, skeleton, spurs under 8% of height pruned, one uniform pen) applied to every query and every reference, null letters included (robustness).

## Null letters and complexity strata

Null pool: the round-27/45 script pool (`S.script_pool(cap=36)`, letters of 35-37 unrelated scripts, about 1,140 glyphs). Strata as round 45: skeleton-length quintiles (edges from the null pool, upright) x has-hole x has-junction (up to 20 cells), computed on the upright clean reference shape.

## 1. Set-level test (primary family)

T(R) = mean over the queries of a group of min over r in R of D_free(q, r). Label permutation of R members versus null letters **within strata** (R keeps its complexity profile), B = 2,000, one-sided, p = (1 + #{T_perm <= T_obs}) / (B + 1); reported with null mean, sd, z, ratio T/null mean.

**Primary family (6 tests):** {U, Dpre, Dlater} x {masters (28), ring signs (72)}, clean, free mode, matched. Holm across the 6. A set "is closer than null letters" for a group if its Holm-adjusted p < 0.05.

Secondary (labelled, cannot rescue a failed primary): plain (unstratified) permutation; upright mode; fast-hand; extended masters; f1r red marks; and the round-45 **coherent-script comparison** (T over 300 random k-subsets of R, k = min(20, |R|), against the same statistic for each null script; rank among the scripts + R, and z), because round 45 found the pooled-label permutation conservative for coherent sets.

## 2. Named cases

For a query (or a group of crops) v and a target sign with k forms in a set S: d_obs = min over the k forms of D_free(v, form) (for a group of crops: mean over the crops of that min). Null: B = 2,000 draws of k null letters, the j-th drawn from the stratum of the j-th form; d_null = the same statistic. p = (1 + #{d_null <= d_obs}) / (B + 1). Also reported: rank of the target among all members of S for v (is it the nearest alchemical sign?), the best transform, and the upright-mode and fast-hand versions (secondary).

| # | Target sign (U code point; dated forms by `sign` key) | Voynich query |
|---|---|---|
| N1 | tin ore (U+1F729; `tin_ore`) | qo unit |
| N2 | tin (U+2643 ♃; dated forms labelled tin: `m1_tin`, `m1_hermes_tin`) | q |
| N2b | the Jupiter sign in the dated lists (glossed electrum: `m1_jupiter`, `p5_jupiter_electrum`); U covered by N2 | q |
| N3 | distill (U+1F760; `distill`) | f57v ring-3 v (positions 5 and 11, 4 repeats, 8 crops, group) |
| N4 | distill | f1r red V (`f1r_02`, `f1r_04`, group) |
| N5 | sublimation (U+1F75E; `sublimate`) | cth |
| N6 | sublimation | ckh |
| N7 | precipitate (U+1F75F; `precipitate`) | cth |
| N8 | precipitate | ckh |
| N9 | dissolve (U+1F761, U+1F762; `dissolve`) | f_hook (v2 hooked f) |
| N10 | retort (U+1F76D; `retort`) | d |

Availability known from the build (before any distance): Dpre has tin, Jupiter sign, tin ore, sublimate (`aithalai`, sublimed vapours); Dlater has Jupiter sign and sublimate; neither dated set has a sign for distill, precipitate, dissolve, retort or gum (only apparatus drawings, excluded). Each row is run for every set (U, Dpre, Dlater) in which the target has at least one form; rows with no form are reported as "not available", not as negative. Holm across all named tests actually run (clean, free mode); pre-1450 and later reported in separate columns. A named pair is "closer than null letters" if Holm p < 0.05.

## 2b. Exploratory named case: GUM (picked by eye; added before any distance was computed; not in the Holm family)

the project owner (verbatim): [project hypothesis, see Research Questions in the ledger], with a screenshot of the Symbol Lab tile for the alchemical sign GUM (U+1F749: two mirrored 2/6-shaped curls flanking a small looped staff) next to the f30v line-1 paragraph opener. ZL f30v.1 reads `{c@132;h}s{c@133;h}ain`: the split bench gallows (round 35 groups G1a @132 = @216, G1b @133 = @196), two half-gallows with loops facing outward on their own c...h benches, s between them, i.e. a symmetric pair flanking a small central sign.

- **E1:** GUM (U+1F749; dated `gum` forms if found) vs the **f30v.1 opener cut whole** from the page image (`data99/split_openers`, `scripts99/995_split_openers.py`: both pieces, raised stems, loops, bar, and the s between them).
- **E2:** GUM vs the other split-bench openers cut whole, as a group. Only crops judged `usable` by eye on the contact sheet before any distance (f100v.14, f102r2.16, f99v.37; f30v.1 reported both alone and in the group) are in the group; the six `partial` crops (pale stems broken, or neighbouring text inside the box) are listed with their D but not tested. Most of these constructions hold several letters between the two pieces (e.g. `{c@132;h}dee{c@133;h}y`), unlike f30v.
- **E3:** GUM vs the composite **@132 + s + @133** built from v2 masters: at132, s, and at196 (round 35: @196 is drawn like @133 and has its role; there is no traced @133 master), side by side in their common frame with gaps of 0.15 x the s width.

Same statistic, null letters, strata, 144-transform freedom, clean primary / fast-hand and upright secondary as section 2. Reported with raw p and labelled exploratory; also the rank of GUM among all 123 U signs for each query. Positive control as PC3 (a warped, rotated GUM must find GUM). Earliest GUM form: none found in the dated sources (no gum sign in Marc. gr. 299 Pl. I-III or BnF gr. 2327 Pl. V-VI); GUM is tested against U only.

## 3. Controls (gates: if a gate fails, the affected readouts are reported as not interpretable)

- **PC1 alchemy-derived script (gate for set level):** 28 queries made by drawing 28 signs (seed 99) from a set, each warped as round 45 (scale 0.9, shear 0.12, rotate 6 degrees), then rotated by a seeded random angle (0-355) and mirrored with probability 0.5, then re-rendered with the fast-hand pen. The set-level test (matched, free mode, clean) against the set they came from must give p < 0.01. Run for U, Dpre and Dlater (Dlater has 22 forms, so its derived script uses all 22). **Cross-source version (reported, not gated):** queries derived from Dpre forms tested against U, and from U against Dpre: says whether a script derived from one tradition of these signs would be recognised by the other.
- **PC2 planted among null letters (gate for set level):** 10 warped + randomly rotated (as PC1) copies of primary Voynich masters added to a pseudo-set of 60 null letters drawn within strata; tested against the masters group as R. Must reach p < 0.01.
- **PC3 named-case machinery (gate for named cases):** for every named target form, a warped + randomly rotated + fast-hand copy used as the query of its own pair test (same set). Pass if p < 0.05 for at least 80% of targets.
- **Calibration (reported):** each null script used as R against the pool of the other scripts (masters group, matched, free, 500 permutations): false-positive rate at p < 0.05.
- **Negative control (reported):** Latin lower case a-z (Noto Sans) as a query group against U, Dpre, Dlater (not expected to be closer than null letters; Latin is in the null pool's neighbourhood only through Greek/Cyrillic look-alikes).

The project's text controls (Bede, Dante, encrypted Latin, Timm fake, shuffled Voynich) do not apply to a glyph-shape comparison; the null-script letters, the planted and derived positive controls and the calibration are the controls here (as in rounds 45, 61, 92).

## 4. Outputs

`results99/queries.json`, `results99/set_tests.json`, `results99/named.json`, `results99/controls.json`, `results99/per_query.csv` (nearest sign per set, transform, D, and nearest null letter), `results99/nearest.png` (contact sheet: each query with its nearest sign from U, Dpre, Dlater, transformed as matched, and its nearest null letter). Symbol Lab sets added to `data32/symbollab_sets.json`: `alchemical_unicode` "Alchemical signs (Unicode)", `alchemical_dated_pre1450` "Alchemical signs (dated, pre-1450)", `alchemical_dated_later` "Alchemical signs (dated, later)". Report `scripts99/REPORT99_ALCHEMICAL_SIGNS.md`.

## 5. Limits stated in advance

- Unicode outlines are modern font drawings of 17th-18th c. table forms; a match with them says nothing about the 15th century by itself.
- Dated forms are cut from reproductions (19th-c. facsimiles or scans) and auto-binarised; per-sign identity depends on the source's own labels.
- Alchemical signs are mostly circles, crosses, arcs and bars: generic geometry that matches many shapes; stratification only partly removes this, and 144-transform freedom makes every short stroke match something.
- Voynich masters are traces (several `fair`); ring crops are small (about 40 px).
- A shape match is not evidence of contact, derivation or meaning, and no reading of any glyph is implied by any result.
