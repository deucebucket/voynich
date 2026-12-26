# Round 168 Report: recalibrating the R119 yardstick `sd_half` on genuinely random stratified half-splits

**Preregistration:** `scripts168/PREREG168_SDHALF_RECALIBRATION.md` (PR #613), merged before any battery was computed. **Addendum A:** `scripts168/PREREG168_ADDENDUM_A.md` (PR #614), merged before any battery ran. It fixed the code tolerance to the prereg text (200 tokens) and changed nothing else.
**Scripts:** `common168.py` (split generator, estimator); `1681_sdhalf_recal.py controls` writes `results168/controls_168.json`; `1681_sdhalf_recal.py eval` writes `results168/eval_168.json`. Split and control batteries are in `results168/work/`.
**Source:** this round follows up the post-hoc finding in Round 167 Addendum A §2 and its Limit 2. It is a methods round: no new corpus, no new simulator, and no meanings are assigned anywhere.

## Verdict

**`SDHALF_V2_CERTIFIED_CONCLUSIONS_CHANGED`**. Only one rule fires: the scale-only rule CR-COUNTS.

- **Core gates: all three pass.** The new scale `sd_half_v2` is certified.
- **Neither distance is certified under `sd_half_v2`.** Both fail G5a rank stability across text halves: D_A tau 0.655 and old D tau 0.588, against a threshold of 0.80. The old D also fails G4 NO-SATURATION, with 39.6% of cells at the cap. So every distance-based change rule is reported but not applied. None of them would fire anyway.
- **What changes:** the quoted constraint and metric counts of the record simulators. M4c goes from 4/14 constraints and 12/26 metrics to 7/14 and 16/26. M5c goes from 4/14 and 13/26 to 8/14 and 19/26.
- **What holds:**
  - no simulator is `viable_3sd`;
  - M5c is still the record simulator under both distances;
  - no language comes within the own-half band;
  - no simulator comes within the own-half band;
  - no non-Latin text and no agglutinative language is nearer than Italian or Latin.

## 1. What was wrong, and the fix

R119's `sd_half_m` is defined as `sqrt(mean_k (FIT_k − EVAL_k)²)` over 30 "random" equal-token stratified bifolium splits. The builder that produced those splits is nearly deterministic: it gives 2 distinct running-text splits across 30 seeds. So `sd_half_m` was close to one split's |FIT − EVAL| difference.

R168 keeps the R119 estimator, the target (R119 EVAL battery, canonical seed 11901), `lib107.battery`, `zvec`, `dist` and R167's `D_A`. Only the splits that feed the estimator change:

- **Generator:**
  - strata are (section, Currier) of each bifolium's majority running tokens: 9 strata, 50 running bifolia, plus 2 label-only bifolia;
  - within each stratum the bifolia are shuffled uniformly and the first floor(n/2) go to FIT, with a coin flip for odd n;
  - label-only bifolia are assigned by coin flip;
  - a split is rejected unless |n_FIT − n_EVAL| ≤ 200 running tokens.
- **Batches:** A uses seeds 168000–168199 and B uses 168200–168399. `sd_half_v2` pools all 400 splits.
- **Own-half distances are cross-fit:** batch-A splits are scored with batch B's sd, and batch-B splits with batch A's.

## 2. Gates

| Gate | Criterion | Result | Pass |
|---|---|---|---|
| **G-DISTINCT** (core) | 200/200 distinct running FIT page sets per batch | A 200/200, B 200/200; overlap 0; 0/400 equal an R119 split; mean imbalance 99 tokens (max 200), mean 15 draws | **pass** |
| **G-OWN-HALF-V2** (core) | median cross-fit own-half old D in [0.75, 1.25] | old D median **0.981**, mean 0.983 ± 0.139, 95% band 0.738–1.300, OWN95 1.239. D_A median 0.789, band 0.629–0.984, OWN95 0.948. Own half meets 13/14 constraints at the median (92% of splits ≥ 12/14) and 25/26 metrics | **pass** |
| **G-STABLE** (core) | sd_A/sd_B in [0.8, 1.25] for ≥ 90% of metrics | **26/26** (ratios 0.93–1.18) | **pass** |

Per-distance gates under `sd_half_v2`, with the same thresholds as PREREG167, plus G-NC:

| Gate | D_A | Old capped D |
|---|---|---|
| G1 PC-OWN-HALF (canonical ≤ 1.5; ≥ 90% ≤ 1.5; mean ≤ 0.5 × min(Bede, Dante)) | canonical 0.803; 100% ≤ 1.5; ratio 0.79/2.51 = 0.31 → **pass** | canonical 0.963; 100%; ratio 0.98/7.06 = 0.14 → **pass** |
| G2 PC-RANK-RECOVERY (mean Spearman ≥ 0.90 in all 4 cells) | Bede ORDER 0.997, Bede GLYPH 0.960, Dante ORDER 0.963, Dante GLYPH 0.973 → **pass** | 0.963 / 0.943 / 0.940 / 0.923 → **pass** |
| G3 PC-LANGUAGE-SEPARATION (≥ 0.80) | 15/15 = 1.00 (block identification 0.92) → **pass** | 14/15 = 0.93 (0.86) → **pass** |
| G4 NO-SATURATION (≤ 10% at a bound) | 1.98% undefined → **pass** | **39.6%** capped or undefined (57.2% under v1) → **FAIL** |
| G5 NC-STABILITY (tau ≥ 0.80: (a) blocks 0–14 vs 15–29; (b) mean of 30 halvings) | **(a) 0.655**; (b) 0.883 → **FAIL** | **(a) 0.588**; (b) 0.850 → **FAIL** |
| G-NC shuffled Voynich EVAL mean > OWN95 (30 seeds) | 1.699 ± 0.037 vs 0.948 (z +9.9 vs the own-half distribution, ratio 2.15) → **pass** | 4.323 ± 0.123 vs 1.239 (z +24.0, ratio 4.40) → **pass** |
| **Certified** | **no** | **no** |

Recalibration improves G5 arm (b), from 0.833 to 0.883 for D_A and from 0.751 to 0.850 for the old D, and it cuts the cap share from 57% to 40%. Arm (a) still fails. Ranking natural languages by distance to Voynich depends on which half of each text is used, whatever the scale. R167's G5 failure is therefore **not** caused by the old `sd_half`.

## 3. `sd_half` v1 vs v2 per metric

`ratio` = v2/v1. The bootstrap uses 1,000 resamples of the 400 splits. The plain sd (ddof 1) of FIT − EVAL agrees with the RMS to 3 significant figures for every metric (the mean differences are about 0).

| Metric | v1 (R119) | v2 (R168) | ratio | v2 95% CI | A/B |
|---|---|---|---|---|---|
| later_rarer | 0.00135 | 0.02380 | **17.6** | 0.0214–0.0261 | 1.09 |
| R_ls | 0.00549 | 0.03739 | **6.8** | 0.0349–0.0402 | 1.01 |
| phi_ex | 0.00387 | 0.02440 | **6.3** | 0.0229–0.0259 | 0.97 |
| qo_o | 0.00846 | 0.03080 | **3.6** | 0.0288–0.0330 | 1.11 |
| mg_excl | 0.01876 | 0.06357 | **3.4** | 0.0596–0.0675 | 1.05 |
| cpl | 0.01126 | 0.03671 | **3.3** | 0.0340–0.0393 | 1.06 |
| lab_o_ex | 0.03893 | 0.09894 | 2.5 | 0.0927–0.1050 | 1.03 |
| closure | 0.02620 | 0.06277 | 2.4 | 0.0590–0.0663 | 0.96 |
| wl | 0.03035 | 0.05286 | 1.7 | 0.0502–0.0557 | 0.99 |
| lab_att | 0.03522 | 0.06010 | 1.7 | 0.0565–0.0637 | 0.99 |
| nwce_pp | 0.00212 | 0.00354 | 1.7 | 0.00329–0.00375 | 1.02 |
| rho_wrap | 0.03783 | 0.06042 | 1.6 | 0.0567–0.0645 | 1.18 |
| bare_ratio | 0.04312 | 0.06497 | 1.5 | 0.0606–0.0698 | 0.97 |
| F1 | 0.00360 | 0.00516 | 1.4 | 0.00484–0.00550 | 0.94 |
| h2 | 0.02715 | 0.03896 | 1.4 | 0.0366–0.0412 | 0.96 |
| D_lang | 1.06315 | 1.49553 | 1.4 | 1.398–1.591 | 0.99 |
| ch_sh | 0.01696 | 0.02201 | 1.3 | 0.0206–0.0234 | 1.01 |
| pd_ed1_across | 0.12721 | 0.14105 | 1.1 | 0.132–0.149 | 1.04 |
| wo_res2 | 0.00578 | 0.00566 | 0.98 | 0.00530–0.00602 | 1.08 |
| wo_res1 | 0.00685 | 0.00627 | 0.91 | 0.00586–0.00669 | 1.06 |
| mg_cov | 0.02641 | 0.02333 | 0.88 | 0.0220–0.0248 | 0.97 |
| dir82 | 0.01662 | 0.01357 | 0.82 | 0.0127–0.0144 | 0.96 |
| ttr | 0.02442 | 0.01884 | 0.77 | 0.0178–0.0199 | 1.04 |
| sp_ed1_tail | 0.12445 | 0.07234 | 0.58 | 0.0684–0.0760 | 0.93 |
| sp_lex_tail | 0.17901 | 0.09540 | 0.53 | 0.0889–0.1013 | 0.96 |
| sp_ed1_lex1 | 0.22492 | 0.08817 | **0.39** | 0.0830–0.0931 | 1.01 |

For 18 of the 26 metrics, v1 sits below v2's 95% CI; it was too small, so z-scores on those metrics were inflated. For 7 metrics it was too large, and for one (`wo_res2`) v1 falls inside v2's CI.

On the v1 scale, the same 400 stratified splits give an own-half old D of **2.80 ± 0.54** (95% band 1.71–3.78) and a D_A of **1.32 ± 0.15**. On v2 they give 0.98 and 0.79. This confirms the R167 diagnostic (unstratified page halves: 2.58 ± 0.53) with stratified bifolium splits.

## 4. Rescoring: top 10 before and after (descriptive for D; neither distance certified)

| # | D_A v1 (R167) | D_A v2 | old D v1 (published) | old D v2 |
|---|---|---|---|---|
| 1 | Voynich FIT (R154 sanity) 0.873 | Voynich FIT 0.803 | Voynich FIT 0.983 | Voynich FIT 0.963 |
| 2 | M5c 1.829 | M5c 1.340 | M5c 4.059 | M5c 2.625 |
| 3 | M5b 1.966 | M5b 1.395 | M5b 4.684 | M5b 2.704 |
| 4 | M4c 1.981 | M5a 1.527 | M5a 4.950 | M5a 3.258 |
| 5 | M5a 2.039 | M4c 1.566 | M4c 5.068 | M4b 3.314 |
| 6 | M3 2.099 | M4b 1.598 | M4b 5.293 | M2 3.438 |
| 7 | M4b 2.107 | M3 1.600 | shuffled Voynich EVAL (fresh) 5.372 | M1 3.450 |
| 8 | M4a 2.186 | M1 1.625 | R119 shuffled_voynich 5.421 | M4c 3.598 |
| 9 | M1 2.210 | M2 1.637 | M3 5.433 | M3 3.599 |
| 10 | M2 2.215 | R154 gate-2 shuffle 1.651 | R154 gate-2 shuffle 5.471 | M4a 3.767 |

Other positions under v2:
- **Shuffled Voynich drops behind every M-series simulator on both distances.** The fresh EVAL shuffle, 30 seeds, scores old D 4.36 (rank 16 of 77 entries) and D_A 1.69 (rank 14). It also drops behind R2_barcode_2dom (4.03) and R2_barcode (4.33) on the old D. Under v1 the shuffle sat at rank 7.
- **Timm & Schinner (R161):** old D 5.22, D_A 1.91.
- **Nearest natural language:**
  - D_A: Italian/Dante (R119 world panel) 2.42, then R165 Dante 2.51, R163 Dante 2.52, Old Czech 2.53, MHG 2.60, OCS 2.62.
  - Old D: Dante 6.98, then OCS 7.01.
  - Farthest: Akkadian, D_A 3.22.
- **Kendall tau between v1 and v2 over all 77 entries:** 0.880 for D_A and 0.836 for old D. Over the 18 simulator arms: 0.935 and 0.882.
- **Own-shuffle null per R165 primary** (D_A v2, 30 NC blocks): z from −0.22 to +11.2, ratio 0.998–1.146.
- **Standard controls (D_A v2 / old D v2):**

| Control | D_A v2 | Old D v2 |
|---|---|---|
| Dante | 2.42 | 6.98 |
| Bede | 2.80 | 7.51 |
| Substitution-encrypted Bede | 2.85 | 7.64 |
| Timm-style fake | 2.87 | 7.51 |

They sit with the languages, as expected.

## 5. Conclusions: what changes and what holds

**Changes (CR-COUNTS fires; this rule needs only the certified scale):**

| Arm | Constraints met (of 14), v1 → v2 | Metrics met (of 26, \|z\| ≤ 2), v1 → v2 |
|---|---|---|
| M4c (R154) | 4 → **7** | 12 → **16** |
| M5c (R157a) | 4 → **8** | 13 → **19** |
| M5b | 4 → 7 | 13 → 18 |
| M5a | 4 → 6 | 12 → 17 |
| M4b | 2 → 6 | 10 → 16 |
| M3 | 4 → 6 | 11 → 15 |
| R2_hom_prose | 4 → 7 | 10 → 15 |
| R2_prose_culpeper | 2 → 6 | 8 → 13 |
| shuffled Voynich EVAL | 6 → 7 | 16 → 17 |
| Voynich own half (canonical) | 14 → 13 | 26 → 25 |

Single-metric z-scores quoted in convergence.md also shrink wherever v1 was too small. These figures were rescaled from the stored z:
- M4c `qo_o`: +8.4 → +2.3;
- M5c `later_rarer`: −7.9 → −0.45;
- M5c `R_ls`: −5.0 → −0.74;
- M5c `phi_ex`: +2.2 → +0.35;
- M4c `cpl`: −8.8 → −2.7.

The ones that stay large are:
- M5c: `F1` +11.3, `h2` +3.8, `ttr` −4.2, `nwce_pp` +3.3;
- M4c: `F1` +9.9, `ttr` −8.4, `ch_sh` +7.6, `D_lang` −7.6.

So the core failures that block viability (C2, C5, C10) are unchanged.

**Holds:**

| Conclusion (rule) | v1 | v2 (descriptive for D rules; neither D certified) |
|---|---|---|
| No contender is `viable_3sd` (CR-VIABLE, applied) | 0/18 | **0/18**. Every arm still fails core C2 (F1), C5 (h2/ttr) or C10 |
| M5c is the record simulator (CR-SIM-RECORD) | M5c | M5c under D_A (1.340) and old D (2.625) |
| Simulator order (CR-SIM-ORDER, tau ≥ 0.80) | — | tau 0.935 (D_A), 0.882 (old D) |
| K15: no language within own-half calibration (CR-K15) | nearest 2.90 (D_A) | nearest 2.42 vs OWN95 0.95 (D_A); 6.98 vs 1.24 (old D) |
| The best simulators are nearer than any language (CR-SIM-LANG) | M5c 1.83 < 2.90 | M5c 1.34 < 2.42; 2.62 < 6.98 |
| The best simulators remain far from own-half calibration (CR-OWN-GAP) | 1.83 vs 0.87 | M5c/OWN95 = 1.41 (D_A), 2.12 (old D) |
| No non-Latin text is nearer than Bede/Dante (CR-NONLATIN-NEARER) | none | none (reference Dante, D_A 2.53 per block) |
| Agglutinative languages are not nearer than Italian/Latin (CR-AGGLUTINATIVE) | 8.05 vs 7.51 | 2.93 vs 2.42 (D_A); 7.60 vs 6.98 (old D) |

The own-half figure itself also survives: canonical old D 0.983 → 0.963, and genuinely random splits give a median of 0.98. The difference is that the ≈ 1 is now a sampling calibration (95% band 0.74–1.30) rather than true by construction.

## 6. Limits

1. **No distance is certified.** Every D number in §4 and every distance rule in §5 is descriptive. G5a fails under both scales. G4 for the old D fails at 39.6%, because many natural-language z values still exceed 10 on v2.
2. **Stratification.** The generator stratifies by (section, Currier) on majority bifolium tokens and splits strata in bifolium counts, not tokens. Hand is not a stratum (R119 used section × Currier × hand). The token tolerance is global (≤ 200). Several strata have only 1–3 bifolia (stars A, astronomical, cosmological, pharmaceutical, text-only), so those strata cannot be balanced in tokens.
3. **Stored z panels** (R119, R150, R154, R157a; rounded to 3 decimals) were rescaled through `x = target + z·sd_v1`. That is exact apart from the rounding, and all published old D values reproduce within 0.01. The one-sided `D_lang` is clipped at 0 under both scales.
4. **The target is unchanged.** It is still the canonical R119 EVAL half. Only the yardstick changed.
5. **Prereg count slip.** The prereg says "19 simulator arms". The defined set (R119 minus `shuffled_voynich`, plus R150 M0–M3, R154 M4a–c, R157a M5a–c and R161 TS) has 18 arms. The rules were applied to that defined set.
6. **Code notes (no effect on numbers):**
   - Addendum A fixed the tolerance default (700 → 200) before any battery ran.
   - Two later launches of `controls` were killed before any result was written. In the job function, `{m: battery(...).get(m) for m in M26}` recomputed the deterministic battery 26 times, making the run about 26× slower. The fix computes it once. Split batteries are now cached in chunks.
7. **Not independent of the battery.** Every number here comes from the same R107_v2 battery and the same transliteration.

## 7. Convergence summary (for `hypotheses/convergence.md`)

Round 168 recalibrated the R119 yardstick `sd_half` on 400 genuinely random (section × Currier)-stratified equal-token bifolium splits.
- **Scale gates.** 400/400 splits were distinct, against 2/30 for the R119 builder. Batch-to-batch sd ratios fell in 0.8–1.25 for 26/26 metrics. Cross-fit own-half old D has a median of 0.98, with a 95% band of 0.74–1.30.
- **How far off v1 was.** Per-metric v2/v1 ranges from 0.39 to 17.6: `later_rarer` 17.6×, `R_ls` 6.8×, `phi_ex` 6.3×, `qo_o` 3.6×, `cpl` 3.3×. On the old scale, own-half D was really 2.80 ± 0.54.
- **Distances.** Neither D_A nor the old D is certified under the new scale. Both still fail rank stability across text halves (tau 0.655 / 0.588), so R167's G5 failure was not caused by `sd_half`.
- **What changes (the one applied rule, CR-COUNTS).** The quoted constraint counts rise: M4c from 4/14 constraints and 12/26 metrics to 7/14 and 16/26, M5c from 4/14 and 13/26 to 8/14 and 19/26. The `qo_o`, `later_rarer`, `R_ls` and `phi_ex` errors quoted for M4c/M5c shrink 3–18×.
- **What holds.**
  - No simulator is `viable_3sd`: F1, h2, ttr and nwce_pp still fail.
  - M5c remains the record under both distances: D_A 1.34, old D 2.62.
  - Descriptively, no language reaches the own-half band (nearest Dante, D_A 2.42 vs OWN95 0.95).
  - No non-Latin or agglutinative text is nearer than Italian/Latin.
  - Shuffled Voynich now falls behind every M-series simulator.
