# Round 88 preregistration: line-start forms, stem-dependent spelling rule vs selected set vs layout (round 72b; issue #327, refs #289)

Written 2026-11-21 and merged before any round-88 statistic is computed on the Voynich text. Refs #327 (review 2 proposal 4, `review/REVIEW_69_79.md` section 5; detail `review/parts69/PART_A_line_grammar_70_72_73_79.md` sections 2 and 6.1; reference script `review/fixes69/r72_length_matched_conservation.py`) and #289 (round 72). Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Why

Round 72's preregistered three-way class is inconclusive: the vocabulary control LEX-real failed its rho gate (median rho 0.08 against the required 0.5; `scripts72/PREREG72_LINE_START_CONSERVATION.md` stop rule), so the report was relabelled "inconclusive (stop rule)". The independent review (`review/parts69/PART_A_*.md` section 2) found three further problems:

1. **R in the code is not the prereg's R.** The prereg says r_u is "clipped at 0; R recomputed as the sum". `fit_model` (`scripts72/721_conservation.py`) returns R = 1 - one_r (the sum of the unclipped r_u; r_o and r_sh are negative), while the null injects the clipped rates. EVAL: 0.114 (code) vs 0.179 (prereg); hand 2: 0.040 vs 0.237.
2. **The vocabulary control's rho gate was mis-set.** A lexicon that replaces random words spreads its deficit over every family, so phi stays small while C is highly significant. The 0.5 threshold was never derived from a simulation.
3. **Natural line-broken texts also break conservation at Voynich's size** (phi_ex 0.10 Herbarium 1485, 0.13 Della Pittura, 0.12 Pliny, against 0.13-0.15 Voynich), mostly in bare words (B), not under the prefix (S +1.6, +2.1). Line-start words are about 9% longer than mid-line words (word wrap); length matching takes EVAL C z from +35.5 to +24.8 and S z from +31.0 to +24.3.

What stands from round 72: the line-start s/d/t forms are stem-selected and the prefix depends on the stem (S, P survive all three corrections); o and sh carry no line-start excess. Round 85 found that labels lean to word selection plus a rare, label-only vocabulary, so "a selected set of words for a position" has a precedent elsewhere in the manuscript.

**Question.** Is the line-start pattern (1) a stem-dependent **spelling rule** applied to whatever word starts the line, (2) a **selected line-start set** of words, or (3) a **layout / wrap effect** of the kind natural line-broken texts show?

**Discriminating predictions.**

- (1) **Spelling rule.** The prefix is a deterministic or probabilistic map stem -> prefix applied to the word that would have stood there anyway. The stem distribution of line-start words, prefix stripped, equals the line-start-slot stem distribution of ordinary text (conservation of **stems**, not of word forms). Each affected stem's family ratio (observed / expected family mass) is about 1, and the only change is which prefix the stem wears.
- (2) **Selected set.** Line starts are drawn (in part) from a restricted vocabulary with its own frequency profile. Line-start stems are a restricted subset: some families far above 1 (now aiin 1.90, ain 2.91), others near 0, unrelated to mid-line frequency.
- (3) **Layout / wrap.** The departure follows word length and wrap mechanics (longer words pushed to the next line). Line-start words are longer; after length matching the departure from conservation largely disappears; there is no prefix-specific stem selection (S near its null), as in the natural line-broken texts.

The models are not exclusive: a layout component can sit under either (1) or (2). The round therefore scores every measure against every model and also against the combined models (1)+(3) and (2)+(3).

Known before this file (disclosure): all round-72 numbers (`scripts72/REPORT72_*.md`, `results72/`), including the per-stem family table, the control results and the natural-text references; the review's reruns (prereg R: EVAL C z +35.5, rho 0.68; length-matched: C z +24.8, S z +24.3, phi_ex 0.090; mean unit length of non-P words 4.43 at the line start vs 4.05 mid-line, ratio 1.095; 6-8-unit stems 1.3-1.8x over-represented); round 51's and 53's line-start tables; round 85's label result. No round-88 statistic (spelling-rule fit, set fit, wrap simulation, any measure M1-M5 below, any length-matched per-stem ratio) has been computed by the author of this round on any corpus before this file.

