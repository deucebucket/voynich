# PREREG AAr: C10 / C10+ and R121 per hand (rule-10 rerun of Wave 6B Proposal AA)

Sub-round id `AAr`. Files: `rounds_rerun/RAAr/` (this prereg, scripts, report); results `results_aar/`
(tracked, so tools/ledger reads them; round key `p-aar`). Written 2026-11-28 before any AAr evaluation.
Never edited after results exist; changes go in `ADDENDUM_AAR_A.md`.

## 1. What is rerun and why

- Original: `scripts_aa/PREREG_AA_WAVE6B.md`, `scripts_aa/REPORT_PROPOSAL_AA_WAVE6B.md`, `scripts_aa/aa1_aa.py`,
  `results_aa/eval_aa_hands.json`, `results_aa/splits_H{1,2,3}.json`, `results_aa/controls_aa.json`.
- Scope review (`var/reviews/rounds/ALL_ROUNDS_SCOPE_REVIEW.tsv`, row `Wave 6 AA`, rating `inadequate`,
  recommended grade `Not interpretable`), `rerun_what`: "Redo per-hand yardsticks with >=200 genuinely
  distinct splits (page-level if bifolia are too few) and score half against half, not whole against half;
  fix the control thresholds to z units; per-hand planted-effect power for C10+ and R121 before calling either
  a mixture effect; overfit arm with >=30 fixed-hash seeds per cell; pooled hand-interaction test (permute
  hand labels over bifolia, >=1,000 permutations) instead of three separate gates". `reason`: "Hand 3's
  'C10+ fails, z(wo_res1) -3.677' divides by sd 0.00146 from a single split and its mirror (H1 0.0093, H2
  0.0081, global v2 0.0063) ... R121 'only in Hand 3' is a power statement: ratios are 1.066 / 1.038 / 1.131,
  all positive, Hand 1 Holm p 0.013."
- Verified defects (checked before this prereg from the saved files): `results_aa/splits_H3.json` has 30
  seeds but 2 distinct splits (a split and its mirror), so Hand 3's `sd(wo_res1) = 0.00146` comes from one
  partition; `results_aa/splits_H2.json` has 18 distinct of 30. `scripts_aa/aa1_aa.py` lines 343 and 372 test
  raw `abs(wo_res1) <= 2` on values near 0.02, so the C10+ component of PC-SCRIBE-SPLIT and NC-SHUF-SCRIBE
  could not fail. AA scored each hand's full text (about 11,000 tokens) against targets built from half
  texts (about 5,500 tokens).
- Claims under test (AA report, headline verdicts 2 and 3): "C10+ (word-order residuals): MIXING ARTIFACT.
  Holds in Hand 1 ... and Hand 2 ...; fails in Hand 3 (wo_res1 z = -3.68, gate |z| <= 2). Constraint C10
  fails with it." and "R121 leaf-turn coupling: MIXING ARTIFACT under the locked joint gate ... only Hand 3
  passes". `hypotheses/convergence.md` (Round 160c / Wave 6 paragraph) turns these into the instruction
  "**`C10+` and R121 must be stated per hand**". This rerun decides whether that instruction stands.
- In scope: C10 (`nwce_pp`), C10+ (`wo_res1`, `wo_res2`) and R121 per hand. Out of scope (stated deviation):
  AA's 3-slot and directionality arms (not disputed by the scope review), and the overfit arm (an M-series
  generator question, not a C10 / R121 question; it stays as published).

### Statistics (imported, not reimplemented)

- C10 / C10+: the three lines of `scripts107/lib107.battery` that compute `nwce_pp`, `wo_res1`, `wo_res2`
  (lib107.pos_class, lib107.shuffle_groups with seeds 107400+s / 107450+s, lib10.next_word_cond_entropy
  within page, lib10.word_mi within line top_k 50). `rounds_rerun/RAAr/c10stat.py` holds the reference path
  (those calls verbatim) and a fast path that applies the same random stream to an integer word array; the
  two agree to 1e-12 and the reference reproduces AA's published Hand 1/2/3 full-text values bit for bit
  (Hand 1 `wo_res1 0.019048481790925026`, `wo_res2 0.011069967705223255`; Hand 2 `0.024733486181410858`;
  Hand 3 `0.022320266068682065`). Every script asserts the agreement on its first text of each kind.
- R121: `scripts150/1501_proposal_l_markov_barcode.eval_r121_leaf_turn` (as AA called it). The module's
  hard-coded `WT` path is set to this worktree's root (the same `results42/codicology.json`). To keep the
  null draws, `rounds_rerun/RAAr/r121draws.py` is a copy of that function that also returns the draw
  arrays; the script asserts its summary equals the original function's output (same seed, same n_perm)
  for every hand and transcription before using it.

