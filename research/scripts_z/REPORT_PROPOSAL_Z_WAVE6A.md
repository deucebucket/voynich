> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Report: Wave 6A Proposal Z

Run 2026-11-27 under PREREG_Z_WAVE6A.md (locked before any Z run; two
amendments to the null-generator design, both recorded in the prereg
file before EVAL was touched). All computation on the project's machine, in a
checkout of the same commit, scripts in scripts_z/, results in results_z/.

## Stage 1: the G5a rank-stable distance (G1, G2)

G5a is a two-stage statistic. Stage 1 is S1, the mean absolute z over
four unsaturated axes (h2, F1, cpl, slot_balance), computed on the
sd_half_v2 scale against the canonical R119 EVAL target, with no
clipping anywhere. Stage 2 is the frozen lib107 14-constraint vote,
reported alongside, never averaged in. slot_balance is the R148
positional-gain statistic as implemented in scripts144/148 (character
positions); its scale (sd 0.0922) is the RMS FIT-EVAL difference across
the 400 R168 bifolium splits, the same estimator form as sd_half.

G1 (PC-OWN-HALF-V2): PASS. Across the 400 R168 splits, the median FIT
half meets 14 of 14 constraints against the EVAL target; 68.75% of
splits meet 14/14; median S1 is 0.695, 95th percentile 1.075.

G2 (rank stability): PASS. On the 26-corpus R165 RANKMAP panel, S1
rankings from the first-half blocks vs the second-half blocks agree at
Kendall tau 0.932; across 30 random halvings the mean tau is 0.964
(sd 0.010, minimum 0.938). Saturation is 0% by construction; 51.9% of
the axis values would have been capped under the old ZCAP=10 scalar
distance. For comparison, the R167/R168 scalar distances scored tau
0.649/0.551 (D_A) and 0.588 (old D) on the same design and failed.

Verdict for this arm: DISTANCE_CERTIFIED. The G5a statistic is
rank-stable where both predecessor distances were not.

Two qualifications. First, the statistic is dominated by F1: across
the panel the mean absolute z is 100.9 for F1, 29.2 for h2, 6.2 for
slot_balance, 5.1 for cpl. The certification covers this frozen
statistic, F1 weighting included. Second, S1 is a four-axis
separation statistic, not the full battery. Its nearest panel corpus
is CHINESE_PINYIN (S1 9.65); that is an artefact of the four axes and
of rank-mapping, not a language finding. The full-battery nearest
corpus in R168 was Italian Dante.

## Stage 2: NC-STRUCT-NULL calibration (G4)

The null specified by the proposal (a meaningless finite-state
generator matching h2, slot_balance, the line-1 {p,f} excess, and the
R121 leaf-turn coupling, with no lexical structure) could not be
calibrated. Three designs were tried, each documented in the prereg
file before the next began:

1. v1, slot pieces drawn independently, only the suffix class
   conditioned on the previous word: best worst-ratio 45.9.
   h2 3.20-3.29 against a target of 2.602; slot_balance 0.000
   against 0.9185.
2. v2, a phase chain over units with suffix-class conditioning and a
   line-level core-class transition, positional leaf copying: best
   worst-ratio 8.8. h2 2.77-2.79 on all fresh seeds; slot_balance
   0.48-0.91, unstable.
3. v3, v2 plus a self-copy mechanism (a word copies an earlier
   own-generated word on the same page): best worst-ratio 9.5.
   h2 2.78-2.84; slot_balance on fresh seeds 0.41-0.70.

Targets and tolerances (h2 and slot_balance and line-1 share within
0.02, R121 ratio within 0.03, on five fresh seeds) were not met by
any design. Sampling noise measured on FIT itself (random page
halves) is h2 2.593-2.631 and slot_balance 0.838-0.926, so the h2
miss of about 0.18 is far outside noise.

A decomposition localises the failure. Shuffling FIT word order
(words intact) moves h2 only to 2.669. Shuffling glyphs within FIT
words moves it to 3.772. The manuscript's glyph-stream
predictability therefore lives inside its word forms: the specific
memorised glyph sequences of its word types. A generator forbidden
from memorising word sequences has a floor near h2 2.78 on this
evidence, 0.18 above the manuscript. The M5c corpus generated for
Stage 4 has h2 2.793, the same floor. slot_balance fails for the
matching reason: the R148 statistic measures whether a word's slot
parts predict its neighbours, which is again a property of a
memorised vocabulary in use, not of slot assembly.