## Data and definitions (unchanged from round 72 unless stated)

- **Voynich**: corpus 10b `voynich_running` via `scripts51/common51.py::voynich()` (35,070 tokens, lib10 units).
- **Eligible lines**: round 51 (`common51.eligible_lines`, as reimplemented in `scripts72/721_conservation.py::eligible`): paragraph text, at least 3 words, first token not paragraph-initial, no `@` unit in the first word. **LS** = first token of an eligible line; **MID** = positions 2 to n-1.
- **FIT / EVAL**: round 53's quire split (FIT quires D E G N O S T; EVAL A B C F H I J M Q). FIT calibrates the simulated scribes. **EVAL is the primary scored set**; full corpus and FIT are secondary. (The split is section-confounded, review 2 note; kept for comparability with round 72.)
- **Prefix sets**: Voynich-type corpora PFX = {s, d, t, o, sh}; letter corpora PFX_P = {s, d, t, o, h}. P-initial = first unit in PFX and at least 2 units.
- **Stems and families**: as round 72. Stem X: unit string whose first unit is not in PFX, no `@` unit. Family F(X) = {X} + {u + X : u in PFX}.
- **Length matching (LM).** The mid-line reference m is reweighted by total unit length so that the length distribution of non-P MID words matches that of non-P line-start words of the same scored set: weight f(L) = P_LS,nonP(L) / P_MID,nonP(L) (1 where the MID length class is empty), applied to every MID word by its length (the review's `r72_length_matched_conservation.py`). One margin, fitted on the scored set itself, refitted inside every null replicate and every simulated corpus. LM is primary for every measure; the unmatched version is reported beside it.

## The two R definitions (both documented)

Model (round 72): each line-start word is a draw w from m; with probability r_u the unit u is prepended. Fit from the first-unit margin: one_r = P_LS(non-P) / m(non-P); r_u = P_LS(P-initial, first unit u) - one_r m(P-initial, first unit u).

- **R_prereg** (round 72 prereg, line 30; **used throughout this round**): r_u clipped at 0, R = sum of the clipped r_u. All expectations use R_prereg (E_bare = N (1 - R) m(X), etc.), as the review's fix.
- **R_code** (round 72 published code): R = 1 - one_r (= sum of unclipped r_u). Reported in part A beside R_prereg for EVAL, full and FIT, never used for a verdict.

## Part A: the round-72 battery rerun (72b)

C (conservation), B (bare depletion), S (stems under the prefix), P (prefix predictable from the stem), phi and phi_ex exactly as round 72's prereg, with R_prereg, on EVAL / full / FIT, in two versions: unmatched and LM (LM primary). Null: own within-page shuffle with the prefix operation applied at the scored set's own clipped r_u (conservation holds by construction), the same LM refit inside each replicate; Voynich 200 seeds (88000-88199). Holm over {C, B, S, P} within a scored set. rho = phi_ex / R_prereg reported, uncalibrated, not used.

**Natural-text-calibrated vocabulary gate (replaces LEX-real's rho gate).** The three natural line-broken texts (`common51.real_text`: herbarium_de, pittura_it, pliny_la; full text, PFX_P, own 30-seed null, LM) give phi_ex_LM and its null sd. Gate value g_nat = max over the three texts of (phi_ex_LM + 2 null sd). Voynich EVAL phi_ex_LM > g_nat reads "departure from conservation beyond natural line-start layout"; otherwise "within the natural layout range". g_nat is computed and written to `results88/` before the Voynich value.

**Per-stem table.** For the top 18 stems (by length-matched expected family count N m_LM(F(X)), chosen from MID only): O_bare, O_pfx, O_fam, E_fam (LM, no operation correction; and LM operation-corrected), family ratio, Poisson sd sqrt(E)/E, preferred prefix and its share. **Band share B18** = number of the 18 stems with family ratio (LM, no correction) in [0.7, 1.4] (#327: a spelling rule predicts >= 14 of 18; round 72 unmatched gives 4 of 18).

## Part B: three models (primary verdict)

### Simulated scribes (all on the Voynich skeleton; calibrated on FIT with LM; scored on EVAL)

All start from the within-page shuffled Voynich (seeded), so the base has no line-start structure of its own.

- **SPELL** (model 1; also the planted positive control of #327). Calibration on FIT: for each of the top 40 FIT stems (by N m_LM(F(X))) and each u in PFX, excess e(u, X) = max(0, O_LS(u + X) - N m_LM(u + X)). The **10 stems** with the largest total excess sum_u e(u, X) form the map; for each, the prefix distribution is proportional to e(u, X) (deterministic when one prefix carries all the excess) and the rate pi_X = min(1, sum_u e(u, X) / (N m_LM(X))). Simulation: on every eligible line whose first word is the bare stem X of a mapped stem, with probability pi_X a prefix u drawn from X's distribution is prepended. Nothing else changes, so stem mass is conserved by construction.
- **SET** (model 2). Calibration on FIT: for every P-initial type w (no `@`), excess e(w) = max(0, O_LS(w) - N m_LM(w)). The set V is the types with e(w) > 0, weights e(w); the replacement rate q = sum_w e(w) / N. Simulation: on every eligible line, with probability q the first word is replaced by a draw from V. Replaced words are lost from whatever family they belonged to.
- **WRAP** (model 3). Each page's within-page shuffled word stream is re-flowed into lines by greedy word wrap: line l of the page gets the width W_l = (sum of unit lengths of its real words) + (number of real words - 1), and words are placed while the running width (units + one space between words) stays <= W_l; a word that does not fit starts the next line (a line always takes at least one word). Words left after the last real line go into extra lines of the page's median width (not paragraph-initial, paragraph text). Line metadata (paragraph flag, paragraph-initial flag, Currier, hand) come from the real line in that slot. No prefix and no vocabulary change: only wrap.
- **SPELL+WRAP**, **SET+WRAP**: WRAP first, then SPELL or SET on the re-flowed lines (same calibration).

Seeds: calibration set 30 seeds per model (88200 + 100 k + j, k = model index 0-4 in the order SPELL, SET, WRAP, SPELL+WRAP, SET+WRAP), validation set 30 further seeds per model (88700 + 100 k + j). Each simulated corpus gets its own nulls (30 replicates; seed offset 1,000,000).

### Measures (EVAL scope; all LM unless stated)

- **M1 length signature** lambda = mean unit length of non-P line-start words / mean unit length of non-P MID words (unmatched by definition). Wrap predicts > 1; SPELL and SET on a shuffled base predict about 1.
- **M2 prefix-specific stem selection** z_S: the S statistic (LM, R_prereg) against the own shuffle + operation null (30 replicates for simulated corpora, 200 for Voynich). Spelling rule and set predict large; wrap predicts about 0.
- **M3 stem conservation** z_Cs: G = 2 sum O ln(O / E) over the families of the top 18 stems plus one remainder category, E = N m_LM(F(X)) (no operation correction: under a spelling rule and under wrap-after-LM the family mass is conserved), against the own within-page shuffle null without any operation (same LM refit). Spelling and wrap predict about 0; set predicts large.
- **M4 family-ratio dispersion** D = standard deviation over the top 18 stems of ln((O_fam + 0.5) / (E_fam + 0.5)), E_fam = N m_LM(F(X)). Spelling and wrap predict sampling noise only; set predicts large.
- **M5 band share B18** (secondary, the #327 statistic; can saturate, so it is reported, not gated).
- Descriptive (not gated): Spearman correlation across the 18 stems between the log family ratio and log mid-line frequency (review 6.1); the share of the departure removed by LM, 1 - phi_ex_LM / phi_ex_unmatched; mean family ratio of the 10 FIT-mapped stems.

### Classification (calibrated gates, fixed before Voynich)

For each model j (5) and primary measure k in {M1, M2, M3, M4}: mean and sd over the 30 calibration seeds; Voynich z_jk = (V_k - mean_jk) / sd_jk; two-sided Gaussian p. **Holm over the 20 cells.** Model j **fits** measure k if its Holm-adjusted p >= 0.05, else it is **rejected** on k. A model **fits Voynich** if it is rejected on no primary measure.

Per-measure statement: for each of M1-M4, the list of models that fit. Then:

- **Layout component**: present if at least one +WRAP model fits M1 and both pure SPELL and pure SET are rejected on M1. Wrap alone: WRAP fits M2 (no prefix-specific selection beyond wrap).
- **Spelling vs set** (on M3 and M4): "spelling rule" if SPELL or SPELL+WRAP fits both M3 and M4 and both SET and SET+WRAP are rejected on at least one of them; "selected set" in the mirror case; "both fit" -> undecided; "neither fits" -> "neither a spelling rule nor a selected set as modelled".
- **Overall label**: the models that fit Voynich (all four measures). If none does, the label is built from the per-measure statements (for example "selected set + layout component; no single model fits"), and the failing measures are named.

**Instrument gates (validation seeds, each scored with the same rule against the calibration distributions; Holm over that model's 4 measures for the own-model check, over the 4 x 4 other-model cells for rejection):**

- G-own: each model fits its own validation seeds in >= 80% of the 30.
- G-ss (spelling vs set): in >= 80% of SPELL and SPELL+WRAP validation seeds, the layout-matched SET model (SET or SET+WRAP) is rejected on M3 or M4; and in >= 80% of SET and SET+WRAP validation seeds, the layout-matched SPELL model is rejected on M3 or M4.
- G-lay (layout): in >= 80% of WRAP validation seeds, pure SPELL and pure SET are rejected on M1 or M2; in >= 80% of SPELL and SET validation seeds, WRAP is rejected on M2.

If G-ss fails, the spelling vs set statement is "inconclusive (instrument)". If G-lay fails, the layout statement is "inconclusive (instrument)". If G-own fails for a model, statements that rely on that model fitting are "inconclusive (instrument)".

### Controls and references

- **Shuffled Voynich** (within page, 30 seeds 88600-88629, EVAL): must give M2 and M3 not Holm-significant against its own null (Holm over the two) in >= 90% of seeds, and lambda within 0.03 of 1 in >= 90%. Reported: nearest model.
- **Timm fake** (`common51.timm`, EVAL and full, own 30-seed null): no-line-start negative; must give M2 and M3 not Holm-significant. Reported with all measures.
- **ADD** (round 72's free prefix on any word, FIT clipped rates, 30 seeds 88630-88659) and **LEX-freq** (round 72, 30 seeds 88660-88689): #327's negatives, all measures reported. Expected: ADD conserves stem mass (M3, M4 low) but has no stem selection beyond its operation (M2 about 0); LEX-freq replaces words at mid-line P-initial frequencies.
- **Natural line-broken texts** (Herbarium 1485, Della Pittura, Pliny; PFX_P; own 30-seed nulls): layout references for every measure. Herbarium and Pittura full text; Pliny on its first pages up to >= 1,600 eligible lines (Voynich EVAL size; M4 and the z values depend on N), and full text for part A. Not gates; Voynich is placed against their range.

### Strata and sensitivity (reported, not in the verdict)

Full corpus and FIT with the same measures (same calibration distributions rescored on the full-corpus skeleton: the simulated scribes are also scored on full scope, 30 calibration seeds, so full Voynich has its own reference distributions). Currier A and B (full corpus, >= 300 eligible lines): measures M1-M4 and part A, against the full-scope distributions, labelled exploratory. The SPELL map size 10 is varied (5, 20) on the calibration seeds only as a sensitivity check of the instrument.

## Outputs

`scripts88/880_lib.py` (LM statistics, R_prereg, simulators, measures), `881_partA.py` (72b battery, natural gate, per-stem tables), `882_models.py` (calibration and validation simulations, controls, natural references), `883_voynich.py` (Voynich measures), `884_verdict.py` (gates, Holm, classification, tables). Results in `results88/` (new files only; `results72/` is not touched). CPU only, at most 3 processes, `nice -n 10`. No network calls. Order: controls and simulations (and g_nat) written before the Voynich script is run.
