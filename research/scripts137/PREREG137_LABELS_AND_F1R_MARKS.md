> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 137: Cross-Section Label Reuse (Pharma ↔ Zodiac) & `f1r` Red V-Marks vs Pre-1450 Hudd/Rziha Marks (`#165`)

- **Issue**: `source issue #165` (Follow-up comments on the project owner's pharma-vs-zodiac label reuse lead `okeos` / `otory` / `okody`, and his `f1r` red V-marks vs Hudd 106 & pre-1450 `V/W/U/M` initial-letter marks in Hudd + Rziha; Round 26 already completed the `f1r` whole-book red-mark search and `data26/prior_research_by_page.json`)
- **Date**: 2026-11-24
- **Scope**: Purely distributional, lexical, and geometric measurements. **No decipherment claims and no assigned meanings.**
- **Blind rule**: All positive and negative controls (`scripts137/1371_controls_pilot.py`) are executed and verified (`all_controls_pass == True`) BEFORE computing any real Voynich scores (`scripts137/1372_run_voynich.py`).

---

## 1. Arm 1 — Cross-Section Label-Vocabulary Reuse (Primary: `pharmaceutical ↔ zodiac`)

- **Corpus**: All label loci (`locus_type[1] == "L"`, excluding single-character tokens in the primary multi-glyph pass, with an all-tokens sensitivity check) in `data/eva_words.jsonl` across all 5 major label-bearing sections:
  - `pharmaceutical` (`15` pages), `zodiac` (`12` pages), `cosmological` (`5` pages), `astronomical` (`5` pages), `biological` (`11` pages).
- **Metrics** (computed for all `10` section pairs, with `pharmaceutical ↔ zodiac` as the single primary preregistered pair and Holm correction across all `10` pairs):
  1. `shared_types`: `|V(A) ∩ V(B)|` (exact shared label word types).
  2. `jaccard`: `|V(A) ∩ V(B)| / |V(A) ∪ V(B)|`.
  3. `idf_overlap`: sum of `log((N_docs + 1) / (df_running(w) + 1))` over `w ∈ V(A) ∩ V(B)` (weights rare / label-specific shared words like `okeos`, `okody`, `otory` above generic high-frequency words).
  4. `label_only_shared`: count of shared types in `V(A) ∩ V(B)` that occur `<= 2` times in running paragraphs across the entire manuscript.
- **Two Preregistered Nulls (`N = 3,000` each)**:
  - **Null A (`NULL_MAIN_LEX_MATCHED`)**: Draw synthetic label token lists for each section from the global Voynich running-text vocabulary matching each real label's exact **word length** and **corpus frequency decile** (preserving exact within-section token count). Tests whether two label sections share MORE words than two independent length/frequency-matched Voynich samples.
  - **Null B (`NULL_LABEL_POOL_PERM`)**: Randomly permute label-page assignments (and separately, label tokens) across all 5 label-bearing sections, holding each section's label count fixed. Tests whether `pharmaceutical ↔ zodiac` is **specifically coupled** above (or below) the cross-section label baseline!
- **Case Table**: Report every shared `pharmaceutical ∩ zodiac` label word (including `okeos`, `otory`, `okody`), its section-by-section label counts, and its running-paragraph count.

---

## 2. Arm 2 — `f1r` Red V-Marks vs Pre-1450 Initial-Letter Marks (`V, W, U, M`) in Hudd & Rziha

- **Targets**: The two `f1r` red V-shaped marks (`A_top_V`, `B_low_V`) plus the two non-V `f1r` red marks (`C_s_mark`, `D_top_right` as within-page negative comparators), extracted directly from `0003-f1r.jpg` via `scripts24/paintlib24.py` using Round 26's exact bounding boxes.
- **Reference Corpora** (scored with Round 130's certified fixed-orientation `D_reg`):
  1. **Latin Capitals (`A..Z`, `26` letters, NotoSans-Regular)**: Test whether `A_top_V` and `B_low_V` rank `{V, U, W, M}` significantly closer than the other `22` letters (Mann-Whitney `AUC` + exact permutation `p`).
  2. **Pre-1450 Hudd Merchant Marks (`241` marks, `data31/merchant_marks/`)**: Test whether `A_top_V` and `B_low_V` are closer to the **`21` pre-1450 `V/W/U/M`-owner marks** (including `hudd.106`, William Draper 1381) than to the **`220` other pre-1450 Hudd marks** (Mann-Whitney `AUC` + permutation `p`), and report exact `D_reg` and rank of `hudd.106` plus the top-10 closest marks across all `241` pre-1450 and all `488` Hudd marks.
  3. **Pre-1450 Rziha Masons' Marks (`169` marks, `data32/masons_marks/`) & Full Rziha (`1,136`)**: Report nearest-neighbor `D_reg`, top-10 closest marks, and comparison against `22` Voynich Font v3 glyph masters (testing whether `A_top_V`/`B_low_V` sit closer to Latin `V/U`, Hudd/Rziha marks, or ordinary Voynich glyphs).

---

## 3. Blind Controls & Gates (Piloted Before Voynich)

| Control | Setup | Gate |
|---|---|---|
| **`PC-LABEL-REUSE`** | `30` seeds: plant `15` shared rare label types (~6% of pharma labels, calibrated MDE) into two disjoint synthetic sections (`n=250, 350`) drawn from real label vocabulary | Primary `idf_overlap` power `>= 0.90` at `p < 0.01` on `NULL_LABEL_POOL_PERM` (unweighted `shared_types` reported as secondary) |
| **`NC-LABEL-SHUF`** | `100` random shuffles of label-section assignments across the 5 sections | FPR at `alpha = 0.05` `<= 0.10` |
| **`PC-VW-SHAPE`** | Synthetic flared/thickened `V` & `U` glyph masks tested against Latin `A..Z` (`{V, U}` top-1 recovery + margin over best non-`{V, U}` letter) | Both rank `#1` in `{V, U}` with `d_reg < 0.15` and margin `>= 0.05` |
| **`NC-NONV-SHAPE`** | Non-V Latin letters (`O, S, E, L, R`) tested for `{V, U}` top-2 hit and `{V, U, W, M}` AUC enrichment | `0 / 5` false positives on both |
