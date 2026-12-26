# Report: Wave 6B Proposal AA — Scribe-Stratified Battery, Overfit Ceiling, Scribe Controls

Preregistration: PREREG_AA_WAVE6B.md (locked before any AA run).
Population: Voynich running text only (35,070 tokens). Label tokens were
excluded from every training set and every scored corpus (label/prose
firewall); constraint C9 is reported as FIREWALLED throughout.
Distance: the certified G5a distance from Proposal Z (Stage 1 mean |z|
over h2, F1, slot_balance, cpl on sd_half_v2 scales, plus the
14-constraint vote). Per-hand z-scores use each hand's own split scales.

## Headline verdicts

1. SCRIBE_INVARIANT_HOLDS does not obtain. Two of the four gated
   constraints hold independently in Hands 1, 2 and 3; two are
   downgraded to SCRIBE_MIXING_ARTIFACT under the locked gates.
2. C10+ (word-order residuals): MIXING ARTIFACT. Holds in Hand 1
   (z = 0.59, 0.37) and Hand 2 (z = 0.27, -0.01); fails in Hand 3
   (wo_res1 z = -3.68, gate |z| <= 2). Constraint C10 fails with it.
3. R121 leaf-turn coupling: MIXING ARTIFACT under the locked joint
   gate. Turn ratios are 1.066 (Hand 1), 1.038 (Hand 2), 1.131
   (Hand 3); only Hand 3 passes both the ratio gate (>= 1.05) and the
   Holm-corrected significance gate (p_holm < 0.01).
4. 3-slot context weighting: INVARIANT. Slot balance holds in all
   three hands (0.726, 0.761, 0.837 against own targets 0.708, 0.681,
   0.851; all within 2 sd; all positional gains above the R148 floor).
5. L-to-R directionality: INVARIANT (|z dir82| = 0.02, 0.23, 1.08).
6. OVERFIT_BOUND: HOLDS for both generators. M5c full-fit drop
   +0.460 S1 (gate <= 0.50). R2_prose full-source drop -1.43 S1
   (full source scores worse, not better).
7. Controls: PC-SCRIBE-SPLIT FAILS its locked 30/30 gate (Bede 15/30,
   Dante 27/30); every failure is a slot-statistic floor event, and
   the C10+ component passes 180 of 180 pseudo-hands. NC-SHUF-SCRIBE
   passes 30/30 in all three hands, through battery
   non-computability on shuffled text (see Controls).

## Per-hand results

Splits: 30 bifolium-blocked random splits per hand, stratified by
(section, Currier); target = mean EVAL battery; sd = RMS of FIT-EVAL
differences. S1 below is each hand's full text scored on its own
scales.

| Group | Tokens | Pages | S1 (own scales) | Prose constraints met | Notes |
|---|---|---|---|---|---|
| Hand 1 | 10,583 | 112 | 0.166 | 12 of 13 (C7 not evaluable) | all gated checks pass except R121 Holm |
| Hand 2 | 10,846 | 46 | 0.280 | 12 of 13 (C7 not evaluable) | R121 ratio 1.038 below gate |
| Hand 3 | 11,762 | 31 | 0.283 | 10 of 13 (C10, C10+ fail; C7 not evaluable) | wo_res1 z = -3.68 |
| Hands 4+5 pooled | 1,418 | 17 | 0.443 (3-axis) | 9 met, 4 not evaluable | descriptive only; slot statistic undefined at this scale |

Each hand's full text sits well inside its own split variation
(S1 0.17 to 0.28, against a global own-half median of 0.695 from
Proposal Z): the hands are internally homogeneous. What differs
between hands is specific: the word-order residual structure in
Hand 3, and the leaf-turn coupling strength in Hand 2.

## Gated checks in detail

C10+: |z(wo_res1)| <= 2 and |z(wo_res2)| <= 2 on the hand's own
scales. Hand 1: 0.588, 0.373. Hand 2: 0.267, -0.012. Hand 3: -3.677,
-1.229. Hand 3 alone breaks the gate, on the first residual.

3-slot: full-text slot balance within target +/- 2 sd and gains
above the R148 floor (min gain > 0.005, max gain > 0.01). Hand 1:
sb 0.726, target 0.708, sd 0.185, gains 0.101 / 0.093 / 0.074.
Hand 2: sb 0.761, target 0.681, sd 0.116, gains 0.088 / 0.084 / 0.110.
Hand 3: sb 0.837, target 0.851, sd 0.044, gains 0.144 / 0.121 / 0.133.
All three pass with margin.

Directionality: |z(dir82)| <= 2. Hands 1 to 3: -0.019, -0.225, 1.079.
All pass.

R121 leaf-turn coupling (R121 detector on each hand's full text;
holds iff turn ratio >= 1.05 and turn_p < 0.01 after Holm correction
across the three hands):
- Hand 1: 53 turns, ratio 1.0655, raw p 0.0066, Holm p 0.0132. Fails
  the corrected significance gate.
- Hand 2: 20 turns, ratio 1.0383, raw p 0.0332, Holm p 0.0332. Fails
  both gates.
- Hand 3: 13 turns, ratio 1.1310, raw p 0.0033, Holm p 0.0099. Passes.
The coupling direction is positive in all three hands; the locked
joint gate is met only in Hand 3.

## Overfit ceiling

Distance: S1 against the canonical EVAL target on the certified
scales, four seeds per arm. Bound: full-fit S1 must not drop more
than 0.50 below held-out S1.

M5c (record parameters, frozen):
- Held out (FIT tables, EVAL layout): 4.136, 3.940, 4.916, 5.007;
  mean 4.500.
