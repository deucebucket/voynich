> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 141: Zodiac Wheels (`f70v2`–`f73v`) — Recurring Label Degree-Position Alignment, Container/Barrel Seasonal Progression, and Star-Hub Paint Structure (`#109`)

- **Issue**: `source issue #109` (the project owner's observations on zodiac figure containers/barrels disappearing from Pisces to Sagittarius, star fill colours by decan/ring/sign, and recurring nymph labels across signs)
- **Date**: 2026-11-24
- **Scope**: Purely geometric, visual-census, paint-colorimetric, and positional measurements. **No decipherment claims and no assigned meanings.**
- **Blind rule**: All positive and negative controls (`scripts141/1411_controls_pilot.py`) are executed and verified (`all_controls_pass == True`) BEFORE running any real Voynich zodiac tests (`scripts141/1412_run_voynich.py`).

---

## 1. Three Preregistered Arms

### Arm 1 — Recurring Zodiac Labels Degree-Position Alignment (`#109` Test 3)
- **Data**: All `12` zodiac panels (`f70v2`–`f73v`, `350` label tokens, `38` label word types that recur across `>= 2` different zodiac panels).
- **Question**: Do recurring zodiac labels sit at the **same angular/degree position** (or same `10`-degree decan sector) across different signs — even allowing an unknown arbitrary starting angle offset `phi_p` per panel?
- **Exact Metric (`ANG_CONCENTRATION`)**:
  - Assign every label `i` on panel `p` (with `n_p` labels) its circular phase `theta_{p,i} = 2*pi * i / n_p`.
  - For every pair of panels `(p, q)` sharing `m >= 2` recurring label types `w_1, ..., w_m`, compute the **rotation-invariant circular phase concentration** `R_{p,q} = |(1/m) * sum_k exp(i * (theta_{p,w_k} - theta_{q,w_k}))| ∈ [0, 1]` (equals `1.0` if recurring labels share an exact angular offset between panels `p` and `q`, invariant to where the transcriber started reading each wheel!).
  - Pool `R_weighted = sum(m * R_{p,q}) / sum(m)` over all panel pairs with `m >= 2` shared labels, plus test exact fixed-start angular alignment (`|theta_p - theta_q|` without rotation) AND decan (`3`-sector) match rate!
  - **Null (`N = 3,000`)**: Independent random permutations of label order within each zodiac panel.

### Arm 2 — "Women in Barrels / Tubs" Seasonal Progression (`Pisces → Sagittarius`, `#109` Comment 1)
- **Visual Census (`results141/zodiac_wheels_12_overview.jpg`)**: Record exact visually verified `in_container` status (`1.0` = all figures bust-up in barrels/tubs; `0.0` = all figures full-body standing nude) AND physical sheet/foldout membership across all `12` zodiac panels in zodiac order (`f70v2` Pisces through `f73v` Sagittarius).
- **Exact Tests**:
  1. **Exact sign-order permutation test** (`N = 10,000` + exact combinatorial `1 / C(12, 5)`) of Spearman `rho` between zodiac sign order and `in_container` rate.
  2. **Same-sheet / foldout confounding check**: Explicitly test whether the `in_container -> nude` transition coincides with a gathering/sheet/painter boundary OR occurs **mid-sheet** inside a single physical foldout (`0130-71v-and-72r.jpg`: `f72r1` Dark Taurus vs `f72r2` Gemini)!

### Arm 3 — Star Paint Colour Structure Across the `7` Tub-Free Zodiac Wheels (`f72r2`–`f73v`) & All `12` Panels (`#109` Test 1)
- **Instrument honesty**: Visual inspection of `debug_ncc_*` and `debug_clean_*` showed that (a) outline template matching on irregular hand-drawn stars achieves `< 30%` precision, and (b) bright-yellow CIELAB hub detection (`db > 8.5, dL > -22` relative to local vellum) achieves high precision (`8/8 = 100%` on `f73v`) at partial recall (~`30%–50%`, missing pale/faded yellow stars), while green `da < -3.0` detects both true green stars (`3` in `f72v1` inner ring) AND verso green paint bleed-through (`f73v` from `f73r` Scorpius).
- **Preregistered Quantitative Measurements (within certified instrument scope)**:
  1. **Angular (decan) clustering of high-precision painted yellow star hubs** across the `7` tub-free wheels (`f72r2, f72r3, f72v3, f72v2, f72v1, f73r, f73v`): Rayleigh resultant `R` and `3`-decan sector chi-square vs `N = 2,000` uniform-angle null (testing whether yellow star painting clusters in one decan or wraps evenly around the wheel).
  2. **Inner-ring vs outer-ring yellow-hub share** vs the expected `1/3` inner : `2/3` outer figure ratio (`10` inner / `20` outer).
  3. **Between-sign heterogeneity** in painted-hub counts across the `7` tub-free panels (exact chi-square vs uniform painting across panels, distinguishing page-by-page colourist variation like `f72r3` vs unpainted `f72v2` from within-wheel decan rules).
  4. **Explicit scope limit**: Full 4-class (`none / yellow / green / other`) per-star census across all `299` figures (including faint yellow vs unpainted hubs and excluding bleed-through) remains flagged for manual workshop tagging rather than uncertified automated thresholding.

---

## 2. Blind Controls & Gates (Piloted Before Voynich)

| Control | Setup | Gate |
|---|---|---|
| **`PC-LABEL-DEGREE`** | `30` seeds: `12` synthetic rotated 30-label wheels sharing `24` recurring labels placed at the exact same degree `± 1` slot | Power `>= 0.95` at `p < 0.01` on `R_weighted` |
| **`NC-LABEL-DEGREE`** | `50` shuffled copies of the real zodiac label wheels | FPR at `alpha = 0.05` `<= 0.10` |
| **`PC-DECAN-CLUSTER`** | `30` seeds: `14` star hubs placed in a single `120°` decan (with `20%` uniform noise) | Rayleigh `R` detects decan clustering at `>= 90%` power at `alpha = 0.05` (matching `NC-UNIF-STARS`; `p < 0.01` power also reported) |
| **`NC-UNIF-STARS`** | `50` seeds: `14` star hubs placed uniformly around `[0°, 360°)` | FPR at `alpha = 0.05` `<= 0.10` |
| **`PC-SEASONAL-STEP`** | Exact permutation calibration of `5`-prefix step in `12`-panel order | Exact one-sided `p = 1/792 = 0.00126 < 0.005` |
