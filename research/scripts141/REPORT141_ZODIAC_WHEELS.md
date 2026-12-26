> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Report 141: Zodiac Wheels (`f70v2`–`f73v`) — Recurring Label Degree Alignment, Container/Barrel Seasonal Progression, and Star-Hub Paint Structure (`#109`)

- **Issue**: `source issue #109`
- **Preregistration**: [`PREREG141_ZODIAC_WHEELS.md`](PREREG141_ZODIAC_WHEELS.md)
- **Scripts**: [`1411_controls_pilot.py`](1411_controls_pilot.py), [`1412_run_voynich.py`](1412_run_voynich.py)
- **Results**: [`results141/controls_pilot141.json`](../results141/controls_pilot141.json), [`results141/zodiac_wheels141.json`](../results141/zodiac_wheels141.json), [`results141/zodiac_wheels_12_overview.jpg`](../results141/zodiac_wheels_12_overview.jpg)
- **Scope**: Purely geometric, visual-census, paint-colorimetric, and positional measurements. **No decipherment claims and no assigned meanings.**

---

## Executive Verdict

All **`5 / 5`** blind positive and negative controls passed BEFORE running real Voynich zodiac measurements (`PC-LABEL-DEGREE`: **`100%`** power at `p < 0.01`; `NC-LABEL-DEGREE`: `FPR = 0.040`; `PC-DECAN-CLUSTER`: **`96.7%`** power at `alpha = 0.05` / `86.7%` at `p < 0.01`; `NC-UNIF-STARS`: `FPR = 0.040`; `PC-SEASONAL-STEP`: exact `p = 0.00126`).

1. **Arm 1 — Recurring Zodiac Labels Degree-Position Alignment (`DEAD_NULL / NOT_DEGREE_LOCKED`)**:
   - Across all `12` zodiac panels (`38` recurring cross-panel label types), **rotation-invariant circular phase concentration** is `R = 0.5908` vs `0.5602 ± 0.0574` within-panel shuffle null (**`z = +0.53, p = 0.300`**).
   - **Fixed-start circular cosine** across all cross-panel recurring pairs is `obs = -0.0419` vs `+0.0059 ± 0.0854` (**`z = -0.56, p = 0.698`**).
   - Recurring zodiac nymph labels do **not** align to matching degree positions across signs.

2. **Arm 2 — Women in Barrels / Tubs Seasonal Progression (raised by the project owner) (`SHARP_MID_SHEET_STEP_CONFIRMED`)**:
   - Direct visual census across all `12` full-wheel crops (`results141/zodiac_wheels_12_overview.jpg`) confirms an **exact binary step function along zodiac order**:
     - **`5 / 5` early-spring panels** (`f70v2` Pisces, `f70v1` Dark Aries, `f71r` Light Aries, `f71v` Light Taurus, `f72r1` Dark Taurus): **`100%` bust-up figures emerging from barrels/tubs**.
     - **`7 / 7` summer-to-winter panels** (`f72r2` Gemini, `f72r3` Cancer, `f72v3` Leo, `f72v2` Virgo, `f72v1` Libra, `f73r` Scorpius, `f73v` Sagittarius): **`0%` barrels/tubs (`100%` full-body standing nude figures)**.
   - **Exact combinatorial significance**: Spearman **`rho = -0.8569`**, exact one-sided **`p = 1/792 = 0.00126`** across `12` panels (two-sided `0.00253`), and **`p = 1/120 = 0.00833`** across the `10` distinct zodiac signs.
   - **Ruling out a quire/painter-stint artifact**: The transition from tubs to standing nude figures happens **SIDE-BY-SIDE ON THE EXACT SAME PHYSICAL FOLDOUT SHEET (`0130-71v-and-72r.jpg`: `f72r1` Dark Taurus `100%` tubs → `f72r2` Gemini `0%` tubs)** — AND `f70v2` (Pisces) is a 30-figure two-ring wheel that *still* places every figure in a barrel/tub — confirming a genuine iconographic break right at the May/Taurus → June/Gemini boundary.

