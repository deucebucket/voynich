> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 151 — Wave-4 Proposal M: Controversial Glyph-Identity (`a/o/y`, `ch/ee`, `ch/sh`, `ir/in`) & Remaining Rare `@`-Singleton Audit

- **Date:** 2026-11-24
- **Preregistration:** [PREREG151_PROPOSAL_M_GLYPH_IDENTITY.md](PREREG151_PROPOSAL_M_GLYPH_IDENTITY.md) (`PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.docx`, Wave-4 Proposal M)
- **Script:** [1511_proposal_m_controls_and_eval.py](1511_proposal_m_controls_and_eval.py) (reuses certified R140 `common140.py` + R130 `common130.py` / `calib130.pkl`)
- **Results & Figures:** `results151/controls_151.json`, `results151/eval_151.json`, `results151/proposal_m_arm1_identity_map.png`, `results151/proposal_m_rare_at_singletons.png`
- **Strict Scope:** Purely distributional, morphological, and fixed-orientation pixel-shape measurements with blind controls and full visual contact-sheet verification. Zero decipherment claims, zero assigned meanings.

---

## Executive Verdicts

| Arm | Preregistered Test | Blind Controls | Verdict | Headline Evidence |
|---|---|---|---|---|
| **Arm 1 (Glyph Identity)** | Dual-metric minimal-pair PPMI substitutability (`2,000` freq-matched perms, Holm) + word-internal `(init, med, fin)` & `(L, R)` JSD across `FULL`, `CURRIER_A`, `CURRIER_B` | **PASS (`3/3`)** (`PC-ALLOGRAPH-SPLIT` `z = +43.08`, `JSD_pos = 0.0000`, `JSD_LR = 0.0005`; `PC-LATIN-MINPAIR` `z = +6.73`; `NC-RANDOM-PAIRS` `0/20` FP) | **`a/o/y`, `ch/ee`, `ir/in` ARE DISTINCT ORTHOGRAPHIC UNITS / PARADIGM PARTNERS (NOT TRANSCRIPTION ALLOGRAPHS); ONLY `ch↔sh` (BESIDE `k↔t`, `l↔r`) SITS IN THE POSITIONAL-TWIN REGIME** | **`a ↔ y`**: only `2` minimal pairs in the entire 35k corpus, opposite positions (`a` 85.5% medial vs `y` 86.6% final, `JSD_pos = 0.772 bits`). **`o ↔ y`**: strong paradigm PPMI (`z = +9.16, p_holm = 0.003`) *but opposite word positions* (`o` 32% init/63% med vs `y` 87% final, `JSD_pos = 0.617`, `JSD_LR = 0.474`). **`a ↔ o`**: paradigm PPMI in B/Full (`z = +5.46/+4.12`, null in A `p_holm = 0.062`) with massive flanking divergence (`JSD_LR = 0.446 bits`, `4×` Latin `a↔o` `0.112`). **`ch ↔ ee`**: decisively distinct (`ch` 55.4% initial vs `ee` **98.2% strictly medial / 1.2% initial**, `JSD_pos = 0.316`, `JSD_LR = 0.413`, Currier A PPMI `z = +0.81, p = 0.405`). **`ir ↔ in`**: paradigm partners (`z = +5.38`, `in` 98.9% final vs `ir` 17.5% medial, `JSD_LR = 0.132`). **`ch ↔ sh`**: the sole primary pair with low internal divergence (`JSD_pos = 0.022`, `JSD_LR = 0.026`, `z = +6.68`), matching the gallows twins `k ↔ t` (`JSD_pos = 0.003, JSD_LR = 0.031`). |
| **Arm 2 (Rare `@`-Singletons)** | R130 certified fixed-orientation `D_reg` & `D_head` (`7/7` blind gates PASS) + visual contact-sheet audit across all **`20`** rare `@`-codes with `n >= 3` (`+ @165;` anchor) | **PASS (`7/7` R130 gates)** + full visual audit of all 21 rendered contact panels | **CLEAN 3-WAY SEPARATION (`10` DISTINCT SIGNS INCLUDING `4/4` `f57v/f66r` DIAL SIGNS, `2` FLOURISHED HEAD VARIANTS, `7` STANDARD VARIANTS, `1` EXCLUDED EVA-FONT PLACEHOLDER BOX)** | **Visual audit caught critical EVA-font artifacts:** `at167.svg` in `results30/v2` is a literal **`[167]` missing-glyph placeholder box** (excluded from shape counts!), while `@192;/@206;/@243;` and `@133;/@196;` share identical EVA-font path outlines. Among the `19` valid glyphs (`n >= 3`): **ALL `4/4` `f57v/f66r` dial-exclusive signs (`@169;, @170;, @171;, @172;`)** plus `@132;, @133;/@196;, @138;, @191;, @204;` classify cleanly as **`GENUINE_DISTINCT_SIGN`** (`outside` both `D_reg` & `D_head`); **`@175;` (tailed `ch`)** and **`@152;` (looped `d`)** are **`FLOURISHED_HEAD_VARIANT`** (`D_head inside = True`); and **`@162;, @246;` (`lig_ckh/cth`)**, **`@140;` (`y`)**, **`@176;` (`e/k`)**, and **`@192;/@206;/@243;` (`n`)** fall inside standard EVA classes. |

