> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 149 — Wave-3 Proposals F & G: Line-1-Stratified Gallows 2×2 Residual Test & Department-Blind `-e` Density Paragraph Split

**Date:** 2026-11-24  
**Source:** `PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.docx` (Wave-3 Proposals F & G)  
**Scope:** Strictly distributional, morphological, and codicological statistics with blind controls. Zero decipherment claims, zero assigned meanings.  
**Blind-Control Rule:** All positive and negative controls (`PC-F-PARALLEL`, `NC-F-TIER-ONLY`, `PC-G-SUBREGISTER`, `NC-G-TOKEN-SHUF`) MUST pass BEFORE any Voynich evaluation is run.

---

## Arm 1 — Proposal F: Line-1-Stratified Gallows `2×2` Residual Test (`{k, f}` vs `{t, p}`)

### Question
Does `{k, f}` vs `{t, p}` next-letter stem pairing hold and strengthen once the Line-1 / plumed `{p, f}` vs `{k, t}` register tier is strictly controlled?

### Strata & Metrics
Using `data/eva_words.jsonl` (`line_type == "paragraph"`, excluding uncertain `?/*` tokens), extract every bare gallows occurrence (`k, t, p, f` NOT preceded by `c`, so bench gallows `ckh/cth/cph/cfh` are tested separately as a clean secondary arm) together with its immediately following EVA character (`next_char`, including `$` for word-final) and immediately following EVA atomic unit (`next_unit`). Stratify into:
1. `ALL` (unstratified baseline)
2. `LINE1_ALL` (`line_in_paragraph == 1`)
3. `LINE2PLUS` (`line_in_paragraph >= 2`)
4. `PARA_INIT_TOK` (`paragraph_initial == True`)
5. `NON_PARA_INIT` (`paragraph_initial == False`)
6. `LINE2PLUS_CURRIER_A` & `LINE2PLUS_CURRIER_B` (dialect-controlled non-Line-1 body!)
7. `BENCH_ALL` & `BENCH_LINE2PLUS` (`ckh, cth, cph, cfh`)

Within each stratum with `min(n_k, n_t, n_p, n_f) >= 15`:
- Compute pairwise next-unit cosine similarity `cos(a, b)` and Jensen-Shannon divergence `JSD(a, b)` (base-2, in `[0, 1]`).
- Primary `2×2` parallel-minus-crossed contrasts (`> 0` favors `(k↔f, t↔p)` over `(k↔p, t↔f)`):
  - `Delta_cos = [cos(k, f) + cos(t, p)] - [cos(k, p) + cos(t, f)]`
  - `Delta_jsd = [JSD(k, p) + JSD(t, f)] - [JSD(k, f) + JSD(t, p)]`
- Null: **`500`-seed permutation null** permuting `{p, f}` labels across all `{p, f}` tokens within the stratum (preserving exact `{k, t}` profiles, exact `{p, f}` counts, and exact stratum register!). Also compute **`500`-replicate page-block bootstrap** 95% CI and `P(Delta > 0)`.

### Blind Controls & Gates (Proposal F)
- **`PC-F-PARALLEL`:** Synthetic corpus matching Voynich's exact Line-1 vs Line-2+ `{k, t, p, f}` counts with a strong Line-1 tier shift PLUS a planted `25%` `{k, f}` / `{t, p}` stem-affinity mixture. Gate: `Delta_cos > 0` AND `Delta_jsd > 0` with `p <= 0.01` in BOTH `LINE1_ALL` and `LINE2PLUS`, AND `P_boot(Delta > 0) >= 0.98`.
- **`NC-F-TIER-ONLY`:** Synthetic corpus with ONLY the strong Line-1 `{p, f}` vs `{k, t}` tier shift and ZERO differential `{k, f}` vs `{t, p}` pairing (`20` independent seeds). Gate: `<= 2/20` false positives at `p < 0.05` in `LINE1_ALL` and `LINE2PLUS`.

---

## Arm 2 — Proposal G: Department-Blind `-e` Density Paragraph Split

