> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 93 preregistration: paragraph-opener gallows, flourish, roof and attached pieces

Issues #96 (extended gallows strokes at paragraph starts: meaningful or scribal?), #169 (gallows variants), #92.
Written and merged before any round-93 image label or Voynich statistic is produced.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

With two reference crops, the project owner added: [project hypothesis, see Research Questions in the ledger]

Reference definitions from those crops: image 2 (`cba0f2e9`) is an ordinary two-legged t. Image 1 (`b1aa050d`) is a **composite**: a small half t on the left (one leg and one small triangular loop at top left, f-like) joined by a low bar to a large gallows whose stem has a left triangular loop and whose upper bar runs right into a big loop or bowl that curves down and back. Per the project owner, the plain t is the top of the composite.

## What is already known (not retested here)

- Round 17: the top stroke ("roof") of paragraph-initial gallows does not end over the first glyph of the next word (1 of 44, FAIL); its length follows the gallows type only (p and f stretch, t and k do not). Only 44 of 713 starts were usable (90 mapped pages).
- Round 28: an automatic left-stroke classifier failed validation (kappa 0.35). So this round uses eye labels, not an automatic feature.
- Round 35: split bench halves @132/@216 (left) and @133/@196 (right) sit on paragraph first lines 81-100%.
- Round 62: tier-3 two-loop gallows open 48% of paragraphs. Round 91: openers are set apart, heading-like, and are not keys.
- Round 28: p = decorated t is undetermined.

## Units

- Paragraphs of `voynich_running` corpus 10b (`par`, first token `pi`); ZL3b-n raw lines are read for @-codes at paragraph starts (split bench pieces).
- **Opener gallows**: the first gallows of the first word if it is the first or second unit (k t p f cth ckh cph cfh or a gallows-like @-code). Paragraphs without one are still located and labelled (form "not gallows"), so a flourish on a non-gallows opener is not lost.
- **Other first-line gallows** are recorded only inside the opener strip (the crop covers the first two to three words of the first line); first-line gallows further right are counted from the transcription only (descriptive).

## Step 1: locate (by eye) and crop

- Every paragraph start is located on the page image (`library/manuscripts/voynich/source/`, full scan resolution) by eye, on a downscaled page with a grid; the full-resolution crop is then cut around that point (generous window, so a locate error of up to about one line height still shows the whole opener and roof).
- Crops whose labeller marks "wrong place" are re-located once; if still wrong they are dropped and counted.
- An x-height ruler (ticks every estimated x-height, from the median height of small ink components in the line band) is drawn under every crop.

## Step 2: label codebook (eye labels, one row per paragraph)

