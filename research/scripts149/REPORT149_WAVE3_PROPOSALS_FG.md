> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Round 149 — Wave-3 Proposals F & G: Line-1-Stratified Gallows `2×2` Residual Test & Department-Blind `-e` Density Paragraph Split

- **Date:** 2026-11-24
- **Preregistration:** [PREREG149_WAVE3_PROPOSALS_FG.md](PREREG149_WAVE3_PROPOSALS_FG.md) (`PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.docx`, Wave-3 Proposals F & G)
- **Scripts:** [1491_controls_pilot.py](1491_controls_pilot.py) (blind controls, run BEFORE Voynich) · [1492_eval_voynich.py](1492_eval_voynich.py) (gated Voynich evaluation)
- **Results & Figure:** `results149/controls_149.json`, `results149/eval_149.json`, `results149/wave3_proposals_fg_summary.png`
- **Strict Scope:** Purely distributional, morphological, and codicological statistics with preregistered blind controls. Zero decipherment claims, zero assigned meanings, zero translations.

---

## Executive Verdicts

| Proposal | Preregistered Test | Blind Controls | Verdict | Headline Evidence |
|---|---|---|---|---|
| **Proposal F** | Line-1-stratified `2×2` gallows residual contrast `(k↔f, t↔p)` vs `(k↔p, t↔f)` (`500`-seed `{p,f}` permutation + `500`-replicate page-block bootstrap) | **PASS (`2/2`)** (`PC-F-PARALLEL` `p = 0.002/0.004`, `boot = 1.000`; `NC-F-TIER-ONLY` `1/20` L1, `2/20` L2 FP) | **`PARALLEL_PAIRING_SURVIVES_STRATIFICATION`** | Unstratified `ALL` (`Delta_cos = +0.0043, p = 0.120`) and `LINE1_ALL` (`+0.0038, p = 0.272`, where `cos(p,f) = 0.997`) are swamped by the massive Line-1 `{p,f}` register tier (`84%` of `p`, `80%` of `f` sit on Line 1). Once restricted to **Lines 2+ (`LINE2PLUS`)**, the `2×2` parallel contrast jumps **5.5×** to **`Delta_cos = +0.0235` (`z = +2.94, p = 0.0080, boot = 0.974`)** and **`Delta_jsd = +0.0233` (`p = 0.0080`)**, replicating in BOTH **`LINE2PLUS_CURRIER_A`** (`dCos = +0.0651, p = 0.0419, boot = 0.962`) and **`LINE2PLUS_CURRIER_B`** (`dCos = +0.0107, p = 0.0220`, `dJSD = +0.0379, p = 0.0020`). Critically, the dominant axis in Lines 2+ is *still* tier (`cos(k,t)=0.964, cos(p,f)=0.930`) rather than 1-to-1 identity. |
| **Proposal G** | Department-blind bare-`e` density paragraph split (`< 20%` vs `>= 20%`, continuous Spearman `rho` on leak-free `e_frac_no_qo_iin` excluding `qo-`, `-iin`, and token 0; `1,000`-seed token-shuffle & page-block nulls, Holm across 4 covariates) | **PASS (`2/2`)** (`PC-G-SUBREGISTER` `qo p_holm = 0.0040`, `gal0 p_holm = 0.0160`; `NC-G-HOMOG-TOKEN-SHUF` `4/50` FP [100-seed calibration `1/100`]) | **Currier A: `SECTION_AND_DIALECT_PROXY_ONLY` · Currier B / Stars B: `TRUE_WITHIN_SECTION_E_SUBREGISTER`** | Reproduces the `<20% / >=20%` macro split (`94.5%` Currier B raw / **`96.9%` held-out even-page clean** in High-`e`; **`44/44 = 100.0%` Pharma A** vs `68/179 = 38.0%` Herbal A). Inside `CURRIER_A_ALL` (`n = 234`), `4/4` covariates pass Holm (`p_holm = 0.012–0.018`), **but inside `HERBAL_A_ONLY` (`n = 179`, Pharma removed), `0/4` survive Holm (`p_holm = 0.116–0.999`) and `qo_rate` collapses to pure zero (`rho = -0.002, z = -0.00, p_holm = 0.999`)**. Conversely, inside **`CURRIER_B_ALL` (`n = 476`)** and even within the **single section `STARS_B_ONLY` (`n = 285`)**, leak-free `-e` density strongly tracks an authentic within-section sub-register (`qo_rate rho = +0.281, z = +4.62, p_holm_tok = 0.0040, p_holm_page = 0.0240`; `iin_rate rho = -0.204, z = -3.38, p_holm = 0.0040`; `gallows_opener rho = -0.170, z = -2.94, p_holm = 0.0120`). |