G4: FAIL. The null does not pass, because its calibration arm
failed. The comparisons in Stage 4 that involve the null are
reported as descriptive only.

## Stage 3: page-completion controls (G3)

PASS. On Latin Bede and Italian Dante (220-word pseudo-pages, first
half train, second half held out), a scorer trained on the real text
beat the same text shuffled within pages on held-out page tails in
30 of 30 seeds for each text (paired per-page sign-flip permutation,
p < 0.01 every seed; smallest mean advantage +0.115 log-probability
per token for Bede, +0.315 for Dante). The completion protocol
detects real within-page structure in natural text.

## Stage 4: EVAL page completion and the viability gates

Held-out set: the 85 canonical EVAL pages with at least 10 tokens.
Scorer: the locked interpolated trigram (weights 0.6/0.3/0.1,
add-0.1 smoothing, FIT vocabulary plus UNK). Each candidate is
scored by training the scorer on the candidate's own corpus
(FIT-sized, 20,289 tokens) and scoring each page's final 30% of
tokens given its first 70%.

Mean per-page tail-score differences (log-probability per token,
paired sign-flip permutation, 10,000 draws):

1. M5c-trained minus FIT-trained: +0.649, p_holm 0.0002.
2. M5c-trained minus null-trained: -0.155, p_holm 0.0002.
3. Null-trained minus FIT-trained: +0.803, p 0.0001 (descriptive;
   the null is uncalibrated).

M5c beats the real-text baseline and loses to the meaningless
null. At this corpus size the trigram scorer rewards the
concentration of a synthetic training corpus over the fidelity of
the real FIT text; both synthetic corpora beat the baseline, and
the lexicon-free one beats M5c. Under the preregistered rule, a
candidate that fails to beat NC-STRUCT-NULL cannot be certified.

Distance gate for the M5c corpus: FAIL. Its battery meets 6 of 14
constraints on the v2 scale (C1, C4, C9, C10+, R80/82, R106 pass).
S1 is 3.41 against an own-half 95th percentile of 1.075. The large
axes are F1 (z +5.79) and h2 (z +4.98); cpl is inside (z -1.72) and
slot_balance is inside (z -1.16). Protocol note: this is a single
corpus generated on the FIT layout, the training corpus of the
completion arm. Under R168's protocol (four EVAL-layout corpora,
mean battery) M5c met 8 of 14 constraints. Either way it is below
the preregistered 12 of 14.

Divergence gate: FAIL. Of the four SPEC metrics, sp_ed1_lex1 and
pd_ed1_across fall inside the own-half 95% band; sp_lex_tail and
sp_ed1_tail fall outside it.

## Verdicts

1. DISTANCE_CERTIFIED: the G5a two-stage statistic passes G1 and
   G2. Work that needs a rank-stable distance can use S1 plus the
   Stage-2 vote.
2. G3 PASS: the completion protocol is validated on natural text.
3. G4 FAIL: NC-STRUCT-NULL as specified cannot be calibrated; the
   low-level targets themselves encode memorised word sequences.
4. GENERATOR_VIABLE: no. M5c fails the completion head-to-head
   against the null and fails the distance and divergence gates.
   Verdict for the generator arm: NULL_OR_PROVISIONAL. All M-series
   number-one rankings remain provisional.

What this does not settle: whether a different scorer (a
character-level or neural model) would rank M5c above the null on
the same held-out pages, and whether a null granted a word bank
could be calibrated (it could, trivially, but it would no longer
be the null the proposal specified). Both are questions for a new
preregistration.

## Files

scripts_z/PREREG_Z_WAVE6A.md (locked design, two amendments),
scripts_z/z1_g5a.py, z2_null.py, z2b_null.py, z2c_null.py,
z3_completion.py; results_z/g5a_g1_g2.json, split_sb.json,
block_sb.json, null_targets.json, null_calibration.json,
null_calibration_v2.json, null_calibration_v3.json,
null_verification_v2.json, null_verification_v3.json,
m5c_battery.json, g3_controls.json, eval_completion.json.
Run in a checkout of the same commit on the project's machine.
