> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 113B — Full 213-Page Objects, Pass-2 Accounting, Unpaint `U2` Repair (`30/30`), & Addenda A–D (`#478`)

- **Date:** 2026-11-23
- **Parent Interim Report (preserved intact):** `scripts113/REPORT113_PAGE_ACCOUNTING.md` (tag `round-113-interim`)
- **Primary Code Fixes:** `scripts113/unpaint113.py` (Ledger Row 53 `U2` fix), `scripts113/1141_two_arm_motif.py` (Ledger Row 53 10%-FPR template bank + ImageMagick 7 SVG argument-order fix), `scripts113/shape113.py` (cached glyph skeleton & distance transforms for `best_glyph`, mathematically identical ~500× speedup).
- **Primary Outputs:** `data113/objects.json` (`3,130` full-book entries), `data113/reconcile_data56.json`, `data113/accounting/` (`213/213` Pass-2 pages), `results113/unpaint_u2.json`, `results113/unpaint_u1.json`, `results113/writing_in_drawings.json`, `results113/roots_as_script.json`, `results113/two_arm_motif.json`, `results113/eye_d1_key.json`.
- **Strict Scope:** Image geometry, colour, and shape measurements only — zero decipherment claims, zero assigned meanings, zero plant/object identifications.

---

## Executive Summary & Gate Calls

| Gate / Addendum | Target | Observed (Round 113B) | Verdict |
|---|---|---|---|
| **`U2` (Unpaint negative control, `n = 30`)** | `>= 99%` unchanged on all 30 clean pages | **`30 / 30` PASS**, `mean_unchanged = 0.99743`, `min = 0.99177` (repaired from `0/30`, `mean 0.94966`) | **PASS (`U2_pass = true`)** |
| **`U1` (Synthetic wash positive control, `n = 240`)** | Wash centreline `F >= 0.793` | `unpaint` wash `mean_f = 0.8714` `[0.8520, 0.8906]` (up from `0.8678`, beats `round24 0.8653`); `no_unpaint` stays `0.8817` (`-0.0103`) | **THRESHOLD MET (`U1_pass = true`), CONTROL TRAILS `no_unpaint`** |
| **Full `1133_objects` & `S2` (`data56` recall, `n = 1,058`)** | Recall `>= 70%` | **`3,130` entries** across 213 pages (`455` objects, `2,286` parts, `389` small); `data56` recall **`13.71%`** (`14.65%` with small) | **FAIL (`S2` not met)** |
| **Pass-2 Page Accounting & `A1` (`213/213`, `204/204` `v2`)** | Overall `>= 98%`, median `>= 98%` | Overall **`90.903%`**, median **`91.961%`**, `0 / 213 >= 98%` (`drawing_ink` rose `11.7% -> 23.2%`) | **NOT MET** (`A2/S1/U3` human blind checks remain pending) |
| **Addendum A (`writing_in_drawings.json`)** | Planted positive recall + beat `null a`/`null b` | Positive recall **`11 / 48 = 22.92%` (`pass_ = false`)**; `null b` `48.63%`/window; pre-1500 herbals `68.45%`/cand (`4.49/1e5 px`) vs Voynich `73.04%`/cand (`9.91/1e5 px`) | **NOT CERTIFIED (positive control failed)** |
| **Addendum B (`roots_as_script.json`)** | Positive `P` passes + roots beat `N1`/`N2` | **`P_pass = false`** (`P_median = 1.5696` vs `N1_p10 = 0.7785`); descriptive: Voynich roots (`1.5011`, `n=316`) vs `N1` (`1.4715`, `p=0.9748`) and `N2` (`1.6021`, `p=0.2370`) NULL; named `f2r` 64th–99.5th pct `N1` | **NOT CERTIFIED (positive control failed; descriptive NULL)** |
| **Addendum C (`two_arm_motif.json`)** | FPR `<= 10%` + Fisher `p < 0.01` & RR CI `> 1` | Calibrated `T = 2.0659` (`72` templates, **`FPR = 10.0%`**, **`recall = 84.0%`**; repaired from `41%` FPR); Voynich plant zones **`71 / 522 = 13.6%`** (`0.0506/1k px`) vs pre-1500 herbals **`12 / 39 = 30.8%`** (`0.4317/1k px`), Fisher `p = 0.9980`, RR **`0.1132 [0.0621, 0.2065]`**; named examples `0/5` | **NOT OVER-REPRESENTED (cleanly calibrated)** |
| **Addendum D (`eye_d1_key.json`)** | Zodiac candidate sheets | **`256` figure candidates** (`245` `data56`, `11` `r113`) across all 8 zodiac images / 12 diagrams | **CANDIDATES READY** (blind eye passes pending) |

---

## 1. Unpaint Repair (`unpaint113.py`, Ledger Row 53)

