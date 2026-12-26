> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# PREREG — Proposal Z (Wave 6A) execution (locked 2026-11-27, before any Z run)

Source: PREREG_WAVE6_TEST_PROPOSALS, Proposal Z, as issued to Carl in
NEXT_TASK_WAVE6_Z_AND_AE.md Part B. This file locks the operational
definitions where the proposal text is compressed. Gates are the proposal's
own. Nothing below was adjusted after seeing a Z number; no Z number exists
yet at lock time.

## Frozen rules
- Hard freeze: no parameter or architectural edits to M5c anywhere in this
  work. M5c is used exactly as R157a left it (scripts157/1572_m5_rerun_157a.py).
- All z-scores use the certified R168 scale sd_half_v2 and the canonical
  R119 EVAL target battery, through scripts107/lib107.py (battery, zvec,
  constraints_met). The 14 constraints are lib107.CONSTRAINTS as they stand.
- Firewalls: label tokens (lt = label) are excluded from every training set
  and every scored tail. FIT/EVAL separation is the R168 bifolium-blocked
  split family; no EVAL page contributes to any fitted quantity.

## G5a: the rank-stable distance (two-stage, frozen here)
- Stage 1 (separation statistic): for a corpus X with battery b,
  z = zvec(b, EVAL target) on the sd_half_v2 scale;
  S1(X) = mean of |z| over the four unsaturated axes h2, F1, slot_balance,
  cpl. No clipping is applied anywhere in G5a (the old dist caps at
  ZCAP = 10; that cap caused the 39.6% saturation in R168).
  slot_balance is the R148 statistic min(I,M,F)/max(I,M,F) over the 3-slot
  glyph-class masses, computed per corpus (or per block) from its token
  stream with the scripts148 slot classifier; its z uses the sd of
  FIT-minus-EVAL slot_balance differences across the 400 R168 splits,
  estimated the same way sd_half_v2 was (RMS of differences).
- Stage 2 (vote): the count of lib107's 14 constraints met by z
  (constraints_met), reported alongside S1, never averaged into it.
- Ranking under G5a = ranking by S1. Stage 2 is a gate, not a rank key.

## G2 (rank stability; the DISTANCE_CERTIFIED gate)
Panel: the 26 R165 corpora as blocked in results165/blocks_165.json
(30 blocks each, batteries already computed), target = R119 EVAL, exactly
the R167 G5 design with d_a / old D replaced by S1.
- Arm 1: mean battery of blocks 0-14 vs blocks 15-29 (first half vs second
  half), Kendall tau between the two 26-corpus rankings by S1.
- Arm 2: 30 random halvings of the 30 blocks (R167 HALVING_SEEDS), tau per
  halving, gate on the mean.
- Saturation: share of S1 axis z values at any bound across the panel.
  G5a applies no bound, so the expected share is 0; the number is still
  computed and reported (an axis value counts as saturated if it equals a
  cap the pipeline imposed; none is imposed).
- DISTANCE_CERTIFIED iff arm-1 tau >= 0.80 AND arm-2 mean tau >= 0.80 AND
  saturation = 0%.

