> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Wave 6 Synthesis and Status

Consolidation of the Wave 6 programme (Proposals Z, AA, AB/160c,
AC, AD, and the AE clustering line), grounded in the evidence
ledger at 80 findings (Holds 37, Partial Support 22, Not
interpretable 21) as of 2026-11-27. All verdicts below are the
preregistered verdicts of their rounds; pointers are to the
reports in this dossier and the ledger rows summarising them.

## Certified advances

1. **G5a rank-stable distance (Proposal Z, Wave 6A):
DISTANCE_CERTIFIED.** The two-stage distance (Stage 1: mean |z|
over h2, F1, slot_balance, cpl on the R168 sd_half_v2 scales, no
clipping; Stage 2: the frozen 14-constraint vote) passed both
stability gates on the 26-corpus R165 panel: Kendall tau 0.932
(first half vs second half) and 0.964 mean over 30 random
halvings, against the 0.80 gate, with 0% saturation where the
old capped distance saturated 51.9% of panel z values. G1
own-half also passed (median bifolium split meets 14/14
constraints, median S1 0.695). Every future distance claim in
this project should be stated in G5a terms.

2. **The {p, f} gallows split (Round 160c + Proposal AB + the
1603 crosscheck): HOLDS.** On 306 certified crops from the project owner's
blinded double-pass labelling (repeat kappa 0.773), the BAR/HOOK
left-stroke variant splits by word position (word-initial HOOK
117/125 = 0.936 vs word-internal 82/181 = 0.453) and by hand
(Hand 5 HOOK share 0.211 vs Hand 1 0.763), significant under both
marginal and stratified statistics, and the split survives all
five sensitivity tiers of the 1603 crosscheck, including both
worst-case assignments of the 54 disagreement crops. The AE
gate BORDERLINE_DEPENDENT does not trigger. The variant is a
distributional fact about position and scribe, established
independently of any clustering claim (see the AE exclusion
below).

3. **Proposal AA scribe decomposition (Wave 6B): PARTIAL
SUPPORT, with the decomposition itself certified.** Per-hand
batteries on bifolium-blocked within-hand scales show two of the
four gated global claims are per-hand invariants (3-slot context
weighting: slot_balance 0.726 / 0.761 / 0.837 in Hands 1/2/3, all
within their own target bands with gains above the floor;
directionality: z −0.019 / −0.225 / 1.079) and two are cross-hand
mixture artifacts (C10+ fails inside Hand 3, z(wo_res1) = −3.677;
R121 leaf-turn coupling meets its joint gate only in Hand 3).
Every hand is internally homogeneous (own-scale S1 0.166–0.283).
The OVERFIT_BOUND holds for both generators tested (M5c drop
+0.460 against the 0.50 limit; R2 −1.434). Global statements of
C10+ and R121 must from now on be stated per hand or not at all.

## Negative and provisional results

1. **NC-STRUCT-NULL: G4 FAIL, and the failure is a finding.**
Three successively stronger lexicon-free finite-state designs
all failed calibration on fresh seeds, localised by shuffle
decomposition: Voynich h2 lives inside word forms. Shuffling
word order moves FIT h2 from 2.602 to 2.669; shuffling glyphs
within words destroys it (3.772). A lexicon-free generator
floors at h2 ≈ 2.78; M5c's own generated corpus sits at 2.793,
the same floor. slot_balance fails for the matching reason.

2. **M5c: NULL_OR_PROVISIONAL.** On the blind 70/30 held-out
page completion, an M5c-trained scorer beat the FIT-trained
baseline (+0.649 log-prob/token) but lost to the uncalibrated
null-trained scorer (−0.155), and the M5c corpus failed both
the distance gate (6/14 constraints, S1 3.414 against an
own-half p95 of 1.075) and the divergence gate. All M-series
rankings, including M5c's #1 position, remain provisional. The
G3 natural-text controls passed 30/30 on Bede and Dante, so the
protocol itself detects real structure where it exists.

3. **The AE k-counting line: closed by exclusion.** Six
preregistered attempts (AE–AE-6) to count morphological
sub-clusters in the 1,395 {p, f} crops all closed
UNTESTABLE_INSTRUMENT at the control gates, and the Voynich
stage was never run. The D_reg representation separated the
known textura classes at the true k in every attempt (forced-k
ARI 1.000); what failed, each time differently, was the
selection rule. Two statistic classes are now excluded as
counting methods for this representation: BIC margins (AE
over-split; AE-2 could not count past 2; AE-3 undercounted at a
pooled-max step threshold; AE-4 failed in both directions at
per-step quantiles) and subsample stability (AE-5 ran away
under largest-k; AE-6 ran away under consecutive-from-2, because
genuine classes split reproducibly at every granularity, so
stability certifies one-vs-many but carries no counting
information). Sub-cluster inspection continues through the
Workshop's visual stacking and borderline triage tools
(PRs #621–#623, live), not through unsupervised counting.

4. **Control-instrument findings worth keeping.** The
PC-SCRIBE-SPLIT failure in AA decomposes entirely to the R148
slot statistic's floor rule at reduced scale (C10+ failed 0 of
180 pseudo-hands); NC-SHUF-SCRIBE passed only through battery
non-computability. Both are recorded so the instruments are not
misread later.

## Paused proposals and their exact prerequisites

**Proposal AC (tracer v2.5 held-out validation): PAUSED on
data.** The existing 46-snippet held-out set is spent (scored
once, for v2.3.x), and the single-run rule forbids re-scoring
it. Shipping v2.5 requires a fresh set frozen with sha256
before scoring: ~20 new 240×90 snippets double-traced and
adjudicated on pages that are neither dev, held-out, nor
synthetic-background, stratified over hands and conditions
(Option A), or the project owner's own post-v2.5 line corrections frozen
the same way (Option B; only 5 line edits are banked today).
The governing ship gate is Proposal AC's SHIP_V2_5 (centreline F
and stroke recall 95% CI lower bounds > 0; parchment FP increase
≤ 0.01), locked 2026-11-27. An unblocking kit accompanies this
synthesis: ac_candidate_snippets.json pre-selects 20 candidate
snippets on unused pages, stratified by hand and proxy
condition, ready for double-team tracing. Separately,
line_zl_map.v2.tsv does not exist yet; it is built from v1 plus
the Workshop line edits when enough edits are banked.

**Proposal AD (cross-codex calibration at scale): PAUSED on
data.** Ready today: the Round 153 panel only, 6 dated hands ×
36 audited ink crops. AD requires 30–50 internally dated
1400–1450 cursive hands at the same standard, plus a
non-European / non-cursive outgroup ink-crop panel (none
exists). The accompanying manifest (ad_prompt20_candidates)
packages the seven Prompt 20 witnesses (two with verified live
IIIF manifests: BAV Pal. lat. 1369 and St. Gallen Cod. Sang.
756); crediting all seven after retrieval and audit reaches 13
of 30. The remaining gap is 17+ further dated codices plus the
outgroup panel.

## Workshop state

Live on the workshop development branch and deployed: the R28 labeller with
the re-cut 500-crop manifest_v2 queue installed (h-ids, recut
boxes), visual stacking with multi-tile stitching, the stand-out
collector with 25 real outlier candidates (the dial-page codes
@169–@172 and @204 remain a data112 coverage gap, not a code
gap), borderline triage against the certified BAR/HOOK stacks,
and glyph minting wired through variants.json into the TTF/WOFF2
build with the built font registered for live previews
(PRs #621, #622, #623; cargo 176 passed, svelte-check 0/0,
vitest 266 passed at the merged HEAD).