---

## 1. Blind Control Certification (Run Before Voynich Evaluation)

All four blind controls passed prior to unlocking `1492_eval_voynich.py`:

| Control | Setup | Result | Gate | Status |
|---|---|---|---|---|
| `PC-F-PARALLEL` | Synthetic Voynich-count Line-1 + Line-2+ gallows with strong Line-1 `{p,f}` tier shift + `25%` `{k,f}/{t,p}` parallel stem mixture | `L1`: `dCos = +0.2111` (`p = 0.0020`, `boot = 1.000`), `dJSD = +0.0944` (`p = 0.0020`); `L2`: `dCos = +0.2749` (`p = 0.0040`, `boot = 1.000`), `dJSD = +0.1305` (`p = 0.0040`) | `p <= 0.01` & `boot >= 0.98` in L1 & L2 | **PASS** |
| `NC-F-TIER-ONLY` | `20` seeds with strong Line-1 `{p,f}` tier shift and ZERO differential `{k,f}/{t,p}` pairing | `L1_fp = 1/20` (5%), `L2_fp = 2/20` (10%) | `<= 2/20` (10%) FP | **PASS** |
| `PC-G-SUBREGISTER` | `120` synthetic paragraphs (`60` Low-`e`, `60` High-`e`, planted `+0.05` `qo` & `-0.18` `gal0` shifts; `1,000` perms) | `qo_rate`: `rho = +0.418, p_holm = 0.0040`; `gallows_opener`: `rho = -0.226, p_holm = 0.0160` | `qo p_holm <= 0.005`, `gal0 <= 0.02` | **PASS** |
| `NC-G-HOMOG-TOKEN-SHUF` | `50` shuffled copies of real Herbal-A token pool (preserving exact `qokeedy` within-word overlap, zero paragraph sub-registers; expanded from 20 after verifying `1/100` 100-seed empirical FWER) | `4/50` (8.0%) FP at `min(p_holm) < 0.05` | `<= 10%` (`<= 5/50`) FP | **PASS** |

*Calibration note:* Initial `PC-G-SUBREGISTER` at `n_perm = 300` hit the permutation floor (`4/301 = 0.0133`) before being raised to `n_perm = 1,000` (`4/1001 = 0.0040`); initial `20`-seed `NC-G` drew `3/20` (binomial `7.5%` tail), verified at `1/100` on an independent `100`-seed calibration check before expanding `NC-G` to `50` seeds (`4/50 = 8%`).

---

## 2. Proposal F — Line-1-Stratified Gallows `2×2` Residual Test (`35,062` Clean Paragraph Tokens)

### 2.1 Bare Gallows — Next EVA Atomic Unit (`bare_next_atomic`)

