> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# PREREG AA (Wave 6B): Scribe-Stratified Battery, Label/Prose Firewall, Overfit Ceiling

Locked 2026-11-27 before any AA run. Source: Proposal AA in
PREREG_WAVE6_TEST_PROPOSALS as tasked in
NEXT_TASK_AE2_AND_PROPOSAL_AA.md. Scoring uses the G5a distance
certified in Wave 6A (Stage 1 S1 + Stage 2 constraint vote).

## Population and firewall

All corpora are lib107 running tokens only (35,070 tokens,
lt = paragraph). Label tokens (768 in the canonical FIT half alone)
are excluded from every training set, battery, and scored corpus in
this round: the hard label/prose firewall. Batteries are computed
with lab = []. The two label metrics (lab_o_ex, lab_att) and the
constraint built on them (C9) are therefore not evaluated; they are
reported as FIREWALLED wherever constraint counts appear, and
counts are given over the 13 prose constraints.

## Hand groups

Page majority hand from running tokens. Groups: Hand 1 (10,583
tokens), Hand 2 (10,846), Hand 3 (11,762), pooled Hands 4+5
(544 + 874 = 1,418; sensitivity arm only, per the proposal's
N >= 1,000 rule). Tokens with no hand attribution (461) are
excluded from all hand arms.

## Within-hand splits and scales

Per group, 30 bifolium-blocked random splits (seeds 171100 +
group_index*1000 + s), built with the R168 stratified algorithm
restricted to the group's pages: bifolia are never split within
the group, strata are (section, Currier) majorities, redraw until
the token imbalance is within max(60, 0.6% of group tokens). Per
split, FIT and EVAL batteries (lab = []) and FIT/EVAL slot_balance
(R148 definition as implemented in the Z run: scripts144
eval_positional_semantics, character-split tokens, seed 148).
Per-group target = mean EVAL battery; per-group scale sd = RMS of
FIT minus EVAL differences per metric (the sd_half estimator,
per group); slot_balance target/scale likewise.

## Gated constraint checks (Hands 1, 2, 3)

On each hand's full running text, z-scored against its own
target/scale:

1. C10+: |z(wo_res1)| <= 2 AND |z(wo_res2)| <= 2.
2. 3-slot equal context weight: full-text slot_balance within
   target +/- 2 sd AND the R148 gains pass the floor rule
   (min gain > 0.005, max gain > 0.01), so the balance is a real
   balance and not the floored zero.
3. L-to-R directionality: |z(dir82)| <= 2.
4. R121 leaf-turn coupling: scripts150 eval_r121_leaf_turn on the
   hand's full running text (its strata are (quire, hand,
   Currier), so a single-hand input is within-hand by
   construction): holds iff turn_whole >= 1.05 AND turn_p < 0.01,
   with Holm correction across the three hands' p-values. A hand
   with fewer than 10 usable page pairs is INSUFFICIENT, not a
   failure.

The battery constraints are z-scale criteria by construction (the
certified framework's hold criterion is |z| <= 2 on split scale);
R121 carries the permutation p-value, Holm-corrected across hands.
Verdict per constraint: SCRIBE_INVARIANT for that constraint iff
it holds in all of Hands 1, 2, 3; otherwise the constraint is
declared a SCRIBE_MIXING_ARTIFACT (downgraded from global
invariant to cross-hand mixture effect). Overall verdict
SCRIBE_INVARIANT_HOLDS iff all four constraints are invariant.
Pooled Hands 4+5 results are descriptive and decide nothing.

Per-group reporting also includes: full battery z-profile, S1 on
the group's own scales, and the prose constraint count (x/13).

## Deliberate overfit ceiling

Distance = S1 against the canonical EVAL target on the certified
scales (sd_half_v2; slot_balance target 0.7974, sd 0.0922 from the
Z run). Four seeds per arm (171500+, M5c; 171510+, R2_prose).

- M5c held-out: tables fitted on canonical FIT
  (scripts157 build_fit_m5_tables, record parameters), generated
  on the EVAL layout.
- M5c overfit: tables fitted with a degenerate all-pages-FIT
  split installed (100% of running text), generated on the EVAL
  layout under the restored canonical split.
- R2_prose held-out: lib107.gen_R2 with the R119 record
  parameters {m 1.4, pi 0.65, v 0.15, kappa 0.5, e1 SPELL},
  src culpeper, on the EVAL layout.
- R2_prose overfit: gen_R2 with a degenerate all-pages-EVAL split
  installed, so the generator pours its full source onto 100% of
  the layout; the whole generated corpus is scored.

OVERFIT_BOUND per generator: drop = mean S1 held-out minus mean
S1 overfit must be <= 0.50 (S1 is a mean |z|, so its units are SD
units). A larger drop flags excessive memorisation capacity for
that generator.

## Blind controls

PC-SCRIBE-SPLIT: Latin Bede and Italian Dante (lib107.bede_words),
30 seeds per text. Each text is chunked into 220-word pseudo-pages
(the Z G3 convention); the page sequence is cut into three
contiguous ranges with cut points jittered +/-10% by seed, and
ranges are assigned to pseudo-hands by a seeded permutation.
Pseudo-hand tokens are built with the round-163 lay machinery (the
same path the R165 batteries used). A pseudo-hand retains the
natural signature iff C10+ holds on battery-internal residuals
(|wo_res1| <= 2 AND |wo_res2| <= 2) AND its slot_balance passes
the floor rule with sb > 0. Control passes iff in 30/30 seeds all
three pseudo-hands retain the signature, per text.

NC-SHUF-SCRIBE: per hand (1, 2, 3), 30 seeds (171700 + hand*100 +
s): the hand's running tokens with word order shuffled globally.
The shuffle must destroy both gated statistics: C10+ fails
(|wo_res1| > 2 OR |wo_res2| > 2) AND slot_balance is floored
(sb = 0). Control passes iff both fail in 30/30 seeds per hand.

Master seed 171100. Work dirs: scripts_aa/, results_aa/ in the
checkout of the same commit. No M-series parameter or architecture changes
(the Wave 6 freeze stands); the overfit arm changes only the
fitting corpus, as the proposal specifies.
