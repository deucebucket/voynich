# Preregistration: Round 168. Recalibrate the R119 yardstick `sd_half` on genuinely random stratified half-splits

Locked 2026-11-26. No battery has been computed on any new split, and no recalibrated number against any Voynich-comparison corpus, simulator or control exists; this file is merged before the script runs. Only page bookkeeping of the new split generator was checked (distinct page sets and token imbalance, no metric). Methods round: no new corpora, no new simulator, no decipherment and no meanings. Words are symbol strings that get counted.

**Motivation.** Round 167 Addendum A §2 and `scripts167/1672_split_diag.py` (`results167/split_diag_167.json`): the R119 "random" equal-token bifolium split builder (`scripts119/1191_r107v2_wave3_ac.build_equal_token_bifolium_split`) assigns bifolia greedily in descending token order, so the seed only breaks ties; 30 seeds give 2 distinct running-text splits. R119's `sd_half` (used for every R107_v2 / R119 z-score, D and own-half PC gate in rounds 119–167) is therefore close to one split's |FIT − EVAL| difference, and "own-half D ≈ 1" holds by construction. 30 genuinely random unstratified page halves gave old D 2.58 ± 0.53 and D_A 1.22 ± 0.17 on the old scale.

## 1. What `sd_half` is in R119 (semantics matched exactly)

`compute_bifolium_null_scale`: for each split k, `d_k,m = battery_FIT[m] − battery_EVAL[m]` (`lib107.battery` on `lib107.half("fit")` / `half("eval")`, labels included); `sd_half_m = sqrt(mean_k d_k,m²)` over splits where both values are finite (RMS of the FIT − EVAL difference, **not** divided by sqrt(2)), floor 1e-6. `lib107.zvec` then uses `z_m = (x_m − target_m) / sd_half_m` against the published R119 EVAL battery (`voynich_eval_target`, canonical split seed 11901), `D_lang` one-sided. **R168 changes only the splits that feed this estimator. The target, the battery, `zvec`, `dist` (old capped D) and R167's `D_A` are unchanged and imported.**

## 2. The new split generator (`scripts168/common168.build_random_stratified_split`)

