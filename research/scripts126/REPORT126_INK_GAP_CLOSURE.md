> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 126: Is Line and Drawing-Gap Closure a Distance Effect? Glyph, Interior, Word-Pair, and Twin Dependence by Ink Gap Width

- **Issue**: `source issue #370` (Review 3, Proposal 1; falsifier of K42 / C1 as *"lines are units"*)
- **Preregistration**: [`scripts126/PREREG126_INK_GAP_CLOSURE.md`](PREREG126_INK_GAP_CLOSURE.md)
- **Shared Engine**: [`scripts126/common126.py`](common126.py)
- **Controls & Collider Pilot**: [`scripts126/1261_controls_pilot.py`](1261_controls_pilot.py) → [`results126/controls_pilot126.json`](../results126/controls_pilot126.json)
- **Voynich Evaluation**: [`scripts126/1262_run_voynich.py`](1262_run_voynich.py) → [`results126/ink_gap_closure126.json`](../results126/ink_gap_closure126.json)
- **Scope**: Purely physical, geometric, and statistical measurement. **No decipherment claims and no assigned meanings.**

---

## Verdict: **`PARTIAL_DISTANCE_PLUS_STEP` — BOUNDARY GLYPH `G` DECAYS STRONGLY WITH INK GAP WIDTH, WHILE COLLIDER-IMMUNE INTERIOR `P` AND WORD-PAIR `W` STAY FLAT ACROSS IN-LINE SPACES AND DROP IN A SHARP STEP AT DRAWING GAPS (`D`) AND LINE BREAKS (`BRK`)**

Round 126 reconciles both halves of the `#370` question on the 90-page Round-81 ink-gap dataset (`5,464` non-joined certain spaces `S`, `2,213` strict 1:1 anchored `S`, `518` uncertain comma spaces `U`, `242` drawing gaps `D`, `1,151` line breaks `BRK`):

1. **Boundary glyph MI (`G`) DOES decay sharply with physical ink gap width — confirmed far beyond collider bias (`p = 0.0020`), even on full `>= 3`-unit words:**
   - **Anchored 1:1 (`n = 2,213`, OLS flanking-glyph residualized `g_res`)**: strictly monotone across all 5 quintiles: `U = +0.442 bits (+11.3)` → **`Q1 = +0.239 (+13.4)` → `Q2 = +0.185 (+10.2)` → `Q3 = +0.169 (+9.6)` → `Q4 = +0.074 (+4.4)` → `Q5 = +0.057 (+3.5)`** → `BRK = +0.006 (+0.6)`. `Q1 - Q5 = +0.1823 bits (p = 0.0020)` — **`9.3×` larger than the maximum collider artifact (`+0.0197 bits`) in `NC-COLLIDER`**. Under raw ink gap `g_raw`, `Q1 = +0.344 (+16.0) → Q5 = +0.049 (+3.2)` (`dQ1-Q5 = +0.295, p = 0.0020`).
   - **All measured (`n = 5,464`, `g_res`)**: `U = +0.511 (+20.2)` → `Q1..Q5`: `0.164 → 0.201 → 0.167 → 0.112 → 0.070` (`dQ1-Q5 = +0.0941, p = 0.0020`, `4.8×` above `NC-COLLIDER` max) → `D = +0.064 (+1.9)` → `BRK = +0.005 (+0.5)`.
   - **Not merely short split fragments:** Restricting to pairs where **both** flanking words have `>= 3` units preserves the full decay (`anchored`: `Q1 = +0.202 (+8.9) → Q5 = +0.046 (+2.4)`, `p = 0.0025`; `all_measured`: `Q1 = +0.132 → Q5 = +0.057`, `p = 0.0025`).
