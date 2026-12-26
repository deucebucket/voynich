> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 151 — Wave-4 Proposal M: Controversial Glyph-Identity (`a/o/y`, `ch/ee`, `ch/sh`, `ir/in`) & Remaining Rare `@`-Singleton Audit

**Date:** 2026-11-24  
**Source:** `PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.docx` (Wave-4 Proposal M)  
**Scope:** Strictly distributional, morphological, and fixed-orientation pixel-shape measurements reusing certified R140 (`common140.py`) and R130 (`common130.py` / `calib130.pkl`) instruments. Zero decipherment claims, zero assigned meanings.

---

## Arm 1 — Controversial Glyph-Identity Minimal-Pair PPMI & Positional Audit

### Target Pairs
1. **`a ↔ o`**, **`o ↔ y`**, **`a ↔ y`** (28.8% of all ZL transcription uncertainties)
2. **`ch ↔ ee`** (one of the longest-running EVA carving debates: bench vs double-`e`)
3. **`ch ↔ sh`** (plumed vs unplumed bench reference)
4. **`ir ↔ in`** (minim + final stroke confusion)
5. **Reference benchmarks:** `in ↔ iin` (R140 confirmed substitutable pair) and `k ↔ t` (gallows pair)

### Dual-Metric Separation (Allograph / Transcription Noise vs. Paradigm-Slot Contrast)
For each pair `(X, Y)` across `FULL`, `CURRIER_A`, and `CURRIER_B`:
1. **External Word-Context PPMI Substitutability** (`common140.build_ppmi_word_context` + `freq_matched_pair_null`, `2,000` perms, Holm-adjusted): mean PPMI cosine across all frequent minimal pairs (`freq >= 8` full, `>= 5` A/B) where replacing `X` with `Y` yields another attested word.
2. **Word-Internal Positional & Flanking Divergence** (`JSD_pos` across `[init, med, fin]`, `JSD_L` left-unit, `JSD_R` right-unit in bits): separates **true allograph / transcription variants** (`JSD_pos < 0.05` & `JSD_LR < 0.15` + high PPMI `z`) from **distinct orthographic signs sharing a morphological paradigm slot** (high PPMI `z` but large `JSD_pos / JSD_LR`) and **unrelated distinct signs** (low PPMI + large `JSD_pos / JSD_LR`).

### Blind Controls (Run Before Voynich)
- **`PC-ALLOGRAPH-SPLIT`:** Planted 50/50 random allograph split (`e -> {e1, e2}` and `a -> {a1, a2}`) on Bede Latin (`data15/corpora/latin_bede.json` or `data11` Latin PROIEL): must show BOTH high PPMI substitutability (`z >= +6.0, p <= 0.001`) AND near-zero internal divergence (`JSD_pos < 0.02`, `JSD_LR < 0.02`).
- **`PC-LATIN-MINPAIR`:** Real Latin inflection/orthographic minimal pairs (`us ↔ um` / `a ↔ e` in Latin PROIEL): must show `z >= +4.0, p <= 0.005` while showing genuine positional/flanking difference (`JSD_LR > 0.05`), demonstrating that our dual metric cleanly separates allographs from paradigm-slot pairs!
- **`NC-RANDOM-PAIRS`:** `20` random frequency-matched unrelated word-pair sets in Latin: `<= 2/20` false positives at `p < 0.05`.

---

## Arm 2 — Remaining Rare `@`-Singleton Visual (`D_reg` / `D_head`) & Context Audit

### Target Inventory
All **`20`** rare `@`-codes with `>= 3` occurrences in `data/eva_words.jsonl` (`@133;`, `@132;`, `@172;`, `@175;`, `@196;`, `@169;`, `@170;`, `@171;`, `@192;`, `@246;`, `@140;`, `@162;`, `@191;`, `@206;`, `@152;`, `@138;`, `@243;`, `@176;`, `@167;`, `@204;`), plus `@165;` as a certified positive check (`m` in R130).

### Certified R130 Pipeline (`bank130.pkl` + `calib130.pkl`, 7/7 Blind Gates Certified)
For each `@`-code's traced master (`results30/v2/glyphs/atNNN.svg`):
1. Score fixed-orientation **`D_reg`** (full glyph) and **`D_head`** (top 70% head, isolating flourished/tailed variants!) against all `22` standard EVA classes (`50` real clean crops each) and against read-only Font v3 masters.
2. Compute manuscript positional profile (`n_total`, `init/med/fin` shares, `f57v/f66r` dial-key count, dominant section/hand/Currier, top words).
3. Classify strictly by pre-specified rules:
   - **`STANDARD_GLYPH_VARIANT`**: `inside_reg == True` (within calibrated 95th-percentile intra-class radius of its nearest standard EVA class).
   - **`FLOURISHED_HEAD_VARIANT`**: `inside_reg == False` BUT `inside_head == True` (standard glyph head + non-standard tail/flourish).
   - **`GENUINE_DISTINCT_SIGN`**: outside BOTH `D_reg` AND `D_head` across all 22 standard classes.
4. Visually inspect all 20 rare `@`-codes paired with their nearest standard glyph in `results151/proposal_m_rare_at_singletons.png`.
