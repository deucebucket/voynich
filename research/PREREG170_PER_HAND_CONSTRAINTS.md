# PREREG 170: which certified constraints hold inside each hand, and which are cross-hand mixtures

Issue #633, lead T1-2 (`docs/leads/LEADS_2026-11-28.md`). Locked before any round-170 control or Voynich run.
No meanings, no decipherment. Numbers against controls only. Corpus version `10b`, running text only,
labels firewalled (C9 is excluded throughout).

## 0. What was already seen, and one instrument finding

- Seen before this prereg: Proposal AA's saved per-hand z-vectors (`results_aa/eval_aa_hands.json`; C10+ fails in
  Hand 3, R121 meets its joint gate only in Hand 3). Not seen: any heterogeneity statistic (Q) below.
- Instrument finding made while building this round: `scripts_aa/aa1_aa.py::hand_split` iterates a Python set, so its
  splits depend on `PYTHONHASHSEED` and AA's saved batteries are one non-reproducible realisation (the same fit half
  gave closure 0.55 to 0.70 across processes). Round 170 uses `hand_split` with sorted iteration (`scripts170/lib170.py`)
  and recomputes every real-hand number itself. AA's saved split batteries are not reused. This is recorded as an
  audit note on AA, not as a change to its published report.

## 1. Units

Hands = AA convention: page groups H1, H2, H3 by majority `hd` of the page (10,583 / 10,846 / 11,762 running tokens).
H4+H5 (1,418 tokens) are descriptive only and are not tested. Section and Currier are confounded with hand
(H1 = Currier A herbal/pharma, H2 = biological and herbal B, H3 = stars); every verdict is therefore "per hand",
never "per section".

## 2. Arms and the original statistic each reuses

| Arm | Constraints | Statistic (reused, not reimplemented) |
|---|---|---|
| A. battery | C1 `closure`; C2 `F1`; C3a `R_ls`, `bare_ratio`; C4 `mg_cov`, `mg_excl`; C5 `h2`, `wl`, `ttr`; C6 `qo_o`, `ch_sh`, `later_rarer`, `dir82`; C7 `D_lang`; C10 `nwce_pp`; C10+ `wo_res1`, `wo_res2`; C11 `cpl` (R80/82); also SPEC (4), R98 `phi_ex`, R106 `rho_wrap` | `lib107.battery(tokens, [])` |
| B. leaf-turn | C11 extension (R121) | `scripts150` pair statistic and `(quire, hand, currier)`-stratified permutation, hand-attributed |
| C. C8 | section contrast | `scripts134/common134.analyze_omnibus` on within-hand section pairs |
| D. C3b | line-start stem conservation | `scripts127` `L88.score`/`brief_score`/`classify_88b` on each hand's lines |
| E. C12 | `daiin` not a terminator (R123); opener capacity (R122) | `scripts123` `run_full_voynich` on each hand; `scripts122` entropy on each hand's openers |

Arms C to E run only if the original script exposes a call on a subset of pages; otherwise the verdict is
`NOT_DECOMPOSED` with the reason. They carry their own positive control or are capped at `DESCRIPTIVE`.

## 3. Arm A design

Splits: for each hand, K = 12 bifolium-blocked fit/eval splits (AA's `hand_split`, seeds `171100 + 1000*hand_index + s`,
`s = 0..11`, stratified by (section, Currier)). Battery on each half with `lab = []`.
Per hand and metric: `theta_h` = mean over splits of the mean of the two half values; `SE_h` = RMS(fit - eval) / 2.
Cochran statistic `Q_m = sum_h (theta_h - theta_w)^2 / SE_h^2` (inverse-variance mean `theta_w`), 2 degrees of freedom nominally.
The 30-split AA protocol is not used; K = 12 is used identically for Voynich and every control (the same number of splits
everywhere keeps the SE estimate comparable).