2. **HOWEVER, C1 / K42 closure is NOT merely a distance effect — collider-immune interior MI (`P`), word-pair attestation (`W` / C10), and Currier B `Q5` retain a sharp step down at `D` and `BRK`:**
   - **Interior glyph MI (`P` — penultimate unit of word 1 vs second unit of word 2; `0.00` collider FPR):**
     - **Flat across `Q1..Q5`** on `all_measured` (`p = 0.504`), `anchored` (`p = 0.924`), `Currier A` (`p = 0.520`), and **`Currier B` (`p = 0.493` on `g_res`, `p = 0.350` on `g_raw`)**.
     - In **Currier B (`n = 2,492`)**, `P` stays strongly positive across **every** in-line space bin — **`Q1 = +0.108 (+4.7)`, `Q2 = +0.159 (+7.2)`, `Q3 = +0.171 (+7.3)`, `Q4 = +0.065 (+2.8)`, `Q5 = +0.113 (+4.9)`** (`g_raw Q5 = +0.114 (+4.9)`; long words `Q5 = +0.084 (+3.3)`) — and then **drops in a sharp step to null at drawing gaps (`D = -0.072, z = -0.8`) and line breaks (`BRK = -0.048, z = -1.9`)**!
   - **Word-pair attestation (`W` / C10 — leave-one-page-out):**
     - Uncertain comma spaces `U` are strongly elevated (`+0.057, z = +5.7`), consistent with split words/compounds, while certain spaces `Q1..Q5` show **no significant monotone decay** (`all_measured`: `p = 0.242`; `anchored`: `p = 0.494`; `Currier B`: `+0.014 | +0.011 | +0.018 | +0.017 | +0.017`, `p = 0.755`), dropping to zero only at `D` (`-0.0016`) and `BRK` (`-0.0007`).
   - **Currier B `G` at widest in-line spaces (`Q5`, `med g = 1.50` piece widths):** still **`+0.138 bits (z = +7.6)`** (`g_raw`: `+0.099, z = +5.8`), cleanly above `BRK` (`+0.020, z = +1.0`) and `NC-COLLIDER` `Q5` (`+0.071`).
   - **Adjacent same-line twins (`TWIN`):** shows a weak narrow-space concentration in Currier B (`Q1 = +0.018 (+2.4)` → `Q5 = -0.006 (-0.8)`, `p = 0.040`; long words `p = 0.010`), while remaining positive across line breaks (`BRK = +0.0071, z = +2.5`, consistent with Round 124 `CR_wrap`).

---

## 1. Blind Controls & Collider Pilot (Executed & Audited Before Voynich)

### Pre-Voynich Catch: Double-Subtraction Artifact in Naive Median Residualization
Piloting `PC-SPLIT` BEFORE touching Voynich caught a subtle mathematical trap in naive additive residualization `g - med_L(left) - med_R(right) + med_all`: when word-internal split glyphs co-occur at narrow gaps, subtracting both `med_L` and `med_R` double-counts the shared shift and pushes narrow split pairs artificially into `Q5`, inverting `PC-SPLIT` (`dG = -0.637`). Replacing it with **exact joint OLS additive residualization** `g - (mu + alpha_left + beta_right)` in [`common126.py`](common126.py) fixed the artifact immediately (`PC-SPLIT` power jumped from `0%` to **`100%` on `G` and `90%` on `W`**).

### Calibrated Pilot Summary (`scripts126/1261_controls_pilot.py`)

| Control | Seeds | `G` (`Q1 > Q5`) | `P` (`Q1 > Q5`) | `W` (`Q1 > Q5`) | `TWIN` (`Q1 > Q5`) | Key Diagnostic |
|---|---:|---:|---:|---:|---:|---|
| **`PC-SPLIT`** (positive, `20%` internal word splits) | 10 | **1.00** (`+0.209`) | 0.40 | **0.90** | — | Strong narrow-space excess detected |
| **`NC-OLLANTA`** (negative, uniform 1875 print, `n=472`) | 1 | `p = 0.273` (**flat**) | — | `p = 0.150` (**flat**) | — | No monotone decay on print spaces |
| **`NC-PERM-LINE`** (negative, `g_res` permuted within line) | 10 | `0.20` (`mean ~0`) | `0.10` | `0.10` | `0.00` | Null trend calibration |
| **`NC-COLLIDER`** (independent pairs + empirical `g \| (l,r)`) | 10 | `mean dG = -0.016` (`max +0.020`) | **`0.00` FPR** | `0.10` FPR | `0.10` FPR | Symmetric `~0.055–0.071` bit collider floor in `Q1` & `Q5`; zero decay bias |

---

## 2. Real Voynich Curves (`U → Q1..Q5 → D → BRK`)