- Strata: (section, Currier) of each bifolium's majority running tokens, from `lib107.page_meta` (hand dropped). 9 running strata, 50 running bifolia, 2 label-only bifolia.
- Inside each stratum the bifolia are put in a uniformly random order (`random.Random(seed)`); the first floor(n/2) go to FIT, the rest to EVAL; for odd n a fair coin decides whether FIT gets ceil(n/2). Label-only bifolia go to FIT/EVAL by a fair coin each. No bifolium is split.
- **Equal-token tolerance:** the whole draw is rejected and redrawn from the same rng stream until `|n_FIT − n_EVAL| <= 200` running tokens (R119's `max_imbalance` = 200; ≈ 0.57% of 35,070), at most 20,000 draws.
- Bookkeeping check already run (no metric): 200 seeds 168000–168199 → 200 distinct running-text FIT page sets, mean 15.3 draws, mean imbalance 102 tokens.
- **Batch A:** seeds 168000–168199. **Batch B:** seeds 168200–168399. Each split: FIT and EVAL batteries via `lib107.battery(*lib107.half(...))` after `R119.install_split(side)`.

## 3. Estimators (fixed)

- `sd_half_v2_m` = R119 estimator (§1) over all 400 splits (A ∪ B). This is the scale used for all rescoring.
- `sd_A`, `sd_B`: the same estimator on each batch alone (for G-STABLE and cross-fitting).
- Reported only: the plain sd (ddof 1) of d and the mean of d per metric; bootstrap 95% CI of `sd_half_v2_m` (1,000 resamples of the 400 splits, seed 168900); ratio `sd_half_v2 / sd_half_v1` per metric.
- **Own-half distances (cross-fit):** each batch-A split's FIT is scored against its own EVAL with `sd_B`, and each batch-B split with `sd_A` (z = (FIT − EVAL)/sd). This avoids in-sample shrinkage. "Own-half distribution" below = these 400 cross-fit values; "OWN95" = its 95th percentile.

## 4. Gates

**Core gates** (all must pass, else verdict `SDHALF_V2_BLIND` and `eval` refuses all rescoring):
- **G-DISTINCT:** batch A gives 200/200 and batch B gives 200/200 distinct running-text FIT page sets. (Overlap A∩B reported.)
- **G-OWN-HALF-V2:** median cross-fit own-half old capped D (`lib107.dist`) over the 400 splits in [0.75, 1.25]. The 2.5–97.5% band, mean, sd and OWN95 are reported for old D and D_A, and the distribution of constraints met (of 14) and metrics met (|z| ≤ 2, of 26).
- **G-STABLE:** `sd_A_m / sd_B_m` in [0.8, 1.25] for ≥ 90% of the 26 metrics (≥ 24/26).

**Per-distance gates** (R167's five gates, same thresholds as PREREG167 §3, computed under `sd_half_v2`, separately for `D_A` (M24, asinh, no cap) and for the old capped D (`lib107.dist`, 26 metrics, cap 10, undefined = 10)):
- **G1 PC-OWN-HALF:** canonical split (seed 11901) FIT vs EVAL D ≤ 1.5; ≥ 90% of the 400 cross-fit own-half D ≤ 1.5; mean own-half D ≤ 0.5 × min(D(Bede), D(Dante)) (R165 RANKMAP mean vectors vs the EVAL target).
- **G2 PC-RANK-RECOVERY:** R167's graded corruptions, reused from the stored batteries `results167/work/rank_recovery.json` (Bede/Dante × ORDER/GLYPH × 30 seeds × levels 0/0.10/0.25/0.50/1.00; target = clean block). Mean Spearman(level, D) ≥ 0.90 in all 4 cells.
- **G3 PC-LANGUAGE-SEPARATION:** R167's design on the R165 RANKMAP blocks; share of the 15 eligible corpora whose own other half is nearer than every other family ≥ 0.80.
- **G4 NO-SATURATION:** 1,320 natural blocks (R165 RANKMAP + NC-shuffle). D_A: share of M24 cells undefined ≤ 10%. Old D: share of the 26-metric cells with |z| ≥ 10 or undefined ≤ 10% (the R167 "old rule").
- **G5 NC-STABILITY:** 26 R165 RANKMAP corpora ranked by D (mean vector vs EVAL target): (a) blocks 0–14 vs 15–29 Kendall tau ≥ 0.80; (b) mean tau over the 30 R167 halvings (seeds 167400–167429) ≥ 0.80.
- **G-NC (negative control, added here):** fresh shuffled Voynich EVAL (within-page shuffle, `lib107.control("shuffled", seed, "eval")`, 30 seeds 168500–168529): mean D > OWN95 of that distance. Mean, sd, z vs own-half distribution and ratio reported.

A distance is **certified** if the core gates and all six of its gates pass.

## 5. Rescoring (only if the core gates pass)

Panels: exactly R167 §4's panels (R165 RANKMAP 24 non-Latin + Bede + Dante; R163 11 corpora (native letters, flagged); R119 simulators and 9 world languages; R150 M0–M3; R154 M4a–c + gate rows; R157a M5a–c + gate rows; R161 Timm & Schinner mean battery) plus fresh standard controls on the canonical EVAL skeleton (Bede, Dante, substitution-encrypted Bede, Timm-style fake, shuffled Voynich EVAL × 30 seeds 168500–168529). Stored z vectors are converted with `x = target + z·sd_half_v1` (exact for the stored values; one-sided `D_lang` clipped at 0 stays at the target), then re-z'd with `sd_half_v2`. The v1 old D is recomputed from stored z and must match the published D within 0.01 (else flagged). Each entry gets old D and D_A under v1 and v2, n_constraints_met (of 14), n_metrics_met (of 26, |z| ≤ 2), core_5_met and viable_3sd (`R119.eval_against_target` semantics) under v1 and v2.

If a distance is not certified, its v2 numbers are written under `descriptive_uncertified` and **no change rule is applied for that distance**. The scale-only rules (CR-VIABLE, CR-COUNTS) need only the core gates.

**Simulator arms** = R119 simulators except `shuffled_voynich` (a control) + R150 M0–M3 + R154 M4a–c + R157a M5a–c + R161 TS (19 arms). **Natural language** = R167's definition (every entry whose kind starts with `natural`: R165, R119 world, R163 period corpora; R163 VOLP music excluded).

**Change rules (fixed now; a rule "fires" = that convergence.md conclusion changes):**
- **CR-SIM-RECORD (per certified D):** the lowest-D simulator arm under v2 is not `R157a|M5c_plus_register`.
- **CR-SIM-ORDER (per certified D):** Kendall tau between v1 and v2 D across the 19 simulator arms < 0.80.
- **CR-VIABLE (scale):** any simulator arm is `viable_3sd` under v2 (all are false under v1) — "no contender is yet viable_3sd" changes.
- **CR-COUNTS (scale):** M4c or M5c `n_constraints_met` changes by ≥ 2 (of 14) or `n_metrics_met` by ≥ 3 (of 26) from v1 to v2 — the quoted constraint counts change. Every simulator's old→new counts are reported regardless.
- **CR-K15 (per certified D):** some natural language has v2 D ≤ OWN95.
- **CR-SIM-LANG (per certified D):** some natural language has v2 D < v2 D(M5c).
- **CR-OWN-GAP (per certified D):** v2 D(M5c) ≤ OWN95 — "the best simulators remain far from Voynich's own-half calibration" changes.
- **CR-NONLATIN-NEARER (per certified D):** R167's rule: some R165 non-Latin representation has mean per-block D below min(Bede, Dante) by more than 2·sqrt(sd_x² + sd_ref²).
- **CR-AGGLUTINATIVE (per certified D):** min v2 D over the 5 R119 agglutinative languages < min v2 D(latin_bede, italian_dante) in the R119 world panel — "agglutinative languages do not move plain natural text closer than Italian or Latin" changes.

Reported only: full v1/v2 rankings (top 10 each), the nearest natural language under each, shuffled-Voynich z/ratio, own-shuffle null per R165 primary (30 NC blocks: mean, sd, z, ratio), per-metric v1 vs v2 table.

**Verdicts:**
- `SDHALF_V2_BLIND`: a core gate fails (no rescoring).
- `SDHALF_V2_CERTIFIED_CONCLUSIONS_CHANGED`: core gates pass and at least one applicable rule fires (listed).
- `SDHALF_V2_CERTIFIED_NO_CHANGE`: core gates pass, at least one distance certified, no applicable rule fires.
- `SDHALF_V2_SCALE_ONLY`: core gates pass, neither distance certified; only CR-VIABLE / CR-COUNTS are applied, all D numbers are descriptive.

## 6. Code and seeds

`scripts168/1681_sdhalf_recal.py controls [workers]` → `results168/controls_168.json` (split batteries cached in `results168/work/`). `... eval [workers]` → `results168/eval_168.json`; it refuses rescoring if a core gate in `controls_168.json` is false. Imports: `lib107`, `scripts119/1191` (install_split, eval semantics, published target, v1 sd_half), `scripts167/1671_capfree` (D_A, d_old, zvec plumbing, panel loaders), `scripts163/1631` (run_pool, jdump). Seeds as listed. If a gate changes after a failure, an addendum is merged before the changed gate is run, and the preregistered verdict stays the verdict.