Layer A1 (literal AA / lead criterion, own scale): hand h passes metric m if `|theta_h - target_h| <= 2 * sd_h`, where
`target_h` is the mean of eval-half values over the K splits and `sd_h` the RMS(fit - eval); computed on the hand's full text
(`lib107.battery` on all of the hand's tokens) so the test is full text against its own half-split scale.

Layer A2 (cross-hand heterogeneity): the null for `Q_m` is built from V-RECUT (60 seeds): the 3,000-odd bifolia of
H1+H2+H3 are randomly reassigned to three pseudo-hands of the real token counts (real layouts, real words, hand identity
randomised), and the identical K = 12 protocol gives `Q_m`. A gamma distribution is fitted by moments to V-RECUT seeds
0-29 and its calibration is checked on seeds 30-59 (empirical rate above the fitted 0.99 quantile must be <= 0.04).
Final `p_m` = upper tail of the gamma fitted on all 60. Holm over the 25 metrics; flagged if `p_Holm < 0.05`.
The hand named for a flag is the one with the largest `|standardised deviation|`.

Controls (all use the real hands' layouts, K = 12, 30 seeds each unless stated):
- NC-LATIN, NC-ITALIAN, NC-ENC (substitution-encrypted Bede, seed 1 key), NC-TIMM (Timm-style generator, seeds 1000+s):
  one homogeneous source poured into the three hand skeletons (disjoint chunks, random assignment per seed).
  Layout differs between hands, so these measure how much `Q_m` the hand layouts alone produce. The fraction of the
  90 NC-LATIN/ITALIAN/ENC seeds that exceed the V-RECUT threshold is `layout_flag_rate_m`; a Voynich flag on a metric with
  `layout_flag_rate_m >= 0.5` is tagged `LAYOUT_CONFOUNDED`.
- NC-SHUF: within-page shuffled Voynich (seeds 1..30), hands keep their pages. Reported for the word-order metrics
  (`wo_res1`, `wo_res2`, `nwce_pp`, `later_rarer`, `cpl`) which must collapse to the shuffle null in all three hands.
- PC-PLANT (positive controls): on each V-RECUT seed, pseudo-hand 3 receives one planted hand-specific change on a fraction f of its pages:
  ORDER (within-page word shuffle), FORM (glyph shuffle inside words), LINE (same words, line breaks re-drawn by permuting
  the page's line lengths), at f = 0.5 and 1.0; SPLICE (f = 0.33 of pages poured with Latin Bede words). 7 plants x 30 seeds.
  Pseudo-hands 1 and 2 are the same V-RECUT seed's, unchanged.
- Power gate: metric m is `POWERED` if `p_m < 0.05` (same gamma, same Holm family) in at least 24 of 30 seeds under at least one
  f = 0.5 plant (or the f = 0.33 SPLICE). Otherwise it is `BLIND`.
- Controls must behave before any Voynich Q is quoted: (i) V-RECUT calibration check above; (ii) at least 90% of metrics
  not flagged in at least 28/30 seeds of each of NC-LATIN, NC-ITALIAN, NC-ENC, NC-TIMM, or the exceeding metrics are tagged
  `LAYOUT_CONFOUNDED`; (iii) NC-SHUF word-order metrics within 2 sd of 1 (ratios) or 0 (residuals) in all hands;
  (iv) each plant flags its expected metrics (ORDER: `wo_res1`/`nwce_pp`; FORM: `h2`/`F1`; LINE: `closure`/`R_ls`;
  SPLICE: `h2` or `D_lang`) in >= 24/30 seeds at f = 1.0. If (iv) fails the affected metrics are `BLIND`.
  If battery errors occur on controls they are counted and reported; a metric with errors in > 10% of seeds is `BLIND`.

### Constraint verdict (Arm A)

- `PER_HAND_INVARIANT`: A1 passes in all three hands for every metric of the constraint, no metric flagged by A2, all metrics `POWERED`.
- `INVARIANT_UNPROVEN`: as above but at least one metric is `BLIND`.
- `MIXTURE`: any A1 failure (hand named) or any A2 flag (hand named; tagged `LAYOUT_CONFOUNDED` if applicable).
- `NOT_EVALUABLE`: statistic undefined in a hand.
A constraint with several metrics takes the worst verdict. A `MIXTURE` verdict removes the pooled number as a simulator
target; it does not say why the hands differ.

## 4. Arm B design (leaf-turn, C11 extension)

On the running text of each hand: the R121/R150 turn statistic `turn_whole = observed mean pair rate / stratified-permutation null mean`
with permutations within `(quire, hand, currier)` strata (2,000 permutations, seed 170001). Per hand `r_h`, with
`se_h = sd(null)/mean(null)`. Pooled: all turns, same permutation. Heterogeneity `Q_LT = sum (log r_h - log r_w)^2 / (se_h)^2`, p from chi-square(2), then also
checked against the PC outcomes. Verdicts: `PRESENT_HOMOGENEOUS` (the lead's label: "present in all hands at different strength"):
pooled `p < 0.01` and `p_Q > 0.05`; `PRESENT_HETEROGENEOUS` (mixture): pooled `p < 0.01` and `p_Q <= 0.05`; `NOT_PRESENT`: pooled `p >= 0.01`.
Also report the unstratified pooled test (permutation across all pages) to expose the mixture artifact.
Controls (30 seeds): PC-LT-ONE (coupling planted in hand 3 only: 20% of the words of each turn's v page copied from its r page),
PC-LT-ALL (same plant in all hands), PC-POOLED-MIX (page word lists permuted within hand across that hand's pages, so only hand
vocabulary remains: unstratified pooled test must be significant in >= 24/30 seeds and the stratified one in <= 3/30),
NC-LT (word lists permuted within stratum: no coupling anywhere; stratified false positive <= 3/30). PC-LT-ONE must give
`PRESENT_HETEROGENEOUS` in >= 24/30 (power gate); PC-LT-ALL must give `PRESENT_HOMOGENEOUS` in >= 24/30.
If PC-LT-ONE fails, Arm B reports `BLIND` for heterogeneity.

## 5. Arms C to E (kept short because they depend on what the original scripts expose)

- C (C8): within-hand section pairs only: H1 `herbal_A | pharmaceutical_A`, H2 `biological_B | herbal_B`; H3 has one cell and is `NOT_EVALUABLE`.
  The three pairs certified in R134 (`herbal_A|stars_B`, `biological_B|herbal_A`, `biological_B|stars_B`) each cross two hands;
  that overlap is reported as a fact, not a verdict. `analyze_omnibus` N = 1000, b = 1, R = 500 on the real pairs; controls: random bifolium bipartition
  of the hand into two pseudo-cells (30 seeds, R = 200, false-positive <= 3/30 at p_Holm < 0.05) and the same with a FORM plant
  on 100% of pseudo-cell 2 (power >= 24/30). Verdict: `HOLDS_WITHIN_HAND`, `NOT_SHOWN_WITHIN_HAND` or `BLIND`.
- D (C3b): `classify_88b` verdict per hand (hand lines as `lf`, FIT calibration of R127). Reported as `DESCRIPTIVE` unless the original SPELL-ANY
  falsification (0/6 targets) can be rerun per hand with its own gate.
- E (C12): R123 `NOT_TERMINATOR` verdict and T1 z per hand; R122 opener entropy per hand with bifolium bootstrap if the labels cover >= 60 openers per hand.
  Otherwise `NOT_DECOMPOSED`.

## 6. Overall rule

Report every constraint as one of the verdicts above, with the hand named for each mixture. No verdict is quoted for a metric whose control gates did not pass.
Quote nothing of the project owner's here; no hypothesis of his is being tested. Outputs: `results170/`, `REPORT170_PER_HAND_CONSTRAINTS.md`.