### Question
On Voynich paragraphs (`>= 10` tokens), does splitting purely on bare-`e` token fraction (`< 20%` vs `>= 20%`, plus continuous Spearman `rho`) genuinely partition Currier A (and Herbal A *within* section!) into distinct sub-registers along `qo_rate`, `-iin_rate`, `para_len`, and `gallows_opener_rate` — BEYOND trivial within-word mechanical overlap (`qokeedy` contains both `qo` and `e`) and BEYOND Herbal-vs-Pharma section mixing?

### Mechanical-Overlap Control & Strata
- For every paragraph `p` with `>= 10` tokens, compute:
  - **`e_frac_raw`**: fraction of tokens in `p` containing `'e'`.
  - **`e_frac_no_qo_iin`**: fraction of tokens in `p` (excluding `qo`-initial tokens, `-iin`-ending tokens, and token 0) containing `'e'` — completely eliminating within-token `qo <-> e` and `iin <-> e` mechanical overlap!
- Test the 4 preregistered covariates:
  1. `qo_rate` (fraction of tokens starting with `qo`)
  2. `iin_rate` (fraction of tokens ending in `iin`)
  3. `para_len` (number of tokens in paragraph)
  4. `gallows_opener_rate` (whether token 0 starts with `k, t, p, f`)
- Evaluate across 5 strata: `ALL_PARAS`, `CURRIER_A_ALL`, **`HERBAL_A_ONLY`** (pure within-section test!), `CURRIER_B_ALL`, and `STARS_B_ONLY`.
- **Two Exact Nulls (`500` permutations each, Holm-adjusted across the 4 covariates per stratum):**
  1. **`NULL_TOKEN_SHUF`**: Shuffle all tokens across paragraphs within the stratum (preserving exact paragraph lengths and exact within-word `e <-> qo / iin` co-occurrence — destroys paragraph-level sub-registers while keeping 100% of mechanical word-level overlap!).
  2. **`NULL_PAGE_BLOCK`**: Permute `e_frac` labels at the **page** level (tests whether the association survives page-level clustering!).
- Also evaluate **held-out page generalization** (odd pages -> even pages: does the `20%` `e_frac` cutoff predict Currier B membership and Herbal-A vs Pharma-A membership out-of-sample?).

### Blind Controls & Gates (Proposal G)
- **`PC-G-SUBREGISTER`:** `120` synthetic Currier-A-sized paragraphs (`60` Low-`e` + `60` High-`e` with planted `+0.05` `qo_rate` shift and `-0.18` `gallows_opener_rate` shift). Gate: `p_holm <= 0.005` on planted covariates under `NULL_TOKEN_SHUF`.
- **`NC-G-HOMOG-TOKEN-SHUF`:** `20` independent homogeneous synthetic copies of `HERBAL_A_ONLY` (tokens shuffled across paragraphs once, preserving exact Voynich within-word `qokeedy` overlap, zero true sub-registers!). Gate: `<= 2/20` seeds false-positive at `p_holm < 0.05` under `NULL_TOKEN_SHUF`!

---

## Pre-Specified Verdicts
- **Proposal F:** `PARALLEL_PAIRING_SURVIVES_STRATIFICATION` (`Delta_cos > 0` & `Delta_jsd > 0` at `p <= 0.01` in `LINE2PLUS` and/or `LINE1_ALL` with `P_boot >= 0.95`), `REGISTER_ARTIFACT_ONLY` (collapses to null once Line-1 vs Line-2+ is stratified), or `OPPOSITE_OR_NULL`.
- **Proposal G:** `TRUE_WITHIN_SECTION_E_SUBREGISTER` (`>= 2/4` covariates survive `p_holm <= 0.01` inside `HERBAL_A_ONLY` under `NULL_TOKEN_SHUF` on clean `e_frac_no_qo_iin`), `SECTION_AND_DIALECT_PROXY_ONLY` (significant across `ALL_PARAS` / `CURRIER_A_ALL` due to Herbal-vs-Pharma and A-vs-B, but null inside `HERBAL_A_ONLY`), or `MECHANICAL_OVERLAP_ONLY`.
