> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Report 143: Rosettes Foldout (`f85–f86` / `fRos`) — Full-Res Castle Merlon Verification, ZL Coding, Label-Register Classification, Recurrence Elsewhere in the Book, and 9-Rosette Topology (`#121`)

- **Issue**: `source issue #121`
- **Preregistration**: [`PREREG143_ROSETTES_FOLDOUT.md`](PREREG143_ROSETTES_FOLDOUT.md)
- **Scripts**: [`1431_controls_pilot.py`](1431_controls_pilot.py), [`1432_run_rosettes.py`](1432_run_rosettes.py)
- **Results**: [`results143/controls_pilot143.json`](../results143/controls_pilot143.json), [`results143/rosettes_foldout143.json`](../results143/rosettes_foldout143.json), [`results143/rosettes_overview.jpg`](../results143/rosettes_overview.jpg), [`results143/castle_R3_native.jpg`](../results143/castle_R3_native.jpg), [`results143/castle_R9_native.jpg`](../results143/castle_R9_native.jpg)
- **Scope**: Visual architectural verification, graph topology, codicological coding audit, and distributional lexical tests. **No decipherment claims and no assigned meanings.**

---

## Executive Verdict

All **`3 / 3`** blind controls passed BEFORE evaluating real `fRos` text (`PC-REG-CLASS`: **`100%`** label vs prose separation; `PC-ROS-LINK`: **`100%`** power at `p < 0.01` on `12` planted shared rare labels; `NC-ROS-SHUF`: `FPR = 0.100 <= 0.10`).