Round 113 interim failed `U2` (`0 / 30` clean pages `>= 99%` unchanged, `mean 0.94966`, `min 0.91963`). Root causes were: (i) low-posterior yellowish parchment borders flagged by `cls24` and `post >= 0.5`, (ii) `7×7` close + `7×7` dilation expanding into clean vellum, and (iii) unmasked Gaussian feathering (`sigma = 1.5`) bleeding a halo outside the paint mask `R`.

**Fix in `scripts113/unpaint113.py`:**
1. Require `v2` `paint_posterior >= 0.25` on `cls24` paint classes and `post >= 0.78 & C >= 16.0` on dark ink-as-paint.
2. Remove isolated half-res specks `< 140` px before upsampling.
3. Replace `7×7` close + `7×7` dilate with a tight `(3, 3)` morphological close only.
4. Keep Gaussian feathering strictly inside `R` (`np.where(R[..., None], np.maximum(a, 0.85), 0.0)`) so zero non-paint pixels outside `R` are modified.

**Validation results:**
- **`U2` (`results113/unpaint_u2.json`, 30 clean pages):** **`30 / 30` PASS (`U2_pass = true`)**, `mean_unchanged = 0.99743`, `min_unchanged = 0.99177` (`f83r`), `max_unchanged = 0.9999` (`f106r`, `f73r`).
- **`U1` (`results113/unpaint_u1.json`, 240 synthetic wash crops):** `unpaint` wash `mean_f = 0.8714` `[0.8520, 0.8906]` (`mean_p = 0.8510`, `mean_r = 0.9284`, **`U1_pass = true`**), improving `+0.0036` over interim (`0.8678`) and beating `round24` (`0.8653`), while still trailing `no_unpaint` (`0.8817`, gap narrowed from `-0.0139` to `-0.0103`).

---

## 2. Full 213-Page Object Catalogue (`1133_objects.py`) & Pass-2 Page Accounting (`1131_accounting.py --pass 2`)