3. **Arm 3 — Star-Hub Paint Structure on the `7` Tub-Free Wheels (`f72r2`–`f73v`) (`PAGE_LEVEL_COLOURIST_HETEROGENEITY_NOT_DECAN_CODE`)**:
   - High-precision CIELAB bright-yellow star-hub detection (visually verified `8/8 = 100%` precision on `f73v`) reveals **strong between-page/sign heterogeneity** (`chi2 = 22.43, p = 0.00101`: `f72r3 = 14`, `f72v3 = 12`, `f72r2 = 9`, `f73v = 8`, `f73r = 7`, vs nearly unpainted `f72v2 = 1` and `f72v1 = 0`).
   - **Inner vs outer ring share is at chance** (`19 / 51 = 0.372` vs expected `10/30 = 0.333`, exact binomial `p = 0.555`).
   - **Angular (decan) clustering**: **`0 / 7`** wheels survive Holm correction (`min raw p = 0.023` on `f72r2` and `0.025` on `f72r3` -> `p_holm = 0.161`; `f72v3 p = 0.326`, `f73r p = 0.160`, `f73v p = 0.894`). Direct visual audit confirms **`3` genuine green/teal-painted inner-ring stars on `f72v1` (Libra)** matching the blue-green central balance pans, and `0` green stars on `f73r`/`f73v` (where green smudges on `f73v` are verso bleed-through from `f73r`'s green Scorpius).
   - **Honest scope boundary**: Automated outline template matching on hand-drawn stars achieved `< 30%` precision and was rejected; a complete 4-class (`none / faint yellow / green / red`) per-star census and manual figure-attribute tagging (crowns, hair, poses) across all `299` figures should be collected via manual Workshop tagging rather than an uncertified automated classifier.

---

## 1. Blind Controls Pilot (`scripts141/1411_controls_pilot.py`)

| Control | Setup | Observed | Gate | Status |
|---|---|---|---|---|
| **`PC-LABEL-DEGREE`** | `30` seeds: `12` rotated 30-label wheels with `24` degree-locked (`±1` slot) recurring labels | `power_p01 = 1.000` (`30/30`) | `>= 0.95` | **PASS** |
| **`NC-LABEL-DEGREE`** | `50` shuffled copies of real zodiac label wheels | `FPR = 0.040` | `<= 0.10` | **PASS** |
| **`PC-DECAN-CLUSTER`** | `30` seeds: `14` star hubs (`11` in one `120°` decan + `3` uniform noise) | `power_p05 = 0.967` (`power_p01 = 0.867`) | `power_p05 >= 0.90` | **PASS** |
| **`NC-UNIF-STARS`** | `50` seeds: `14` uniform-angle star hubs | `FPR = 0.040` | `<= 0.10` | **PASS** |
| **`PC-SEASONAL-STEP`** | Exact combinatorial permutation of `5`-prefix step in `12` panels | `p = 1/792 = 0.001263` | `< 0.005` | **PASS** |

---

## 2. Arm 2 & Arm 3 Summary Table (`12` Zodiac Panels)

| Order | Folio | Sign | Physical Scan / Sheet | Rings | Figures in Barrels/Tubs? | Bright-Yellow Hubs (`in / out`) | Rayleigh `R` (`p`) |
|---:|---|---|---|---:|---|---|---|
| 1 | `f70v2` | Pisces | `0127-70v-part.jpg` | 2 | **Yes (`100%`)** | *(painted tubs present)* | — |
| 2 | `f70v1` | Aries (dark) | `0128-70v-part-2.jpg` | 1 | **Yes (`100%`)** | *(painted tubs present)* | — |
| 3 | `f71r` | Aries (light) | `0129-f71r.jpg` | 1 | **Yes (`100%`)** | *(painted tubs present)* | — |
| 4 | `f71v` | Taurus (light) | `0130-71v-and-72r.jpg` | 1 | **Yes (`100%`)** | *(painted tubs present)* | — |
| 5 | `f72r1` | Taurus (dark) | **`0130-71v-and-72r.jpg`** | 1 | **Yes (`100%`)** | *(outline tubs present)* | — |
| 6 | `f72r2` | Gemini | **`0130-71v-and-72r.jpg`** | 2 | **No (`0%`, nude)** | `9` (`3 / 6`) | `0.632` (`0.023`, `p_h=0.16`) |
| 7 | `f72r3` | Cancer | `0130-71v-and-72r.jpg` | 2 | **No (`0%`, nude)** | `14` (`8 / 6`) | `0.496` (`0.025`, `p_h=0.16`) |
| 8 | `f72v3` | Leo | `0131-72v-part.jpg` | 2 | **No (`0%`, nude)** | `12` (`3 / 9`) | `0.311` (`0.326`) |
| 9 | `f72v2` | Virgo | `0131-72v-part.jpg` | 2 | **No (`0%`, nude)** | `1` (`0 / 1`) | — |
| 10 | `f72v1` | Libra | `0132-72v-part-2.jpg` | 2 | **No (`0%`, nude)** | `0` (`+3` visual inner green stars) | — |
| 11 | `f73r` | Scorpius | `0133-f73r.jpg` | 2 | **No (`0%`, nude)** | `7` (`2 / 5`) | `0.515` (`0.160`) |
| 12 | `f73v` | Sagittarius | `0134-f73v.jpg` | 2 | **No (`0%`, nude)** | `8` (`3 / 5`) | `0.117` (`0.894`) |