### Disclosure of numbers seen before this prereg

- AA's published values (all of them) and the reproduction of AA's three full-hand `c10` values above.
- A timing pilot of the R121 detector on ZL (lib_r10, running, glyph) with 1,000 permutations printed:
  Hand 1 turns 53, `turn_whole 1.0687`, p `0.004`; Hand 2 turns 20, `1.0372`, p `0.027`; Hand 3 turns 13,
  `1.1308`, p `0.001`. These are the primary R121 cells of this prereg recomputed with the same seed, so
  they are disclosed here; nothing in the design below was chosen after seeing them (the design follows the
  scope-review row, which predates them).
- A control-only check: Bede laid on the Hand 3 skeleton gives `wo_res1 0.0222`, `wo_res2 0.0034`,
  `nwce_pp 0.953` (one seed).
- No other Voynich C10 / C10+ number on the lib_r10 transcriptions has been computed.

## 2. Design

### Data, strata, transcriptions

- Primary: `zl` (lib_r10 `transcriptions.load("zl", "running", "glyph", "split")`, words with `?` dropped;
  34,977 running tokens). Hands from the IVTFF page header (`hd`), identical to lib10 on every page.
  Hand 1: 112 pages, 10,548 tokens (all Currier A). Hand 2: 46 pages, 10,832 (all B). Hand 3: 31 pages,
  11,721 (28 B, 2 A, 1 unknown). Hands 4 and 5 (541 and 874 tokens) are below the size AA itself required
  and are not tested.
- Robustness transcriptions: `it` and `rf` (EVA, glyph carving; `coverage_report()`: IT 34,411 running
  tokens, same words 0.907; RF 34,625, 0.842). Replication criterion for any primary rejection or
  difference: the same sign and p < 0.05 (or, for a gate, the same gate outcome) in **both** IT and RF.
- Carving: glyph only (the statistics are word-level; the carving enters only through the first / last glyph
  of the C10+ constrained shuffle). Spaces: split. View: running (labels excluded, method rule 6).
- Currier: Hand 1 is Currier A and Hands 2 and 3 are Currier B, so a Hand 1 vs Hands 2/3 difference cannot
  be told from a Currier difference. The Hand 2 vs Hand 3 comparison inside Currier B is the one that
  separates hand from language, and it is a separate test (G-INT-B below).

### Arm 1. Per-hand yardsticks, page level, 200 distinct splits (descriptive repair of AA's gate)

