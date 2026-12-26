> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 152 — Wave-4 Proposal I: Real 1400s Medieval Scribal Shorthand / Cappelli Medical & Treatise Benchmark

**Date:** 2026-11-24  
**Source:** `PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.docx` (Wave-4 Proposal I) & `hypotheses/convergence.md` (closing the open gap *"real medieval scribal abbreviation remains untested"*)  
**Primary Data Source:** Authentic, strictly graphematic, unexpanded diplomatic manuscript transcriptions from **`CATMuS/medieval`** (66 real 14th–15th century Latin & Italian manuscripts, `23,525` diplomatic lines, up to **`70.6%`** of words carrying genuine MUFI/Cappelli scribal abbreviation marks — including real medical manuscripts *Philadelphia College of Physicians 10a 135* [C14, `57.4%` abbreviated] and *Paris BIU Santé Médecine 5119* [C15, `43.1%` abbreviated]).  
**Strict Scope:** Strictly distributional, morphological, and information-theoretic measurements on real diplomatic medieval shorthand. Zero decipherment claims, zero assigned meanings.

---

## 1. Corpora & Tokenizations
All corpora are laid onto the exact `voynich_EVAL` line skeleton (`17,489` tokens for `R107_v2`; up to `30,000` tokens for R144/R145/R148):
1. **`CATMUS_LAT_HEAVY_ATOMIC`:** 14th–15th c. Latin Treatises & Medical MSS with `>= 43%` abbreviated words (Sorbonne, Mazarine 915, Philadelphia College of Physicians 10a 135, Paris BIU Santé Médecine 5119, BnF lat 7720, BnF lat 15168, Vat. Pal. lat. 373, Laur. Plut. 5, etc.; `~35k` words). Base+combining abbreviation diacritics (e.g. `p̃`, `q̃`, `ẽ`, `ã`) are fused as atomic scribal signs alongside standalone MUFI/Cappelli signs (`ꝑ`, `ꝓ`, `ꝗ`, `ꝯ`, `ꝝ`, `ꝰ`, `⁊`).
2. **`CATMUS_LAT_HEAVY_SEPMARK`:** Exact same heavily abbreviated Latin corpus with NFD combining abbreviation marks kept as separate trailing symbols (matching EVA-style decomposed carving).
3. **`CATMUS_LAT_DOCS_ATOMIC`:** 14th–15th c. Latin Documents of Practice / registers / charters (BL Nero E VI, Oxford Christ Church, Edinburgh Adv., Paris AN LL 110/108A/108B/106B; `~25k` words, `38%–59%` abbreviated).
4. **`CATMUS_ITA_DIPLOMATIC`:** 14th–15th c. diplomatic Italian manuscripts (`~30k` words, preserving authentic Italian scribal abbreviations).
5. **`CATMUS_LAT_MEDICAL_ONLY`:** Pure medical subset (*Philadelphia College of Physicians 10a 135* + *Paris BIU Santé Médecine 5119*, `3,553` words; scored on sample-size-robust metrics `h1, h2, h1-h2, wl, F1, U2+S3 OFC, order_dag, slot_rigidity`).

---

## 2. Blind Controls (Run Before Reading Verdicts)
1. **`CTRL_LAT_PLAIN` (`latin_bede`) & `CTRL_ITA_PLAIN` (`italian_dante`):** Unabbreviated baselines on the identical evaluator.
2. **`PC_ABBR_SENSITIVITY`:** Compare `CATMUS_LAT_HEAVY_SEPMARK` / `ATOMIC` against its own diacritic-stripped copy (`CATMUS_LAT_STRIPPED`) to verify our instruments sensitively detect the real effect of authentic Cappelli/MUFI marks (word length, `h1`, `h2`, `F1`, `U2+S3`).
3. **`NC_SHUFFLED_CATMUS`:** Within-line word shuffle of `CATMUS_LAT_HEAVY_ATOMIC` (`30` seeds on R145 `U1+S1` & R148 `K=25`) — must read null (`U1+S1 dH ≈ 0`, `K=25 dH2 ≈ 0`, `cpl ≈ 1.0`).

---

## 3. Certified Multi-Battery Evaluation & Pre-Specified Gate
Every corpus is evaluated on:
1. **R119 `R107_v2`** (`14` constraints / `26` metrics / composite `D`, using R119's exact `14/14` sanity-gated `sd_half`).
2. **R144 (Composite-Sign & 3-Slot Context):** `h1`, `h2`, `h1 - h2`, `order_dag`, `slot_rigidity`, `edge_nmi`, `gain_init / gain_med / gain_final`, `slot_balance`.
3. **R145 (Sentence Frames):** `U1+S1 (dH, OFC)`, `U2+S3 (dH, OFC)`, `U2+S1 WP_null`.
4. **R148 (Proposal K):** `K = 25` word-cluster `dH2, dH3, ARI`.

**Pre-Specified Pass/Falsification Gate (Proposal I):**
- **`SHORTHAND_MOVES_INTO_SURVIVING_REGION`:** Any authentic medieval shorthand corpus simultaneously achieves `h2 <= 2.95`, `h1 - h2 >= 1.00`, `U2+S3 OFC > 0.906`, `U1+S1 dH <= 0.060`, `F1 >= 0.60`, and `R107_v2 D < 6.50`.
- **`SHORTHAND_FALSIFIED_AS_DIRECT_VOYNICH_MODEL`:** Authentic 14th–15th c. heavily abbreviated Latin/Italian shorthand fails the joint gate (e.g., `h2` remains high `> 3.1`, `F1` remains low `< 0.50`, `slot_balance` stays suffix-dominated `< 0.35`, `U1+S1` remains prose-like or `C10+` fails, and `R107_v2 D >= 7.0`), closing the open "untested real medieval scribal abbreviation" caveat in `convergence.md`.
