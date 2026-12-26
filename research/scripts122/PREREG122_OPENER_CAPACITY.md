# Preregistration — Round 122: How Many Bits Do Paragraph-Opener Gallows Carry? Capacity & Held-Out Link Test (`#375`)

- **Date:** 2026-11-24
- **Source proposal:** GitHub Issue `#375` (Review 3 Proposal 6, `review/REVIEW_80_94.md` Section 5; complements Round 93).
- **Strict scope:** Purely information-theoretic and statistical measurements on the Round-93 opener catalogue (`results93/catalogue.json`, `n = 714` labelled paragraphs, excluding `F == "unreadable"`) and Round-59 blind plant counts (`results59/counts.json`). Zero digit mappings, zero decipherment claims, zero assigned meanings.

## 1. Reliable Label Set (Strict `kappa.json` Gate)
Per `results93/kappa.json` (`n = 143` double-coded pairs), **ONLY** the 10 slots passing `gate == true` are used:
- **Core Categorical Shape Vector (`L_cat`, 7 discrete slots):** `F` ($\kappa = 0.888$), `LG` ($\kappa = 1.000$), `LP` ($\rho = 0.763$), `R` ($\kappa = 0.876$), `RE` ($\kappa = 0.781$), `RG` ($\kappa = 0.859$), `QTR` ($\kappa = 0.824$).
- **Extended Discrete Vector (`L_ext`, 9 discrete slots):** `L_cat` + integer reach spans `RS_w` ($\rho = 0.876$) and `RS_g` ($\rho = 0.900$).
- **Continuous Reach Length (`RL`, $\rho = 0.896$):** evaluated separately as a continuous ordinal predictor (and 4-quantile binned in a sensitivity check) so floating-point measurement precision never creates spurious discrete entropy.
- **Excluded (`gate == false`):** `LE, AT, BR, BW, PL, H8, QTL, QBR, QBL`.

## 2. Part 1 — Information Capacity (Entropy in Bits, No Digit Mapping)
For `L_cat`, `L_ext`, and `L_cat | F` (conditional on opener gallows form `F`):
1. **Empirical Shannon entropy** $H_{\text{emp}}(L)$ (bits) and **Miller-Madow bias-corrected entropy** $H_{\text{MM}}(L) = H_{\text{emp}} + \frac{K - 1}{2 N \ln 2}$ (where $K$ is observed distinct label vectors and $N$ is sample size), with 1,000-draw bifolium-cluster bootstrap 95% CIs.
2. **Noise-adjusted channel capacity estimate** $H_{\text{clean}}(L)$: subtracts the empirical inter-rater disagreement noise $H_{\text{noise}}$ calibrated from the `kappa.json` per-slot disagreement rates (and reports both raw $H_{\text{emp}}$ and noise-adjusted $H_{\text{clean}}$ transparently).
3. **Target Property Bit Requirements:** Compare $H(L)$ directly against the empirical Shannon entropy $H(Y)$ (bits needed to encode) of each candidate count/index property:
   - `n_words` (paragraph word count)
   - `n_lines` (paragraph line count)
   - `first_line_words` (words on first line)
   - `order` (running paragraph index `0..740`)
   - `par_on_page` (paragraph ordinal on page)
   - `folio_num` (folio number)
   - Herbal plant counts (`leaves`, `flowers`, `roots`, `stems`, from `results59/counts.json`, `n ≈ 119` herbal pages)
4. **Preregistered Capacity Thresholds (`#375`):**
   - **Number / count / year capacity:** $\ge 5.0$ clean bits per opener (or $\ge H(Y)$ for the target property).
   - **Small sign alphabet:** $< 3.0$ clean bits per opener (for `L_cat`, and $< 2.0$ conditional bits within opener form `F`).

## 3. Part 2 — Held-Out Monotone / Rank Link (No Digit Mapping)
Fit predictors strictly on **FIT** half and evaluate Spearman rank correlation $\rho$ (two-sided permutation $p$-value, 5,000 permutations, Holm-Bonferroni corrected across the 10 target properties) strictly on **EVAL** half:
- **Primary split:** Bifolium-blocked, section×Currier-balanced 50/50 split (`FIT` vs `EVAL` — keeping every bifolium intact so no leaf/bifolium leaks across halves, while balancing Quire T Stars `285` pars and Quire M Bio `90` pars evenly across both halves). Secondary check: reversed split (`EVAL → FIT`) and strict quire-level split.
- **Three model-free predictors (fitted on FIT only, scored on EVAL):**
  1. **Ordinal Visual Complexity (`complexity`):** a simple preregistered integer complexity score `LG + LP + (1 if R else 0) + RS_w + (1 if QTR != 'none' else 0)` (zero fitted parameters!).
  2. **Supervised Ridge / Ordinal Rank Score (`ridge_slots`):** ridge regression trained on FIT one-hot reliable slots (`L_cat` + `RS_w`, `RS_g`, `RL`) to predict `rank(Y)` (allows *any* monotonic mapping of reliable slots to numbers without guessing a digit codebook!).
  3. **Within-Form Analysis (`within_F`):** repeats BOTH (1) and (2) strictly **within** the 4 major opener forms (`p`, `f`, `t`, `k`, plus `bench`), controlling for `F` (which Round 91/102 showed is strongly tied to paragraph-first-line & section!).

## 4. Mandatory Controls & Gates (Piloted BEFORE Any Voynich Numbers)
Fixed seed `12201`, 30 realizations per control on the exact Voynich `(bifolium, section, F)` skeleton:
- **Positive Control P1 (`planted_codebook_count`):** Encodes `n_words` (and separately `n_lines`) into the **actual achievable Round-93 reliable label vectors** (monotone rank-to-codebook mapping, using ONLY label tuples observed in the Round-93 domain), then flips each slot independently with the **exact measured inter-rater error rate `1 - agreement` from `kappa.json`**!
  - *Gate:* Power (`EVAL` Spearman $p < 0.01$) `>= 0.80` on both `n_words` and `n_lines`!
- **Negative Control N1 (`fixed_6_sign_alphabet`):** Random draws from a fixed 6-sign alphabet (`log2(6) = 2.585` bits) with zero link to paragraph properties.
  - *Gate:* Capacity `< 3.0` bits in `30/30` runs AND `EVAL` false-positive rate (`p < 0.05`) `<= 0.10`!
- **Negative Control N2 (`shuffled_voynich_labels`):** Shuffles actual Voynich reliable label vectors across paragraphs within each section.
  - *Gate:* `EVAL` false-positive rate (`p < 0.05`) `<= 0.10` across all properties!

## 5. Verdict Rules
- **Number / Count Supported:** Controls pass AND clean capacity $\ge 5.0$ bits (or $\ge H(Y)$) AND at least one property shows a held-out link ($p_{\text{Holm}} < 0.01$) that survives **within opener form `F`** (not merely an `F`/section confound).
- **Small Sign Alphabet / Not a Count:** Controls pass AND clean `L_cat` capacity $< 3.0$ bits (or conditional $H(L_{\text{cat}} \mid F) < 2.0$ bits) AND **no** target property holds a within-form held-out link ($p_{\text{Holm}} \ge 0.05$).