---

## 1. Blind Control Certification (Executed Before Scoring Voynich)

| Control | Setup | Result | Gate | Status |
|---|---|---|---|---|
| `PC-ALLOGRAPH-SPLIT` | Planted 50/50 random split of Latin `e → {E, Q}` (`n = 60` pairs) | `PPMI cos = 0.3107` vs null `0.0339` (**`z = +43.08, p = 0.0010`**); **`JSD_pos = 0.0000`**, **`JSD_LR = 0.0005`** | `z >= +6.0`, `JSD_pos < 0.02`, `JSD_LR < 0.02` | **PASS** |
| `PC-LATIN-MINPAIR` | Real Latin inflection minimal pairs `us ↔ um` (`n = 25` pairs) | `cos = 0.0795` vs null `0.0258` (**`z = +6.73, p = 0.0010`**); `JSD_pos = 0.0078`, `JSD_LR = 0.1159` | `z >= +4.0`, `p <= 0.005` | **PASS** |
| `NC-RANDOM-PAIRS` | `20` random frequency-matched 20-pair sets in Latin | **`0 / 20` false positives** at `p < 0.05` | `<= 2 / 20` FP | **PASS** |
| *Latin Benchmark `a ↔ o`* | Real distinct Latin vowels (`n = 15` pairs) | `cos = 0.0959` (`z = +6.98, p = 0.0010`); `JSD_pos = 0.0299`, `JSD_LR = 0.1121` | Calibration reference | Logged |
| `ARM 2 R130 Gates` | `results130/controls_pilot130.json` (`AUC(m) = 0.976/0.981`, `0%` singleton false-inside) | `all_controls_pass = True` (`7 / 7`) | `7 / 7` PASS | **PASS** |

---

## 2. Arm 1 — Controversial Glyph-Identity Audit (`FULL`, `CURRIER_A`, `CURRIER_B`)

### 2.1 `FULL` Clean Paragraph Corpus (`34,956` Tokens, `min_freq = 8`)

| Pair | Group | `n_pairs` | `PPMI cos` (Null) | `z_PPMI` | `p_holm` | `JSD_pos` | `JSD_LR` | `pos(A) [I,M,F]` | `pos(B) [I,M,F]` | Classification |
|---|---|---:|---:|---:|---:|---:|---:|---|---|---|
| **`a ↔ o`** | Primary | 59 | 0.0668 (0.0435) | +5.46 | **0.0030** | 0.052 | **0.446** | `[0.14, 0.86, 0.01]` | `[0.32, 0.63, 0.05]` | `PARADIGM_SLOT_PARTNERS_DISTINCT_POS` |
| **`o ↔ y`** | Primary | 60 | 0.0786 (0.0403) | +9.16 | **0.0030** | **0.617** | **0.474** | `[0.32, 0.63, 0.05]` | `[0.11, 0.03, 0.87]` | `PARADIGM_SLOT_PARTNERS_DISTINCT_POS` |
| **`a ↔ y`** | Primary | 2 | 0.0000 (0.0000) | 0.00 | 1.0000 | **0.772** | **0.553** | `[0.14, 0.86, 0.01]` | `[0.11, 0.03, 0.87]` | **`DISTINCT_ORTHOGRAPHIC_UNITS`** |
| **`ch ↔ ee`** | Primary | 29 | 0.0529 (0.0372) | +2.63 | 0.0170 | **0.316** | **0.413** | `[0.55, 0.44, 0.00]` | `[0.01, 0.98, 0.01]` | **`DISTINCT_ORTHOGRAPHIC_UNITS`** |
| **`ch ↔ sh`** | Primary | 67 | 0.0699 (0.0425) | +6.68 | **0.0030** | **0.022** | **0.026** | `[0.55, 0.44, 0.00]` | `[0.72, 0.28, 0.00]` | `TRUE_ALLOGRAPH_CANDIDATE` (positional twins) |
| **`ir ↔ in`** | Primary | 10 | 0.1021 (0.0494) | +5.38 | **0.0030** | 0.068 | 0.132 | `[0.00, 0.18, 0.83]` | `[0.00, 0.01, 0.99]` | `PARADIGM_SLOT_PARTNERS_DISTINCT_POS` |
| `in ↔ iin` | Bench R140 | 32 | 0.0958 (0.0454) | +8.44 | 0.0045 | 0.000 | 0.199 | `[0.00, 0.01, 0.99]` | `[0.00, 0.01, 0.99]` | `PARADIGM_SLOT_PARTNERS_DISTINCT_POS` |
| `k ↔ t` | Bench Gallows | 99 | 0.0759 (0.0429) | +9.88 | 0.0045 | 0.003 | 0.031 | `[0.12, 0.87, 0.01]` | `[0.16, 0.83, 0.01]` | `TRUE_ALLOGRAPH_CANDIDATE` (positional twins) |
| `l ↔ r` | Bench Final | 79 | 0.0848 (0.0415) | +12.15 | 0.0045 | 0.038 | 0.095 | `[0.15, 0.30, 0.56]` | `[0.07, 0.16, 0.77]` | `TRUE_ALLOGRAPH_CANDIDATE` (positional twins) |