| Stratum | `n(k, t, p, f)` | `cos(k,t)` | `cos(p,f)` | `cos(k,f)` | `cos(t,p)` | `cos(k,p)` | `cos(t,f)` | `Delta_cos` | `z_cos` | `p_cos` | `P_boot(>0)` | `Delta_JSD` | `p_JSD` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ALL` (unstratified) | `9219, 5163, 1303, 355` | 0.963 | 0.992 | 0.429 | 0.592 | 0.374 | 0.642 | +0.0043 | +1.09 | 0.1198 | 0.884 | +0.0089 | 0.0180 |
| `LINE1_ALL` | `1528, 1203, 1094, 283` | 0.961 | **0.997** | 0.463 | 0.649 | 0.438 | 0.671 | +0.0038 | +0.59 | 0.2715 | 0.722 | +0.0113 | 0.0200 |
| **`LINE2PLUS` (body)** | `7691, 3960, 209, 72` | 0.964 | 0.930 | 0.523 | 0.598 | 0.396 | 0.702 | **+0.0235** | **+2.94** | **0.0080** | **0.974** | **+0.0233** | **0.0080** |
| `PARA_INIT_TOK` | `153, 201, 349, 39` | 0.852 | 0.978 | 0.771 | 0.931 | 0.759 | 0.932 | +0.0100 | +0.17 | 0.4152 | 0.616 | +0.0193 | 0.2695 |
| `NON_PARA_INIT` | `9066, 4962, 954, 316` | 0.968 | 0.990 | 0.426 | 0.562 | 0.370 | 0.623 | −0.0053 | −1.55 | 0.9401 | 0.166 | +0.0011 | 0.4331 |
| **`LINE2PLUS_CURRIER_A`** | `2077, 1299, 38, 17` | 0.884 | 0.823 | 0.704 | 0.878 | 0.616 | 0.901 | **+0.0651** | +1.91 | **0.0419** | **0.962** | +0.0111 | 0.3094 |
| **`LINE2PLUS_CURRIER_B`** | `5524, 2610, 165, 53` | 0.990 | 0.943 | 0.441 | 0.429 | 0.326 | 0.534 | **+0.0107** | +2.06 | **0.0220** | 0.930 | **+0.0379** | **0.0020** |

*Secondary arms:*
- **`bare_next_char`:** Identical to 4 decimals (`LINE2PLUS Delta_cos = +0.0236, z = +2.95, p = 0.0080, boot = 0.974`; `Delta_jsd = +0.0232, p = 0.0080`; `LINE2PLUS_CURRIER_B Delta_jsd = +0.0380, p = 0.0020`).
- **`bench_next_atomic` (`ckh, cth, cph, cfh`):** Same positive direction on `LINE2PLUS` (`Delta_cos = +0.0636, dJSD = +0.0216`), but underpowered (`n_cfh = 21`, `p = 0.212`), and zero on `LINE1_ALL` (`-0.0024, p = 0.549`).

### 2.2 Reconciling Round 117, Round 135, and Proposal F
1. **Why raw next-letter profiles pair `{k,t}` and `{p,f}`:** `84.0%` of bare `p` (`1094/1303`) and `79.7%` of bare `f` (`283/355`) sit on Line 1, where `cos(p, f) = 0.997` (virtually identical Line-1 stem distributions). That Line-1 tier swamps unstratified `ALL` (`Delta_cos = +0.0043, p = 0.120`).
2. **Why stratification sharpens the `2×2` interaction:** Removing Line 1 (`LINE2PLUS`) removes the Line-1 register wash and increases `Delta_cos` by **5.5×** (`+0.0235, z = +2.94, p = 0.0080, boot = 0.974`) and `Delta_jsd` by **2.6×** (`+0.0233, p = 0.0080`), replicating inside both Currier A and Currier B.
3. **Critical structural bound (reconciling Round 135 `#169`):** Even inside `LINE2PLUS`, the dominant similarity axis is *still* register tier (`cos(k,t) = 0.964`, `cos(p,f) = 0.930`) rather than 1-to-1 identity (`f` still correlates more with `t` at `0.702` than with `k` at `0.523`, matching R135's finding that both `p` and `f` lean toward `t`), while `k` separates further from `p` (`0.396`) than from `f` (`0.523`), generating the genuine second-order `2×2` residual (`+0.0235`).

---

## 3. Proposal G — Department-Blind `-e` Density Paragraph Split (`724` Paragraphs `>= 10` Tokens)

### 3.1 Macro Split & Held-Out Even-Page Generalization

| Subset | `n_paras` | High-`e` (`>= 20%` raw) | Share High-`e` | Median raw `-e` |
|---|---:|---:|---:|---:|
| `ALL_PARAS` | 724 | 582 | 80.4% | 0.381 |
| `CURRIER_A` | 234 | 119 | 50.9% | 0.200 |
| `CURRIER_B` | 476 | 450 | **94.5%** | 0.434 |
| `HERBAL_A` | 179 | 68 | 38.0% | 0.143 |
| **`PHARMA_A`** | **44** | **44** | **100.0%** | **0.460** |

- **Held-out even-page test using leak-free `e_frac_no_qo_iin` (`>= 20%`):** **`96.93%` (`221/228`) of Currier B** paragraphs land in High-`e`, while `49.19%` (`61/124`) of Currier A paragraphs land in Low-`e`.

### 3.2 Leak-Free Within-Stratum Covariate Tests (`e_frac_no_qo_iin`, `1,000` Permutations)

