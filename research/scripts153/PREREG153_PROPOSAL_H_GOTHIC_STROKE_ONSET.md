> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 153 — Wave-3b Proposal H: 1407–1454 Dated Gothic Cursive Controls & Prefix/Minim-Normalized Stroke-Onset Benchmark

**Date:** 2026-11-24  
**Source:** `PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.docx` (Wave-3b Proposal H — final proposal `13 / 13` of Waves 3 & 4!)  
**Scope:** Strictly geometric, paleographic, and distributional measurements with preregistered blind controls and visual glyph-extraction verification. Zero decipherment claims, zero assigned meanings.

---

## Arm 1 — Prefix/Minim-Normalized Stroke-Onset Decomposition (`C / I / G` Bias Origin)

### Question
Raw Voynich token-weighted stroke-onset shares sit near **`68%` c-curve / `22%` i-stroke (minim) / `11%` gallows/vertical** vs. Latin/Italian **`35–45%` / `36–46%` / `19%`**. Does this massive c-curve onset excess arise from **repetitive prefixes/affixes (`qo-`, `o-`, `y-`, `-dy/-ey/-aiin`)** or from **`a` hiding a trailing minim (`a = c + \`, REPORT118 Arm 3)** — or is it intrinsic to **Voynich word stems**?

### Exact Decomposition Ladder (with `500`-replicate bifolium-block bootstrap 95% CIs)
On clean paragraph words (`data/eva_words.jsonl`, `34,956` tokens), benchmarked against `latin_bede`, `italian_dante`, and `CATMuS` 14th–15th c. diplomatic Latin & Italian shorthand:
1. **`RAW_EVA_CHAR` & `RAW_EVA_ATOMIC`:** Unmodified glyph-onset classification (`C` = c-curve onset `{c, e, o, a, d, s, g, y, r, ch, sh, q}`; `I` = minim/vertical-short onset `{i, n, m, l}`; `G` = tall gallows/ascender `{k, t, p, f, ckh, cth, cph, cfh}`).
2. **`NORM_A_AS_C_MINIM` (REPORT118 Arm 3):** Expand every `a` into `(c_curve, i_minim)` so `a`'s trailing vertical minim counts toward `I`.
3. **`STRIP_QO_PREFIX`:** Strip word-initial `qo-` (`92.2%` valid stem) before scoring onsets.
4. **`NORM_A_AND_STRIP_QO`:** Apply BOTH `a = c + \` AND `qo-` stripping simultaneously.
5. **`PURE_STEM_STRIP_AFFIXES`:** Strip front prefixes (`qo-, o-, y-, d-, s-` when residual stem `>= 2` chars) AND closing-hook suffixes (`-edy, -eey, -dy, -ey, -aiin, -ain, -in, -ol, -or, -al, -ar, -y, -m, -g` when residual stem `>= 1` char) — isolating pure **stem-core** stroke-onset shares!
6. **Stratifications:** Word-Initial vs Medial vs Word-Final; Currier A vs Currier B; Hands 1–5; Type-weighted vs Token-weighted.

### Blind Controls (Arm 1 — Run Before Voynich)
- **`PC-PREFIX-DRIVEN`:** Take `latin_bede` and prepend a `c`-onset prefix `co-` (or `qo-`) to `30%` of words -> stripping the prefix must restore baseline Latin `C`-share within `±1.5%` (reversing `>= 90%` of the added c-curve excess).
- **`PC-STEM-DRIVEN`:** Synthetic stream where stems themselves are `70%` c-curve + `15%` `qo-` prefix -> stripping `qo-` must shift `C`-share by `< 3%` (leaving stem `C > 65%`).

---

## Arm 2 — Expanded 1350–1454 Dated Gothic Cursive & Erbario Benchmark in `REPORT117 T3`

### Six Dated 1350–1454 Reference Manuscripts (Downloaded Directly via e-codices / Penn OPenn IIIF)
1. **Frauenfeld, Kantonsbibliothek Thurgau, `Y 12`** (`1407`, Nicolaus Bertrucius *Collectorium*)
2. **St. Gallen, Stiftsbibliothek, `Cod. Sang. 794`** (`1422`, Petrus Lombardus)
3. **St. Gallen, Stiftsbibliothek, `Cod. Sang. 625`** (`1454`, Hartlieb *Alexanderroman*)
4. **Basel, Universitätsbibliothek, `F IV 44`** (`14th/15th c.`)
5. **Zürich, Zentralbibliothek, `Ms. Rh. 15`** (`c. 1375`)
6. **Penn, `LJS 419`** (`c. 1400–1450`, Northern Italian *Erbario*)
*(Plus same-codex `f116v` extracted in R146, expanding R117's `N = 12` pre-1500 pool to **`N = 19` pre-1500 medieval hands**!)*

### Extraction, Visual Verification & Dual Measurements
1. Extract `30–50` clean single-letter/connected-stroke ink masks from each of the 6 dated manuscripts using adaptive background-removed ink segmentation (filtering out rulings, borders, paint, and multi-word blobs) and **visually inspect EVERY manuscript's extracted glyph contact sheet** (`results153/six_dated_hands_glyphs.png`) BEFORE scoring.
2. **T3a — Exact `REPORT117 T3` Locked `K = 6` MDL Stroke Economy (`mdl_stroke_economy`):** Re-evaluate Voynich Hands 1–5 + Unified v3 against the expanded **`N = 19` pre-1500 negative-control pool** and R117's `3` compositional positive controls (`bits_saved_per_glyph`, `top2_primitive_ink_coverage`, `segs_per_glyph`).
3. **T3b — Direct Ink-Skeleton Primitive Share (`c-curve` vs `minim` vs `other`):** Compute ink-skeleton curved-segment share (`c_curve_ink`) and straight-vertical-segment share (`minim_ink`) directly on skeletonized stroke segments of Voynich real-ink crops (`var/r130/crops_r130.pkl` + Font v3 Hands 1–5) vs the 6 dated 1350–1454 hands & `f116v`, testing directly whether Voynich ink skeletons sit inside the 1407–1422 Gothic cursive cluster!