| Code | Label | Values |
|---|---|---|
| F | form | k, t, p, f, bench (cth/ckh/cph/cfh), split piece, **composite** (half t + gallows bound by a bar, the project owner's image 1), other gallows-like, not gallows, unreadable |
| LG | legs (stems reaching the baseline) | 1, 2, 3+ |
| BR | bars across or between stems below the head (besides the roof) | 0, 1, 2+ |
| BW | bowl: a large loop hanging below the roof/bar on the right, curving down and back | yes / no |
| LP | loops on the gallows head | 0, 1, 2, 3+ |
| LE | left element | none, bar, hook, loop, curl |
| R | roof (top stroke running right past the gallows' own loops by at least one x-height) | yes / no |
| RL | roof length, x-heights from the stem to the roof's right end (ruler ticks) | number |
| RS | roof span: glyphs and words under the roof after the gallows word's first glyph | glyphs, words |
| RE | roof end | plain, curl/loop, downturn hook, upturn |
| RG | roof end sits above a gallows in a following glyph group | yes / no / n.a. |
| AT | attached extra element | none, full t-like (two legs + loop), half t (one leg + loop), other |
| AP | its placement | attached / adjacent (not touching), and where: on roof, at roof end, beside stem |
| PL | plume or tick above the gallows | yes / no |
| H8 | 8-like twisted head (as f6r) | yes / no |
| OG | other gallows in the strip carrying a roof or flourish | count |
| Q | quality | ok, faint, damaged, wrong place |

- **Primary labeller**: agents working sheet by sheet; they see the crop and the first line's transcription, not section, hand, paragraph length or page position.
- **Blind second labeller**: an independent agent on a random 20% of crops (seed 93), shown with shuffled IDs, without the primary labels or any metadata.
- **Reliability gate**: Cohen's kappa ≥ 0.60 for each categorical label (F, LG, LE, R, RE, RG, AT, BR, BW, PL, H8); Spearman ≥ 0.70 for RL. A label that fails its gate is reported but not tested.
- Reference definitions: the coordinator's sheet of f7v.1, f15v.1, f16r.1, f23v.1 (p) and f6r.1, f9v.1, f20v.1, f13v.6 (f), and any crops the project owner sends during the round.

## Step 3: tests (paragraphs with a located, readable gallows opener)

Outcomes: O1 roof present, O2 roof length (among roofed), O3 left element present (bar/hook/loop/curl vs none), O4 attached extra element present, O5 roof-end curl (among roofed).

Predictors:

| Code | Predictor | Null |
|---|---|---|
| P1 | section | pages as units: page labels permuted among pages, within opener form |
| P2 | hand | as P1 |
| P3 | paragraph length, lines | outcome permuted within page (pages with ≥ 2 gallows openers), within form |
| P4 | paragraph length, words | as P3 |
| P5 | position on page (first paragraph vs later) | as P3 |
| P6 | stripped heading word (opener word minus its gallows): pairs with the same stripped word agree on the outcome | within bifolium, within form |
| P7 | following line's start (line 2 first unit is a gallows: yes/no) | as P3 |
| P8 | first-word length (glyphs) and first-line length (words) | as P3 |

- Statistic: numeric predictor and numeric/binary outcome: Spearman correlation pooled within form strata; categorical predictor: Cramér's V summed over form strata; P6: agreement rate among same-word pairs.
- 1,999 permutations per test; mean, sd, z, ratio and one-sided p reported.
- **Holm** over all outcome × predictor tests that pass the reliability gate (at most 5 × 8 = 40; P8 counts as two).
- Every test controls for opener form (round 17: form drives roof length).

### Controls

- **Positive control (planted link)**: synthetic labels at the observed n, form mix and marginals, with a planted dependence (roof length ↔ paragraph lines Spearman 0.30 within form; binary outcome ↔ position on page odds ratio 3; roof presence ↔ stripped heading word: one word in four forces the outcome). Required: detected (Holm-level) in ≥ 80% of 200 simulations. A test whose planted version is detected less often is labelled underpowered and cannot be called positive or negative.
- **Negative controls (text side)**: P3, P4, P6, P7, P8 recomputed on Bede Latin, Dante Italian, substitution-encrypted Latin, the Timm-style generator and the within-page shuffled Voynich laid on the same 10b skeleton (the image labels stay as they are). These have no link by construction; required: none Holm-significant. A null label control: image labels permuted within page (30 seeds), required not significant.
- Image measurements get no text control beyond this (as in round 28).

### Verdict rules

- **Meaningful-link candidate (not certified)**: an O × P3-P8 test Holm-significant within form, with controls passing and the positive control powered.
- **Scribal style**: only form, hand or section explain the outcomes.
- **Undetermined**: reliability gate fails for the outcome, or the positive control is underpowered.

## Step 4: composite sign or decoration (the project owner's composite-sign idea)

- Configuration of each opener with an attached element: (base form, AT, AP placement, attached/adjacent, roof yes/no).
- **Fixed composite** if (a) the joint configuration is more concentrated than the independent-attributes null (each attribute drawn from its own marginal, 1,999 draws; statistic = share of the commonest configuration and joint entropy), p < 0.05, and (b) one configuration has ≥ 5 occurrences on ≥ 3 pages. Otherwise **free decoration**.
- Comparison: the split-bench halves of round 35 (@132/@216 left, @133/@196 right) as a known fixed construction: their recurrence (same pair, same placement) is reported on the same statistic.
- Also descriptive: does the same configuration come with the same stripped heading word more often than the bifolium null.

## Step 3b: find the composite book-wide

- The project owner's two crops are located by multi-scale template matching against every page image (the round-17 matcher, `scripts17/177_locate_crops.py` method).
- Candidates elsewhere: every ZL locus with two gallows adjacent inside one word (e.g. `ft`, `kt`, `pt`, `tp`), every gallows-like @-code, and every catalogued opener labelled composite; candidates are checked by eye on crops.
- For each confirmed composite: page, line, position (paragraph-initial, first line, elsewhere), and how ZL, RF1b and GC v101 transcribe it at that locus (one glyph, two glyphs, @-code).
- Compared by eye and on the step-4 statistic with the split-bench halves (@132/@216 + @133/@196): same construction or not.

## Step 5: counting or tally (the project owner: [project hypothesis, see Research Questions in the ledger])

Each opener gallows becomes a **parts vector** of slots: legs (LG), head loops (LP), left element (LE), bars (BR), roof (R), roof terminal (RE curl yes/no), attached half t (AT), bowl (BW), plume (PL). Complexity = number of slots that are not empty / not the base value (LG 1 or 2 counts as base; LP above 1, any LE, BR, R, curl, AT, BW, PL each add one).

- **(a) Digit-like slots**: total pairwise mutual information between slots, against a null where each slot is permuted independently across openers within form (1,999 draws). Near the null = slots combine independently (digit-like or free decoration); far above = a fixed inventory of whole signs.
- **(b) Ordered sequence**: Spearman of complexity against paragraph order within page (pooled, null: order permuted within page); autocorrelation of complexity at lags 1-12 along book order (null: pages permuted within quire, each page's openers kept together, and within-page order permuted). Runs test of complexity above/below median along book order (same null).
- **(c) Counting by one**: share of consecutive opener pairs differing in exactly one slot, and mean slot (Hamming) distance, for consecutive paragraphs within a page (null: within-page order permutation) and across page boundaries (null: pages permuted within quire).
- **Positive controls**: (i) a simulated book with the same paragraph skeleton whose openers are Cistercian-style numerals for entry numbers 1..N in book order: four digit slots (units, tens, hundreds, thousands), each slot label misread with probability 0.15 and 5% of entries misnumbered (number skipped or repeated); (ii) a book of random decorative openers (each slot drawn independently from the observed Voynich marginals). Required: (i) detected by (c) within page and across pages and by (a) as near-independent; (ii) not detected by (b) or (c), in ≥ 80% / ≤ 5% of 200 simulations. If the method fails to tell them apart, step 5 is not interpretable.
- **Verdict**: "counting-like" only if (a) is near-independent AND (b) or (c) is significant against its own null (Holm over the step-5 family of 6: a, b-within-page, b-autocorrelation, b-runs, c-within-page, c-across-pages); otherwise "no counting structure detected".
- Hand and section cluster along the book; the within-page and within-quire nulls keep that clustering, so a style drift is not read as a count.

## Outputs

`scripts93/` code, `results93/catalogue.json` (one row per paragraph), `results93/kappa.json`, `results93/tests.json`, `results93/controls.json`, `results93/composite.json`, `results93/counting.json`, `results93/composites_found.json`, contact sheet `results93/openers.png` grouped by form, report `scripts93/REPORT93_OPENER_GALLOWS.md`.

No meanings are assigned to any glyph, stroke or word.