- Per hand, 200 **distinct** unordered page-level partitions into two halves (a split and its mirror count
  once). Pages are shuffled inside (section, Currier) strata of the hand and dealt alternately, starting
  side chosen at random; a draw is kept if the token imbalance is at most max(60, 1% of the hand's tokens)
  and its partition is new. If 200 distinct partitions are not found in 200,000 draws, the tolerance doubles
  (recorded). Bifolium blocking is not used: Hand 3 has too few bifolia (AA found two splits).
- Per split: c10 of both halves. Yardstick (AA's estimator): target = mean of the 200 second halves;
  sd = RMS of (first half - second half).
- Reported (descriptive, not gates): AA's exact gate recomputed with the repaired yardstick (full hand text
  against its own half target, size-mismatched as in AA); each hand's half-mean on each other hand's
  yardstick (3 x 3).

### Arm 2. G-HAND: each hand on the global C10 / C10+ yardstick, half against half (primary gate)

- Global size-matched yardstick per hand: 200 pairs of disjoint page sets drawn from all running pages
  (every hand), each set filled stratum by stratum ((Currier, section) strata, quotas proportional to the
  whole manuscript) up to that hand's mean half-size in tokens (tolerance 2%). T_g = mean c10 of the second
  sets, sd_g = RMS(first - second) (AA's estimator at the hand-half size).
- Score: z_h = (mean over the hand's 200 half texts of the metric - T_g) / sd_g, for `nwce_pp`, `wo_res1`,
  `wo_res2`.
- Gate G-HAND-C10+(h): C10+ holds in hand h iff |z_h(wo_res1)| <= 2 and |z_h(wo_res2)| <= 2.
  Gate G-HAND-C10(h): C10 holds iff |z_h(nwce_pp)| <= 2 (AA's |z| <= 2 rule on split scale, unchanged).

### Arm 3. G-PRESENT: within-line word-order structure present in each hand (primary, p-values)

- wo_res1, wo_res2: null = the statistic's own constrained shuffle (words permuted within (page, position
  class, first glyph, last glyph)), seeds 50000+k; nwce_pp: null = shuffle within (page, position class),
  seeds 60000+k. 1,000 draws per hand on ZL (p-values), 200 on IT and RF. Direction: wo_res greater,
  nwce_pp less. Every draw saved.

### Arm 4. G-INT: pooled hand-interaction test (primary, p-values)

- Statistic per metric: Q = sum over hands h of (m_h - mean of the three m_h)^2, m_h = metric on hand h's
  full text (sizes 10.5-11.7 k tokens).
- Null G-INT-ALL: the pages of Hands 1-3 reassigned at random to three pseudo-hands whose token counts
  match the real hands within 2% (pages dealt in random order to the group furthest below its quota;
  redrawn until all three are within tolerance). 1,000 permutations on ZL, 200 on IT/RF. Page level, not
  bifolium level (the scope review asked for bifolia; Hand 3's bifolia are too few to permute, stated).
- Null G-INT-B: the same with only the Currier B pages of Hands 2 and 3 and two pseudo-hands
  (Q over two groups). 1,000 permutations on ZL, 200 on IT/RF.
- Also reported per hand: the deviation d_h = m_h - mean of the other two, against its own permutation
  draws (descriptive, two-sided).

### Arm 5. R121 per hand (primary, p-values) and heterogeneity

- `eval_r121_leaf_turn(hand tokens, n_perm=1000, seed=150)` per hand (AA's call with 1,000 in place of 300
  permutations), draws kept. Primary statistic: turn_whole (ratio to the within-stratum page-permutation
  null), p one-sided (greater).
- Heterogeneity H-R121: Cochran's Q on the three hands' excess e_h = turn_whole_h - 1 with
  se_h = null_sd(turn mean) / null_mean, df = 2, parametric p (stated as parametric).
- AA's joint gate (ratio >= 1.05 and p_holm < 0.01) is reported per hand for continuity, not used as a gate.

### Holm family (ZL, primary)

G-PRESENT 9 (3 hands x 3 metrics) + G-INT 6 (2 designs x 3 metrics) + R121 3 + H-R121 1 = **19 p-values**,
Holm at 0.05. With 1,000 draws the empirical floor is 1/1001 < 0.05/19, so Holm is not floor-blocked
(`nulls.draws_for_holm(19) = 380`). H-R121 enters with its parametric p. IT and RF cells are robustness
only (replication criterion above), not in the family.

## 3. Controls (all seven, `lib_r10.controls`, built on each hand's own tokens / skeleton)

Bede, Caesar, Dante, Decameron laid on the skeleton (seed s uses the text rotated by 7919 s + 1 words,
s = 0..29, the round-49 convention, through the lay_on_skeleton rule), encrypted Latin = substitution of
that Bede (seed 1), Timm = `controls.timm(tokens, 8 + s)`, shuffled Voynich = `controls.shuffled(tokens,
20261117 + s)`. 30 seeds per control and gate; the seed-0 control also gets a full null (200 draws) stored as
the cell's control record.

| Gate | Control(s) | Expected | Pass rule (each control and hand on its own) |
|---|---|---|---|
| PC-PRESENT | Bede, Caesar, Dante, Decameron, encrypted Latin on hand h | natural word order is detected | z(wo_res1) >= 3 (vs that control's own 200-draw null at seed 0) in >= 27 of 30 seeds |
| NC-PRESENT | shuffled Voynich on hand h | no within-line order | |z| >= 3 on any of the three metrics in <= 3 of 30 seeds |
| (reference) | Timm on hand h | no fixed expectation (self-citation copying can create pair structure) | reported only, no gate |
| NC-HAND | all seven, pseudo-hand h of a text laid on / generated from all running pages | a homogeneous text holds every pseudo-hand inside its own global yardstick | G-HAND fails (either C10+ metric or C10) in <= 3 of 30 seeds (10 splits per seed; yardstick from that control's seed 0, 200 pairs) |
| NC-INT | all seven on the Hands 1-3 skeleton (and the B-only skeleton for G-INT-B) | no hand interaction (hands are labels of skeleton pages only) | p_emp < 0.05 (vs that control's 200-permutation null at seed 0) in <= 5 of 30 seeds |
| NC-R121 | Bede, Caesar, Dante, Decameron, encrypted Latin, Timm on hand h, tokens in folio order | no leaf-turn coupling (text chunks on pages are unrelated) | turn_p < 0.05 (200 permutations) in <= 5 of 30 seeds |
| INV-R121 | shuffled Voynich on hand h | R121 reads page vocabularies only, so it equals the Voynich value | turn_whole identical to the Voynich hand value (1e-12) in 30 of 30 seeds |

A failed control gate makes the arm it controls BLIND (reported, not read as a rejection).

## 4. Power (planted effects, >= 30 seeds each; sizes below 10% included)

Original effects that matter: AA's Hand 3 C10+ claim is a shift of `-0.0054` in wo_res1 (z `-3.677` times
sd `0.00146`), about 24% of Hand 3's value; the global R121 effect is `turn_whole 1.0754`.
Analytic pre-estimate for G-HAND: AA's distinct-split scales for Hands 1/2 (sd 0.0093 / 0.0081) suggest a
half-size yardstick sd near 0.009-0.011, so |z| > 2 needs a shift near 0.02, i.e. about the whole wo_res1
value: G-HAND can catch a hand with no within-line structure, not a 24% shift. The planted curves measure it.

- P-C10 (for G-HAND and G-INT): in hand h, words are shuffled within a fraction f of its lines
  (f in 0.02, 0.05, 0.10, 0.20, 0.40, 1.0), 30 seeds per f and hand. Detection for G-INT: the planted text's
  Q exceeds the 95th percentile of the unplanted Voynich permutation null (fixed null) on that metric.
  Detection for G-HAND: |z_h| > 2 with the hand mean taken over 10 random splits of the 200 (20 halves).
  Each plant's mean achieved shift in wo_res1 is recorded.
  Gate P-HAND(h): G-HAND detection >= 90% at f = 1.0, else G-HAND in that hand is BLIND.
  Gate P-INT: G-INT-ALL detection >= 90% at the smallest f whose mean |shift| >= 0.0054 in each hand; if not
  met, "no interaction" is reported as "not detected; underpowered at AA's effect size", not as invariance.
- P-R121: base = hand h's text with page identities permuted within the detector's strata (coupling removed),
  then for every turn pair a fraction q of the second page's words (len >= 2) is replaced by words drawn from
  the first page (q in 0.005, 0.01, 0.02, 0.04, 0.08, 0.16), 30 seeds per q and hand, 200 permutations per run.
  Detection: turn_p < 0.05. q = 0 (base only) gives the false-positive rate (<= 5 of 30 required).
  Gate P-R121(h): detection >= 90% at the smallest q whose median achieved turn_whole >= 1.0754; a hand that
  misses it is underpowered for the global effect, and its non-significance is not evidence of absence.

## 5. Decision rules and fixed wording

C10+ / C10 per hand (claim "C10+ fails in Hand 3; mixture effect"):
- REPLICATES if a hand fails G-HAND-C10+ with P-HAND and every control gate of the arm passing, and IT and RF
  give the same gate outcome.
- DOES_NOT_REPLICATE if all three hands hold G-HAND-C10+ (P-HAND passing) and G-INT-ALL and G-INT-B are not
  Holm-significant for wo_res1 / wo_res2 with P-INT met: "C10+ holds in every hand at the size AA claimed;
  the per-hand instruction for C10+ does not stand."
- NARROWER if all hands hold G-HAND-C10+ but a G-INT test is Holm-significant (replicated in IT and RF):
  "C10+ holds in every hand on the global yardstick; hands differ in level (state the per-hand values as a
  level difference, not a failure)". Also NARROWER if G-INT is not significant but P-INT fails: "no hand
  failure and no detected difference, but the difference AA claimed is below what the test can see".
- BLIND if P-HAND or a control gate of G-HAND / G-INT fails.
- The same rules, separately, for C10 (nwce_pp).

R121 per hand (claim "R121 only in Hand 3; mixture effect"):
- REPLICATES iff Hand 3 is Holm-significant, at least one other hand is not significant **with** P-R121
  passing for that hand, and H-R121 is Holm-significant.
- DOES_NOT_REPLICATE if H-R121 is not significant, or every non-significant hand fails P-R121 (then the
  pattern is a power statement): "R121's per-hand differences are not shown to be real; state R121 globally
  with a per-hand power caveat."
- NARROWER if every hand is significant or H-R121 is significant without a powered null hand
  (say which).
- BLIND if NC-R121, INV-R121 or the q = 0 false-positive check fails.

Recommended grade and constraint impact are stated in the report from these outcomes; every control, every
gate and every run is reported, including failures.

## 6. Runtime

Measured on controls and AA's published hand texts: c10 fast path 0.4 s per hand text (0.15-0.2 s per half),
R121 1-3 s per hand at 1,000 permutations. Estimated total about 4-5 CPU hours, 4 worker processes
(nice 10), about 1.2 h wall.

## 7. Deviations

None at registration.
