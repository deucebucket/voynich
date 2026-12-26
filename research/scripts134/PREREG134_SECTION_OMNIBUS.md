> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 134 (77b): Omnibus Section Contrast with Power — Bifolium Blocks `b = 1` and `b = 2` (`#331`)

- **Issue**: `source issue #331` (Review 2, Proposal 8; replaces underpowered Round 77)
- **Date**: 2026-11-24
- **Output directory**: `results77b/` (per `#331`) + scripts & reports in `scripts134/`
- **Scope**: Purely structural and statistical corpus measurement. **No decipherment claims and no assigned meanings.**
- **Blind rule**: All positive (`PC-PLANT-4X`, `PC-PLANT-2X`) and negative (`NC-VHALF` within-cell halves of `herbal_A`, `biological_B`, `stars_B`; `NC-TIMM-SKELETON` single-generator Timm/self-citation stream on the exact 51-bifolium Voynich skeleton) controls (`scripts134/1341_controls_pilot.py`) are executed and audited BEFORE computing real Voynich section contrasts (`scripts134/1342_run_voynich.py`).

---

## 1. Why Round 77 Was Uninformative & How 77b Fixes It

Round 77 (`results77/`) failed its positive control: a planted 4-fold line-edge shift on the `6` `stars_B` bifolia reached only `z = -2.6 / -2.3` because:
1. Testing 9–11 metrics individually forced Holm correction over `27–155` tests across only `51` bifolia.
2. Conditioning the null on `len(cell) >= N` (`reject-until-N`) rejected `19,705` permutations to retain `1,000` at `N = 5000`, distorting the null distribution.

**Round 134 (77b) fixes both directly (per `#331`)**:
1. **Single omnibus statistic per section pair**: **Leave-one-out regularized Mahalanobis distance `D_M`** of the 9-metric difference vector (`hapax, heaps, zipf, top50, h2, wlen, f1, prefix, mg`) with covariance estimated strictly from the block-permutation null (`ridge = 0.05 * I` on null-standardized metrics; exact Sherman-Morrison LOO covariance for every null draw so null `D_M` has zero in-sample shrinkage bias).
2. **Holm correction over PAIRS ONLY**:
   - **`N = 1000` tier**: `10` pairs among the `5` main illustrated cells (`stars_B, herbal_A, biological_B, herbal_B, pharmaceutical_A`; `text_only_B` also reported in sensitivity).
   - **`N = 5000` tier**: `3` pairs among the `3` large cells (`stars_B, herbal_A, biological_B`).
3. **Zero `reject-until-N` bias**: Every block permutation replicate (`R = 500`) is retained without rejection; within each replicate and pair `(A, B)`, both cells are evaluated at the **exact same matched window length `N_eff = min(N, len(A), len(B))`** (skipping only degenerate replicates where `N_eff < 250`, < 0.5% of draws).
4. **Block size `b = 1` (primary) and `b = 2` (drift check)**:
   - Content/register differs by section: `herbal_A vs stars_B` and `biological_B vs herbal_A` exceed the null at **BOTH `b = 1` and `b = 2`** (`p_holm < 0.05`).
   - Generator parameter drift along writing order: passes at `b = 1`, fails at `b = 2`.

---

## 2. Blind Controls & Gates (Piloted Before Voynich)

| Control | Setup | Gate |
|---|---|---|
| **`PC-PLANT-4X`** | Single-table generator on the exact 51-bifolium Voynich skeleton (`LS + LE` active everywhere), with `LS + LE` disabled on `100%` of `stars_B` lines (~4-fold line-edge shift, matching Round 77) | `stars_B vs herbal_A` reaches **`z_M >= 3.0`** AND **`p_holm < 0.05`** at BOTH `b = 1` and `b = 2` (`N = 1000` and `N = 5000`) |
| **`PC-PLANT-2X`** | Same single-table skeleton with `LS + LE` disabled on `50%` of `stars_B` lines (~2-fold line-edge shift) | `stars_B vs herbal_A` reaches **`z_M >= 3.0`** AND **`p_holm < 0.05`** at `b = 1` (and reported at `b = 2`) |
| **`NC-TIMM-SKELETON`** | Single-generator Timm-style self-citation stream (`gsc3` / copying from recent window with ONE shared vocabulary table, NO section switching!) on the exact 51-bifolium Voynich skeleton | **`0` pairs pass** `p_holm < 0.05` at `b = 1` and `b = 2` |
| **`NC-VHALF`** | Within-cell first-half vs second-half splits of Voynich `herbal_A`, `biological_B`, and `stars_B` (tested at `N = 1000`, `b = 1` and `b = 2`) | No false omnibus pass (`p_holm >= 0.05`) on stationary cells (any real within-section drift recorded explicitly) |

---

## 3. Preregistered Decision Rule

| Verdict | Criteria (Holm over pairs only, `alpha = 0.05`) |
|---|---|
| **`SECTION_CONTENT_OR_REGISTER_DIFFERS`** | `herbal_A vs stars_B` AND `biological_B vs herbal_A` pass `p_holm < 0.05` at **BOTH `b = 1` AND `b = 2`** (at `N = 1000` and `N = 5000`), with `PC-PLANT-4X` and `PC-PLANT-2X` both reaching `z_M >= 3.0` and `NC-TIMM-SKELETON` clean. |
| **`DRIFT_ALONG_WRITING_ORDER`** | Key section pairs pass at `b = 1` (`p_holm < 0.05`) but fail at `b = 2` (`p_holm >= 0.05`) while `PC-PLANT` passes at `b = 2`. |
| **`NO_SECTION_CONTRAST_NULL`** | Pairs fail to beat the bifolium-block null even at `b = 1` while `PC-PLANT` passes. |
