> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 42 preregistration: scribe habits with section held fixed, and relative chronology of the five scribes

Written 2026-11-21, before any round-42 measurement. Looked at before writing (counts only, no feature contrasts): pages and running-text tokens per (hand, section, Currier) cell in corpus 10b, the ZL page headers ($Q quire, $B bifolium, $H hand), the v101 pairing file of round 28 and the round-24 page image list. Deviations go in a dated "Deviations" section of the report, never silently.

## The project owner's words (verbatim, issue #202)

> [project hypothesis, see Research Questions in the ledger]

## Questions

1. **Habits.** Do the five scribes (Davis's hands as coded in ZL `$H` / corpus `hd`) differ in glyph and variant use once section and Currier language are held fixed, and what is each scribe's "strangeness" (rare codes, variants)?
2. **Relative chronology.** Can the scribes (and the quires) be put in a stable order by letterform/variant features (seriation), does any variant look adopted along that order, what do ink colour/darkness and the bifolium structure say, and is the Currier A -> B order consistent with the data?

No absolute date is given beyond the radiocarbon range of the vellum (1404-1438), which dates the parchment, not the writing. Seriation gives an order of least feature change; reading it as time is an assumption, and its direction (which end is first) is not identifiable from the features. No meaning is assigned to any glyph.

## Data

- Text: `lib10.load_corpus("voynich_running", version="10b")` (paragraph text; 10b units: `cth ckh cph cfh` single units, rare glyphs as `@nnn`, `'` kept). Hand `None` (f115r) is dropped. Secondary: `voynich_all` 10b (all loci) for the @-code inventory.
- v101: `results28/v101_pairs.json` (9,970 running-text gallows paired between ZL and Glen Claston's v101; one row per gallows with page, ZL letter, v101 code).
- Codicology: page headers of `ledger/sources/voynich_nu_transliterations/ZL3b-n.txt`: quire `$Q`, bifolium within quire `$B` (1 = outermost), leaf `$F`, hand `$H`, language `$L`, illustration `$I`. A bifolium is the pair (Q, B).
- Images: the 204 page images of round 24 (`data24/paint_map.json`, `library/manuscripts/voynich/source/`), classified with `scripts24/paintlib24.classify` unchanged.

## Page features (fixed now)

Computed per page from running text; every statistic pools numerators and denominators over the pages of a group (a ratio of sums, not a mean of page ratios).

| id | feature | numerator / denominator |
|---|---|---|
| qo | qo rate | `qo` units / all units x 1000 |
| sh | sh share | `sh` / (`ch` + `sh`) |
| ckh | ckh share of c-bench | `ckh` / (`cth` + `ckh`) |
| pfb | p/f bench share | (`cph`+`cfh`) / (`cth`+`ckh`+`cph`+`cfh`) |
| kt | k share of k/t | `k` / (`k`+`t`) |
| pf | p share of p/f | `p` / (`p`+`f`) |
| x, v, g, m | rare-letter rates | unit / all units x 1000 |
| at | rare-code rate | units starting `@` or equal to `'` / all units x 1000 |
| lfm | line-final m/g | line-final words ending in `m` or `g` / line-final words |
| lip | line-initial p/f | line-initial words (paragraph-first lines excluded) whose first unit is `p`, `f`, `cph`, `cfh` / such words |
| wl | word length | units / words |
| wlsd | word-length spread | sd of units per word (from sum and sum of squares) |
| wpl | line length | words / lines |
| Vu | v101 flat-bar f | `u` / (`f`+`u`+`w`) among EVA `f` |
| Vw | v101 hooked f | `w` / (`f`+`u`+`w`) among EVA `f` |
| Vj | v101 p variant | `j` / (`g`+`j`) among EVA `p` |
| VJ | v101 cph variant | `J` / (`G`+`J`) among EVA `cph` |
| VU | v101 cfh variant | `U` / (`F`+`U`) among EVA `cfh` |
| VW | v101 k variant | `W` / all codes among EVA `k` |

**Letterform/variant set S_letter** = ckh, pfb, x, v, g, at, Vu, Vw, Vj, VJ, VU, VW. **Full set S_full** = all 20. **Generic set S_gen** (identical for Voynich and the language controls) = shares of the 15 most frequent units of the text + wl. A feature enters a seriation only if every scribe in it has denominator >= 20 in running text; features dropped by this rule are listed.

## Part 1: habits with section controlled

**Cells (contrasts), fixed now:**
- **HB (main):** herbal, Currier B: hand 2 (20 pages) vs 3 (6) vs 5 (6); pairwise 2-3, 2-5, 3-5. Section and language are both held.
- **HAB:** herbal: hand 1 (Currier A, 95 pages) vs hands 2+3+5 (B). Hand and language are confounded here; labelled so.
- **S3:** stars, hand 3 only: Currier A (2 pages) vs B (22). Language within one scribe (exact enumeration, 276 splits).
- **C24:** cosmological: hand 2 (3 pages) vs hand 4 (all hand-4 cosmological pages). Underpowered (the smallest attainable p may exceed 0.01); reported, never gated.
- **P1:** hand 1 only: pharmaceutical (16) vs herbal A (95): a section effect inside one scribe, as a yardstick for how large section effects are next to scribe effects.
- text_only (hands 1, 2, 5; 1-4 pages each): descriptive only.

**Statistic per feature:** D = pooled value(group a) − pooled value(group b). **Null:** page-label permutation inside the cell (group page counts kept), 10,000 permutations (or exact enumeration when fewer splits exist), seed 42; two-sided p = (1 + #{|D_null| >= |D_obs|}) / (N + 1); z and ratio reported. Holm across the 20 features within each contrast. A feature is a **section-controlled scribe habit** if Holm p < 0.01 in at least one HB pair.

**Omnibus test (identical pipeline for Voynich and controls):** in a cell, the chi-square statistic of the group x unit contingency table (units with total count >= 20 in the cell, others pooled into one column), page-permutation null as above (10,000). Reported as z and ratio obs/null mean.

**Controls for Part 1 (required before quoting a Voynich number):**
- **Standard:** Bede (latin_bede), Italian prose, substitution-encrypted Bede (seed 1) and the Timm-style fake (`sf23.nulls.timm_tokens`, seed 42) laid on the Voynich running skeleton, each pseudo page mapped back to the Voynich page it copies (round-38 `control_with_meta` logic), so it carries that page's section, Currier and hand. The omnibus is run in HB and HAB. Expectation: no pass for Bede, Italian, encrypted Bede (their pages are a random order of one text). A Timm pass would mean that local self-copying along the page order alone can produce hand differences, and Voynich passes are then reported with that caveat.
- **Negative (Voynich):** running text with tokens shuffled across the pages of each cell (page sizes kept): the scribe signal is destroyed. 20 seeds; omnibus and all feature tests must give p < 0.01 in at most 10% of seed x test combinations.
- **Positive (planted habit):** the same across-page shuffle, then on hand-3 pages of HB only, 15% of `ch` units become `sh` and 30% of `ckh` become `cth`. 20 seeds; the omnibus HB and the `sh` and `ckh` features in pairs 2-3 and 3-5 must reach Holm p < 0.01 in >= 80% of seeds. Bede gets the same plant (15% of `u` -> `v` on hand-3 pages of HB): the omnibus must pass in >= 80% of seeds. If the positive control fails, Part 1 is labelled underpowered and no habit is claimed.
- The within-page shuffle of Voynich is not used for Part 1 (page composition is unchanged by construction).

**Strangeness per scribe (descriptive):** for each hand, glyphs and @-codes (voynich_all, all loci) used only by that hand or at >= 3x its book-average rate with >= 5 occurrences, with the number of pages they occur on.

## Part 2: relative chronology

### 2a. Seriation of scribes

- **Hand effects:** for every feature, a weighted least-squares two-way model on page values y_p = num_p / den_p (weight den_p): y = hand + section (model M1, primary; sections herbal, pharmaceutical, biological, cosmological, stars, text_only, astronomical). Model M2 adds a Currier term (identified only through hand 3's stars A/B pages), reported as secondary. Hand effects are standardised by the residual page sd of that feature.
- **Order:** all 60 orders of the five hands (reversals identified); the order with the smallest sum of Euclidean distances between neighbours is the seriation order.
- **Bootstrap:** pages resampled with replacement inside each (hand, section) cell, features and model refit, order recomputed; 1,000 replicates, seed 42. Reported: support of the modal order, support of every adjacency, how often each hand is at an end.
- **Stable order** (fixed now): modal order support >= 0.5 and every adjacency in it >= 0.7.
- Run on S_letter (primary), S_full and S_gen.
- **Linearity check (reported, not gated):** best-order path length vs the mean over the other 59 orders, and the share of hand-effect variance on the first principal axis. A stable order of scribes that differ in unrelated ways is not a gradient.

**Positive control (must pass before any Voynich order is reported as an order):** synthetic scribes built from the real running text: tokens shuffled across all pages (page sizes, section and hand labels kept), v101 codes shuffled within EVA letter across all gallows; a constant **section plant** (biological pages: 10% of `o` -> `qo`; herbal pages: 10% of `y` -> `o`) that the two-way model must absorb; then a **planted drift** in a known random order of the five hands, position r = 0..4: fraction r x delta of `ch` -> `sh`, `cth` -> `ckh`, `k` -> `t`, v101 `f` -> `u` and `g` -> `j`, with delta = 0.05 (20% at the far end). 50 replicates, 200 bootstrap replicates each. Pass: median |Kendall tau| (seriation order vs planted order, reversal allowed) >= 0.8 and a stable order in >= 80% of replicates. **Negative control:** identical with delta = 0: a stable order in <= 20% of replicates. **Language controls:** Bede, Italian prose, encrypted Bede and Timm on the skeleton with mapped hands, S_gen: expected unstable. If the positive control fails, 2a is uninformative; if the negative control or Bede/Italian give stable orders, stability is not evidence and is reported as such.

### 2a'. Seriation of quires

Units: ZL quires with running text. Features S_letter pooled per quire (no section adjustment: most quires are one section, which is stated as the main confound). Order: spectral seriation (Fiedler vector of the Gaussian-kernel similarity, kernel width = median distance) refined by 2-opt on path length. Bootstrap: pages within quire, 500 replicates. Reported: order, adjacency supports, Kendall tau with the bound quire order and with the scribe of the quire. Positive control: the synthetic drift above applied to quires (planted order = random permutation of quires, delta chosen so the far end has 20% conversion), 20 replicates: median |tau| >= 0.8. Bifolia are too short for features (most carry under 1,000 units); they are used only in 2d.

### 2b. Shared-variant adoption (exploratory)

For each S_letter feature f: the seriation order without f (leave-one-out); along that order, the trend of f: Spearman between a page's hand position and its section-adjusted value (M1 section effect removed), with a null that permutes hand labels among pages within section, 10,000. Also which hands use the variant at all. An "adoption" pattern = absent or rare at one end and increasing along the order with permutation p < 0.01. Exploratory, no verdict rides on it.

### 2c. Ink

Per page image (single-page images only; composite foldout images are skipped unless every page on them has one hand): `paintlib24.classify`; on ink pixels: median dL (darkness relative to local vellum), median ink chroma C and median ink hue relative to vellum (atan2 of median da, db), and the absolute median L*. Per hand, and within cells HB and HAB, page-permutation tests as in Part 1 (Holm across the 4 measures). **Reliability gate:** split-half (top half vs bottom half of each page) correlation across pages must be >= 0.5 for a measure to be used. Photo limits stated in the report: one imaging campaign and white balance per image, ink pixels include drawing outlines, threshold truncation of the darkness distribution, fading/retouching, hair/flesh side unknown.

### 2d. Codicology

From the ZL headers: hands per bifolium and per quire; list of bifolia whose two leaves carry different hands, and in mixed quires which hand holds the outer and which the inner bifolia ("who fills gaps"). **Test:** agreement of hand between the two leaves of a bifolium vs the agreement expected if hands were assigned to leaves at random within the quire (permutation within quire, 10,000; one-sided). Descriptive: the hand composition of each quire in bound order. The bound order is not the original order (README), stated.

### 2e. Currier A -> B as one candidate order

Candidate: hand 1 (all Currier A) at one end, then hand 3 (stars pages in both A and B), then the Currier-B hands. Reported: (i) share of bootstrap optima (2a, S_letter, M1) with hand 1 at an end, and with hands 1 and 3 adjacent; (ii) path-length excess of the best order with 1 at an end and 3 next to it over the best order, with the bootstrap share in which that candidate is optimal; (iii) inside hand 3 stars: whether the two Currier A pages are closer to hand 1 in S_letter (letterform features only) than the 22 B pages, exact enumeration of the 276 splits. **Consistent** if (i) hand 1 at an end in >= 0.7 of replicates and (iii) p < 0.05; **inconsistent** if hand 1 is at an end in < 0.3; otherwise **undetermined**.

## Verdict rules

- **Habits:** "section-controlled scribe habits exist" if the Part-1 positive control passes, the negative control and Bede/Italian/encrypted Bede behave, and at least one feature is a section-controlled habit (HB, Holm p < 0.01). Each hand's habits table is reported regardless, labelled by cell.
- **Chronology:** "a stable relative order of scribes" if the 2a positive and negative controls pass and the Voynich S_letter order is stable; otherwise "no stable order". In either case it is a relative order of least feature change with unknown direction, not a dating. Ink and codicology are reported as separate lines of evidence and are not merged into one order.

## Files

`scripts42/common42.py` (features, permutation, seriation), `420_habits.py`, `421_seriation.py`, `422_ink.py`, `423_codicology.py`, `424_verdict.py`; outputs in `results42/`; report `scripts42/REPORT42_SCRIBES.md`.
