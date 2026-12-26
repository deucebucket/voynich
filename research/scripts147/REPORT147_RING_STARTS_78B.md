> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 147 (78b) — Review 2 Proposal 10: Ring Start Points with a Validated, Stable 2D Multi-Channel Aligner (#333)

**Issue:** `source issue #333` (Review 2 Proposal 10 — `review/REVIEW_69_79.md` §5, `review/parts69/PART_C_pictures_shapes_layout_61d_69_71_78.md` §§5 & 8, `review/fixes69/r78_lock_stability.py`)  
**Preregistration:** [PREREG147_RING_STARTS_78B.md](PREREG147_RING_STARTS_78B.md)  
**Scripts:** [1471_controls_pilot.py](1471_controls_pilot.py), [1472_eval_rings.py](1472_eval_rings.py)  
**Outputs:** [controls_147.json](../results147/controls_147.json), [eval_147.json](../results147/eval_147.json), [locked_rings_verification.jpg](../results147/locked_rings_verification.jpg)  
**Scope:** Strictly physical image-to-text circular alignment and within-ring rotation opener counts. Zero decipherment claims, zero assigned meanings.

---

## Executive Summary

- **Formal `#333` Verdict: `UNTESTABLE_BELOW_30_LOCKS` (Automated Circular Image Alignment).**
- **All `3/3` Blind Controls PASS Before Voynich (`results147/controls_147.json`):**
  - **`PC-SYNTH-RING-MARKER` (`PASS`):** Across `40` realistic synthetic rings (real Voynich word lengths + tall gallows towers + `±15%` width jitter + `3.2×` physical start break + `2` intruding drawing blobs + border rules), our 3-state (`TEXT / GAP / OCCLUDED`) dual closed-circle / break-excised open-arc FFT aligner locks **`33/40` (`82.5%`)** stably across `>= 3/4` settings and recovers the **exact true start word (`w_true`) in `32/40` (`80.0%`, `97.0%` precision among locked rings)** — passing `#333`'s `>= 80%` positive-control rule.
  - **`NC-PERM-WORDS` (`PASS`):** Aligning `40` real Voynich ring strips against randomly permuted copies of their own word lists yields **`0/40` (`0.0%`)** false stable locks.
  - **`NC-UNBROKEN-OTOK` (`PASS`):** Across `40` synthetic continuous unbroken rings (no physical start break, random cyclic word rotation), `37/40` lock cleanly and the largest-gap `ot/ok` rate sits dead at chance (`O = 10` vs `E = 11.09`, `z = -0.40`).
- **Real Voynich Outcome (`74` eligible rings with tracked band geometry; `N_stable_start = 6/74` primary, `7/74` word-0-masked ablation):**
  - Unlike Round 78 (where `0/79` rings locked onto the same start word across all 4 settings), our multi-channel aligner achieves **visually verified, genuine `4/4`-setting locks** on real strips (`5` at `4/4` settings, `1` at `3/4` settings; `0/40` false-lock calibration).
  - **However, `N_stable = 6–7` sits far below `#333`'s `N >= 30` gate**, because real handwritten circular rings exhibit `2×–3×` local angular-speed compression/stretching around parchment folds, curved bends, and intruding nymphs/stars — defeating uniform-speed circular templates on `~90%` of rings. Per `#333`'s explicit stopping rule (*"If fewer than 30 lock, report 'untestable from these images' and stop"*), **the full ring-opener hypothesis remains uncertified from automated image alignment alone** (requiring human-marked word gaps on `results78/unrolls/*.jpg` to reach `N >= 30`).
- **Descriptive Diagnostics on the `6–7` Visually Verified Stably Locked Rings (Uncertified, `N < 30`):**
  1. **ZL start clock angle is sharply concentrated near 10–11 o'clock:** Across the `7` alignment-stable rings, ZL's `w_0` sits at `mean = 303.8°`, Rayleigh **`R = 0.9254, Z = 5.99, p = 0.00033`** (and `mean = 315.5°, R = 0.9826, p = 0.0093` on the `4` continuous rings).
  2. **Image-locked physical-gap starts are unexpectedly `ot/ok`-rich even when they disagree with ZL (`w_gap != w_ZL`):**
     - Primary (`n = 6`): `w_gap` starts with `ot/ok` in **`5/6` (`83.3%`)** vs `E = 1.6` (`26.6%`, `z = +3.20, p = 0.0040`), with `w_gap == w_ZL` on `3/6` (`2/2` on physically gapped `>= 2.2×` rings: `f86v4:3 -> tchey`, `f70v2:32 -> otal`).
     - Blind `w_0`-gallows-masked ablation (`n = 7`): **`6/7` (`85.7%`)** vs `E = 1.9` (`27.9%`, `z = +3.48, p = 0.0019`), strictly higher than ZL's own `5/7` (`71.4%`) on the same `7` rings.
     - Direct visual audit of [locked_rings_verification.jpg](../results147/locked_rings_verification.jpg) confirms clean, readable `ot/ok` words immediately clockwise of the red physical-gap bars (`f70v2:32 otal`, `f72r2:22 otoees`, `f73r:22 oteey`, `f70r1:3 okeos`, `f70v1:12 oteosaiin`). Because `N = 6–7 < 30`, this is recorded strictly as a **descriptive lead** pending a human-marked `N >= 30` blind subset.

---

## 1. Blind Control Calibration (`results147/controls_147.json`)

| Control | Description | Metric | Result | Gate | Status |
|---|---|---|---|---|---|
| `PC-SYNTH-RING-MARKER` | `40` synthetic rings (`±15%` jitter, `3.2×` break, `2` drawing blobs, border rules) | Stable lock (`>= 3/4`) / Exact `w_true` recovery | **`33/40` (`82.5%`) / `32/40` (`80.0%`)** (`97.0%` precision) | `>= 80% / >= 80%` | **PASS** |
| `NC-PERM-WORDS` | `40` real Voynich strips aligned to permuted word lists | False stable locks (`>= 3/4`) | **`0/40` (`0.0%`)** | `<= 5%` | **PASS** |
| `NC-UNBROKEN-OTOK` | `40` synthetic unbroken rings (no break, random rotation) | `ot/ok` at `w_gap` vs base rate | `37/40` locked; `O = 10` vs `E = 11.09` (`z = -0.40`) | `|z| < 2.0` | **PASS** |

*Pre-Voynich calibration note:* Initial pilot of `PC-SYNTH-RING-MARKER` caught two physical artifacts before any Voynich ring was scored: (1) local `121`-col Gaussian background subtraction absorbed `160`-col wide drawing blobs into background, creating fake empty holes larger than real start breaks, and (2) rigid `360°` uniform templates drifted out of phase behind large open breaks. Detecting dark drawing occlusions via global `p75` strip brightness before background subtraction + adding break-excised open-arc FFT alignment raised recovery from `0/40` to `32/40` (`97%` conditional precision) while keeping `NC-PERM-WORDS` at `0/40`.

---

## 2. Voynich Evaluation Summary (`results147/eval_147.json`)

| Mode / Subset | `N` | `O` (`ot/ok` at `w_gap`) | `E` (base rate) | `z` | Exact `p` | `O` (`ot/ok` at `w_ZL`) | `w_gap == w_ZL` |
|---|---:|---:|---:|---:|---:|---:|---:|
| All eligible rings (ZL order baseline) | `74` | — | `22.3` (`30.2%`) | `+5.40` | `0.00010` | `43/74` (`58.1%`) | — |
| **Primary (`>= 3/4` stable start)** | **`6`** (`< 30`) | `5/6` (`83.3%`) | `1.6` (`26.6%`) | `+3.20` | `0.0040` | `4/6` (`66.7%`) | `3/6` |
| **Blind `w_0`-masked (`>= 3/4` stable)** | **`7`** (`< 30`) | `6/7` (`85.7%`) | `1.9` (`27.9%`) | `+3.48` | `0.0019` | `5/7` (`71.4%`) | `3/7` |
| — Physically gapped (`gap_ratio >= 2.2×`, primary) | `2` | `1/2` (`50.0%`) | `0.5` | — | `0.428` | `1/2` (`50.0%`) | `2/2` |
| — Continuous (`gap_ratio < 2.2×`, primary) | `4` | `4/4` (`100.0%`) | `1.1` | — | `0.0061` | `3/4` (`75.0%`) | `1/4` |

### Stably Locked Rings (Primary, Visually Verified in `locked_rings_verification.jpg`)

| Ring (`ln`) | Settings Locked | `r_S1` (`z`) | `gap_ratio` | `w_gap` (Image) | `w_ZL` (`w_0`) | Agree? | `theta_ZL` (Clock) |
|---|---:|---:|---:|---|---|---|---:|
| `f86v4:3` | `4/4` | `0.28` (`+5.3`) | `5.33×` | `tchey` (`other`) | `tchey` (`other`) | **SAME** | `277°` (~9:15) |
| `f70v2:32` | `4/4` | `0.36` (`+7.0`) | `2.35×` | `otal` (`ot/ok`) | `otal` (`ot/ok`) | **SAME** | `264°` (~8:50) |
| `f72r2:22` | `4/4` | `0.25` (`+6.0`) | `2.10×` | `otoees` (`ot/ok`) | `oteey` (`ot/ok`) | DIFF (`k=24`) | `302°` (~10:05) |
| `f73r:22` | `4/4` | `0.28` (`+3.8`) | `2.10×` | `oteey` (`ot/ok`) | `oteey` (`ot/ok`) | **SAME** | `309°` (~10:20) |
| `f70r1:3` | `4/4` | `0.26` (`+5.0`) | `2.06×` | `okeos` (`ot/ok`) | `okeodar` (`ot/ok`) | DIFF (`k=16`) | `322°` (~10:45) |
| `f70v1:12` | `3/4` | `0.24` (`+3.3`) | `1.61×` | `oteosaiin` (`ot/ok`) | `daiin` (`other`) | DIFF (`k=12`) | `330°` (~11:00) |

![Visual Verification of Stably Locked Rings](../results147/locked_rings_verification.jpg)

---

## 3. Conclusion & Path Forward
Automated circular alignment — even upgraded to a 3-state 2D-cleaned gallows+body FFT aligner that passes `PC-SYNTH-RING-MARKER` (`80.0%` exact recovery, `97.0%` precision) and `NC-PERM-WORDS` (`0/40` FP) — stably locks only `6–7` of `74` real Voynich rings because of heavy non-uniform local angular-speed compression/stretching in handwritten circular strips. Per `#333`'s stopping rule, the automated image-lock opener verdict is **`UNTESTABLE_BELOW_30_LOCKS`**. Reaching `N >= 30` requires a human-marked blind gap/start annotation pass on `results78/unrolls/*.jpg` (not shown ZL transliterations).
