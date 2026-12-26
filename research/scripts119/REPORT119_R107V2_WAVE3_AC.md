> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 119 — `R107_v2` Equal-Token Stratified Split + Wave-3 Proposals A, A2 & C

- **Date:** 2026-11-23
- **Script:** `scripts119/1191_r107v2_wave3_ac.py`
- **Results JSON:** `results119/r107v2_wave3_ac.json`
- **Preregistration:** `docs/ideas/PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.md` (Proposals A, A2, C) + Ledger Row 51 (`R107_v2` methodological repair)
- **Strict Scope:** Structural, distributional, and directional measurements only — zero decipherment claims, zero assigned meanings, zero translations.

---

## Executive Verdicts

| Track | Test / Proposal | Outcome | Headline Evidence |
|---|---|---|---|
| **Step 1 (`R107_v2` Repair)** | Equal-token stratified bifolium split + 30-split empirical `sd_half` | **SANITY GATE PASS (`14/14`)** | `FIT = 17,581`, `EVAL = 17,489` (`imbalance = 92`); `voynich_FIT` vs `voynich_EVAL` meets **`14/14` constraints**, **`26/26` metrics**, **`D = 0.983`** (repaired from R107's broken `3/14, D = 6.95` alternating split). |
| **Step 2 (Proposals A & A2)** | Faceted barcode simulators (`R2_barcode`, `R2_barcode_2dom`, `R2_barcode_pos_ctrl`) vs `R1_v2`, `R2_prose`, `R2_hom_prose`, `N2`, `shuffled` | **BARCODE CLEARS `C10+` & BEATS PROSE / SLOT-TABLE (`viable_3sd = False`)** | **`R2_barcode_2dom` reaches `D = 5.7941`** (`3/14`, `11/25`) and **`R2_barcode` reaches `D = 6.0901` (`4/14`, `11/25`)**, decisively beating `R2_hom_prose` (`D = 6.8287`), `R1_v2_slot_table` (`D = 7.0113`), `R2_prose_culpeper` (`D = 7.2053`), and `N2` (`D = 7.2857`), while clearing `C10+` (`wo_res1 = 0.0087 / 0.0127`, `nwce_pp = 0.9910 / 0.9848`). Neither reaches the `viable_3sd` (`<= 3 SD` across core 5) bar — `h2` (`3.01–3.08` vs `2.61`), `cpl` (`1.58–1.65` vs `1.20`), and `R_ls` (`0.35–0.36` vs `0.45`) remain open. |
| **Step 3 (Proposal C, Arm 1)** | Agglutinative & R→L world-typology controls (Quechua, Nahuatl, Turkish, Hungarian, Basque + Latin, Italian, Hebrew, Arabic) | **AGGLUTINATIVE LANGUAGES DO NOT RESCUE PLAIN NATURAL TEXT** | All 5 agglutinative languages sit at **`D = 8.0475–8.2413` (`0–2/14` constraints)** — worse than plain Italian (`D = 7.5099`) and Latin (`D = 7.9090`), and far behind `R2_barcode_2dom` (`D = 5.7941`). All fail `h2` (`2.87–3.74` vs `2.61`), `F1` (`0.000–0.384` vs `0.854`), word length (`5.07–8.14` vs `4.27`), `C1`, `C10`, and `C10+`. |
| **Step 4 (Proposal C, Arm 2)** | Full `L→R` vs `R→L` directional mirror battery (`forward`, `word_rev`, `line_rev`, `full_rev`) with L→R (`Latin`) and R→L (`Hebrew`, `Arabic`) positive controls | **NO `R→L` ADVANTAGE ON VOYNICH (`L→R` STRONGLY PREFERRED)** | Positive controls work cleanly with opposite signs on space-prediction `F1` (`full_rev - forward`): **`hebrew_biblical_RtoL` = `+0.3155`**, **`arabic_quran_RtoL` = `+0.1650`**, **`latin_bede_LtoR` = `-0.0520`**. **`voynich_EVAL` = `-0.3016`** (`0.8543 → 0.5527`) with `word_bigram_H` worsening `+0.03610` bits (`3.66814 → 3.70424`) and `nwce_pp` flat (`-0.0003`). |

---

## 1. Step 1: Repairing Round 107's Broken Sanity Gate (`R107_v2`)

Round 107's alternating bifolium split produced an unequal corpus split (`20,289` vs `14,781` tokens) and used a fragile calibration variance, causing real Voynich FIT vs real Voynich EVAL to fail its own sanity gate (`3/14` constraints, `D = 6.95`).

Round 119 replaces it with a **section × Currier-stratified equal-token bifolium split** (`FIT = 17,581` tokens, `EVAL = 17,489` tokens, `imbalance = 92`) and calibrates `sd_half` empirically across **30** matched equal-token bifolium splits (`max imbalance <= 92`).

- **Sanity gate (`voynich_FIT` vs `voynich_EVAL`):** **`14 / 14` constraints met (`C1, C2, C3a, C4, C5, C6, C7, C9, C10, C10+, R80/82, SPEC, R98, R106`)**, **`26 / 26` metrics within 3 SD**, **`D = 0.983`**, **`core_5_met = true`**, **`viable_3sd = true`**.
- **Voynich EVAL target profile:** `closure = 0.3988`, `F1 = 0.8543`, `h2 = 2.6139`, `wl = 4.2690`, `ttr = 0.4490`, `R_ls = 0.4520`, `mg_cov = 0.1629`, `mg_excl = 0.6977`, `nwce_pp = 0.9760`, `wo_res1 = 0.0176`, `wo_res2 = 0.0087`, `cpl = 1.1956`, `D_lang = 22.7014`, `alphagram_ratio_r114 = 1.1684`.

---

## 2. Step 2: Proposals A & A2 — Faceted Barcode vs Prose & Slot-Table Contest

All simulators were fitted strictly on `voynich_FIT` (`17,581` tokens) and evaluated against `voynich_EVAL` (`17,489` tokens) on the calibrated 14-constraint / 26-metric scorecard:

| Model / Control | Seeds | Constraints | Metrics | Mean `D` | `h2` | `F1` | `wl` | `ttr` | `nwce_pp` | `wo_res1` | `cpl` | `C10+` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`voynich_FIT` (Sanity Gate)** | 1 | **14 / 14** | **26 / 26** | **0.9830** | 2.5870 | 0.8580 | 4.2370 | 0.4249 | 0.9738 | 0.0238 | 1.1816 | PASS |
| `shuffled_voynich` (within-line word shuffle) | 6 | 4 / 14 | 14 / 26 | 5.4206 | 2.6872 | 0.8543 | 4.2690 | 0.4488 | 1.0002 | 0.0000 | 1.0276 | FAIL |
| **`R2_barcode_2dom` (Proposal A2: 2-domain barcode)** | 6 | 3 / 14 | **11 / 26** | **5.7941** | 3.0818 | 0.8617 | 4.0052 | 0.5097 | **0.9910** | **0.0087** | 1.5823 | **PASS** |
| **`R2_barcode` (Proposal A: faceted barcode)** | 6 | **4 / 14** | **11 / 26** | **6.0901** | 3.0133 | 0.8832 | 3.9572 | 0.5053 | **0.9848** | **0.0127** | 1.6511 | **PASS** |
| `R2_barcode_pos_ctrl` (slot-reordered positive control) | 4 | 3 / 14 | 10 / 26 | 6.2102 | 3.0730 | 0.8474 | 4.0691 | 0.5712 | 0.9981 | 0.0023 | 1.7595 | FAIL |
| `R2_hom_prose` (homophonic prose on line skeleton) | 4 | 4 / 14 | 10 / 26 | 6.8287 | 3.8123 | 0.6382 | 3.3916 | 0.3995 | 0.7283 | 0.3750 | 1.1524 | FAIL |
| `R1_v2_slot_table` (line-composed slot table) | 6 | 3 / 14 | 8 / 26 | 7.0113 | 3.3456 | 0.8194 | 4.4828 | 0.2594 | 0.8292 | 0.0489 | 2.5781 | FAIL |
| `R2_prose_culpeper` (running prose on line skeleton) | 6 | 2 / 14 | 8 / 26 | 7.2053 | 3.7955 | 0.6279 | 3.3407 | 0.3542 | 0.7217 | 0.3505 | 1.0043 | FAIL |
| `N2_cipher_negative` (substitution cipher negative) | 4 | 2 / 14 | 9 / 26 | 7.2857 | 3.5282 | 0.2350 | 6.0791 | 0.6105 | 0.9507 | 0.0245 | 1.1109 | PASS |

### Key Takeaways on Proposals A & A2
1. **Clear mechanism separation on `C10`/`C10+` and composite `D`:**
   - Both prose models (`R2_prose_culpeper`, `R2_hom_prose`) collapse badly on word-order smoothness (`nwce_pp = 0.7217–0.7283`, `wo_res1 = 0.3505–0.3750` vs Voynich `0.9760` / `0.0176`) and character entropy (`h2 = 3.7955–3.8123` vs `2.6139`).
   - Both faceted barcode models (`R2_barcode`, `R2_barcode_2dom`) eliminate the prose `C10+` failure (`wo_res1 = 0.0127` / `0.0087`, `wo_res2 = 0.0112` / `0.0090`), cut `h2` by `~0.75` bits (`3.0133` / `3.0818`), hit Voynich-level space prediction (`F1 = 0.8832` / `0.8617` vs `0.8543`), and cut overall profile distance `D` by **`1.03–1.41` units** below prose and **`0.92–1.22` units** below `R1_v2_slot_table`.
2. **Proposal A2 Domain-Separation & `C/I/G` Check (`R2_barcode_2dom` vs `R2_barcode`):**
   - `R2_barcode` (single domain) achieves `mean_herbal_ab_acc = 0.5106` (chance) with identical `C/I/G` proportions across A and B (`C: 0.717/0.718, I: 0.154/0.157, G: 0.129/0.126`).
   - `R2_barcode_2dom` (2-domain vocabulary split, shared chassis) achieves **`mean_herbal_ab_acc = 1.0000`** (matching Voynich EVAL's `1.0000`) and lowers `D` further (`6.0901 → 5.7941`), though its `C/I/G` split drifts slightly more between domains (`C: 0.681 vs 0.614, I: 0.227 vs 0.258, G: 0.093 vs 0.129`) than real Voynich EVAL (`C: 0.698 vs 0.710, I: 0.196 vs 0.185, G: 0.106 vs 0.105`).
3. **Why no simulator is `viable_3sd = True` yet:**
   - Even the best non-trivial simulator (`R2_barcode_2dom`, `D = 5.7941`) still leaves `h2` too high (`3.08` vs `2.61`, `z = +17.2`), `cpl` too high (`1.58` vs `1.20`, `z = +34.3`), `R_ls` too low (`0.36` vs `0.45`, `z = -16.7`), and `phi_ex` too low (`z = -19.6`). Closing the `2.61` `h2` gap while preserving `C10`, `R_ls`, and `cpl` remains the central open generative problem.

---

## 3. Step 3: Proposal C, Arm 1 — Agglutinative & R→L Typology Controls

Five agglutinative corpora (Quechua, Nahuatl, Turkish, Hungarian, Basque), two Indo-European references (Bede Latin, Dante Italian), and two Semitic R→L references (Biblical Hebrew, Quranic Arabic) were evaluated on the exact `R107_v2` 14-constraint / 26-metric scorecard plus Round 114's `alphagram_ratio`:

| Corpus | Typology | Constraints | Metrics | `D` | `h2` | `F1` | `wl` | `ttr` | `nwce_pp` | `wo_res1` | `alpha_ratio` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`voynich_EVAL`** | **Target** | **14 / 14** | **26 / 26** | **0.0000** | **2.6139** | **0.8543** | **4.2690** | **0.4490** | **0.9760** | **0.0176** | **1.1684** |
| `italian_dante` | Indo-European | 2 / 14 | 8 / 26 | **7.5099** | 3.3772 | 0.1914 | 3.9477 | 0.4332 | 0.9142 | 0.1015 | 1.0662 |
| `hebrew_biblical` | Semitic (R→L) | 2 / 14 | 7 / 26 | 7.8228 | 3.5983 | 0.0000 | 6.3087 | 0.4612 | 0.8446 | 0.0513 | 1.0099 |
| `latin_bede` | Indo-European | 2 / 14 | 8 / 26 | 7.9090 | 3.4724 | 0.2449 | 6.1313 | 0.5956 | 0.9493 | 0.0238 | 1.0307 |
| `hungarian_bible` | Agglutinative | 0 / 14 | 4 / 26 | 8.0475 | 3.7381 | 0.0000 | 5.0695 | 0.4114 | 0.8785 | 0.0844 | 1.0093 |
| `turkish_bible` | Agglutinative | 1 / 14 | 4 / 26 | 8.0581 | 3.6137 | 0.0005 | 6.1032 | 0.5373 | 0.8349 | 0.0546 | 1.0208 |
| `quechua_huallaga` | Agglutinative | 2 / 14 | 4 / 26 | 8.0971 | 3.0152 | 0.0000 | 8.1429 | 0.5599 | 0.8404 | 0.0927 | 1.0101 |
| `nahuatl_nt` | Agglutinative | 1 / 14 | 3 / 26 | 8.2193 | 2.8678 | 0.0736 | 6.6791 | 0.3124 | 0.8455 | 0.2227 | 1.0075 |
| `arabic_quran` | Semitic (R→L) | 2 / 14 | 5 / 26 | 8.2201 | 3.2205 | 0.1177 | 7.4797 | 0.5304 | 0.7872 | 0.1277 | 1.0087 |
| `basque_1571` | Agglutinative | 0 / 14 | 3 / 26 | 8.2413 | 3.3502 | 0.3838 | 6.1597 | 0.4657 | 0.8750 | 0.1289 | 1.0181 |

**Finding:** Agglutinative morphology lowers `h2` modestly in Nahuatl (`2.8678`) and Quechua (`3.0152`), **but at the direct cost of much longer words (`6.68–8.14` chars vs `4.27`), near-zero space predictability (`F1 = 0.000–0.384`), near-1.0 alphagram ratio (`1.008–1.021` vs Voynich `1.1684`), and broken `C1`/`C10`/`C10+`.** Plain agglutinative text does not move closer to Voynich than Latin or Italian.

---

## 4. Step 4: Proposal C, Arm 2 — Full `L→R` vs `R→L` Directional Mirror Battery

Each corpus was tested in four orientations: `forward`, `word_rev` (glyphs reversed within each word), `line_rev` (word order reversed within each line), and `full_rev` (both reversed — true right-to-left reading).

| Corpus | Direction | `h2` | `F1` (Space Pred) | `nwce_pp` | `wo_res1` | `kn4` (bits/w) | `word_bigram_H` | `Δ F1 (full−fwd)` | `Δ word_bi_H` | `Δ kn4` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`voynich_EVAL`** | `forward` | 2.6139 | **0.8543** | 0.9760 | 0.0176 | 12.18569 | **3.66814** | **−0.3016** | **+0.03610** | −0.02886 |
| `voynich_EVAL` | `word_rev` | 2.6821 | 0.5528 | 0.9761 | 0.0177 | 12.15687 | 3.68055 | | | |
| `voynich_EVAL` | `line_rev` | 2.6828 | 0.8543 | 0.9757 | 0.0181 | 12.18544 | 3.69339 | | | |
| `voynich_EVAL` | `full_rev` | 2.6153 | 0.5527 | 0.9757 | 0.0179 | 12.15683 | 3.70424 | | | |
| **`latin_bede` (L→R ctrl)** | `forward` | 3.4724 | **0.2449** | 0.9493 | 0.0238 | **17.47117** | **2.61814** | **−0.0520** | **+0.01095** | +0.02783 |
| `latin_bede` | `full_rev` | 3.4745 | 0.1929 | 0.9590 | 0.0234 | 17.49900 | 2.62909 | | | |
| **`hebrew_biblical` (R→L ctrl)** | `forward` | 3.5983 | 0.0000 | 0.8446 | 0.0513 | 16.78530 | 2.80663 | **+0.3155** | **−0.01084** | −0.00680 |
| `hebrew_biblical` | `full_rev` | 3.6008 | **0.3155** | 0.8718 | 0.0511 | **16.77850** | **2.79579** | | | |
| **`arabic_quran` (R→L ctrl)** | `forward` | 3.2205 | 0.1177 | 0.7872 | 0.1277 | 17.81297 | 2.51053 | **+0.1650** | +0.01043 | +0.00618 |
| `arabic_quran` | `full_rev` | 3.2252 | **0.2827** | 0.8242 | 0.1277 | 17.81915 | 2.52096 | | | |

**Finding:** The directional mirror positive controls succeed cleanly: reversing genuine R→L corpora (`hebrew_biblical`, `arabic_quran`) jumps space-prediction `F1` **up** by `+0.3155` and `+0.1650` respectively (and lowers Hebrew's word-bigram entropy and `kn4`), while reversing L→R Latin drops `F1` by `−0.0520` and worsens both `kn4` and `word_bigram_H`. On **`voynich_EVAL`**, reversing collapses space-prediction `F1` from **`0.8543` down to `0.5527` (`−0.3016`)**, worsens `word_bigram_H` (`+0.03610` bits), and flips line-wrap correlation `rho_wrap` from `−0.0568` to `+0.1307`. There is **no statistical R→L reading advantage on Voynich**; its strong word-final marker structure (`C2`) and word-transition asymmetry are decisively `L→R`.