1. **Arm 1 — Full-Res Architectural Verification & 9-Rosette Topology**:
   - **Swallow-tail (Ghibelline) merlons 100% verified at 1:1 native resolution (`results143/castle_R3_native.jpg`)**: Top-Right Rosette `R3` (9 o'clock wall) carries unmistakable V-notched swallow-tail battlements (*merli a coda di rondine*, characteristic of 14th–15th c. Northern Italy and the South-Alpine corridor) along two tiered curtain walls, with a tall central spire, blue portal dot, and flanking turrets. A second 3-spired walled town sits inside the `R3–R6` causeway, and Bottom-Right Rosette `R9` (`results143/castle_R9_native.jpg`) depicts a walled fortress with `12–13` parallel crenellated/tiled ramparts, a blue X-roofed central keep with cupola, `4` projecting towers separating text blocks (`Pb`), and an outer arcaded wall.
   - **Consistent `3 × 3` grid & radial symmetries (`results143/rosettes_overview.jpg`)**: `9` rosettes (`R1..R9`, larger central `R5`) joined consistently by `10` grid causeways/channels (`R1–R2, R2–R3, R1–R4, R4–R7, R2–R5, R5–R8, R3–R6, R6–R9, R7–R8, R8–R9`) plus `4` corner diagonal projections toward `R5`. Symmetric radial counts: **`R2 = 12`** blue rays / `12` gold starry wedges / `12` outer arches; **`R4 = 12`**-petal starburst; **`R8 = 8`** blue rays / `8` gold starry wedges; **`R7 = 8`**-lobed beaded core.

2. **Arm 2 — ZL Coding & Label-Register Classification (`ALL fRos DIAGRAM TEXT = C9 LABEL REGISTER`)**:
   - ZL codes `fRos` (`539` tokens) as **`157` labels (`@L0/+L0`)**, **`343` circular ring tokens (`@Cc/=Cc/+Ca`)**, and **`39` corner-box tokens (`@Pb/+Pb/*Pb`)**, while the reverse/adjacent panels of the same foldout (`f85r1, f86v3, f86v5, f86v6`, `1,508` tokens) are ordinary running paragraph prose (`@P0/+P0`).
   - **Both `fRos` labels AND `fRos` circular rings sit cleanly inside the manuscript's `o-/no-qo` label register (C9)**, sharply contrasting with the prose written on the reverse side of the exact same foldout:
     - `fRos_L` (`157` tok): `o- = 61.8%`, `ot/ok- = 29.3%`, **`qo- = 0.6%`** (`JSD(Labels) = 0.0177` vs `JSD(Prose) = 0.1585`)
     - `fRos_C` (`343` tok): `o- = 61.2%`, `ot/ok- = 30.6%`, **`qo- = 1.7%`** (`JSD(Labels) = 0.0151` vs `JSD(Prose) = 0.1455`)
     - `fRos_P` (`39` box tok): `o- = 48.7%`, `qo- = 10.3%` (`JSD(Labels) = 0.0441` vs `0.0657`)
     - Reverse-side foldout prose (`1,508` tok): `o- = 25.3%`, `ot/ok- = 11.3%`, **`qo- = 14.0%`** (`JSD(Prose) = 0.0039` vs `JSD(Labels) = 0.1110`)

3. **Arm 3 — `fRos` Vocabulary Recurrence Elsewhere in the Manuscript (`PAN-MANUSCRIPT LABEL VOCABULARY; NO SINGLE-SECTION COUPLING`)**:
   - **`211 / 352` (`59.9%`)** of multi-glyph `fRos` word types occur in Voynich running text (`175` in `stars`, `167` in `herbal`, `115` in `biological`, `93` on the reverse foldout prose `f85/f86`, `74` in `pharmaceutical`, including `70` rare words with `run = 1–3`).
   - Against the pooled cross-section label permutation null (`NULL_SEC_POOL_PERM`, `100%` power), **`0 / 5`** target label sections show specific vocabulary coupling with `fRos`: `zodiac` (`41` shared, `z = -0.83, p_holm = 1.0`), `biological` (`29`, `z = +1.23, p_holm = 0.595`), `astronomical` (`25`, `z = +0.34, p_holm = 1.0`), `cosmological` (`15`, `z = +0.61, p_holm = 1.0`), and `pharmaceutical` (`27`, `z = -2.31, p_holm = 1.0`).

---

## 1. Arm 2 & Arm 3 Summary Tables (`scripts143/1432_run_rosettes.py`)

### Register Classification (`fRos` vs Book Labels & Reverse-Side Foldout Prose)

| Group | `n` Tokens (`types`) | `o-` | `ot/ok-` | `qo-` | `JSD(Labels)` | `JSD(Prose)` | Class |
|---|---:|---:|---:|---:|---:|---:|---|
| **`fRos_L_labels`** | 157 (143) | `0.618` | `0.293` | **`0.006`** | **`0.0177`** | `0.1585` | **LABEL_REGISTER** |
| **`fRos_C_rings`** | 343 (217) | `0.612` | `0.306` | **`0.017`** | **`0.0151`** | `0.1455` | **LABEL_REGISTER** |
| `fRos_P_boxes` | 39 (37) | `0.487` | `0.256` | `0.103` | `0.0441` | `0.0657` | LABEL_REGISTER (mild prose pull) |
| `ref_other_labels` | 961 (674) | `0.552` | `0.363` | `0.009` | `0.0000` | `0.1294` | LABEL_REGISTER |
| `ref_foldout_prose` (`f85/f86`) | 1,508 (720) | `0.253` | `0.113` | **`0.140`** | `0.1110` | **`0.0039`** | **PROSE_REGISTER** |
| `ref_book_prose` | 35,031 (7,700) | `0.205` | `0.111` | **`0.148`** | `0.1294` | **`0.0000`** | **PROSE_REGISTER** |

### `fRos` Label+Ring Recurrence vs Other Label Sections (`NULL_SEC_POOL_PERM`, `N = 2,000`)

| Target Label Section | Shared Types | `IDF` Overlap | Null Mean | `z` | `p_holm` |
|---|---:|---:|---:|---:|---:|
| `zodiac` | `41` | `100.94` | `111.25` | `-0.83` | `1.0000` |
| `biological` | `29` | `57.13` | `45.52` | `+1.23` | `0.5947` |
| `pharmaceutical` | `27` | `57.86` | `85.49` | `-2.31` | `1.0000` |
| `astronomical` | `25` | `57.23` | `53.68` | `+0.34` | `1.0000` |
| `cosmological` (non-`fRos`) | `15` | `27.77` | `23.41` | `+0.61` | `1.0000` |
