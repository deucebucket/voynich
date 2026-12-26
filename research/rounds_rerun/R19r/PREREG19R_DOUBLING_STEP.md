# PREREG19R: same-line doubling and the first-line step (rule-10 rerun of round 19, tests 1 and 3)

Status: written and committed before any Voynich cell of this round was evaluated. Never edited after results exist;
changes go in `PREREG19R_ADDENDUM_A.md`. Scripts: `rounds_rerun/R19r/scripts/` (`stats19r.py`, `r19r_run.py`).
Results: `results19r/eval_19r_doubling.json` and `results19r/eval_19r_step.json` (the folder the ledger reads), report
`rounds_rerun/R19r/REPORT19R.md`.

## 0. Disclosures

- While checking the token format the author printed the raw number of adjacent identical words (same line, no
  break) for four transcriptions and two space policies: ZL 285 / 252 (split / merge), IT 292, RF 229 / 222, v101 226 /
  203. No null, expectation, ratio, z or per-stratum figure was seen. The ZL split count matches round 19's 285.
- The pipeline was run only on non-Voynich texts (controls) and on planted data built from within-page shuffles; the
  planted-effect levels below were set from two small calibration runs of 6 to 8 seeds on seeds that the 30-seed
  curves do not use (calibration seed 770000, curves 30000).
- Round 19's own numbers are known from `scripts19/REPORT19_TEXT_STRUCTURE.md` and are used only to size the test.

## 1. What is rerun and why

- Original: `scripts19/REPORT19_TEXT_STRUCTURE.md`. Test 1: 285 same-line doubles against 221.2 +- 14.4 under the
  within-page shuffle (ratio 1.289, z +4.44, 100 seeds), concentrated in `chol` and `qokeedy`; the preregistered A/B
  stability verdict was `not_stable`; one transcription; planted controls single-draw. Test 3: paragraph-initial
  once-only is a step over the first line, not a decay (decay minus step_line paired z -2.9 on 426 gallows-initial
  openers; -3.5 on all 740), 30 seeds.
- Scope-review row (round 19): "Doubling on RF, IT, v101 (doubles depend on how spaces are transcribed) with 1,000
  seeds and saved draws; per-word test inside A and B with pooled word classes; step-vs-decay on all four
  transcriptions; 30 seeds per planted control". Current and recommended grade Partial Support.
- Constraints: K06 (doubling) and K02 (first-line step over decay); the round also touches C4 / K05 (line-final
  class), K07 and K08, which are not rerun here (round 19 test 2 is out of scope).
- Statistics reuse the original code: the doubling mask is `Text.M` of `scripts19/common19.py` (adjacent identical
  words, same line, no `brk` between) and `scripts19/10_doubling.py` `dstats`' `n_doubles`; the step statistics call
  `scripts19/30_operator.py` unchanged (`type_props`, `page_group`, `para_windows`, `para_designs`, `cv_models`,
  `verdict_para`).

## 2. Statistics

Doubling (Frame, within-page shuffle null, round 19's null):
- `doubles`: the count of doubles. Round 19's excess rule is kept: excess when ratio >= 1.10 and z >= 4.
- `doubles_ex_top2`: the same count after removing the two word types with the most doubles in the data under test (the
  same removal in every null draw). It asks whether the excess is carried by a couple of words. Descriptive.

First-line step (original machinery, `once_only` property, window d = 1..20 inside the paragraph, 5-fold
cross-validation by page, models null / step_line / step_k / decay), per draw:
- `ll_step_minus_decay` = held-out LL(step_line) - LL(decay). Positive means the flat first line is preferred over a
  decaying one (K02). Primary step statistic. Direction: greater.
- `dll_best` = best non-null model LL - null LL (any anchor effect). Existence. Greater.
- `paired_z_decay_minus_step_line`, round 19's analytic paired z, with its null distribution (negative favours step;
  direction less). Descriptive.