## G1 (PC-OWN-HALF-V2 under G5a)
The 400 R168 stratified splits (seeds 168000-168399; batteries cached in
results168/work). Aggregation follows the R168 own-half precedent: the
median split.
- PASS iff the median split meets 14/14 constraints (Stage 2 vote on the
  FIT half's z against EVAL) AND the median S1 of the FIT halves <= 1.20.
- Reported regardless: the full distribution of constraint counts and S1
  across the 400 splits, and the share of splits meeting 14/14.

## NC-STRUCT-NULL (the meaningless structured null)
A finite-state generator over the 3-slot word skeleton, fitted on FIT only:
- Word assembly: each token is assembled fresh as initial-slot glyph +
  medial-slot glyph(s) + final-slot glyph, drawn from FIT slot-conditional
  glyph distributions. No word bank and no stored vocabulary: the only
  fitted objects are slot glyph distributions, a finite-state transition
  table over slot-state classes, page/line layout counts, a line-1
  emission distribution, and one leaf-coupling strength.
- Matched by construction, with calibration on FIT and verification on
  fresh seeds: (i) h2 within +/- 0.02 of the FIT value; (ii) slot_balance
  within +/- 0.02 of FIT; (iii) Line-1 {p, f} excess: generated line-1
  gallows share within +/- 0.02 of FIT's; (iv) R121 leaf-turn coupling:
  the scripts150 detector (turn_whole vs facing_whole within
  (quire, hand, currier)) reads the generated corpus within +/- 0.03 of
  the FIT ratio. Calibration tunes only the state-persistence probability,
  the leaf-catalog strength, and the line-1 boost, on a small grid fixed
  in the build script; parameters are then frozen and the verification
  run uses seeds disjoint from calibration.
- Output: generated corpora in the same (run, lab) shape lib107.battery
  consumes, page and line structure preserved, labels never generated.

## Page completion (G3 controls and the EVAL scoring)
- Scorer (fixed for every candidate): a token-level interpolated
  trigram/bigram/unigram model, add-alpha smoothing (alpha = 0.1,
  interpolation weights 0.6 / 0.3 / 0.1), vocabulary = FIT token types
  plus one UNK type. A candidate is scored by training this scorer on the
  candidate's own training corpus and measuring mean per-token
  log-likelihood on held-out page tails. Candidates:
  (a) baseline: trained on Voynich FIT running text;
  (b) M5c: trained on a M5c-generated corpus of FIT token count, generated
      by the frozen R157a code from FIT tables;
  (c) NC-STRUCT-NULL: trained on a null-generated corpus of the same size.
- Held-out set: the canonical EVAL pages. For each EVAL page, context is
  the first 70% of its running-text tokens in line order; the scored tail
  is the final 30%. The scorer is never trained on any EVAL token.
  Per-page score = mean log-likelihood over that page's tail tokens.
- G3 (controls, must pass before EVAL is scored): the identical protocol
  on Latin Bede and Italian Dante, each split into its own FIT/EVAL
  halves. The real-trained scorer must beat a shuffled-page scorer
  (trained on the same text with pages shuffled at the token level within
  page, destroying within-page continuation) on held-out tails in 30/30
  seeds, paired per-page sign-flip permutation, p < 0.01.
- G4: NC-STRUCT-NULL passes iff its calibration targets verify on fresh
  seeds (above) AND it is not GENERATOR_VIABLE on the EVAL completion
  (it must fail to beat the baseline under the EVAL rule below).
- EVAL rule (GENERATOR_VIABLE): a candidate is viable iff its per-page
  tail scores beat BOTH the baseline's and NC-STRUCT-NULL's (for M5c) at
  p_holm < 0.01 (paired per-page sign-flip permutation, 10,000 draws,
  Holm across the candidate comparisons), AND its generated corpus passes
  the frozen distance gate (Stage 2 vote >= 12/14 constraints, the level
  92% of own-half splits reach or exceed in R168) with S1 inside the
  own-half 95% band from G1, AND the independent divergence check: the
  generated corpus's SPEC metrics (sp_ed1_lex1, sp_lex_tail, sp_ed1_tail,
  pd_ed1_across) sit within the own-half 95% band of the same metrics.
  If M5c fails to beat NC-STRUCT-NULL on completion, the verdict is
  NULL_OR_PROVISIONAL and all M-series #1 rankings remain provisional,
  per the proposal.

## Seeds and outputs
Master seed 170100. Work in a checkout of the same commit under scripts_z/ and
results_z/. Deliverable: REPORT_PROPOSAL_Z_WAVE6A.md with the G1-G4
control logs and the completion results, plus ledger rows.
A null here rules out the current M5c parameter family as an explanation
of within-page continuation beyond local slot statistics; it does not
rule out non-barcode or higher-order discourse mechanisms.

