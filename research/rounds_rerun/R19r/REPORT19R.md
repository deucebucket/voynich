# Round 19r: same-line doubling and the first-line step, rule-10 rerun of round 19 (tests 1 and 3)

Preregistration: `rounds_rerun/R19r/PREREG19R_DOUBLING_STEP.md` (committed before any Voynich cell was evaluated, commit 42af9b59).
Code: `rounds_rerun/R19r/scripts/` (`stats19r.py`, `r19r_run.py`, `r19r_tables.py`; the step statistics call `scripts19/30_operator.py`
unchanged). Results: `results19r/eval_19r_doubling.json` (42 cells, 3,000 saved within-page draws per Voynich cell, 200 per
control cell) and `results19r/eval_19r_step.json` (45 cells, 2,000 saved draws per Voynich cell, 200 per control cell), each with
a `.md` table. Planted controls: 30 seeds per effect, 200-draw detection nulls. No meaning is assigned to any word.

## Verdicts

| Test | Verdict | One line |
|---|---|---|
| 1 Doubling (K06) | **NARROWER** | ZL reproduces round 19 (285 vs 221.0, ratio 1.29, z +4.3); same direction in RF, IT, v101 and both space policies, significant in all but v101 with split spaces (ratio 1.11, p 0.053) |
| 3 First-line step (K02) | **REPLICATES** | Step over decay on the null-calibrated statistic in ZL, IT, RF and v101 (z +6.0 to +19.4); the original analytic paired z is weaker (-1.4 to -3.1) and v101 reads "ambiguous" on it |

All gates passed in both tests (doubling 20 gates, step 17 gates, each on its own).

## Test 1: same-line doubling (K06)