Anchors: all paragraph-initial tokens (`all_pi`, primary: round 19's own robustness set and the only set defined for
v101); gallows-initial openers (`gallows_pi`, round 19's primary set) for ZL, IT and RF in the all stratum only.
The null shuffles word identities within pages and keeps anchors, windows and folds fixed (round 19's `_para_seed`).

## 3. Cells

Doubling: ZL, IT, RF, v101; space policy split and merge (IT merge equals split and is not run); strata all, Currier A,
Currier B. 7 blocks x 3 strata x 2 statistics. Sections and hands are not run (round 19 had no hand or section claim for
doubling beyond A/B stability, which the scope row asks for per dialect).
Step: ZL, IT, RF, v101, split policy, strata all, A, B with `all_pi` anchors (12 cells); plus `gallows_pi` all stratum
for ZL, IT, RF (3 cells); 3 statistics each.

Primary (confirmatory) cells, one per test, each a family of one at alpha 0.05 (each test is the single claim of its
constraint): doubling, ZL split all, `doubles`; step, ZL split all, `all_pi`, `ll_step_minus_decay`. Holm over every
tested cell of each file is reported beside it (families: doubling 42, step 45; with 3,000 / 2,000 draws the
empirical floors times the family sizes are 0.014 and 0.022, so the families are feasible). All other cells are
robustness or descriptive.

## 4. Power and sample size

- Doubling. Original z +4.44 on 35,070 tokens. Tokens needed for 90% power at alpha 0.05 (`power.n_for_power_from_pilot`):
  **18,693**; at the original effect with Holm over 42 cells: 36,389 (more than the data hold, so the Holm-adjusted
  p of a single transcription cannot be called adequately powered, and is reported as a sensitivity only); at half the
  original effect: 74,770. A stratum with fewer than 18,693 tokens is **pilot / descriptive in advance**: Currier A
  (about 11,000 tokens) is a pilot, Currier B (about 23,000) is adequate at alpha 0.05 only.
  The planted-excess curve (section 5) shows the detection rate at the original size is well below 0.9 in a calibration
  run (+29% excess detected in 3 of 8 calibration seeds; +20% in 1 of 8; +50% and +100% in 8 of 8), so a non-significant cell at this size is not a refutation.
- Step. Original all-opener z -3.5 on 739 anchors: **634 anchors** for 90% power at alpha 0.05 (533 from the gallows z
  -2.9 on 426). The all stratum with all openers clears it; Currier A and B, and the gallows anchors, are pilots.

## 5. Nulls, controls, planted controls

- Nulls: within-page word shuffle, saved draws. Doubling: 3,000 draws per Voynich cell, 200 per control cell, 200 per
  detection null. Step: 2,000 draws per Voynich cell, 200 per control cell, 200 per detection null (each draw is
  about 0.1 s). Seeds `19000 + s` (doubling) and `19000 + 5000 + s` (step).
- Controls from `lib_r10.controls.load_set` in the same call as each block, cut to each stratum: Bede, Caesar,
  Dante, Decameron (matched skeleton), encrypted Latin (seed 1), Timm fake (seed 8), shuffled Voynich (seed
  20261117). All seven, in every cell.
- Expected behaviour (known from round 19 and from a controls-only run of `doubles` before this commit): the four
  language texts and the encrypted Latin avoid doubling (z about -8 to -16 on the full text, ZL skeleton: Bede 2 vs
  114.6, Caesar 0 vs 109.7, Dante 14 vs 261.3, Decameron 16 vs 258.4, encrypted equal to Bede); the shuffled Voynich is
  the null shape (|z| < 4); the Timm fake, whose generator copies recent words with no edit in one case in five, shows
  an excess (338 vs 182.9, z +11.8) and serves as the mechanism positive control for `doubles`. For the step
  statistics no control has an anchor effect: |z| < 4.
- Planted doubling (positive control): base ZL split, within-page shuffled per seed; each eligible adjacent pair
  becomes an exact repeat with probability set so that the excess over the null expectation is +3, +5, +10, +20,
  +29 (round 19's size), +50 and +100%. Detection: round 19's rule on a 200-draw null (ratio >= 1.10 and z >= 4). 30
  seeds each. Negatives on the same seeds: effect 0, Bede, Caesar, Dante, Decameron, encrypted Latin.
- Planted step (positive control): in the within-page shuffled ZL base, every word of the opener's first line (up to
  d = 20) is replaced by a unique type with probability q = 0.05, 0.10, 0.20, 0.35 or 0.70; detection: both
  `ll_step_minus_decay` and `dll_best` have z > 4 against a 200-draw null. Planted decay: q_d = 0.70 x 0.8^(d-1) (round
  19's decay), which must not be called a step. Negatives: effect 0 and the six controls (Bede, Caesar, Dante,
  Decameron, encrypted, Timm).

## 6. Gates (each on its own, every run recorded; no k-of-n, no best run)

Doubling:
| Gate | Threshold | Runs |
|---|---|---|
| NC one per language / encrypted control (5) | doubles z < +4 | every non-pilot cell |
| AV one per language / encrypted control (5) | doubles z <= -4 (avoidance reproduced) | every all-stratum cell (7) |
| NC shuffled Voynich | \|z\| < 4 | every non-pilot cell |
| PCT Timm fake | doubles z >= +4 | every all-stratum cell (7) |
| PC planted doubling +100%, +50% | detection >= 0.90 of 30 seeds | 2 runs |
| FPR effect 0 and 5 negatives (6 gates) | detection <= 0.10 | 6 runs |
Step:
| Gate | Threshold | Runs |
|---|---|---|
| NC one per control (7) | every step statistic \|z\| < 4 | the four all-stratum `all_pi` cells |
| PC planted step q = 0.70, 0.35 | detection >= 0.90 of 30 seeds | 2 runs |
| PC planted decay | "step" detection <= 0.10 | 1 run |
| FPR effect 0 and 6 negatives (7 gates) | detection <= 0.10 | 7 runs |
The smaller planted levels are reported, not gated.

## 7. Verdicts (fixed in advance; one per test)

- BLIND: any gate of that test fails.
- Doubling. DOES_NOT_REPLICATE: gates pass and the ZL split all cell fails the excess rule (ratio >= 1.10, z >= 4,
  p_emp < 0.05). REPLICATES: gates pass, ZL split all passes, and each of RF, IT and v101 (split, all) and ZL, RF and v101
  (merge, all) has ratio > 1 and p_emp < 0.05, and ZL Currier B (the adequately powered stratum) has ratio > 1 and
  p_emp < 0.05. NARROWER: ZL split all passes, anything else fails (every failing cell named). A / B, the top-2
  removal and the per-dialect word classes are reported descriptively.
- Step. DOES_NOT_REPLICATE: gates pass and the ZL all-stratum `all_pi` cell fails (`ll_step_minus_decay` p_emp < 0.05
  and `dll_best` p_emp < 0.05). REPLICATES: it passes and IT, RF and v101 pass the same test in their all stratum.
  NARROWER: ZL passes and any of the others fails.
- Grade statements follow the verdict as in PREREG14R section 7: only REPLICATES supports raising a grade; a test
  that is NARROWER or DOES_NOT_REPLICATE keeps or lowers it; BLIND leaves it unchanged.

## 8. Not rerun

Round 19 test 2 (line-end words, refrain, template), the mid-text operator arms, the pre-registered Spearman A/B
stability statistic (undefined at this size, replaced in round 19 by a post-hoc statistic), and the ending / prefix /
length properties of test 3 are not rerun. K07 and K08 are not touched.

## 9. Deviations

None at registration.
