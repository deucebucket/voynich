> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 147 (78b) — Review 2 Proposal 10: Ring Start Points with a Validated, Stable Multi-Channel Aligner (#333)

**Date:** 2026-11-24  
**Issue:** `source issue #333` (Review 2 Proposal 10 — `review/REVIEW_69_79.md`, `review/parts69/PART_C_pictures_shapes_layout_61d_69_71_78.md` sections 5 & 8, `review/fixes69/r78_lock_stability.py`)  
**Scope:** Strictly geometric/physical image alignment and distributional opener counts against within-ring rotation nulls. Zero decipherment claims, zero assigned meanings.  
**Blind-Control Rule:** All positive and negative controls (`PC-SYNTH-RING-MARKER`, `NC-PERM-WORDS`, `NC-UNBROKEN-OTOK`) MUST pass BEFORE any Voynich opener count is computed. Per `#333`, if fewer than `30` Voynich rings lock stably (`>= 3 of 4` settings agreeing on the exact same start word), report `"untestable from these images"` for the full opener verdict and do not claim opener significance.

---

## 1. Diagnosis of Round 78 Failure

Round 78 (`scripts78/782_ring_starts.py`) locked only `7/79` rings (and only `1/23` locked across all 4 settings, with its start word changing between settings) for two structural reasons visible directly on `results78/unrolls/*.jpg`:
1. **Fragile 1-to-1 discrete gap cutting:** Cutting a handwritten ring at its `n` largest 1D gaps assumes zero missed spaces and zero split words; one single tight space shifts all subsequent word indices by `+1` and destroys width correlation.
2. **Unfiltered drawing & rule intrusions:** Round 78's 1D darkness projection counted intruding dark drawings, circular border rules, and creases as text or false gaps.

---

## 2. Repaired Method (`78b`: 2D-Cleaned Multi-Channel Circular Aligner + 4-Setting Stability)

### 2D Band Cleaning & Multi-Channel Physical Profile (Pre-Voynich Calibration Amendment 1)
*Blind pilot finding before Voynich evaluation:* `PC-SYNTH-RING-MARKER` caught two physical alignment bugs on synthetic rings with intruding drawing blobs and a `3.2×` start break (`lock = 11/40`, `recovery = 0/40`, while `NC-PERM-WORDS` passed at `0/40` FP): (1) erasing an intruding drawing blob turned its columns into a massive false empty gap larger than the true start break, and (2) compressing `n` words into `< 360°` behind a large start break caused a rigid `360°` uniform template to drift out of phase. Before evaluating Voynich, we fix both cleanly:
1. **3-State Physical Mask (`TEXT_INK` / `TRUE_PARCHMENT_GAP` / `OCCLUDED_DRAWING`):** Dark drawing intrusions spanning `> 55%` of band height over wide spans (`>= 24` cols) relative to global strip parchment brightness (`p75`) are detected BEFORE local background subtraction and flagged `occluded = True` (NOT `empty`), so local background subtraction cannot erase a wide dark drawing into a fake empty gap.
2. **Dual Closed-Circle + Open-Arc Alignment (Same `150`-Permutation Null):** For each ring, evaluate BOTH (a) full-circle `360°` FFT circular correlation across all `1440` shifts and (b) break-anchored open-arc FFT correlation on the excised text-bearing arc outside the largest clean non-occluded parchment gap (`>= 2.0×` median gap). Lock threshold per setting: `R_max >= 0.22`, `z_perm >= 2.8`, `R_max > q95(R_perm)`, and `R_max - R_second >= 0.03`; multi-setting shift agreement `<= 12.0°` with exact `w_gap` match across `>= 3/4` settings. Take `max(R_closed, R_open)` identically on both the real word sequence and all `150` word-order permutations.

For each ring band `(P, off)` extracted from the full-resolution page scan via `lib78.track_ring` and `lib78.flat_band` (`1440` columns at `0.25°/col`):
1. Compute local parchment background (`median` per column neighborhood) and threshold ink darkness at setting-specific threshold `tau`.
2. **2D Non-Text Filtering:** Remove horizontal border rule components spanning `> 120` columns (`30°`) and solid drawing-intrusion blobs occupying `> 85%` of the band height or `> 160` columns continuously, leaving a clean 2D text-only mask `B(y, theta)`.
3. Extract two physical 1D profiles across `theta in [0..1440)`:
   - **`I_body(theta)`**: mean text ink density across the middle `60%` of the text rows (high inside words, near `0` in gaps).
   - **`I_asc_top(theta)` & `I_asc_bot(theta)`**: mean ink density in the top `22%` and bottom `22%` of the band (capturing tall gallows ascenders `k, t, p, f` regardless of whether a ring's text faces inward or outward!).

### Continuous Circular Alignment (Blind to `ot/ok` Opener Status)
- Given a ring's ZL word sequence `w_0, ..., w_{n-1}` (`n >= 5`, excluding `f57v:3` and `f57v:5` per Round 78), render a continuous `1440`-bin circular 2-channel template `(T_body, T_asc)` where each word occupies width proportional to `eva_len(w)` separated by gap width `g_w`, and `T_asc` places a unit Gaussian pulse at every gallows `{k, t, p, f}` character position.
- **Blindness Ablation:** Also run a strict blind variant masking out word `0`'s gallows pulse so the aligner cannot use `w_0`'s `ot/ok` status to lock the ring.
- Score all `1440` cyclic shifts via exact FFT circular correlation in BOTH radial text orientations (`top` vs `bottom` ascender zone):
  `R(shift) = w_b * corr(I_body, roll(T_body, shift)) + (1 - w_b) * max(corr(I_asc_top, roll(T_asc, shift)), corr(I_asc_bot, roll(T_asc, shift)))`.
- **Significance & Lock Rule (per setting):** Compare `R_max` against `200` word-order permutation nulls (permuting the ring's `n` words and taking `max_shift R_perm(shift)`). A ring **locks in setting `s`** iff:
  - `R_max >= 0.30`, `z_perm >= 3.0`, AND `R_max > q95(R_perm)`, AND second-best peak separated by `>= 20` cols (`5°`) satisfies `R_max - R_second >= 0.04`.
- **Physical Gap Start Word (`w_gap`):** Once locked at shift `theta_ZL` (mapping every word `i` to its physical angular window `[th_0(i), th_1(i)]`), measure the **physical inter-word blank arc** `gap_px(i)` (longest empty run in `I_body < empty_thresh` between word `i-1`'s core and word `i`'s core, plus any wider physical gap spanning `>= 1` inter-word interval). The **image-locked physical start word `w_gap`** is the word immediately clockwise (or anticlockwise for `Ca` rings) of the largest true physical inter-word gap!

### Four Independent Settings (`S1..S4`) & `#333` Stability Rule
- `S1` (default): `tau = 0.42`, `g_w = 1.8`, `w_b = 0.55`, `empty = 0.03`
- `S2` (strict ink): `tau = 0.50`, `g_w = 1.8`, `w_b = 0.55`, `empty = 0.02`
- `S3` (loose ink / wider gap): `tau = 0.35`, `g_w = 2.0`, `w_b = 0.50`, `empty = 0.04`
- `S4` (gallows-heavy): `tau = 0.42`, `g_w = 1.5`, `w_b = 0.40`, `empty = 0.03`

**Multi-Setting Lock Criterion (`#333`):** A ring counts as **stably locked** ONLY if:
1. It locks in **`>= 3 of 4`** settings (`S1..S4`), AND
2. Its locked ZL alignment shift `theta_ZL` agrees within `±8°` (`±32` cols) across those locked settings, AND
3. Its image-locked physical start word **`w_gap` is IDENTICAL across `>= 3 of 4` settings**!

---

## 3. Blind Controls & Gates (Run BEFORE Any Voynich Opener Count)

1. **`PC-SYNTH-RING-MARKER`** (`40` synthetic rings generated from real Voynich ring word-length & gallows patterns, with `±15%` random handwriting width jitter, a planted `3.2×` physical start gap at a random unknown angle `theta_true`, and `2` random drawing-blob intrusions per ring):
   - **Pass gate (matching `#333`'s exact `>= 80%` positive-control rule):** Stable lock rate `>= 80%` (`>= 32/40`) AND exact true start-word (`w_true`) recovery **`>= 80%`** (`>= 32/40`) across `>= 3/4` settings.
2. **`NC-PERM-WORDS`** (`40` real Voynich ring band images aligned against a **randomly permuted** copy of their own word list — zero real alignment possible; zero opener counts computed):
   - **Pass gate:** False stable lock rate **`<= 5%`** (`<= 2/40`).
3. **`NC-UNBROKEN-OTOK`** (`40` synthetic continuous unbroken rings with uniform inter-word gaps + `±15%` jitter and NO physical start break, using real Voynich ring words rotated randomly):
   - **Pass gate:** `ot/ok` rate at `w_gap` sits within chance of the ring base rate (`p >= 0.05`, `|z| < 2.0`), confirming the aligner induces zero artificial `ot/ok` bias!

---

## 4. Voynich Evaluation & Pre-Specified Verdicts (Only After All 3 Controls Pass)

Evaluate all `79` eligible Voynich rings (`data78/ring_bands.json`, `n >= 5`, excluding `f57v:3, f57v:5`):
1. **Primary `#333` Gate:** Count `N_stable` stably locked rings (`>= 3/4` settings agreeing on exact `w_gap`).
   - If `N_stable < 30`: verdict **`UNTESTABLE_BELOW_30_LOCKS`** (report exact `N_stable`, visual verification sheet, and physical-break vs unbroken diagnostics without claiming opener significance).
   - If `N_stable >= 30`: compute `O = #{w_gap starts with ot/ok}` vs exact within-ring rotation null `E = sum_r P_r(ot/ok)` (`10,000` within-ring word rotations, exact p-value):
     - **`OPENER_EFFECT_REAL`**: `O/N >= 0.45` AND `p <= 0.01` (matches ~`0.57` prediction), replicating when `w_0` gallows is masked during alignment.
     - **`TRANSCRIBER_ARTIFACT_AT_PHYSICAL_STARTS`**: `O/N <= 0.38` AND `p > 0.05` (matches ~`0.30` ring base rate) while ZL's own `w_0` on the exact same stably locked rings sits at `~0.57`!
2. **Secondary Diagnostics (Descriptive):**
   - Split stably locked rings into **physically broken/gapped (`gap_ratio = G_max / median(G) >= 2.2`)** vs **continuous unbroken (`gap_ratio < 2.2`)**; compare `w_gap == w_ZL` agreement and `ot/ok` rate in both strata.
   - Compute Rayleigh circular concentration of `theta_ZL` (where on the clock face did ZL begin each ring?) for unbroken vs physically broken rings!
   - Save visual verification contact sheet (`results147/locked_rings_verification.jpg`) showing stably locked strips with aligned word ticks, largest physical gap (red), and ZL start word (blue).
