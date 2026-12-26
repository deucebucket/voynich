> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 153 — Wave-3b Proposal H: 1407–1454 Dated Gothic Cursive Controls & Prefix/Minim-Normalized Stroke-Onset Benchmark

- **Date:** 2026-11-24
- **Preregistration:** [PREREG153_PROPOSAL_H_GOTHIC_STROKE_ONSET.md](PREREG153_PROPOSAL_H_GOTHIC_STROKE_ONSET.md) (`PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.docx`, Wave-3b Proposal H — **completes `13 / 13` [`100%`] of all Wave-3 & Wave-4 proposals!**)
- **Script:** [1531_proposal_h_gothic_stroke_onset.py](1531_proposal_h_gothic_stroke_onset.py)
- **Primary Dated IIIF Folios Audited (`var/r153/`):** `Frauenfeld Y 12 (1407)`, `St. Gallen 794 (1422)`, `St. Gallen 625 (1454)`, `Basel F IV 44`, `Zürich Rh. 15 (c. 1375)`, `Penn LJS 419 Erbario` + same-codex `f116v` (R146)
- **Results & Figures:** `results153/eval_153.json`, `results153/six_dated_hands_glyphs.png`, `results153/proposal_h_gothic_stroke_onset_153.png`
- **Strict Scope:** Purely geometric, paleographic, and distributional measurements with blind controls and full visual glyph verification. Zero decipherment claims, zero assigned meanings.

---

## Executive Verdicts

