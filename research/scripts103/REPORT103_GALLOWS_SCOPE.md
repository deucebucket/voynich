> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 103: gallows reach and scope (issue #183)

Preregistered in `scripts103/PREREG103_GALLOWS_SCOPE.md` (PR #396, merged before any round-103 Voynich number was computed). Structural only: no glyph, span or word is given a sound or a meaning.

## Verdict

**Not decided, but nothing points to scope.** The automatic reach measurement failed its eye gate, so by the prereg the scope tests are "not interpretable". Their numbers all run against scope:

- **The bars stop inside words.** Only 6% of p/f/cph/cfh bars end at a word edge. Sliding the same lengths along the same lines gives 17% (z -2.3). Swapping lengths within gallows type and hand gives 9% (z -1.4).
- **Text adds nothing to bar length.** Text features do not improve a layout-only length model (z +0.6).
- **Layout explains almost nothing either.** The layout model does not beat the median.
- **No traced bar covers a whole following word.** The covered-word test (T4) has n = 0.
- **All 12 control runs behave (section 4).** A planted word-edge scope rule is caught at z +9 to +21 against both nulls: on the Voynich geometry and on Bede, Dante, encrypted Latin and shuffled Voynich it passes all four tests, and on the Timm-style text it passes two. The six layout-only runs pass nothing.

**Out-of-sample check of a round-93 observation (exploratory, not preregistered).** Round 93 found that a split-bench bar ends over a gallows in a later word in 8 of its 13 openers, against 2 of 163 ordinary roofs. Ordinary bars do not do this:

| Bar set | Ends over a later-word gallows | Slide null | z |
|---|---|---|---|
| non-opener p/f/cph/cfh | 1.2% (1 of 85) | 2.6% | -0.8 |
| t/k/cth/ckh | 0.2% (659 bars) | 1.6% | -3.3 |

So the round-93 pattern belongs to the split construction, not to long bars in general (`later_gallows.json`, `1039_later_gallows.py`).

**Leg landings (descriptive census).** These give the one clear structural contrast:

- **p and f long bars never bring their far end down.** This holds for 33 of 33 consensus cases; the blind coders agree on this question with kappa 0.73. The bar ends in the air, in a loop or a curl.
- **Split gallows do.** In 10 of the 13 with a visible crossbar, the far leg comes down to the line.
- **Where the feet land.** Two coders put most split-gallows feet between a c-curve and a following stroke (bench, c-c or c-o): the main pass, which saw the transcription, and blind coder A. These are the project owner's three cases. A second blind coder called them plain glyphs, so the landing category is not reproducible (kappa 0.40 to 0.45).

The project owner withdrew his bench rule. The descriptive 2x2 is consistent with "leg down implies a bench under it" (9 of 9), but every leg-down case is a split gallows, so the table only restates the construction.

**Figures:**
- `results103/reach_sheet.png`: the 24 longest automatic reaches and the glyphs under them. About 6 of the 24 rows are trace errors (see Limits).
- `results103/landing_sheet.png`: the leg landings, grouped by far-end outcome.

![longest reaches](../results103/reach_sheet.png)

## The project owner's words (verbatim, in order)

> [project hypothesis, see Research Questions in the ledger]

The project owner withdrew the bench rule later in the same exchange. It appears only as a descriptive table (section 6).

## 1. Measurement

**Lines.** Round-17 mapped lines: same page mapping, darkness cache and word-blob rule. Tier `count` (blob count equals word count) has 258 lines. Tier `prefix` adds 191 lines for sensitivity. Units are corpus 10b, so cph and cfh are single units.

**Tracing.** Every gallows on those lines was traced with the round-17 `top_stroke` (chain on). On tier `count` that gives:

| Type | p | f | cph | cfh | t | k | cth | ckh |
|---|---|---|---|---|---|---|---|---|
| Traced | 58 | 22 | 16 | 4 | 282 | 378 | 66 | 46 |

Two quantities are used, both in line heights (lh):
- **Overhang O**: the bar end minus the right edge of the gallows' own glyph box.
- **Length L**: the bar end minus the leg.

**One change to the tracer** (a deviation, made before any Voynich test). Round 17 judged "writing above" from any ink in the band of the line above. A tall bar on a free first line therefore counted as writing above, and the tracer clipped the bar itself (end accuracy in free space was 21% in the control). `common103.trace` ignores the bar's own ink in that check. Code: `1031_measure.py`, `common103.py`.

### Method positive control (gate M-syn): PASS

Synthetic bars (a line, a stretched loop or a hook) were painted into real line crops at known overhangs of 0.3 to 4 lh (`1032_method_control.py`, `method_control.json`).

| Regime | n | Found | End within 0.15 lh | Covered-word count exact | Median abs. error |
|---|---|---|---|---|---|
| free space (line above erased) | 100 | 99% | 85% (line 94, loop 85, hook 76) | 96% | 0.02 lh |
| under writing | 61 | 97% | 53% | 93% | 0.14 lh |

### Eye validation (gate M-eye): FAIL

54 seeded cases (32 test set, 22 reference) were drawn on `results103/eye/sheet_01-06.png` and judged by eye (`eye_validation.json`).

| Check | Result | Bar |
|---|---|---|
| End within 0.15 lh (53 readable cases) | 73.6% | 80% |
| Covered count exact or off by one | 84.9% | 70% |
| End within 0.15 lh, test set / reference set | 66% / 86% | |

The failures:
- the end runs 0.2 to 0.3 lh past a loop (6 cases);
- a long bar is truncated at its left curl (f81r:1 p, f112v:11 t);
- the glyph boxes do not match the ink, because they are a nominal split where ink pieces do not separate (f9v:1, f34r:12, f16r:10).

**Consequence (prereg):** the scope tests are reported as not interpretable. They are given in full because the controls show what they would have caught.

## 2. Layout model: is the reach a choice or just layout?

Fitted on all 872 traced bars (`layout_model.json`). The target is L. The features are:
- gallows type, hand, section, language;
- first line, paragraph-initial word, line-initial word, page-first line;
- x position, space to the line end, free space above, clipped flag;
- pitch, glyph widths, ascenders within 3 lh.

Validation: 5-fold cross-validation grouped by page, 20 repeats.

| Model | MAE (lh) | R² |
|---|---|---|
| median only | 0.251 | 0 |
| gallows type, ridge / GBR | 0.253 / 0.253 | 0.03 / 0.03 |
| full layout, ridge / GBR | 0.296 / 0.258 | 0.02 / 0.12 |

- **Median L by type:** p 0.95, f 0.84, cph 0.78, cfh 1.05, t 0.71, k 0.63, cth 0.73, ckh 0.64 lh.
- **Layout explains at most 12% of the variance** and does not beat the median in absolute error.
- **On the 83 test-set bars** the layout residual (MAE 0.45) is larger than the spread around the median (0.41).

## 3. Scope tests

**Deciding set.** The prereg fallback applies: all test-set bars with O > 0 (n = 83). Only 30 extended free-space bars were traced, against a minimum of 40.

**Nulls.** Two nulls, 100 seeds each:
- **N-slide:** same length, random start on the same line.
- **N-shuffle:** lengths permuted within type x hand.

A test's p is the larger of its two nulls. Holm runs over T1, T2, T3 and T5 (`scope_tests.json`).

| Test | Observed | N-slide mean (sd) | z | N-shuffle mean (sd) | z | p | Holm |
|---|---|---|---|---|---|---|---|
| T1 bar ends at a word edge | 0.060 | 0.170 (0.047) | -2.33 | 0.094 (0.025) | -1.37 | 0.99 | 1.00 |
| T2 word edge or just before a frequent ending | 0.229 | 0.340 (0.050) | -2.22 | 0.275 (0.034) | -1.37 | 0.99 | 1.00 |
| T3 covered spans alike (Simpson of last glyph + sequence; 46 spans) | 0.224 | 0.147 (0.022) | +3.55 | 0.237 (0.030) | -0.43 | 0.62 | 1.00 |
| T4 covered words take a different next word | not testable: no traced bar covers a whole following word (n = 0) | | | | | | |
| T5 text features improve the layout model (MAE gain, lh) | +0.001 | | | -0.010 (0.018), 30 seeds | +0.62 | 0.35 | 1.00 |

**Reading the tests.**
- **T1 and T2** are below both nulls: bars avoid ending in a word gap and stop over their own word.
- **T3's slide null is biased.** A span that starts right after a gallows is more uniform than a random span. The reference set (z +13) and the layout-only negative control (z +3) show the same slide excess. The shuffle null keeps the starts fixed and shows nothing.

**Reference set** (t/k/cth/ckh, n = 461, 50 seeds):

| Test | Observed | Slide mean | z | Shuffle mean | z | Holm |
|---|---|---|---|---|---|---|
| T1 | 0.074 | 0.176 | -4.75 | 0.097 | -2.34 | 1.00 |
| T2 | 0.217 | 0.291 | -3.07 | 0.235 | -1.47 | 1.00 |
| T3 | 0.272 | 0.138 | +12.95 | 0.260 | +1.15 | 0.55 |

**Secondary sets** (50 seeds, no Holm across sets). Nothing passes:
- top residual quartile: T1 z +0.2 / +1.5;
- free space only;
- O >= 0.3 lh (n = 30): T3 shuffle z +1.5;
- Hand 1, 2 and 3: Hand 2 T3 shuffle z +2.2, Holm 0.12;
- tiers count + prefix: T1 z -6.5 / -1.5.

## 4. Controls

| Control | Expected | T1 z (slide / shuffle) | T2 z | T3 z | T5 z | Holm p (T1, T2, T3, T5) | Behaves |
|---|---|---|---|---|---|---|---|
| PC-syn: Voynich geometry, bar ends moved to word edges | positive | +16.8 / +12.6 | +9.3 / +8.3 | +20.7 / +14.9 | +18.0 | 0.040, 0.040, 0.040, 0.040 | yes (4 of 4 pass) |
| NC-syn: Voynich geometry, layout-predicted lengths | negative | -1.2 / +0.7 | +1.0 / +1.9 | +3.3 / -0.8 | +0.1 | 1.000, 0.713, 1.000, 1.000 | yes (0 of 4 pass) |
| latin_bede, layout-only bars | negative | +0.5 / -0.0 | +0.4 / -0.2 | -0.2 / -0.6 | +0.1 | 1.000, 1.000, 1.000, 1.000 | yes (0 of 4 pass) |
| latin_bede, word-scoped bars | positive | +16.4 / +15.7 | +14.2 / +13.3 | +6.8 / +7.4 | +11.8 | 0.040, 0.040, 0.040, 0.040 | yes (4 of 4 pass) |
| italian_dante, layout-only bars | negative | +0.0 / -0.2 | -0.1 / +0.5 | +1.4 / +0.5 | -1.9 | 1.000, 1.000, 1.000, 1.000 | yes (0 of 4 pass) |
| italian_dante, word-scoped bars | positive | +9.9 / +9.8 | +7.7 / +9.3 | +6.6 / +4.3 | +15.0 | 0.040, 0.040, 0.040, 0.040 | yes (4 of 4 pass) |
| encrypted_latin, layout-only bars | negative | +0.9 / +1.0 | +1.4 / +1.3 | +0.3 / +0.2 | +0.2 | 0.594, 0.594, 0.772, 0.772 | yes (0 of 4 pass) |
| encrypted_latin, word-scoped bars | positive | +17.2 / +17.3 | +13.3 / +15.4 | +7.6 / +6.5 | +13.5 | 0.040, 0.040, 0.040, 0.040 | yes (4 of 4 pass) |
| timm_generated, layout-only bars | negative | +1.6 / +0.4 | +1.5 / +0.2 | -1.3 / -1.2 | +0.3 | 1.000, 1.000, 1.000, 1.000 | yes (0 of 4 pass) |
| timm_generated, word-scoped bars | positive | +11.1 / +10.9 | +9.7 / +10.0 | +2.7 / +1.6 | +17.3 | 0.040, 0.040, 0.065, 0.065 | yes (2 of 4 pass) |
| shuffled_voynich, layout-only bars | negative | +0.1 / +0.1 | -0.2 / +0.4 | -0.6 / -0.7 | -2.3 | 1.000, 1.000, 1.000, 1.000 | yes (0 of 4 pass) |
| shuffled_voynich, word-scoped bars | positive | +9.3 / +8.9 | +7.9 / +8.2 | +6.9 / +5.8 | +12.9 | 0.040, 0.040, 0.040, 0.040 | yes (4 of 4 pass) |

Holm p has a floor of 0.040 at 100 seeds (4 tests). A positive control behaves if T1 and at least one other test pass Holm; a negative one behaves if at most one passes. T3 is listed as a slide/shuffle pair; its slide null is biased toward positives on Voynich geometry (section 3).

**PC-real** (descriptive; fewer than 20 bars, so by the prereg it does not decide):
- Wellcome MS.683 f.36r: 3 suspension bars in 5 lines, located by eye. All 3 lie inside their host word (`pc_real.json`).
- Most abbreviations in this hand are superscript letters, not bars. The tracer was not run on this hand.
- PC-syn and the text controls decide instead.

## 5. Split gallows

- **Loci.** 16 have a round-35 box (fRos.33 has none). Crops: `results103/split/`, `results103/landing/crops/S01-S16.png`, index in `split/index.json`.
- **Not analysed here:** what lies inside the bar (round 102 owns it).
- **Two are not visible splits.** On f68r1.30 and f90v2.1 no joining crossbar is visible at the box (both blind coders and the main pass). ZL lists them as split codes, but they look like two separate gallows.
- **f86v6.13** has one stem, and its far end curls down without reaching the line.
- **Round 93's observation, in sample** (bar ends over the right half in 8 of 13): this is the split construction itself. Out of sample, ordinary bars do not end over later gallows (verdict and `later_gallows.json`).

## 6. Leg-landing census (descriptive)

**Crops: 95.**
- 79 long-bar p/f candidates: the union of round-103 traces with O >= 1.0 lh and round-17 paragraph-start strokes with L >= 1.0 lh.
- 16 split gallows.
- Code: `1035_split_crops.py`, `1036_landing_crops.py`, `1038_landings.py`, output `landings.json`.

**Coding passes.**
- Two blind passes by sonnet agents that saw only the crops (no transcription, no other labels).
- The main eye pass on the splits, which saw the transcription.
- Consensus: the two blind coders agree. For split cases where they differ, the main pass breaks the tie if it agrees with one of them.
- 47 crops have a long bar that both coders see. The rest are short strokes the automatic trace over-measured, or crops that cut the bar.

**Agreement** (Cohen's kappa, blind A vs B, 95 crops):

| Field | kappa |
|---|---|
| far end descends | 0.73 |
| bar visible | 0.56 |
| near landing | 0.45 |
| far landing | 0.40 (the same with bench, c-c and c-o merged into one family) |
| bench under the far end | 0.21 |
| bench elsewhere under the bar | 0.21 |

On the splits, the main pass agrees with blind A on the merged near-landing family in 69% of cases and with blind B in 13% (B called almost every foot "plain glyph"). **Only "far end descends" is reliable.**

**Counts** (visible bars, consensus):

| Type | n | Near leg | Far end descends | Far landing |
|---|---|---|---|---|
| p | 29 | own stem 28, unclear 1 | no 29 | stays up 29 |
| f | 5 | own stem 5 | no 4, disputed 1 | stays up 4 |
| split gallows | 13 | disputed 8, plain 5 (main + A: bench-type 8 of 16) | yes 10, partial 1, no 1, disputed 1 | disputed 10, bench 1, plain 1 (main + A: bench-type 7 of 16) |

- **By hand** (long bars): Hand 1 n = 17, Hand 2 n = 9, Hand 3 n = 7, Hand 5 n = 1. No far end comes down in any hand.
- **By section:** herbal 19, biological 8, stars 7. No far end comes down in any section.
- **Hand and section of the splits** were not coded.
- **Relation of landing to measurable variables:** not testable. Among long bars the far end never comes down (33 of 33 up), so the landing label has no variance. The split gallows (n = 13) are too few and their landing labels are disputed.

**Withdrawn rule, descriptive only.** Far end down against a bench-type pair under the far end, all visible cases:

| | bench under far end | no bench |
|---|---|---|
| far end down | 9 | 0 |
| far end not down | 7 | 18 |

- P(bench | down) = 1.00; P(down | bench under the bar end) = 0.56; Fisher p = 0.0002. No counterexample to "down implies bench".
- **Confounded by type:** every "down" case is a split gallows, every "not down" case is a p/f long bar, and split gallows are drawn over benches by construction.
- **The bench-under coding is weak** (kappa 0.21).
- **Slide baseline** (from transcription boxes): a bench-type unit (ch sh cth ckh cph cfh) lies under the traced end of 18% of long bars, against 16% at slid positions of the same length.

## Deviations from the prereg

1. The tracer's clip rule ignores the bar's own ink (section 1). This was set before any Voynich test.
2. The deciding set fell back to O > 0, as the prereg allows when there are fewer than 40 extended free bars.
3. Null seeds were cut from 200 to 100 (deciding set, controls) and 50 (reference, secondary) for run time. The minimum is 30.
4. T4 could not be run (n = 0). PC-real is descriptive (3 bars).
5. The landing census used two blind agent passes, plus the main pass on the splits only.
6. The "eye-confirmed bars" secondary set was not run: the eye checks covered a sample, not every bar.
7. The round-93 out-of-sample check (`1039_later_gallows.py`) was added after the prereg, at the coordinator's request, and is exploratory.

## Limits

- **Eye gate.** The automatic end measurement failed (74% against 80%). On the reach sheet, the rows for f9v:1 cfh, f18r:1 f, f44r:1, f93v:1, f42r:13 and f43r:1 are trace errors. The long p bars in the top rows are real.
- **Glyph boxes.** Where the ink pieces do not separate, the boxes are a nominal split, so "covered glyphs" is approximate. The word-edge tests use the measured word blobs instead.
- **Coverage.** Only round-17 mapped pages are used: 258 lines on tier `count`, with no foldouts, rings or labels. The split gallows enter only the census.
- **Not reused.** Round 93's roof labels (kappa 0.88) cover openers only. They were not used to recalibrate this round's trace.
- **Sample size.** 83 test-set bars, 33 visible long bars, 13 split gallows.
- **Coding reliability.** Landing categories are not reliable between coders (kappa 0.40 to 0.45). "Far end descends" is (0.73).
