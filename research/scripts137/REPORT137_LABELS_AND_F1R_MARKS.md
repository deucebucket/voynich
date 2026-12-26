> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Report 137: Cross-Section Label Reuse (`pharmaceutical ↔ zodiac`) & `f1r` Red V-Marks vs Pre-1450 Hudd/Rziha Marks (`#165`)

- **Issue**: `source issue #165` (Follow-up quantitative tests completing `#165` alongside Round 26's `data26/prior_research_by_page.json` and `results26/f1r_red_marks.json`)
- **Preregistration**: [`PREREG137_LABELS_AND_F1R_MARKS.md`](PREREG137_LABELS_AND_F1R_MARKS.md)
- **Scripts**: [`common137.py`](common137.py), [`1371_controls_pilot.py`](1371_controls_pilot.py), [`1372_run_voynich.py`](1372_run_voynich.py)
- **Results**: [`results137/controls_pilot137.json`](../results137/controls_pilot137.json), [`results137/labels_and_f1r_marks137.json`](../results137/labels_and_f1r_marks137.json)
- **Scope**: Purely distributional, lexical, and geometric measurements. **No decipherment claims and no assigned meanings.**

---

## Executive Verdict

All **`4 / 4`** blind positive and negative controls passed BEFORE any real Voynich score was computed (`PC-LABEL-REUSE`: `100%` power on primary `idf_overlap` at `p < 0.01`; `NC-LABEL-SHUF`: `FPR = 0.08 / 0.07`; `PC-VW-SHAPE`: synthetic flared `V` and `U` both rank `#1` on `{V, U}` at `d_reg = 0.109 / 0.107` with `0.095–0.159` margin; `NC-NONV-SHAPE`: `0 / 5` false positives on `O, S, E, L, R`).

1. **Arm 1 — Cross-Section Label-Vocabulary Reuse (`AT_BASELINE / NOT_SPECIFICALLY_COUPLED`)**:
   - `pharmaceutical` (`233` multi-glyph label types across `15` pages) and `zodiac` (`282` types across `12` pages) share **`27` label types** (`idf = 69.32`, `4` with running-text count `<= 2`: `arom`, `otalam`, `okeeos`, `otear`, plus the project owner's `okeos` `run=4` and `okody` `run=5`).
   - Against **length- and corpus-frequency-matched draws from Voynich running text (`NULL_MAIN_LEX_MATCHED`)**, that overlap sits squarely within chance (`shared = 27` vs `21.63 ± 3.76`, `z = +1.43, p_holm = 0.634`; `idf = 69.32` vs `53.58 ± 12.52`, `z = +1.26, p_holm = 0.680`).
   - Against **the pooled 5-section label vocabulary (`NULL_LABEL_POOL_PERM`)**, `pharmaceutical ↔ zodiac` is actually slightly **below** the average cross-section sharing rate (token-perm `idf z = -1.24, p_holm = 1.000`, `shared z = -2.20`; page-perm `idf z = -0.58, p_holm = 1.000`).
   - Across **all `10` pairs** of the `5` label-bearing sections (`pharmaceutical, zodiac, cosmological, astronomical, biological`), **`0 / 10`** survive Holm correction under any of the three nulls (`zodiac | cosmological` is highest at `28` shared, `pg_idf z = +2.58, p_holm = 0.160`).
   - **Takeaway**: `okeos` and `okody` are genuine shared `pharma ↔ zodiac` label words, but the *rate* of sharing reflects the manuscript's common `o-/ok-/ot-` label register rather than a special pharmaceutical-to-zodiac lexicon link.

2. **Arm 2 — `f1r` Red V-Marks vs Latin `A..Z`, Pre-1450 Hudd Merchant Marks (`241`), and Pre-1450 Rziha Masons' Marks (`169`) (`GENERIC_SIMPLE_V_FAMILY / NOT_HUDD_VWUM_OWNER_SPECIFIC`)**:
   - **Latin `A..Z` geometry**: `B_low_V` strongly matches plain **Latin capital `V`** as its **`#1 / 26` nearest letter** (`d_reg = 0.2874`, margin `+0.092` over `#2 = Y`, `VWUM AUC = 0.920, p = 0.0030`). `A_top_V` (flared wide arms + base stroke) ranks `#1 = Y (0.3975)`, `#2 = V (0.4378)`, `#3 = X (0.4588)` (`VWUM AUC = 0.716, p = 0.096`). Within-page non-V comparators (`C_s_mark`, `D_top_right`) confirm clean specificity (`VWUM AUC = 0.443 / 0.375, p = 0.658 / 0.803`).
   - **Pre-1450 Hudd Merchant Marks (`241`; `21` `V/W/U/M`-owner vs `220` other) & `hudd.106` (1381)**:
     - The project owner's cited visual match **`A_top_V ↔ hudd.106` (1381)** is genuinely close on RGBA ink geometry: **rank `#6 / 241`** pre-1450 Hudd marks (**`#13 / 488`** overall, `d_reg = 0.3688`, top `2.5%`).
     - However, **`hudd.106` is neither unique nor specific to `V/W/U/M` initial-letter owners**: `5` pre-1450 Hudd marks by *non*-`V/W/U/M` owners (`hudd.144` Edward Pounset 1392 `0.325`, `hudd.54` 1345 `0.350`, `hudd.79` Aqvila Tome 1364 `0.351`, `hudd.137` John Inhyne 1392 `0.363`, `hudd.142` 1392 `0.368`) score closer to `A_top_V`; pre-1450 `V/W/U/M`-owner marks show **zero enrichment** (`A_top_V AUC = 0.551, p = 0.224`; `B_low_V AUC = 0.495, p = 0.538`); and `B_low_V` places `hudd.106` near the bottom (`rank 198 / 241`, `d_reg = 0.573`).
   - **Pre-1450 Rziha Masons' Marks (`169`; `1,136` total)**: Both `A_top_V` (`d_reg = 0.2986`) and `B_low_V` (`d_reg = 0.2423`) independently pick the **exact same simple V-shaped mason's mark** (`rziha.t64.07`, Buckelquaderthürme, Pottendorf) as their **`#1 / 169`** closest pre-1450 Rziha mark — closer than any Hudd mark (`0.325 / 0.337`) or Voynich Font v3 glyph (`0.418 / 0.359`).
   - **Takeaway**: Geometrically, the `f1r` red V-marks behave like simple medieval V/forked-V rubrication, topic, or masonry/initial strokes rather than complex merchant-mark monograms specific to `V/W/U/M` owners.

---

## 1. Blind Controls Pilot (`scripts137/1371_controls_pilot.py`)

| Control | Setup | Observed | Gate | Status |
|---|---|---|---|---|
| **`PC-LABEL-REUSE`** | `30` seeds planting `15` rare shared labels (~6% of pharma) into synthetic `250 × 350` label sections | `idf_overlap` power `= 1.000` (`30/30` at `p < 0.01`; unweighted `shared = 0.633`) | Primary `idf_overlap` power `>= 0.90` | **PASS** |
| **`NC-LABEL-SHUF`** | `100` random splits of real label tokens across sections | `FPR_shared = 0.080`, `FPR_idf = 0.070` | `FPR <= 0.10` | **PASS** |
| **`PC-VW-SHAPE`** | Synthetic flared `V` and `U` masks vs Latin `A..Z` | Flared `V`: `#1 = V (0.109)`, margin `+0.159`; Flared `U`: `#1 = U (0.107)`, margin `+0.095` | Both `#1 ∈ {V, U}`, `d < 0.15`, margin `>= 0.05` | **PASS** |
| **`NC-NONV-SHAPE`** | Dilated `O, S, E, L, R` vs Latin `A..Z` | `0 / 5` hit `{V, U}` in top-2 or `VWUM p < 0.05` (each recovers itself `#1`) | `0 / 5` false positives | **PASS** |

---

## 2. Arm 1: Cross-Section Label Reuse Across All `10` Section Pairs

| Section Pair | Shared Types (`rare <= 2`) | `IDF` Overlap | `NULL_MAIN_LEX` (`z`, `p_holm`) | `NULL_LABEL_TOK` (`z`, `p_holm`) | `NULL_LABEL_PAGE` (`z`, `p_holm`) |
|---|---:|---:|---:|---:|---:|
| **`pharmaceutical \| zodiac`** *(primary)* | **`27` (`4`)** | **`69.32`** | **`+1.26` (`0.680`)** | **`-1.24` (`1.000`)** | **`-0.58` (`1.000`)** |
| `zodiac \| cosmological` | `28` (`6`) | `71.19` | `+1.93` (`0.267`) | `-0.38` (`1.000`) | `+2.58` (`0.160`) |
| `zodiac \| biological` | `20` (`1`) | `44.03` | `+1.45` (`0.565`) | `-0.23` (`1.000`) | `-1.02` (`1.000`) |
| `pharmaceutical \| cosmological` | `18` (`2`) | `41.40` | `+0.83` (`0.968`) | `-1.51` (`1.000`) | `+0.21` (`1.000`) |
| `cosmological \| biological` | `17` (`1`) | `34.33` | `+1.94` (`0.299`) | `+0.28` (`1.000`) | `+0.32` (`1.000`) |
| `pharmaceutical \| biological` | `16` (`1`) | `35.92` | `+2.20` (`0.233`) | `-0.04` (`1.000`) | `-1.98` (`1.000`) |
| `cosmological \| astronomical` | `15` (`2`) | `27.94` | `+0.69` (`0.968`) | `-1.04` (`1.000`) | `+1.25` (`1.000`) |
| `pharmaceutical \| astronomical` | `15` (`1`) | `23.62` | `-0.17` (`1.000`) | `-1.97` (`1.000`) | `-0.89` (`1.000`) |
| `zodiac \| astronomical` | `11` (`1`) | `18.61` | `-1.72` (`1.000`) | `-3.34` (`1.000`) | `-0.93` (`1.000`) |
| `astronomical \| biological` | `10` (`1`) | `18.68` | `+0.87` (`0.968`) | `-0.65` (`1.000`) | `-0.80` (`1.000`) |

- **All `27` shared `pharmaceutical ∩ zodiac` label words** (sorted by running-paragraph frequency): `arom` (`run=1`), `otalam` (`1`), `okeeos` (`2`), `otear` (`2`), `okeoly` (`3`), **`okeos` (`4`)**, `otaldy` (`4`), `otoly` (`4`), **`okody` (`5`)**, `okary` (`6`), `otaly` (`9`), `dan` (`16`), `ary` (`18`), `otair` (`22`), `okeody` (`25`), `okam` (`29`), `ches` (`32`), `olaiin` (`43`), `okol` (`64`), `am` (`73`), `char` (`76`), `oky` (`91`), `sheol` (`104`), `otal` (`125`), `otar` (`126`), `okaiin` (`204`), `dy` (`245`). Including 1-char labels adds only 1 token (`28` total).

---

## 3. Arm 2: `f1r` Red Marks vs Latin `A..Z`, Pre-1450 Hudd (`241`), Pre-1450 Rziha (`169`), and Voynich Font v3

| `f1r` Red Mark | Latin `A..Z` Top-3 (`VWUM AUC`, `p`) | Pre-1450 Hudd `VWUM AUC` (`p`) | `hudd.106` Rank (`pre-1450` / `all`, `D_reg`) | Pre-1450 Hudd `#1` (`D_reg`) | Pre-1450 Rziha `#1` (`D_reg`) | Voynich Font v3 `#1` (`D_reg`) |
|---|---|---|---|---|---|---|
| **`A_top_V`** (`1116 px`) | `Y (0.398), V (0.438), X (0.459)` (`0.716, p = 0.096`) | `0.551` (`0.224`) | **`#6 / 241`** (`#13 / 488`, `0.369`) | `hudd.144` E. Pounset 1392 (`0.325`) | **`rziha.t64.07`** Pottendorf (`0.299`) | `lig_cth` (`0.418`) |
| **`B_low_V`** (`655 px`) | **`V (0.287)`**, `Y (0.379), K (0.403)` (**`0.920, p = 0.0030`**) | `0.495` (`0.538`) | `#198 / 241` (`#371 / 488`, `0.573`) | `hudd.417` R. Palmer 1253 (`0.337`) | **`rziha.t64.07`** Pottendorf (`0.242`) | `t` (`0.359`) |
| `C_s_mark` *(comparator)* | `A (0.542), S (0.545), R (0.549)` (`0.443, p = 0.658`) | `0.521` (`0.379`) | `#238 / 241` (`0.904`) | `hudd.414` R. Palmer 1253 (`0.521`) | `rziha.t59.15` Hambach (`0.474`) | `y` (`0.532`) |
| `D_top_right` *(comparator)* | `S (0.426), R (0.459), B (0.465)` (`0.375, p = 0.803`) | `0.529` (`0.336`) | `#222 / 241` (`0.592`) | `hudd.165` 1403 (`0.337`) | `rziha.t66.12` Rom/Spalato (`0.402`) | `p_mixed` (`0.460`) |