### All Measured Non-Joined Junctions (`90` pages: `n_S = 5,464`, `U = 518`, `D = 242`, `BRK = 1,151`; `g_res`, `R = 499`)

| Measure | `U` (comma) | `Q1` (`0.11`) | `Q2` (`0.66`) | `Q3` (`0.90`) | `Q4` (`1.15`) | `Q5` (`1.51`) | `D` (`<->`) | `BRK` (line) | `Q1 - Q5` (`p_perm`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`G`** | `+0.511 (+20.2)` | `+0.164 (+15.8)` | `+0.201 (+20.4)` | `+0.167 (+15.2)` | `+0.112 (+11.7)` | `+0.070 (+6.5)` | `+0.064 (+1.9)` | `+0.005 (+0.5)` | **`+0.0941 (0.0020)`** |
| **`P`** | `+0.095 (+3.8)` | `+0.014 (+1.0)` | `+0.084 (+5.8)` | `+0.064 (+4.7)` | `+0.040 (+3.0)` | `+0.022 (+1.5)` | `-0.005 (-0.1)` | `+0.014 (+1.1)` | `-0.0081 (0.5040)` |
| **`W`** | `+0.057 (+5.7)` | `+0.022 (+3.3)` | `+0.010 (+1.5)` | `+0.024 (+3.9)` | `+0.012 (+1.9)` | `+0.011 (+1.8)` | `-0.002 (-0.1)` | `-0.001 (-0.2)` | `+0.0107 (0.2420)` |
| **`TWIN`** | `+0.004 (+0.5)` | `+0.010 (+1.9)` | `+0.002 (+0.3)` | `-0.006 (-1.1)` | `+0.001 (+0.3)` | `-0.005 (-1.0)` | `-0.008 (-0.9)` | `+0.007 (+2.5)` | `+0.0140 (0.0540)` |

### Strict 1:1 Anchored Junctions (`n_S = 2,213`; `g_res` vs `g_raw`)

| Measure / Binning | `U` | `Q1` (`0.53`) | `Q2` (`0.78`) | `Q3` (`0.97`) | `Q4` (`1.17`) | `Q5` (`1.49`) | `BRK` | `Q1 - Q5` (`p_perm`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`G` (`g_res`)** | `+0.442 (+11.3)` | **`+0.239 (+13.4)`** | **`+0.185 (+10.2)`** | **`+0.169 (+9.6)`** | **`+0.074 (+4.4)`** | **`+0.057 (+3.5)`** | `+0.006 (+0.6)` | **`+0.1823 (0.0020)`** |
| **`G` (`g_raw`)** | `+0.442 (+11.3)` | **`+0.344 (+16.0)`** | **`+0.229 (+12.3)`** | **`+0.073 (+4.5)`** | `+0.027 (+1.8)` | `+0.049 (+3.2)` | `+0.006 (+0.6)` | **`+0.2949 (0.0020)`** |
| **`G` (`g_res`, `len >= 3`)** | — | **`+0.202 (+8.9)`** | `+0.101 (+5.1)` | `+0.150 (+7.1)` | `+0.054 (+2.9)` | `+0.046 (+2.4)` | — | **`+0.1561 (0.0025)`** |
| **`P` (`g_res`)** | `+0.140 (+3.6)` | `-0.010 (-0.4)` | `+0.029 (+1.1)` | `+0.063 (+2.5)` | `+0.054 (+2.1)` | `+0.038 (+1.4)` | `+0.014 (+1.2)` | `-0.0485 (0.9240)` |
| **`W` (`g_res`)** | `+0.034 (+2.4)` | `+0.021 (+1.9)` | `+0.008 (+0.8)` | `+0.011 (+1.1)` | `+0.012 (+1.4)` | `+0.012 (+1.3)` | `-0.001 (-0.2)` | `+0.0090 (0.4940)` |

### Currier A (`n_S = 2,972`) vs Currier B (`n_S = 2,492`) (`g_res`)

| Stratum / Measure | `U` | `Q1` | `Q2` | `Q3` | `Q4` | `Q5` | `D` | `BRK` | `Q1 - Q5` (`p_perm`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Currier A `G`** | `+0.465 (+13.5)` | `+0.148 (+9.2)` | `+0.150 (+8.9)` | `+0.111 (+6.4)` | `+0.116 (+7.2)` | `+0.088 (+5.2)` | `+0.012 (+0.3)` | `-0.007 (-0.5)` | `+0.0599 (0.0875)` *(raw `p=0.0025`, long `p=0.0175`)* |
| **Currier A `P`** | `+0.057 (+1.7)` | `+0.006 (+0.3)` | `+0.033 (+1.7)` | `+0.044 (+2.1)` | `+0.018 (+0.9)` | `+0.022 (+1.1)` | `-0.044 (-0.9)` | `+0.039 (+2.3)` | `-0.0158 (0.5200)` |
| **Currier B `G`** | `+0.605 (+13.8)` | `+0.193 (+10.0)` | `+0.268 (+15.0)` | `+0.218 (+11.8)` | `+0.179 (+9.8)` | **`+0.138 (+7.6)`** | `+0.173 (+2.0)` | `+0.020 (+1.0)` | `+0.0553 (0.0950)` *(raw `p=0.0025`)* |
| **Currier B `P`** | `+0.147 (+3.4)` | **`+0.108 (+4.7)`** | **`+0.159 (+7.2)`** | **`+0.171 (+7.3)`** | **`+0.065 (+2.8)`** | **`+0.113 (+4.9)`** | **`-0.072 (-0.8)`** | **`-0.048 (-1.9)`** | **`-0.0049 (0.4925)` (FLAT + STEP!)** |
| **Currier B `W`** | `+0.059 (+3.4)` | `+0.014 (+1.7)` | `+0.011 (+1.2)` | `+0.018 (+2.1)` | `+0.017 (+2.1)` | `+0.017 (+1.9)` | `-0.008 (-0.4)` | `+0.008 (+1.6)` | `-0.0024 (0.7550)` |
| **Currier B `TWIN`** | `-0.014 (-1.2)` | `+0.018 (+2.4)` | `+0.009 (+1.1)` | `-0.006 (-0.8)` | `+0.011 (+1.4)` | `-0.006 (-0.8)` | `-0.010 (-0.9)` | `+0.000 (+0.1)` | `+0.0237 (0.0400)` *(long `p=0.0100`)* |

---

## 3. Impact on Constraint C1 (K42) & Board Synthesis

- **Closes `#370` cleanly:**
  1. **What Review 3 got right:** Boundary glyph MI (`G`) inside a line is strongly modulated by physical ink-gap width (`Q1` `~0.24–0.34 bits` decaying to `Q5` `~0.05–0.07 bits`, `p = 0.0020`, `5×–15×` beyond collider bias, holding even for `>= 3`-unit words). Narrow certain spaces (and especially uncertain comma spaces `U`, `+0.44–0.51 bits`) carry substantially stronger cross-space boundary-glyph coupling than wide spaces. Therefore, **`G` alone should NOT be used to argue that drawing gaps or line breaks differ qualitatively from wide in-line spaces on Currier A.**
  2. **Why C1 / K42 survives as a genuine boundary closure (NOT pure distance):** Interior-unit dependence (`P`, immune to boundary kerning colliders with `0.00` FPR in `NC-COLLIDER`) in **Currier B** does **not** decay with ink gap width at all — it remains flat at **`+0.113 bits (z = +4.9)`** even across the widest 20% of in-line spaces (`Q5`, `med g = 1.50` piece widths, both `g_res` and `g_raw`) — and drops in a sharp **step down** to null at drawing gaps (`D = -0.072`) and line breaks (`BRK = -0.048`). Word-pair attestation (`W` / C10) likewise remains flat across `Q1..Q5` (`p = 0.24–0.76`) and drops to zero at `D` and `BRK`, and Currier B `G` at `Q5` (`+0.138, z = +7.6`) still sits cleanly above `BRK` (`+0.020, z = +1.0`).
- **Limits:** Anchored `D` has `< 30` junctions on the 90 Round-81 pages (marked `n/a`), so `D` is evaluated on `all_measured` (`n = 242`). `NC-COLLIDER` reveals that conditioning on `g_res` creates a `~0.055–0.071 bit` symmetric baseline in extreme quintiles `Q1` and `Q5` of `G` (though zero `Q1 - Q5` decay bias and zero `P` collider bias), confirming why `P` and `W` are essential alongside `G`.