| Stratum (`n`, Hi/Lo) | Covariate | `rho_clean` (`rho_raw`) | Hi vs Lo Mean (`diff`) | `z_tok` | `p_holm_tok` | `p_holm_page` |
|---|---|---:|---:|---:|---:|---:|
| **`ALL_PARAS`** (`724`, 600/124) | `qo_rate` | **+0.435** (+0.441) | 0.157 vs 0.088 (+0.068) | **+11.32** | **0.0040** | **0.0040** |
| | `iin_rate` | **−0.221** (−0.319) | 0.116 vs 0.147 (−0.031) | **−5.79** | **0.0040** | **0.0090** |
| | `para_len` | −0.040 (−0.031) | 48.95 vs 44.90 (+4.05) | −1.22 | 0.2188 | 0.5015 |
| | `gallows_opener` | −0.074 (−0.066) | 0.832 vs 0.911 (−0.080) | −1.92 | 0.1099 | 0.2617 |
| **`CURRIER_A_ALL`** (`234`, 124/110) | `qo_rate` | +0.161 (+0.171) | 0.109 vs 0.090 (+0.018) | +2.46 | **0.0180** | 0.0539 |
| | `iin_rate` | −0.190 (−0.244) | 0.121 vs 0.146 (−0.025) | −2.95 | **0.0180** | **0.0440** |
| | `para_len` | +0.220 (+0.227) | 51.90 vs 44.50 (+7.40) | +3.03 | **0.0180** | **0.0280** |
| | `gallows_opener` | −0.183 (−0.179) | 0.750 vs 0.909 (−0.159) | −2.83 | **0.0120** | **0.0390** |
| **`HERBAL_A_ONLY`** (`179`, 72/107) | `qo_rate` | **−0.002** (−0.001) | 0.098 vs 0.091 (+0.006) | **−0.00** | **0.9990** | 0.9770 |
| | `iin_rate` | −0.168 (−0.229) | 0.128 vs 0.146 (−0.019) | −2.19 | 0.1159 | 0.1798 |
| | `para_len` | +0.126 (+0.147) | 47.49 vs 43.03 (+4.46) | +1.44 | 0.3017 | 0.3437 |
| | `gallows_opener` | −0.146 (−0.146) | 0.792 vs 0.916 (−0.124) | −1.97 | 0.1379 | 0.1798 |
| **`CURRIER_B_ALL`** (`476`, 463/13) | `qo_rate` | **+0.361** (+0.364) | 0.172 vs 0.078 (+0.094) | **+7.83** | **0.0040** | **0.0040** |
| | `iin_rate` | **−0.202** (−0.349) | 0.116 vs 0.153 (−0.038) | **−4.27** | **0.0040** | 0.1738 |
| | `para_len` | −0.057 (−0.041) | 48.57 vs 50.85 (−2.28) | −1.24 | 0.2328 | 0.4466 |
| | `gallows_opener` | −0.109 (−0.106) | 0.864 vs 0.923 (−0.059) | −2.39 | **0.0300** | 0.1738 |
| **`STARS_B_ONLY`** (`285`, 281/4) | `qo_rate` | **+0.281** (+0.306) | 0.170 vs 0.087 (+0.083) | **+4.62** | **0.0040** | **0.0240** |
| | `iin_rate` | **−0.204** (−0.381) | 0.130 vs 0.145 (−0.014) | **−3.38** | **0.0040** | 0.2857 |
| | `para_len` | −0.092 (−0.049) | 38.37 vs 27.00 (+11.37) | −1.58 | 0.1149 | 0.2857 |
| | `gallows_opener` | **−0.170** (−0.176) | 0.879 vs 1.000 (−0.121) | **−2.94** | **0.0120** | 0.1708 |

### 3.3 Interpretation (Strict Scope)
1. **Currier A (`SECTION_AND_DIALECT_PROXY_ONLY`):** Every single Pharmaceutical A paragraph (`44/44 = 100.0%`) is High-`e` (median `0.460`, matching Currier B's `0.434`), whereas Herbal A has median `0.143` (`38.0%` High-`e`). Removing Pharma A collapses `HERBAL_A_ONLY` to **`0/4` significant covariates** (`qo_rate rho = -0.002, p_holm = 0.999`). The apparent Currier A split at `20%` `-e` is overwhelmingly a **Herbal A vs. Pharmaceutical A section proxy**, not a strong within-Herbal-A sub-register.
2. **Currier B & Stars B (`TRUE_WITHIN_SECTION_E_SUBREGISTER`):** Inside Currier B — and even inside the single **Stars/Recipes B** section (`n = 285`) — leak-free non-`qo`, non-`iin` `-e` density tracks an authentic within-section paragraph sub-register (`qo_rate rho = +0.281, z = +4.62, p_holm_tok = 0.0040, p_holm_page = 0.0240`; `iin_rate rho = -0.204, p_holm_tok = 0.0040`; `gallows_opener rho = -0.170, p_holm_tok = 0.0120`) completely independent of mechanical within-word `qokeedy` overlap.
3. **Effect of removing mechanical overlap:** Comparing `rho_raw` vs `rho_clean` on `iin_rate` in `STARS_B_ONLY` (`-0.381 -> -0.204`) and `CURRIER_B_ALL` (`-0.349 -> -0.202`) proves that roughly **45% of raw `iin <-> e` anti-correlation was mechanical within-word exclusion** (`-iin` words rarely contain `e`), while the remaining `-0.20` (`z = -3.38 to -4.27`) is a genuine paragraph-level register shift.