- **Objects (`data113/objects.json`):** Running `1133_objects.py` across all 213 SAM-segmented pages produced **`3,130` entries** (`455` objects, `2,286` parts, `389` small objects), replacing the interim 5-page dev slice (`35` entries).
- **`data56` reconciliation (`S2`, `data113/reconcile_data56.json`):** `13.71%` recall (`14.65%` including small objects) across `1,058` entries on 48 pages — **FAIL** vs `>= 70%` target, reflecting granularity mismatch between SAM whole-plant/part trees and `data56`'s fine-grained object boxes.
- **Pass-2 Page Accounting (`data113/accounting/`, 213/213 pages; `204` `v2` strokes + `9` binding/cover images):**
  - Total marked pixels (0.5×): `86,068,824`; unaccounted: `7,829,650`.
  - Overall accounted: **`90.903%`**; median page: **`91.961%`**; min: `63.198%` (`72v-part`, improved from `56.532%` on `f103r` in Pass 1); max: `97.948%` (`tail`); **`0 / 213 >= 98%`** (**A1 NOT MET**).
  - Class redistribution under `v2` strokes + Pass-2 polygons: `paint:green` `27.359%` (`23.55M`), `drawing_ink` **`23.240%`** (`20.00M`, doubled from Pass 1's `11.714%`), `text` `22.729%` (`19.56M`), `unaccounted` `9.097%` (`7.83M`), `paint:red_brown` `6.647%`, `paint:yellow_ochre` `6.057%`, `paint:blue` `3.057%`, `label_text` `0.894%`, `margin_addition` `0.466%`, `stain_damage` `0.453%`.
  - Section overall / median % accounted: `herbal` `93.062% / 92.865%` (`n=128`), `binding` `92.772% / 93.140%` (`9`), `bath` `89.881% / 90.023%` (`20`), `cosmo` `89.516% / 86.950%` (`2`), `pharma` `89.514% / 89.511%` (`12`), `stars` `88.974% / 89.866%` (`24`), `rosettes` `82.356% / 87.215%` (`4`), `astro_zodiac` `76.347% / 75.527%` (`14`).

---

## 3. Exploratory Addenda A–D

### 3.1 Addendum A: Writing in Drawings (`results113/writing_in_drawings.json`)
- **Performance fix (`scripts113/shape113.py`):** Cached font-v3 glyph skeletons and Euclidean distance transforms in `best_glyph()` (mathematically identical to per-pair chamfer, eliminating 5.4M redundant skeleton thinnings).
- **Controls:** Planted positive control (`48` font-v3 glyphs planted inside leaves/plants) recovered only **`11 / 48` (`22.92%`, `pass_ = false`)**, while `null b` random 1-pitch drawing-ink windows fired on **`23,787 / 48,915` (`48.63%`)**, and `null a` pre-1500 dated herbals fired **`766 / 1,119` (`68.45%` per candidate; `4.489` flags per `1e5` full px)**.
- **Voynich descriptive census (`3,130` objects):** `30,240` flags (`73.04%` per candidate; `9.908` per `1e5` full px; `998,307` known-text px overlapping object polygons). **Verdict: not certified (positive control failed; detector cannot separate real text from drawing-ink clutter).**

### 3.2 Addendum B + Amendment B-1: Drawn Roots as Script (`results113/roots_as_script.json`)
- **Controls (`4,144` scored shapes):** Positive control `P` (`40` real ink segments + stem, median `1.5696`) fails to beat `N1_p10` (`0.7785`) -> **`P_pass = false` (`not certified: positive control failed`)**.
- **Descriptive distributions:**
  - Voynich roots (`n = 316`, median `1.5011`) vs `N1` random non-root drawing windows (`n = 1,421`, median `1.4715`): Mann-Whitney `U = 240,291`, `p = 0.9748`, `P(root < N1) = 0.4649`.
  - Voynich roots (`1.5011`) vs `N2` pre-1500 dated herbal roots (`n = 19`, median `1.6021`): `U = 2,708`, `p = 0.2370`, `P(root < N2) = 0.5490`.
  - **Named `f2r` root (Amendment B-1):** `f2r_root_whole` `d = 1.6467` (`rot90`, `word:cthaiin`, 63.9th pct Voynich / 64.1th `N1` / 57.9th `N2`), `owner4` `d = 3.2947` (`rot180m`, 98.7th / 99.5th / 100th); `f2r_root_centre` `d = 2.2844` (`rot90m`, 93.7th / 95.9th / 100th), `owner4` `d = 2.9452` (`rot180`, 98.7th / 99.4th / 100th).

### 3.3 Addendum C: Two-Arm Curl Motif (`results113/two_arm_motif.json`, Ledger Row 53)
- **Calibration & SVG Fixes (`1141_two_arm_motif.py`):** Restricted the template bank to genuine curled two-arm motifs on a base (`b >= 0.5`, `phi >= 90°`, `72` templates) and locked `T = min(T_neg10, T_pos90) = 2.0659`, cutting false alarms from `41.0%` down to **`10.0%`** at **`84.0%`** positive recall (`pos_median = 1.5198`, `neg_median = 3.0046`). Fixed ImageMagick 7 CLI argument ordering (`<input>` before `-flatten`) and local temp dir in `svg_mask()` so all `947` period SVGs rasterized cleanly with zero failures.
- **Hit rates by source:**

| Source | `n` | Hits (`s <= 2.0659`) | Share | Outward / Inward |
|---|---:|---:|---:|---:|
| **`H` (pre-1500 dated herbals, null)** | 39 | 12 | **30.77%** | 1 / 11 |
| `D_cipher` (1379–1450 ciphers) | 332 | 67 | 20.18% | 7 / 60 |
| `D_briquet` (1350–1450 watermarks) | 251 | 48 | 19.12% | 1 / 47 |
| **`V_root` (Voynich plant roots)** | 260 | 46 | **17.69%** | 2 / 44 |
| `V_whole` (all Voynich objects) | 3,130 | 395 | 12.62% | 23 / 372 |
| `D_homeyer` (Lübeck house marks) | 364 | 43 | 11.81% | 19 / 24 |
| **`V_top` (Voynich plant tops)** | 262 | 25 | **9.54%** | 4 / 21 |
| `R` (Voynich red marks) | 38 | 2 | 5.26% | 0 / 2 |
| `G` (Font v3 glyphs) | 130 | 4 | 3.08% | 0 / 4 |
| `D_merchant` (Bristol marks) | 488 | 1 | 0.20% | 0 / 1 |
| **`named` (`f2r` root + 4 `f1r` red marks)** | 5 | **0** | **0.00%** | 0 / 0 |

- **Over-representation test (`V_root + V_top` vs `H`):** **`not over-represented at the stated rule`** — Voynich `71 / 522` (`13.6%`, `0.0506 / 1,000 px`) vs pre-1500 herbals `12 / 39` (`30.8%`, `0.4317 / 1,000 px`), Fisher one-sided `p = 0.9980` (`OR = 0.3542`), Poisson rate ratio **`0.1132 [0.0621, 0.2065]`** (root-only `46/260` vs `8/19`, `p = 0.9961`; top-only `25/262` vs `4/20`, `p = 0.9585`). All 5 named examples miss (`s = 2.9423–3.6915 > 2.0659`).

### 3.4 Addendum D: Zodiac Headwear Candidates (`results113/eye_d1_key.json`)
- Generated **`256` figure candidates** (`245` from `data56`, `11` from `r113`) across all 8 zodiac images (`71v-and-72r`: `72`, `72v-part`: `37`, `f73r`: `30`, `70v-part`: `29`, `72v-part-2`: `29`, `f73v`: `25`, `70v-part-2`: `18`, `f71r`: `16`) and blind sheets under `var/r113/eye/d1/`. Manual blind human passes (`A2`, `S1`, `U3`, `D1`) remain explicitly deferred as human-eye validation tasks.