### 2.2 Currier A vs. Currier B Stratification (`min_freq = 5`)
- **Currier A (`11,267` tokens):** ONLY `o ↔ y` (`z = +4.45, p_holm = 0.0030, JSD_pos = 0.526`) clears Holm among the 6 primary pairs! **`a ↔ o`** (`z = +2.45, p_holm = 0.0624, JSD_LR = 0.389`), **`ch ↔ ee`** (`z = +0.81, p_holm = 0.4048, JSD_pos = 0.295`), **`ir ↔ in`** (`z = +2.45, p_holm = 0.0780`), and **`a ↔ y`** (`n = 1, JSD_pos = 0.730`) all fail external substitutability while showing massive internal divergence.
- **Currier B (`23,140` tokens):** Replicates `FULL` cleanly — `a ↔ o` (`z = +4.12, JSD_LR = 0.498`), `o ↔ y` (`z = +4.66, JSD_pos = 0.675`), `ch ↔ ee` (`z = +3.58, JSD_pos = 0.319, JSD_LR = 0.479`), and `ir ↔ in` (`z = +4.95, JSD_LR = 0.122`) are all paradigm-slot partners with strongly distinct internal syntax; `a ↔ y` remains completely distinct (`n = 2, JSD_pos = 0.802`); and **`ch ↔ sh`** (`z = +5.41, JSD_pos = 0.019, JSD_LR = 0.028`) remains the sole primary pair in the near-identical positional-twin cluster.
- **Key Takeaway for Downstream Modeling:** Do **NOT** collapse `a/o/y`, `ch/ee`, or `ir/in` as transcription noise — every single one carries distinct word-internal positional/flanking grammar (`JSD_LR = 0.13–0.55 bits`, `260×–1,100×` higher than a planted true allograph `0.0005 bits`). Only `ch ↔ sh` shares near-identical slot syntax (alongside `k ↔ t`), reflecting a plumed-vs-unplumed modifier pair rather than random noise (`sh` is enriched word-initially `71.8%` vs `ch 55.4%`).

---

## 3. Arm 2 — All `20` Rare `@`-Codes (`n >= 3`) + `@165;` Anchor on R130 `D_reg` / `D_head`

Visual inspection of [proposal_m_rare_at_singletons.png](../results151/proposal_m_rare_at_singletons.png) caught two critical provenance caveats in `results30/v2/glyphs/at*.svg` (which derive from the EVA Hand 1 TTF font):
1. **`@167;` (`n = 3`) is a literal `[167]` missing-glyph placeholder box** in the EVA font — excluded from shape counts and flagged as requiring raw Beinecke pixel cropping!
2. **`@192;`, `@206;`, `@243;`** share an identical EVA-font path outline (reversed-`s`/`n`, `2,354` bytes), and **`@133;`, `@196;`** share an identical EVA-font path outline (`7,435` bytes).