- Full fit (tables built with all pages on the fit side, EVAL
  layout): 3.579, 4.348, 3.876, 4.356; mean 4.040.
- Drop +0.460. Bound holds, by 0.040.

R2_prose (R119 record parameters, Culpeper source):
- Held out (eval-parity source entries, EVAL layout): 22.241,
  20.219, 21.544, 19.919; mean 20.981.
- Full source (all source entries, EVAL layout; variant, see
  run-integrity note): 20.355, 23.416, 22.303, 23.586; mean 22.415.
- Drop -1.434. Bound holds; giving R2 the full source makes its
  distance worse, not better.

Neither generator gains more than the bound from seeing all of its
input. M5c's full-fit gain (+0.460) is close to the bound and is
reported as measured, not rounded down.

## Controls

PC-SCRIBE-SPLIT (positive control): Bede and Dante rank-mapped onto
Voynich units, cut into three contiguous pseudo-hand ranges per
seed (cut points jittered +/- 10%), ranges assigned to pseudo-hands
by seeded permutation, 30 seeds per text. A pseudo-hand retains the
signature iff C10+ holds on battery-internal residuals and slot
balance passes the floor with sb > 0. Gate: 30/30 seeds with all
three pseudo-hands retaining, per text.
- Latin Bede: 15/30 seeds. FAIL.
- Italian Dante: 27/30 seeds. FAIL.
Decomposition across all 180 pseudo-hands: zero battery errors;
C10+ fails 0 times (|wo_res1| max 0.03 Bede, 0.11 Dante); slot
balance floors to 0 in 16 of 90 Bede pseudo-hands and 3 of 90 Dante
pseudo-hands, and those floor events account for every failed seed.
The control therefore fails on the slot component only: at
roughly 11,600 words per pseudo-hand, the R148 slot statistic
floors on natural text at a non-trivial rate. The Voynich hand
results are not near this floor (sb 0.73 to 0.84, all gains well
above the floor thresholds), so the 3-slot invariance verdict
stands; the control failure is recorded against the control's
30/30 gate as locked, and it limits how strongly the slot
component of any future scribe test can be gated at this scale.

NC-SHUF-SCRIBE (negative control): each hand's running tokens with
word order shuffled globally, 30 seeds per hand; the shuffled
corpus must fail both C10+ and the slot floor in 30/30 seeds.
Result: 30/30 in Hand 1, 30/30 in Hand 2, 30/30 in Hand 3. PASS.
Mechanism, stated plainly: in all 90 seeds the battery could not be
computed on the shuffled corpus at all (the R98 reference counts
are empty once word order is destroyed), so the failure is at the
instrument level rather than a marginal metric miss. The signature
does not survive shuffling; the control cannot distinguish
"destroyed" from "never present" beyond that.

## Run-integrity note

All deviations below are implementation-level; no preregistered
gate, threshold, or verdict rule was changed.

1. D_lang is absent from the full-text hand batteries (it is
   present in the split batteries), so constraint C7 is NOT
   EVALUABLE per hand and is excluded from the per-hand counts.
2. The split tolerance (0.6% of group tokens) is unreachable for
   the pooled Hands 4+5 group (17 pages, coarse bifolia). The
   splitter now accepts the best draw within a documented cap
   after 2,000 draws and records the achieved imbalance. Hands 1
   to 3 met the original tolerance.
3. The R148 slot statistic returns no gains on the pooled
   Hands 4+5 halves (about 700 tokens each); recorded as floored
   zero with an explicit undefined flag. That group's S1 is the
   3-axis form (h2, F1, cpl); the group is descriptive only.
4. The overfit stage initially crashed because the two generators
   share mutable caches in lib107 when run in one process, and
   because gen_R2 requires an installed split. The arms were run
   in separate processes with the canonical R119 split installed;
   held-out values were recomputed in the clean runs.
5. R2 full-fit arm: the preregistration assumed lib107 partitions
   the Culpeper source by the installed split. It does not; it
   partitions by entry-index parity (even entries fit, odd eval),
   and pouring onto a full 35,070-token layout exhausts gen_R2's
   without-replacement sampler (IndexError, seed 171510). The arm
   was run as the closest faithful variant: full source (all
   entries, interleaved) on the canonical EVAL layout, same seeds,
   same target. An earlier attempt that patched the wrong function
   produced output identical to the held-out arm; that run was
   discarded and is not reported.
6. The controls stage initially crashed inside the negative
   control (battery non-computable on shuffled text) before
   writing results, losing one completed positive-control run.
   The stage was rerun with per-pseudo-hand error capture and
   incremental result writes; the positive-control counts
   reproduced exactly (Bede 15/30 in both runs).

## Evidentiary boundaries

Firmly documented by this run: the per-hand z-scores, constraint
outcomes, R121 ratios and p-values, the overfit S1 values, and the
control counts and their decomposition, all from the saved result
files (results_aa/eval_aa_hands.json, eval_aa_overfit_m5.json,
eval_aa_overfit_r2.json, controls_aa.json).

Inference: calling C10+ and R121 "mixture effects" follows the
proposal's own downgrade rule; the underlying measurements are
that Hand 3's word-order residual and Hand 2's coupling strength
differ from the other hands at the stated magnitudes. Nothing here
identifies why a hand differs.

Not established: anything about Hand 4 or Hand 5 separately (the
pooled group is below the size at which the slot statistic and
several battery metrics are defined); constraint C7 per hand; and
any claim that the positive control would pass at larger
pseudo-hand sizes, which was not tested.
