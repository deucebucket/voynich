> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 21: plant part counts vs text counts (#143) and keyed reading orders (#144)

Status: both tests run. No decipherment claim, no meanings assigned. Nothing here is certified as a key.

## The project owner's words

- #143: [project hypothesis, see Research Questions in the ledger]
- #144: [project hypothesis, see Research Questions in the ledger]
- Added during the run: [project hypothesis, see Research Questions in the ledger]
- Added during the run: [project hypothesis, see Research Questions in the ledger]

## Short answer

| Question | Result | Control status |
|---|---|---|
| Can a program count the plant parts? | No. Leaf, flower, knot and drawing counters all fail validation. | 12 held-out pages counted by eye first |
| Do part counts track any text count? (automatic counts, 119 pages) | Blind. Best of 216: rho -0.29, family-wise p 0.16 | planted link detected 100%; false-positive rate 4.5% |
| Same, hand counts on 37 pages | No link detected. Best of 144: rho +0.49, family-wise p 0.19. No exact-match rate above chance | planted link detected 100% (exact noise) |
| Does any of 172 reading orders beat the transcription order? | No. Best is "reverse the words inside each line", lift 0.1325 vs 0.1322 bits, z 0.13 | all step-k scrambles of Latin recovered; unscrambled controls keep the original |
| Plant count as a reading key | No. Own count does no better than another page's count (p 0.30 automatic, 0.28 hand) | planted plant-key scramble recovered, p 0.005 |
| Glyph count as a reading key | No. Best of 100 is below the original; permuted-key p 0.29 | planted letter-key scramble recovered (see note on its p-value) |

## Pre-registration

`results21/criteria.json` was written before any Voynich number. Four amendments, each written before the numbers it governs:

1. knot counts added (the project owner's knots remark);
2. glyph and symbol counts added as text-side targets and as reading keys (an owner request: [project hypothesis, see Research Questions in the ledger]);
3. a hand-count subset of 37 pages, added once the automatic counter was seen to fail on images (before any text number);
4. Test B computing budget cut because the machine was loaded by other jobs: max-statistic nulls 30 repetitions instead of 100, glyph-key null 40 permutations. No statistic or decision rule changed.

Deviations: data10 holds no Timm-style generated fake, so none was used. The Currier A/B split in Test B was not pre-registered and is labelled exploratory.

## Test A: plant part counts vs text counts

### The counter (`scripts21/10_count_parts.py`)

It works on the 119 herbal pages that have their own image file. The 9 foldout panels (f90r1-f90v2, f94v, f95r1-f95v2) are excluded.

- Green parts: HSV threshold, opening, distance transform, seeds at width maxima, seeded split, area and width filters.
- Flowers: blue and red blobs, same procedure. Yellow cannot be separated from the vellum and is not counted.
- Knots: brown stem/root segments separated by pale bands, longest chain. A width-profile version returned 0 on every checked page.
- Drawings: separate painted clusters.
- Stars: the herbal pages have none.

Thresholds were set on 7 development pages. On f3v (the project owner: 6 leaves + 2 flower heads + 7 root segments = 15) the counter gives 6 + 1 + 5 = 12.

### Validation: the counter is unreliable

I counted 12 held-out pages by eye on low-resolution views before running the counter on them. The rule was Spearman >= 0.80, median relative error <= 0.25 and at least half the pages within +-1.

| Counter | Spearman (12 pages) | Median rel. error | Within +-1 | Exact | Spearman (all 37 hand pages) | Verdict |
|---|---|---|---|---|---|---|
| green (leaves) | 0.52 | 0.57 | 17% | 8% | 0.39 | unreliable |
| flowers | 0.32 | 1.00 | 67% | 17% | 0.03 | unreliable |
| knots | 0.54 | 0.00 | 67% | 67% | 0.07 | unreliable |
| knots (width profile) | undefined (always 0) | - | 92% | 92% | - | unreliable |
| drawings | - | - | - | 30% (truth is 1 on every page) | - | unreliable |

Why it fails: the green pigment ranges from olive to blue-green and overlaps the show-through from the other side of the leaf; long leaves split and clumped leaves merge; brown paint on the page edge reads as root. The knot agreement figures are inflated because 11 of 12 pages have no knots.

The unit is also not well defined. On f4r, f45v and f11v a "leaf" could be a frond or one of 50 to 100 leaflets. Any count-based key needs the project owner's own definition per page.

So Test A on automatic counts is **blind**. Its numbers are listed for completeness only.

### Hand counts

To have something that is not blind, I hand-counted 24 more pages (amendment 3). With the 12 validation pages and the project owner's f3v that makes 37. Caveats: one rater, 500 to 620 pixel views, rough on leafy pages. Counts are in `results21/hand_counts.json`.

### Controls (`results21/testA_controls.json`)

Synthetic pages, 200 replicates per cell, real count rows resampled, real text rows permuted, then n_lines set to the count plus noise.

| Planted noise (sd) | Detect by Spearman, 119 / 37 pages | Detect by exact match, 119 / 37 pages |
|---|---|---|
| 0 | 100% / 100% | 100% / 100% |
| 1 | 100% / 100% | 100% / 99% |
| 2 | 100% / 100% | 62% / 47% |
| 4 | 100% / 100% | 1% / 3% |
| no link (negative) | 4.5% / 4.5% false positives | 3% / 2.5% |

Positive and negative controls pass for both page sets. When the planted count is read through an error as large as the counter's (sd of log ratio 1.12), exact-match detection drops to 0%. A rank correlation would still show at 119 pages in that model, but only 57% of the time at 37.

### Voynich numbers (`results21/testA_summary.json`, full matrix in `results21/testA_matrix.json`)

Null: 10,000 permutations of the counts across pages. Family-wise p is the max-statistic p over the whole family; Holm is next to it in the matrix.

**Automatic counts, 119 pages, 6 counts x 36 text targets = 216 Spearman and 396 match comparisons (BLIND).**

- Strongest: green count vs number of `ch` glyphs, rho -0.294, raw p 0.0014, Holm 0.30, family-wise 0.16. The 95% point of the null maximum is |rho| 0.324.
- 25 of 216 have raw p < 0.05; none survives Holm or the max-statistic.
- No exact or +-1 match rate is above chance (smallest family-wise p 0.27 on hand counts, 0.39 on automatic).

**Hand counts, 37 pages, 4 counts x 36 targets = 144 Spearman and 264 match comparisons.**

| Count | Target | rho | raw p | family-wise p | exact match (null) |
|---|---|---|---|---|---|
| leaves | lines | -0.30 | 0.075 | 1.00 | 2.7% (3.6%) |
| leaves | paragraphs | +0.17 | 0.33 | 1.00 | 5.4% (4.4%) |
| leaves | words | +0.04 | 0.84 | 1.00 | 0% (0%) |
| leaves | words in first line | +0.45 | 0.007 | 0.44 | 2.7% (4.6%) |
| leaves | lines in first paragraph | -0.33 | 0.041 | 0.97 | 2.7% (4.3%) |
| leaves | `p` gallows on page | +0.49 | 0.002 | 0.19 | - |
| flowers | paragraphs | +0.04 | 0.82 | 1.00 | 27% (16%) |
| flowers | `sh` glyphs | -0.48 | 0.003 | 0.21 | - |
| knots | lines | -0.01 | 0.98 | 1.00 | 0% (0.7%) |
| knots | words | -0.05 | 0.78 | 1.00 | 0% (0%) |
| total parts | lines | -0.21 | 0.22 | 1.00 | 5.4% (3.1%) |
| total parts | words in first line | +0.38 | 0.022 | 0.84 | 2.7% (2.7%) |

- 10 of 144 have raw p < 0.05, against about 7 expected by chance; none survives correction.
- The highest exact-match rate is knots == labels, 84%, which is just both being 0 on most pages (null 84%).
- Decision by the pre-registered rule: **no count-structure link detected at the stated power.**

Two things worth knowing, neither certified:

- Leaf count vs words in the first line (rho +0.45 by hand, +0.25 automatic) and vs glyphs in the first line show up in both count sets. Neither passes correction. The layout explanation is the obvious one: a plant that reaches the top of the page changes how the first line fits around it.
- On f3v itself, the project owner's 6 leaves equal the 6 lines of the first paragraph and his 2 flower heads equal the 2 paragraphs. Across the 37 pages those matches occur at 2.7% (chance 4.3%) and 27% (chance 16%, not significant). One page is a coincidence until more pages are tagged.

What this does not rule out: a link that needs the project owner's own part definition, or one weaker than about |rho| 0.55 at 37 pages. `results21/counter_validation.json` lists the 82 herbal pages still to be hand-tagged and the 5 pages where I saw knots (f3v, f22v, f23r, f28r, f45v).

## Test B: keyed reading orders

### Method (`scripts21/30_testB.py`)

Every order is a permutation of the words inside each page.

- S1 = next-word conditional entropy, S2 = top-50 mutual information at distance 1 (lib10 definitions; the array version is asserted equal to lib10).
- lift1 = within-page-shuffle mean minus S1, in bits. ratio1 = S1 / shuffle mean, ratio2 = S2 / shuffle mean. 100 shuffles.
- An order "wins" if it lowers S1 below the original with z >= 3.5 (page bootstrap, 300 resamples; Bonferroni for about 200 orders) and raises S2. "Transposition supported" also needs lift1 >= 1.5 x the original.

172 orders on the full text:

- 6 fixed: reverse words in line, reverse lines, reverse page, column-wise, boustrophedon odd and even;
- 66 step-k: k = 2..12, scope line / paragraph / page, read and write direction;
- 100 glyph-keyed: 20 glyph classes, key = class count in the line (or page) mod line length.

27 plant-keyed orders on the herbal pages: 3 counts x 9 ways of using the count.

### Controls (`results21/testB_controls.json`)

Negative controls, unscrambled text on the Voynich skeleton:

| Corpus | lift1 | ratio1 | ratio2 | Rank of original | Winners |
|---|---|---|---|---|---|
| latin_bede | 0.220 | 0.938 | 2.48 | 1 | none |
| encrypted latin_bede | 0.220 | 0.938 | 2.48 | 1 | none |
| latin_caesar | 0.323 | 0.919 | 2.63 | 2 | none |
| italian_dante | 0.441 | 0.908 | 6.43 | 2 | none |
| italian_prose | 0.520 | 0.895 | 5.95 | 2 | none |
| token-shuffled Voynich | 0.007 | 0.999 | 0.98 | 38 | none |

Where the original ranks 2, the order above it is "reverse page", the same text read backwards with the same word pairs (difference at most 0.004 bits, z at most 2.2). Token-shuffled Voynich: best of 172 orders has lift 0.014 against a max-of-172 null of 0.011 +- 0.002 (z 1.7). Negative controls pass.

Positive controls, Latin scrambled and handed to the search:

| Scramble | lift1 scrambled | Top order found | lift1 recovered | z | Pass |
|---|---|---|---|---|---|
| step 5 per page | 0.007 | step_page_k5_write | 0.219 | 23.0 | yes |
| step 7 per paragraph | 0.000 | step_paragraph_k7_write | 0.220 | 23.2 | yes |
| step 3 per line | 0.007 | step_line_k3_write | 0.219 | 24.4 | yes |
| key = count of `e` in the line | 0.038 | glyph_line_self_e_write | 0.220 | 24.4 | see note |
| key = plant count of the page | 0.017 | plant_green_count_line_mod_write | 0.152 (unscrambled 0.152) | 13.0 | yes, permuted-count p 0.005 |
| Voynich itself, step 5 per page | 0.009 | step_page_k5_write | 0.132 | 17.1 | yes |

Note: the glyph-key control found the right order and recovered the full structure (0.220 against a permuted-key null maximum of 0.044, z 120). It fails the literal "p <= 0.01" line only because amendment 4 cut that null to 40 permutations, so the smallest possible p is 0.024. The gate (step controls plus negatives) passes.

### Voynich numbers (`results21/testB_voynich.json`)

Original order, voynich_running, 35,070 tokens: S1 4.408 bits, shuffle 4.540 +- 0.004, **lift1 0.132, ratio1 0.971 (z -33), ratio2 1.90 (z +41)**. With brk flags respected S1 is 4.4075.

| Order | lift1 | ratio1 | ratio2 | D vs original | z |
|---|---|---|---|---|---|
| original | 0.1322 | 0.9709 | 1.899 | - | - |
| reverse words in line | 0.1325 | 0.9708 | 1.902 | +0.0003 | 0.13 |
| best glyph key (count of `f`, moves 2% of words) | 0.1313 | 0.9711 | 1.890 | -0.0010 | -1.8 |
| reverse lines | 0.1303 | 0.9713 | 1.902 | -0.0019 | -0.8 |
| reverse page | 0.1143 | 0.9748 | 1.899 | -0.018 | |
| boustrophedon (odd / even) | 0.099 / 0.097 | 0.978 / 0.979 | 1.63 | -0.033 / -0.036 | |
| column-wise | 0.028 | 0.994 | 1.13 | -0.104 | |
| step 2 per line (read / write) | 0.027 / 0.019 | 0.994 / 0.996 | 1.13 / 1.08 | -0.106 / -0.113 | |
| step 5 per page (write) | -0.004 | 1.001 | 0.99 | -0.136 | |

- One order of 172 has D > 0, and by 0.0003 bits (z 0.13). **No order wins. Best alternative lift / original lift = 1.002**, against the 1.5 the rule needs and the 20 to 30 fold jump the positive controls show.
- Max-statistic null, best of 172 random orderings (30 repetitions): 0.011 +- 0.002. The original (0.132) and the best alternative (0.1325) are both about 63 sd above it. The structure is real; it is already in the transcription order.
- Line-intact null (random line order, random line reversal, best of 172): 0.101 +- 0.001. The original exceeds it by 32 sd, so line order and direction carry structure too.
- Every step-k order that moves words lies between -0.006 and 0.124. The ones near 0.12 leave most lines untouched.
- Glyph-key family: best lift 0.1313; with keys permuted among lines the best is 0.1309 +- 0.0009 (p 0.29). The real glyph counts do no better than random keys.
- Column-wise reading gives 0.028, matching the earlier rejection of the column contender.
- Exploratory split: Currier A original 0.062, best alternative 0.064 (z 1.8); Currier B original 0.148, best 0.149 (z 0.5). No winner in either.

One descriptive point: reversing the words inside each line costs the Voynich nothing (0.1325 vs 0.1322), while it costs Latin a fifth of its lift (0.173 vs 0.220) and whole-page reversal costs the Voynich more (0.114). The Latin loss is the break at pseudo-line ends; the Voynich shows no such loss, which fits the known behaviour of the line as a unit. It is not a reading-order finding.

### Plant-count keys (herbal pages)

| Page set | Original lift1 | Best plant-key order | Its lift1 | z vs original | Same procedure with counts permuted across pages | p |
|---|---|---|---|---|---|---|
| 119 pages, automatic counts (blind keys) | 0.056 | start reading at word (total count) and wrap | 0.068 | 2.8 | 0.066 +- 0.002 | 0.30 |
| 37 pages, hand counts | 0.036 | start reading at word (total count) and wrap | 0.048 | 1.8 | 0.046 +- 0.003 | 0.28 |

No plant-key order wins. Rotating a page by any number does as well as rotating it by its own count, so the small gain is a property of rotation and not of the plant. The step orders keyed by the count ("k = count mod line length") give lift 0.005 to 0.013 on the automatic counts and -0.007 to 0.030 on the hand counts, far below the original.

## What is and is not settled

- Settled at this power: no reading order in the searched families (reversals, columns, boustrophedon, step 2 to 12 by line, paragraph or page, glyph-count keys, plant-count keys) exposes more word-to-word structure than the transcription order. The search finds every scramble of that kind planted in Latin and in the Voynich itself.
- Not tested: transpositions outside these families (a different key per line from an outside table, orders that cross pages, glyph-level rather than word-level reordering), and any scheme where the plant sets something other than word order.
- Test A is limited by counting, not by statistics. The automatic counter cannot be trusted; the 37-page hand count finds nothing that survives correction. The next useful step is the project owner's own tags on the remaining pages, with his definition of a part.

## Files

- `scripts21/common21.py`, `10_count_parts.py`, `20_testA.py` (stages validate / controls / voynich), `30_testB.py` (stages controls / voynich)
- `results21/criteria.json`, `criteria_amendment_1.json` to `criteria_amendment_4.json`
- `results21/page_sets.json`, `part_counts.json`, `hand_counts.json`, `counter_validation.json`
- `results21/testA_controls.json`, `testA_matrix.json` (every comparison with raw, Holm and family-wise p), `testA_summary.json`
- `results21/testB_controls.json`, `testB_voynich.json` (every order), run logs `*.log`