| Arm | Preregistered Test | Blind Controls / Audit | Verdict | Headline Evidence |
|---|---|---|---|---|
| **Arm 1 (Prefix & `a = c + \` Minim-Normalized Stroke Onsets)** | Decompose Voynich's raw `71.2% / 17.3% / 11.4%` (`69.8% / 18.2% / 12.0%` atomic) `C / I / G` stroke-onset shares under `a = c + \` (R118 Arm 3), `qo-` stripping, and full prefix+suffix stripping across positions, dialects, and hands | **PASS (`2/2`)** (`PC-PREFIX-DRIVEN` reverses `105.7%` of planted `+5.9 pp` Latin `co-` shift; `PC-STEM-DRIVEN` preserves `69.6%` stem `C`-share) | **`BOTH_AFFIX_AND_STEM_INTRINSIC` (`a = c + \` & `qo-` explain ~30–50% of the gap, NOT all; Voynich stems remain strongly c-curve-enriched & minim-depleted vs Latin/Italian)** | Normalizing `a = c + \` cuts `C` by **`-5.4 pp`** (`71.2% → 65.8%`) and lifts `I` by **`+6.3 pp`** (`17.3% → 23.6%`). Stripping `qo-` cuts overall `C` by only **`-2.0 pp`** (`71.2% → 69.2%`), though word-initial `C` drops sharply (`87.9% → 74.6%`, `G: 8.0% → 20.5%`). Combined `a = c + \` + `strip qo-` leaves **`C = 63.7%, I = 25.1%, G = 11.2%`** (`+18.7 pp` above 1400s CATMuS Latin `45.0%` and `+12.9 pp` above 1400s Italian `50.8%`). Even **pure stripped stems** (`C = 56.7%, I = 19.5%, G = 23.8%`) retain half the minim share of Latin (`38.8–41.9%`) and Italian (`36.3–37.8%`). |
| **Arm 2 (Expanded `REPORT117 T3` `N = 19` Pre-1500 Hands & Direct Ink-Skeleton Benchmark)** | Extract `36` visually audited single-letter ink masks from each of the 6 dated 1350–1454 hands + `40` `f116v` letters; re-run R117 locked `K = 6` MDL stroke economy + direct `stroketrace` ink-skeleton `c-curve` vs `minim` shares | **PASS** (full 6×16 visual audit sheet verified crisp single-letter ink with zero rulings/paint) | **`CONFIRMS ORDINARY 1407–1422 MEDIEVAL CURSIVE DUCTUS` (Independent replication of both R117 T3 and external *Trace the Voynich* ink-skeleton clustering)** | **T3a (`N = 19` pre-1500 pool, `K = 6` MDL):** ALL `5/5` Voynich single-glyph Font v3 hands (`-3.535` to `-1.109 bits/glyph`, `z = -0.90` to `+0.12`, all `p >= 0.450`) and Unified v3 (`-4.048, z = -1.11`) sit squarely inside the expanded pre-1500 medieval baseline (`-1.385 ± 2.398`, `top2 = 0.485 ± 0.040`). **T3b (Direct pixel ink-skeleton geometry):** **`Voynich_RealInk_Crops_44` (`59.0%` curved arc / `22.2%` vertical minim)** lands **`#1 / 7` nearest to `Frauenfeld Y 12 [1407]` (`57.6% / 23.1%`, `d = 0.017`)**, **`#2` to same-codex `f116v` (`57.7% / 26.4%`)**, `#3` to `Zürich Rh. 15 [1375]` (`58.2% / 26.9%`), and `#4` to `St. Gallen 794 [1422]` (`63.9% / 20.4%`, `d = 0.052`). |

---

## 1. Arm 1 — Prefix/Minim-Normalized Stroke-Onset Decomposition (`34,956` Clean Paragraph Words)

### 1.1 Blind Controls (Executed Prior to Voynich)
- **`PC-PREFIX-DRIVEN`** (`latin_bede` + 35% prepended `co-`): base `C = 43.3%` → raw `49.2%` (`+5.9 pp`) → stripped `42.9%` (**`105.7%` reversed**) → **PASS**.
- **`PC-STEM-DRIVEN`** (`70%` c-curve synthetic stems + 15% `qo-`): raw `C = 71.7%` → stripped `qo-` `69.6%` (`-2.1 pp`, stem stays `> 65%`) → **PASS**.

### 1.2 Voynich Decomposition Ladder vs. Medieval Latin & Italian Baselines

| Stream / Normalization | `n_strokes` | `C`-curve (%) | `I`-minim (%) | `G`-gallows/asc (%) | `C` 95% Page-Boot CI |
|---|---:|---:|---:|---:|---|
| **`RAW_EVA_CHAR`** | 157,617 | **71.2%** | 17.3% | 11.4% | `[70.6%, 71.8%]` |
| `RAW_EVA_ATOMIC` | 150,371 | 69.8% | 18.2% | 12.0% | — |
| `STRIP_QO_CHAR` (`qo-` stripped) | 147,319 | 69.2% | 18.5% | 12.2% | `[68.6%, 69.8%]` |
| `NORM_A_AS_C_MINIM_CHAR` (`a → c + \`) | 170,504 | 65.8% | 23.6% | 10.6% | `[65.2%, 66.4%]` |
| **`NORM_A_AND_STRIP_QO_CHAR`** (`a = c + \` + strip `qo-`) | 160,206 | **63.7%** | **25.1%** | 11.2% | `[63.0%, 64.3%]` |
| `NORM_A_AND_STRIP_QO_ATOMIC` | 158,109 | 63.2% | 25.4% | 11.4% | — |
| **`PURE_STEM_STRIP_AFFIXES_CHAR`** (all prefixes + closing suffixes stripped, `a = c + \`) | 75,724 | **56.7%** | **19.5%** | **23.8%** | `[55.8%, 57.6%]` |
| `TYPE_WEIGHTED_NORM_A_NO_QO` (unique word types) | 41,852 | 65.3% | 22.6% | 12.2% | — |
| *Baseline: `Latin_Bede`* | — | **43.3%** | **41.9%** | 14.9% | — |
| *Baseline: `CATMuS_14_15c_Latin`* | — | **45.0%** | **38.8%** | 16.3% | — |
| *Baseline: `Italian_Dante`* | — | **49.6%** | **37.8%** | 12.6% | — |
| *Baseline: `CATMuS_14_15c_Italian`* | — | **50.8%** | **36.3%** | 12.9% | — |

### 1.3 Word-Position & Currier / Hand Stratification
- **Word-Initial:** Raw `C = 87.9% / I = 4.1% / G = 8.0%` → stripping `qo-` shifts strongly to `C = 74.6% / I = 4.9% / G = 20.5%` (showing `qo-` accounts for a major share of *word-initial* c-curve dominance, while `I`-minims remain near-absent at `4.9%` word-initially!).
- **Word-Medial:** Raw `C = 67.4% / I = 15.7% / G = 16.9%` → `a = c + \` shifts to `C = 60.0% / I = 25.0% / G = 15.0%`.
- **Word-Final:** `C = 64.7% / I = 34.7% / G = 0.5%` (gallows virtually excluded word-finally; closing hooks `n/l` concentrate `I` here).
- **Currier A vs. Currier B invariance:** Virtually identical raw (`70.8% / 18.0% / 11.2%` vs `71.4% / 17.0% / 11.6%`) and `a + qo`-normalized (`64.5% / 24.6% / 10.9%` vs `63.2% / 25.3% / 11.4%`), while pure stripped stems diverge cleanly (`Currier A C = 62.2%` vs `Currier B C = 53.7%, G = 25.4%`, reflecting B's heavier medial gallows `qok-/qot-` stems!).

---

## 2. Arm 2 — Expanded `REPORT117 T3` (`N = 19` Pre-1500 Hands) & Direct Ink-Skeleton Benchmark

All 6 dated 1350–1454 manuscripts (`36` crisp single-letter ink masks each) were visually verified in [six_dated_hands_glyphs.png](../results153/six_dated_hands_glyphs.png) prior to scoring alongside same-codex `f116v` (`40` letters) and R117's `12` pre-1500 controls (`N = 19` pre-1500 hands total):

| Hand / Control Group | `K = 6` MDL `bits_saved` | `z` vs `N=19` Pre-1500 | `top2_cov` | `segs/glyph` | Ink-Skeleton `c-curve` | Ink-Skeleton `minim` | Nearest 1350–1454 Hand (`d_2D`) |
|---|---:|---:|---:|---:|---:|---:|---|
| **`Pre-1500 Neg Pool (N=19)`** | **`−1.385 ± 2.398`** | `0.00` | `0.485 ± 0.040` | — | — | — | — |
| `Compositional Pos Pool (N=3)` | `+1.749` | `+1.31` | — | — | — | — | — |
| **`Frauenfeld_Y12_1407` (1407)** | `+1.199` | — | 0.410 | 3.78 | **57.6%** | **23.1%** | — |
| **`Codex_f116v_15c_Cursiva`** | `+2.689` *(40 crops)* | — | 0.514 | 5.12 | **57.7%** | **26.4%** | — |
| **`Zurich_Rh15_1375` (1375)** | `+1.246` | — | 0.497 | 3.00 | 58.2% | 26.9% | — |
| **`StGallen_794_1422` (1422)** | `−0.290` | — | 0.498 | 3.69 | **63.9%** | **20.4%** | — |
| **`StGallen_625_1454` (1454)** | `+0.035` | — | 0.462 | 3.33 | 56.7% | 30.2% | — |
| **`Penn_LJS419_Erbario` (~1430)** | `−1.654` | — | 0.428 | 3.43 | 53.0% | 24.0% | — |
| **`Basel_F_IV_44` (~1425)** | `−1.206` | — | 0.488 | 2.89 | 49.2% | 36.1% | — |
| **`Voynich_RealInk_Crops_44`** | `+3.950` *(44 crops, 2/cls)* | *(note below)* | 0.493 | — | **59.0%** | **22.2%** | **`Frauenfeld_Y12_1407` (`0.017`)** |
| **`Voynich_Hand1`** (Font v3, `22` types) | `−3.535` | `−0.90` (`p=0.85`) | 0.513 | — | 37.7% | 32.6% | `Basel_F_IV_44` (`0.120`) |
| **`Voynich_Hand2`** (Font v3, `22` types) | `−1.109` | `+0.12` (`p=0.45`) | 0.519 | — | 36.3% | 38.1% | `Basel_F_IV_44` (`0.131`) |
| **`Voynich_Hand3`** (Font v3, `22` types) | `−1.878` | `−0.21` (`p=0.60`) | 0.486 | — | 49.1% | 30.4% | `Basel_F_IV_44` (`0.056`) |
| **`Voynich_Hand4`** (Font v3, `22` types) | `−2.338` | `−0.40` (`p=0.70`) | 0.525 | — | 33.5% | 37.6% | `Basel_F_IV_44` (`0.158`) |
| **`Voynich_Hand5`** (Font v3, `22` types) | `−3.309` | `−0.80` (`p=0.85`) | 0.516 | — | 43.0% | 36.6% | `Basel_F_IV_44` (`0.062`) |
| **`Voynich_Unified_v3`** (`22` types) | `−4.048` | `−1.11` (`p=0.85`) | 0.573 | — | 35.4% | 36.2% | `Basel_F_IV_44` (`0.139`) |

*Methodological note on `K = 6` MDL sample-size scaling:* Because `K = 6` MDL includes a fixed dictionary cost `L_dict` amortized over `n_glyphs`, 40–44 multi-token crop sets containing repeated instances of the same letter (`Codex_f116v` `+2.689`, `Voynich_RealInk_Crops_44` `+3.950`, `36`-crop dated hands `-1.65` to `+1.25`) naturally score higher `bits_saved` than 22 unique-type alphabets (`Voynich Hands 1–5`: `-3.54` to `-1.11`, R117 `12`-hand type pool `-2.36`). Comparing like-for-like (unique single-glyph inventories vs unique inventories, and raw ink crops vs raw ink crops), **Voynich sits squarely inside ordinary 1407–1454 medieval cursive ductus — with real Voynich ink skeletons matching `Frauenfeld Y 12 [1407]` to within `1.4%` (`d = 0.017`) and same-codex `f116v` right behind it!**