---

## Amendment 2026-11-27 (before any EVAL scoring; EVAL untouched)

Null v1 (slot pieces drawn independently; only the suffix class conditioned
on the previous word) failed calibration on all seeds tried: h2 3.20-3.29
vs target 2.602 (tolerance 0.02), slot_balance 0.000 vs 0.9185 (the R148
positional gains require a word's slot parts to predict its neighbours,
which independent assembly destroys), r121 0.99-1.02 vs 1.0577. The grid
was exhausted; the design, not the seed, is the failure.

Null v2 replaces the generator internals, targets and tolerances unchanged:
(1) one phase chain over units, state = (slot phase, previous unit), every
junction fitted from the FIT decomposition, so glyph transitions are
fitted inside slots and across slot boundaries; (2) the next word's
initial distribution is conditioned on the previous word's suffix class,
and a line-level core-class transition (first core unit) ties medial
material to line context; (3) leaf coupling is positional: on a verso
page, each word copies the recto page's word at the same index with
probability leaf_s. Knobs remain three: core-class persistence, leaf
strength, line-1 mixture weight, on a fixed grid. No word bank; every
recto word is still assembled fresh.

## Amendment 2, 2026-11-27 (EVAL still untouched)

Null v2 calibration: worst-ratio 8.8 (v1: 45.9). h2 2.77-2.79 vs 2.602 on
every seed; slot_balance 0.48-0.91 (unstable, centred low); line1_pf
0.185-0.199 at the selected mixture. Sampling-noise check on FIT itself
(random page-halves, n~9-11k): h2 2.593-2.631, slot_balance 0.838-0.926,
line1_pf 0.263-0.324. The tolerances are strict but the v2 h2 miss
(~0.18) is far outside noise: a memoryless chain cannot reproduce the
manuscript's glyph-stream predictability, which is carried partly by
word burstiness (words recur inside a page). Null v3 adds one mechanism:
self-copy. With probability copy_p, a word copies a word already
generated on the same page (uniform over the page's last 20 words; never
at a line start). The copied word is the generator's own output, so the
generator still has no FIT word bank. Knobs for v3: persist {0.3, 0.6},
copy_p {0.05, 0.12, 0.20}, leaf_s {0.0, 0.2}, l1_q {0.85, 1.0}. Targets,
tolerances and the verification rule are unchanged. If v3 also fails,
the null arm is reported as a calibration failure and G4 fails with it;
no fourth design will be attempted under this preregistration.

## Amendment 2, 2026-11-27 (EVAL still untouched)

Null v2 calibration: worst-ratio 8.8 (v1: 45.9). h2 2.77-2.79 vs 2.602 on
every seed; slot_balance 0.48-0.91 (unstable, centred low); line1_pf
0.185-0.199 at the selected mixture. Sampling-noise check on FIT itself
(random page-halves, n~9-11k): h2 2.593-2.631, slot_balance 0.838-0.926,
line1_pf 0.263-0.324. The tolerances are strict but the v2 h2 miss
(~0.18) is far outside noise: a memoryless chain cannot reproduce the
manuscript glyph-stream predictability, which is carried partly by word
burstiness (words recur inside a page). Null v3 adds one mechanism:
self-copy. With probability copy_p, a word copies a word already
generated on the same page (uniform over the page last-20 words; never
at a line start). The copied word is the generator own output, so the
generator still has no FIT word bank. Knobs for v3: persist {0.3, 0.6},
copy_p {0.05, 0.12, 0.20}, leaf_s {0.0, 0.2}, l1_q {0.85, 1.0}. Targets,
tolerances and the verification rule are unchanged. If v3 also fails,
the null arm is reported as a calibration failure and G4 fails with it;
no fourth design will be attempted under this preregistration.
