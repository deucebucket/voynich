> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 103 preregistration: gallows reach and scope (issue #183)

Written and merged **before any round-103 Voynich number is computed**. When this file is merged, no round-103 bar has been traced, no reach measured, no null drawn and no landing coded. Deviations go in the report's "Deviations" section. Everything is structural: no glyph, span or word is given a sound or a meaning, and nothing is deciphered.

Scripts `scripts103/1030-1039_*`, results `results103/`, report `scripts103/REPORT103_GALLOWS_SCOPE.md`.

## The project owner's words (verbatim, in order)

> [project hypothesis, see Research Questions in the ledger]

The project owner stated a rule (far leg down implies a bench under it; a bench does not imply the leg comes down) and later withdrew it. It is not tested as his claim. Its 2x2 table is reported as descriptive only (section 6).

**Model under test (his):** a gallows can be stretched so that a part (the bent leg or long bar of p and f, the crossbar of a split gallows) reaches over following or enclosed glyphs, and the reach may mark a scope: the glyphs "encompassed" belong together or are read differently.

## Prior work this round builds on and does not redo

- **Round 17** (`scripts17/`, paragraph-initial first-word gallows only, 44 mappable): the stroke does not end over the next word's first glyph (1 of 44); length follows gallows type only; scope ideas not supported at n = 44. Round 103 widens the sample to **every** gallows on mapped lines (all positions), adds the layout-residual model, the slide null, span-similarity and covered-word tests, a real-manuscript positive control, and the leg-landing census. Its page mapping, darkness cache (`results17/cache/dark`), line geometry, word-blob rule and top-stroke tracer (`gallows17.stroke.top_stroke`) are reused unchanged; its synthetic painter (`gallows17.synth.paint`) is reused for the method control.
- **Round 35** (`results35/locations.json`, `crops.npz`): eye-located boxes of every ZL @-code, including the split gallows G1a (@132 = @216) and G1b (@133 = @196) and the one-sided cases. These boxes give the split-gallows crops; nothing is re-located except where a box is missing or wrong (each correction recorded).
- **Round 28 / 61**: flat-bar vs hook p/f crops, used only as a cross-check of end form.
- **Round 102** (agent a204a306f9b8d0e31) owns the p = t + modifier question and the content inside split gallows. Round 103 does not test whether p is t, does not cluster the enclosed glyphs and does not score inventories. Where round 103 records what lies under a bar, it is a covered span, not an identification.
- **tools/stroketrace (round 96)**: used for figure overlays where a page has a trace; not needed for the measurement.

## Data

- Text: corpus 10b, `load_corpus("voynich_running", version="10b")`. cph and cfh are single units; split-gallows halves are units `@132 @216 @133 @196`.
- Pages: the round-17 mapped pages (row count equals line count, same detector rule); lines with the round-17 word-blob tier `count` (blob count equals word count and the first three widths fit). The 10b units replace the round-10 units on those lines; a line whose 10b word count differs from its round-17 blob count is dropped (count reported).
- Page images: `library/manuscripts/voynich/source/` (Yale), as used by rounds 16, 17 and 35.
- Text controls (data10, round-10 rules): `latin_bede`, `italian_dante`, encrypted Latin `substitution_encrypt(latin_bede, seed=1)`, the Timm-style generated text (`scripts23/sf23/nulls.timm_tokens` on the voynich_running skeleton, seed 8; data/corpora2.json `generated` if that function is unavailable), and token-shuffled Voynich (`shuffle_tokens(..., "within_page", seed=20261117)`).
- Real-manuscript control images: Wellcome MS.683 f.36r and MS.542 f.84r, already cached in `data61/apothecary_hand/_raw/` (Public Domain Mark).

## 1. Measurement

For every gallows token on a usable line, of types **p, f, cph, cfh** (test set) and **t, k, cth, ckh** (reference set):

- Window: the token's x-range from the line's glyph bounds (round-17 `glyph_bounds`), widened by 0.15 p left and 0.05 p right (p = line pitch).
- Trace: `top_stroke(..., chain=True, allow_floating=False)`. Main value: **bar end xr** (rightmost ink of the top structure, continued across short breaks). Leg = leftmost foot.
- **Overhang** O = (xr minus the right edge of the gallows' own glyph box) / p. **Length** L = (xr minus leg) / p.
- **Covered glyphs**: following glyphs of the same line whose box centre is left of xr. **Covered words**: following word blobs whose right edge is at most xr + 0.10 p. For the bar end, a **word-edge landing** is xr inside a gap between word blobs, or within 0.10 p of a blob's right edge.
- Flags: `clipped` (writing above forced the round-17 clipped zone), `free` (no writing above), end form (round-17 classes), first line of paragraph, paragraph-initial word, line-initial word.
- **Deciding set** for the scope tests: test-set gallows with O >= 0.30 p and not clipped ("extended bars"). If fewer than 40, all test-set bars with O > 0 are used and the report says so. The reference set is analysed the same way and reported beside it.
- **Eye validation:** a seeded random sample of at least 50 traced bars (at least 30 test set, 20 reference), drawn on contact sheets with the traced xr and the glyph and word boxes. Each is scored: bar end correct within 0.15 p (yes / no / unreadable), covered glyph count correct (yes / off by one / worse). **Gate M-eye:** at least 80% of readable cases have the end within tolerance and at least 70% the covered count exact or off by one. If it fails, the scope tests are reported as not interpretable.
- **Method positive control (gate M-syn):** synthetic bars (line, stretched loop, hook) painted with `synth.paint` at known overhangs (0.3 to 4 p) into 100 real line crops in free space and 100 under writing. Success: found in at least 90% and end within 0.15 p in at least 80% (free space); under writing reported, not gated. Covered-word count exact in at least 80% (free).

## 2. Layout model (is the reach a choice or layout?)

Target: L (length, line heights). Features (layout only): gallows type, hand, section, Currier language, first line of paragraph, paragraph-initial word, line-initial word, word index and x position as a share of the line, space from the gallows to the line end (p), free space above (round-17 `space_above`), clipped flag, line pitch, mean glyph width on the line, own glyph width, number of other ascenders (gallows, d, l tops) in the next 3 p of the same line, page-first line. Models: ridge and gradient boosting (sklearn), 5-fold CV grouped by page, 20 repeats, seed 103. Reported: MAE of median-only, type-only, layout; R^2. The **residual** = observed L minus the out-of-fold layout prediction.

## 3. Scope tests (Holm across T1 to T5, alpha 0.05)

All on the deciding set. Two nulls each, both required:

- **N-slide**: each bar keeps its length; its start is moved to a uniformly random x on the same line (bar fully inside the line's x-extent), and the statistic is recomputed on what then lies under it.
- **N-shuffle**: lengths are permuted among bars of the same gallows type and hand (starts fixed).
- 200 seeds each (at least 30 required); report mean, sd, z = (obs - mean)/sd and the one-sided empirical p (+1 corrected). A test's p is the larger of its two nulls' p.

| Test | Statistic | Direction |
|---|---|---|
| T1 word-edge end | share of bars with a word-edge landing | higher |
| T2 unit end | share of bars whose covered span ends at a word edge OR directly before a frequent ending (aiin, ain, dy, ol, or, ar, y; round-17 list) | higher |
| T3 span similarity | Simpson concentration (sum of squared shares) of the last covered glyph plus that of the whole covered sequence, over covered spans; N-slide here takes spans of the same glyph count at random positions on the same lines (uncovered spans of equal length) | higher |
| T4 covered words differ | for word tokens fully covered by a bar (the gallows' own word excluded), mean surprisal of the next word under a bigram model fitted on all occurrences of the same word type that are not covered (add-0.5 smoothing); only the N-shuffle null applies (N-slide is reported as a secondary) | different (two-sided) |
| T5 residual tracks text | gain in out-of-fold MAE when text features are added to the layout model: distance from the gallows to the end of its own word, of the next word and of the word after (p), and to the nearest frequent-ending onset; null: text features permuted within type x hand (30 seeds) | higher |

T5 is the residual test the task asks for: reach is "layout" if the text features add nothing beyond layout. Secondary (no Holm): T1-T3 on the residual-extended subset (top quartile of residual), on free space only, by hand, and on the reference set.

**Verdict rule:** "Reach tracks the text" if at least one of T1, T2, T3, T5 passes Holm with both nulls, the controls behave (section 4) and gate M-eye passes. "Reach is layout" if none passes and the positive controls show the tests would have caught a scope rule at the observed n. Otherwise "not decided".

## 4. Controls

- **PC-real (real manuscript scope):** abbreviation bars (macron / tittle) on Wellcome MS.683 f.36r and MS.542 f.84r. Lines are found with the same line detector; word blobs with the same rule; each bar is traced with the same tracer from an eye-placed start point (the left end of the bar, located on a contact sheet; the eye never places the right end). Scope truth, by eye from the image: the bar lies over letters of one word. Statistic: share of bars whose end lies inside the host word's blob (word-confined), against N-slide (same length, random start on the line). Expected: word-confinement above N-slide at p < 0.05. If fewer than 20 bars are traceable, PC-real is reported as descriptive and PC-syn decides.
- **PC-syn (synthetic scope, positive):** on the real Voynich line geometry and real Voynich glyph boxes of the deciding lines, each bar's end is replaced by a scope end: the right edge of the k-th following word (k from the observed covered-word distribution) plus noise sd 0.10 p. T1 to T5 are run unchanged. Expected: T1, T2, T5 pass.
- **NC-syn (synthetic layout-only, negative):** each bar's length is drawn from the layout model's prediction plus resampled residuals (no text input). Expected: no test passes Holm (at most 1 of 5 at nominal 0.05 is tolerated as noise and reported).
- **Text controls:** Bede, Dante, encrypted Latin, Timm-style generated, shuffled Voynich. Each control text is laid out on the Voynich running-text skeleton with nominal glyph widths (round-17 NOMINAL_W; 1.0 for Latin letters), and bars are placed at the same per-line positions (by share of line) as the Voynich deciding set, with (a) layout-only lengths and (b) scope lengths (Latin abbreviation-style: a bar over the end of the host word, the rule a medieval suspension mark follows). T1, T2, T5 are run. Expected: (a) null in all five, (b) positive in all five. A test whose controls fail is reported as not interpretable.

## 5. Split gallows

Every split gallows in ZL (round-35 G1a/G1b cases and the other ZL split codes), and the one-sided cases f42r.1, f68r1.30, f68r2.7, fRos.33, f90v2.1, f100r.12, f101r.3: crop from the round-35 box widened to the full crossbar; record crossbar extent, the glyphs under it (enclosed) and the ZL text of the enclosed span. Descriptive only (n < 40): enclosed glyph count, whether the span crosses a word gap, ends before a frequent ending, and the same against N-slide on the same lines (reported, no Holm).

## 6. Leg-landing census (the project owner's revised wording; descriptive)

For each leg (near and far) of every split gallows and every long-bar p, f, cph, cfh (O >= 1.0 p, traced, any position), code what the leg lands on: **bench** (c-h, the leg forming part of the bench), **c-c**, **c-o**, **plain glyph** (name it), **nothing** (leg ends in a space), **not descending**. Two passes: my eye pass, then a second blind pass by a separate agent that sees only the crops (no first-pass labels, no transcription). Agreement reported (Cohen's kappa); disagreements resolved by a third look and listed.

- Counts per gallows type, per hand and per section.
- Relation to measurable variables (position in line, line-initial, hand, section, what is under the bar (covered glyph count, crosses a gap), reach length): chi-square or Kruskal statistics against a 1000-permutation shuffle null of the landing labels (within gallows type), Holm across the variables. Descriptive at n < 40 per cell.
- Contact sheet grouped by landing type (`results103/landing_sheet.png`) so the project owner can check by eye.
- **Withdrawn rule, descriptive only:** the 2x2 of far leg down x bench-type glyph under the far end, P(bench | leg down), P(leg down | bench under the bar), Fisher exact, every counterexample with its crop, and the slide baseline (how often a bench-type glyph sits under a random position at the same bar length). Labelled "descriptive, rule withdrawn by the project owner".

## 7. Outputs

- `results103/measure.json` (every traced gallows), `eye_validation.json`, `method_control.json`, `layout_model.json`, `scope_tests.json`, `controls.json`, `split_gallows.json`, `landings.json` (both passes), `reach_sheet.png` (longest reaches with what they cover), `landing_sheet.png`, eye-validation sheets.
- Report: verdict first, the project owner verbatim, controls, tables (obs, null mean, sd, z, p, Holm), limits.
- Compute: CPU only, at most 2 threads (OMP/MKL/OPENBLAS = 2), nice 10. Any job over 30 minutes is checkpointed with a log that advances.