| `@`-Code | `n` | `f57v/f66r` | `D_reg` Nearest (`TI`, In?) | `D_head` Nearest (`TI`, In?) | Font v3 Nearest | Classification (Post-Visual Audit) |
|---|---:|---:|---|---|---|---|
| **`@169;`** | 5 | **5** | `e` (1.44, No) | `e` (1.20, No) | `a` (0.343) | **`GENUINE_DISTINCT_SIGN`** (`f57v/f66r` dial) |
| **`@170;`** | 5 | **5** | `lig_ch` (2.57, No) | `a` (1.82, No) | `q` (0.504) | **`GENUINE_DISTINCT_SIGN`** (`f57v/f66r` dial) |
| **`@171;`** | 5 | **5** | `lig_ckh` (1.85, No) | `lig_ckh` (1.61, No) | `s` (0.403) | **`GENUINE_DISTINCT_SIGN`** (`f57v/f66r` dial) |
| **`@172;`** | 6 | **6** | `t` (1.52, No) | `i` (1.53, No) | `t` (0.367) | **`GENUINE_DISTINCT_SIGN`** (`f57v/f66r` dial) |
| `@133;` *(dup `@196;`)* | 11 | 0 | `n` (1.68, No) | `lig_sh` (1.76, No) | `lig_cph` (0.395) | **`GENUINE_DISTINCT_SIGN`** (crossbar-bench) |
| `@196;` *(dup `@133;`)* | 5 | 0 | `n` (1.68, No) | `lig_sh` (1.76, No) | `lig_cph` (0.395) | **`GENUINE_DISTINCT_SIGN`** *(shares EVA outline w/ `@133;`)* |
| `@132;` | 10 | 0 | `p` (1.61, No) | `q` (1.66, No) | `m` (0.284) | **`GENUINE_DISTINCT_SIGN`** (tall pin-stem) |
| `@191;` | 4 | 0 | `e` (1.32, No) | `e` (1.07, No) | `e` (0.310) | **`GENUINE_DISTINCT_SIGN`** (L-bench hybrid) |
| `@138;` | 3 | 0 | `s` (1.54, No) | `o` (1.77, No) | `l` (0.285) | **`GENUINE_DISTINCT_SIGN`** (S-curve) |
| `@204;` | 3 | 0 | `o` (1.63, No) | `o` (2.03, No) | `o` (0.255) | **`GENUINE_DISTINCT_SIGN`** (thick open arch) |
| **`@175;`** | 6 | 0 | `lig_ch` (1.66, No) | **`lig_ch` (1.09, Yes)** | `lig_ch` (0.294) | **`FLOURISHED_HEAD_VARIANT`** (tailed `ch`) |
| **`@152;`** | 3 | 0 | `p` (1.41, No) | **`d` (1.21, Yes)** | `lig_ckh` (0.329) | **`FLOURISHED_HEAD_VARIANT`** (looped `d` head) |
| **`@162;`** | 4 | 0 | **`lig_ckh` (1.02, Yes)** | **`lig_ckh` (0.92, Yes)** | `lig_cth` (0.218) | **`STANDARD_GLYPH_VARIANT`** (bench gallows) |
| **`@246;`** | 4 | 0 | **`lig_ckh` (0.95, Yes)** | **`lig_ckh` (0.88, Yes)** | `lig_cth` (0.212) | **`STANDARD_GLYPH_VARIANT`** (bench gallows) |
| **`@140;`** | 4 | 0 | **`y` (1.28, Yes)** | `y` (1.59, No) | `y` (0.295) | **`STANDARD_GLYPH_VARIANT`** (`y` variant) |
| **`@176;`** | 3 | 0 | **`e` (1.02, Yes)** | **`k` (0.94, Yes)** | `e` (0.259) | **`STANDARD_GLYPH_VARIANT`** (stem/foot variant) |
| `@192; / @206; / @243;` | 4/4/3 | 0 | **`n` (0.76, Yes)** | **`n` (0.78, Yes)** | `n` (0.231) | **`STANDARD_GLYPH_VARIANT`** *(identical EVA `n`-outline)* |
| `@167;` | 3 | 0 | `[167]` box | `[167]` box | — | **`EXCLUDED_FONT_PLACEHOLDER`** *(needs Beinecke crop)* |
| *Anchor `@165;`* | 1 | 0 | `f` (0.94, Yes) | `f` (0.98, Yes) | `q` (0.208) | `STANDARD_GLYPH_VARIANT` *(EVA SVG; real pixel crop = `m` in R130)* |

**Summary of Arm 2 (`19` valid non-placeholder `@`-codes with `n >= 3`):**
- **`10 / 19` (`52.6%`)** are **`GENUINE_DISTINCT_SIGN`**, led by **100% (`4/4`) of the `f57v/f66r` dial-exclusive signs (`@169;, @170;, @171;, @172;`)**, independently validating R118 Arm 2's codex-key finding on fixed-orientation shape!
- **`2 / 19` (`10.5%`)** are **`FLOURISHED_HEAD_VARIANT`** (`@175;` tailed `ch`; `@152;` looped `d`).
- **`7 / 19` (`36.8%`)** are **`STANDARD_GLYPH_VARIANT`** (`@162;, @246;` bench gallows; `@140;` `y`; `@176;` `e/k`; `@192;/@206;/@243;` `n`), confirming that roughly half of the recurring EVA "weirdos" are indeed standard or flourished Voynich glyphs, while the other half (especially the `f57v/f66r` dial set) are genuinely distinct non-standard marks.