Statistic: adjacent identical words on one line with no break between them (round 19's `n_doubles`), against a within-page
word shuffle, 3,000 draws per Voynich cell and 200 per control cell, saved. `doubles_ex_top2` removes the two word types with
the most doubles (the same removal in every draw). Round 19's excess rule: ratio >= 1.10 and z >= 4.

### Primary cell and replication (stratum all)

| Transcription | spaces | doubles | null mean | ratio | z | p_emp |
|---|---|---|---|---|---|---|
| **ZL (primary)** | split | **285** | 221.0 | 1.29 | **+4.3** | 0.0003 |
| ZL | merge | 252 | 178.5 | 1.41 | +5.6 | 0.0003 |
| RF | split | 229 | 181.6 | 1.26 | +3.6 | 0.0007 |
| RF | merge | 222 | 170.4 | 1.30 | +4.0 | 0.0003 |
| IT | split (= merge) | 292 | 217.6 | 1.34 | +5.2 | 0.0003 |
| v101 | split | 226 | 203.6 | **1.11** | **+1.7** | **0.053** |
| v101 | merge | 203 | 166.8 | 1.22 | +2.9 | 0.0030 |

Round 19: 285 vs 221.2 +- 14.4, ratio 1.289, z +4.44 (100 seeds). The ZL cell reproduces it (285 vs 221.0, z +4.3, ratio 1.29)
and passes the excess rule. Doubling is present with the same direction in all four transcriptions; it is significant at
p < 0.05 in ZL, RF and IT with spaces split and in ZL, RF and v101 with uncertain spaces merged, and it is **not**
significant in v101 with split spaces (ratio 1.11, p 0.053). RF with split spaces is at z +3.6, under the z >= 4 rule
(ratio 1.26). Joining the uncertain spaces raises the ratio in every transcription that has them (ZL 1.29 to 1.41, RF 1.26
to 1.30, v101 1.11 to 1.22), so the count of doubles does depend on how spaces are transcribed, as the scope review said.

### By dialect (Currier A, B)

| Transcription (split) | A doubles / null (z, p_emp) | B doubles / null (z, p_emp) |
|---|---|---|
| ZL | 95 / 78.5 (+1.9, 0.033), pilot | 187 / 140.7 (+4.0, 0.0003) |
| RF | 86 / 67.3 (+2.4, 0.011), pilot | 140 / 113.2 (+2.7, 0.0047) |
| IT | 102 / 78.2 (+2.8, 0.0033), pilot | 187 / 137.7 (+4.2, 0.0003) |
| v101 | 87 / 71.8 (+1.8, 0.039), pilot | 136 / 129.6 (+0.6, 0.30) |

Currier A (about 11,000 tokens) is below the 18,693 tokens that 90% power needs at the original effect and is a
pilot; B (about 23,000 tokens) is adequately powered at alpha 0.05 only. Both dialects have a ratio above 1 in every
transcription (A 1.21 to 1.30, B 1.05 to 1.36) and B passes p < 0.05 in ZL, RF and IT but not in v101.

### Is the excess carried by a few words?

Removing the two most doubled word types leaves a larger, not smaller, excess: ZL 243 vs 176.9 (ratio 1.37, z +5.0), RF
+4.3, IT +6.4, v101 split +2.2 (p 0.020), v101 merge +3.9. Round 19 said the doubling is concentrated in `chol` and
`qokeedy`; the top-2 removal here (which removes the two words with most doubles in the data and, in each draw, in the
shuffle) does not support the idea that two words carry it. This is a different statistic from round 19's per-word
page-local test, which was not rerun; the per-dialect word classes were not rerun either.

### Controls and planted controls

- Controls, stratum all (z): Bede -9 to -12, Caesar -10 to -11, Dante -14 to -16, Decameron -15 to -16, encrypted Latin
  = Bede; the language texts avoid doubling in every block (gate AV). Shuffled Voynich -0.7 to +1.4. Timm fake +10.9 to
  +14.7 (self-citation produces doubling and the statistic sees it). All 12 doubling control gates passed in every run.
- Planted doubling (30 seeds per excess): detected 0, 0, 1, 9, 20, 30, 30 of 30 at +3, +5, +10, +20, +29, +50, +100% excess
  over the null expectation (round 19's excess was +29%). False positives: 0 of 30 for effect 0 and for each of Bede, Caesar,
  Dante, Decameron and encrypted Latin. The minimum detectable excess (>= 90%) is +50%. At the original size the rule detects
  the plant in 20 of 30 seeds (0.67), so a single cell at this size passes about two times in three; a failed cell at z 2 to 4
  is not a refutation.

### Verdict (test 1): NARROWER

All gates pass. The ZL cell passes the rule, ZL Currier B passes, and RF, IT (split) and ZL, RF, v101 (merge) are significant
in the same direction, but v101 with split spaces is not (ratio 1.11, p 0.053). The excess is real in the EVA transcriptions
and depends on the space policy in v101; per dialect it is clear in B and only suggestive in A.

## Test 3: paragraph-initial once-only is a step over the first line, not a decay (K02)

Original machinery (`once_only` property, window d = 1..20 inside the paragraph, models null / step_line / step_k / decay, 5-fold
cross-validation by page), run per draw. Statistics: `ll_step_minus_decay` (held-out LL of the flat first-line step minus the
decay; positive favours the step; primary) and `dll_best` (any anchor effect); round 19's analytic paired z is carried as a
descriptive third statistic with its own null. Anchors: every paragraph-initial token (`all_pi`, primary; defined for v101),
and gallows-initial openers (round 19's primary set) for the EVA transcriptions. 2,000 draws per cell.

### Stratum all, all openers

| Transcription | openers | `ll_step_minus_decay` obs vs null (z) | `dll_best` z | paired z (round 19 form): obs, null mean, p_emp | round 19 verdict rule |
|---|---|---|---|---|---|
| ZL | 739 | 32.2 vs 0.54 (+19.4) | +87.8 | -3.15, -0.43, 0.0020 | step |
| IT | 769 | 19.3 vs 0.49 (+11.6) | +76.1 | -2.05, -0.40, 0.059 | step |
| RF | 739 | 27.8 vs 0.56 (+16.7) | +78.8 | -3.02, -0.43, 0.0065 | step |
| v101 | 774 | 13.6 vs 1.09 (+6.0) | +56.1 | -1.43, -0.54, 0.198 | ambiguous |

Every `ll_step_minus_decay` and `dll_best` cell has p_emp 0.0005 (1/2,001; no draw reached the observed value) and Holm over the
45 cells of the file 0.0225. The ZL all-opener paired z of -3.15 reproduces round 19's -3.5 (all 740 openers); for the gallows-initial
set it is -3.05 (round 19: -2.9, 426 anchors). On round 19's own verdict rule (paired z) ZL, IT and RF read "step"; v101 reads
"ambiguous" because its paired z is only -1.4 although its step is strongly preferred on the calibrated statistic (+13.6 vs 1.09).

By dialect (all pilot, 233 to 518 openers, below the 634 needed): `ll_step_minus_decay` is positive and p_emp 0.0005 in Currier A
and B of all four transcriptions (z +7.8 to +19.4); the analytic paired z is -1.8 to -3.4. Gallows-initial openers (pilot, 419 to
442): z +12.2 to +17.7, paired z -2.3 to -3.1.

Controls (z of `ll_step_minus_decay`, all seven in every all-stratum cell): between -1.7 and +1.9; no control has an anchor
effect (`dll_best` also inside |z| < 4). Planted step (a unique type replaces each first-line word with probability q, 30 seeds):
detected 4, 29, 30, 30, 30 of 30 at q = 0.05, 0.10, 0.20, 0.35, 0.70 (the edge is q about 0.1); false positives 0 of 30 for effect 0
and for each of Bede, Caesar, Dante, Decameron, encrypted Latin and the Timm fake. Planted decay (q = 0.70 x 0.8^(d-1)): the
step is never called (0 of 30; z of the statistic -213), so the statistic separates the two shapes.

Verdict (test 3): **REPLICATES**. The flat first-line step for once-only holds in all four transcriptions, with the gate
set clean. Limits: only the once-only property is rerun (round 19 found ending, prefix and length ambiguous between decay and step, and
those are not rerun); the all-opener stratum is the only adequately powered cell and the dialect and gallows cells are pilots;
on the original analytic paired z the evidence is graded: strong in ZL and RF (-3.2, -3.0), weaker in IT (-2.0, p 0.059) and
v101 (-1.4, p 0.20), both still negative.

## Constraint and grade

- K06 (doubling): supported as a transcription- and space-policy-dependent effect, present in every EVA transcription and in
  v101 only when uncertain spaces are merged; not carried by two words. K02 (first-line step over decay): supported in four
  transcriptions on the calibrated statistic. C4 / K05, K07, K08 are not touched (round 19 test 2 not rerun).
- Grade for the rerun row: **Partial Support**, unchanged from round 19. The doubling excess is real in the EVA data but narrower
  than a transcription-independent claim (v101 split), and per dialect only B is adequately powered; the step is supported but
  rests on one property and one calibrated statistic. The round 19 row's carried-by-two-words reading is not supported by the
  top-2 removal here. The pre-registered A/B stability statistic of round 19 and its test 2 are unaffected.

## Deviations and limits

- None from the preregistration. The step run's grid took 41 minutes and its planted-control stage 2 hours on a machine at load
  60-100, within the prereg's 4-process cap.
- The pipeline was run on non-Voynich texts and plants before the prereg commit; the planted levels were set from two small
  calibration runs on other seeds (prereg section 0).
- IT merge equals split (no uncertain spaces) and was not run. Sections and hands were not run for either test.
