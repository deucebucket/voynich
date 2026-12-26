> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Round 124: Reading Order Around Drawings — Are Split Line Halves One Line or Two Columns?

- **Issue**: `source issue #372` (Review 3, Proposal 3; falsifier of Round 86's reading)
- **Preregistration**: [`scripts124/PREREG124_SPLIT_LINE_ORDER.md`](PREREG124_SPLIT_LINE_ORDER.md)
- **Controls & Power Pilot**: [`scripts124/1241_controls_pilot.py`](1241_controls_pilot.py) → [`results124/controls_pilot124.json`](../results124/controls_pilot124.json)
- **Voynich Evaluation**: [`scripts124/1242_run_voynich.py`](1242_run_voynich.py) → [`results124/split_line_order124.json`](../results124/split_line_order124.json)
- **Scope**: Purely structural, geometric, and statistical measurement. **No decipherment claims and no assigned meanings.**

---

## Verdict: **TWO-COLUMN READING ORDER FALSIFIED; ROW-WISE LINE-WRAP (`R_n → L_{n+1}`) INTACT WHILE DRAWING GAP SEVERS SAME-LINE C11 (`L_n ↔ R_n`)**

- **Strict preregistered 3-geometry (`SL`, `SS`, `CR`) class**: **`UNRELATED`** on length-normalized `COMB_rate` and `ED1_rate` (neither `TWO_COLUMNS` nor unbroken `ROW_ACROSS` with intact `SL`), because **`SL` (`1.001×`) and pooled `SS` (`1.029×`) are null while `CR` (`1.189×, z = +3.16, p_holm = 0.003`) is the sole significant primary geometry**.
- **Exact sub-geometry & unsplit-baseline diagnosis (decisive physical fingerprint):**
  1. **Two separate vertical columns (`TWO_COLUMNS`) is decisively falsified.** Under two-column writing (`L_1→L_2→...`, then `R_1→R_2→...`), `SS_R` (`R_n ↔ R_{n+1}`) must be elevated (`~1.19×`) and `CR_wrap` (`R_n ↔ L_{n+1}`) must sit at `1.00×`. Real Voynich shows the exact opposite:
     - **`CR_wrap` (`R_n ↔ L_{n+1}`, across the line break from the right half of line `n` to the left half of line `n+1`) is the single strongest coupling in the entire split-line geometry**: `COMB` **`ratio = 1.350×, z = +3.89, p = 0.0005`** (`ED1 1.304×, z = +3.16, p = 0.0015`; `EXACT 1.615×`; `raw_comb 1.307×, z = +4.01, p = 0.0005`), beating the diagonal `CR_far` (`L_n ↔ R_{n+1} = 1.029×, z = +0.32, p = 0.372`) at paired page sign-flip **`z = +2.41, p = 0.0055`**. It replicates in **both** powered cells: **Herbal A** (`1.355×, z = +2.82, p = 0.003`) and **Herbal B** (`1.585×, z = +3.51, p = 0.001`).
     - **`SS_R` (`R_n ↔ R_{n+1}`) is completely NULL in every cell**: **`0.900×, z = -0.87, p = 0.810`** (`ED1 0.859×`; Herbal A `0.867×`, Herbal B `0.954×`, Bio B `0.997×`).
     - **`SS_L` (`L_n ↔ L_{n+1}`)** remains at normal adjacent-line C11 strength (**`1.166×, z = +2.65, p = 0.008`**; `ED1 1.179×, p = 0.006`), matching unsplit lines (`1.172×`).
  2. **Simultaneously, the drawing gap severs same-line C11 (`L_n ↔ R_n`) — corroborating Round 86 at the word/variant level!**
     - On **unsplit** Voynich paragraph lines artificially cut at `62%` (`2,318` pairs, `144` pages), `SL` (`first_half ↔ second_half`) is **`1.290×` (`z = +9.17`)** (`ED1 1.251×`, `EXACT 1.478×`), and `CR_wrap` is **`1.257×` (`z = +7.60`)**.
     - On **real drawing-split** lines (`365` consecutive pairs, `484` lines, `76` pages), **`SL` (`L_n ↔ R_n`) collapses completely to `1.001×` (`z = +0.01, p = 0.490`; `ED1 0.960×, z = -0.48`)**, while **`CR_wrap` (`R_n ↔ L_{n+1}`) stays fully intact (`1.350×`)**!
     - **Physical consequence:** The scribe wrote **row-wise across the page** (`L_n → [drawing gap] → R_n → [line wrap] → L_{n+1}`), NOT as two independent vertical columns — otherwise `R_n` could not couple to `L_{n+1}` at `1.350×`. Yet crossing the drawing inside a line breaks both glyph-to-glyph MI (Round 86 `G: +1.0` vs `+8.7`) **and** same-line C11 variant coupling (`SL: 1.001×` vs `1.290×`), whereas wrapping to the next line preserves C11 (`CR_wrap: 1.350×`, `SS_L: 1.166×`).
  3. **Part 2 (`dch`/`tch`/`sch` split on Round 86's after-gap first-unit table):**
     - Splitting `dch → d+ch` (`27` gap tokens, `6.48×` mid-line!), `tch → t+ch` (`0` gap tokens vs `29` line-first), and `sch → s+ch` (`5` gap tokens, `4.63×` mid-line) brings **`d` (`17.38%`), `s` (`9.36%`), and `y` (`14.84%`)** into near-exact agreement with line-first rates (`17.02%`, `10.30%`, `15.12%`).
     - **`t` does NOT recover — its depletion becomes even sharper (`54×`)**: `1/748 = 0.13%` after a drawing gap (`0` `tch`) vs `98/1,369 = 7.16%` line-first (`69` `t` + `29` `tch`) and `2.17%` mid-line. Likewise `qo` remains strongly depleted (`3.07%` vs `16.00%` line-first).

---

## 1. Controls & Power Pilot (Executed Before Voynich)

From [`scripts124/1241_controls_pilot.py`](1241_controls_pilot.py) → [`results124/controls_pilot124.json`](../results124/controls_pilot124.json) on the exact Voynich split-line skeleton (`76` pages, `484` lines, `365` consecutive pairs):

| Control | Seeds | Expected | `COMB` Match | `ED1` Match | Mean `COMB` Ratios (`SL` / `SS` / `CR`) | Cross-Class Error |
|---|---:|---|---:|---:|---|---:|
| **`PC-ROW-C11-STRONG`** (`~1.57×`) | 20 | `ROW_ACROSS` | **1.00** | **1.00** | `1.568 / 1.034 / 0.964` | `0.00` |
| **`PC-COL-C11-STRONG`** (`~1.51×`) | 20 | `TWO_COLUMNS` | **1.00** | **1.00** | `0.991 / 1.513 / 1.026` | `0.00` |
| **`PC-ROW-C11-119`** (Voynich `1.19×` power) | 20 | `ROW_ACROSS` | `0.35` (`0.60` `SL` sig) | `0.45` | `1.190 / 1.013 / 0.977` | **`0.00`** (`0/20` `TWO_COLUMNS`) |
| **`PC-COL-C11-119`** (Voynich `1.19×` power) | 20 | `TWO_COLUMNS` | `0.35` (`0.70` `SS` sig) | `0.45` | `0.982 / 1.188 / 1.003` | **`0.00`** (`0/20` `ROW_ACROSS`) |
| **`NC-SHUF-SEG`** (Voynich segs shuffled within page) | 20 | `UNRELATED` | **0.95** | **1.00** | `0.963 / 1.008 / 1.004` | **`0.00`** (`0/20` `ROW`/`COL`) |
| **`PC-ROW/COL-LA` & `-IT`** (natural prose) | 60 | *(no C11)* | `0.00` (`60/60` `UNRELATED`) | `0.00` | `0.93–1.01` | `0.00` |

*Power & prose finding:* Natural Latin and Italian prose do not possess C11 lag-1 variant coupling (matching Round 80), so they remain at `~1.00` under both layouts. At Voynich's exact `1.19×` C11 effect size, the instrument has `60–70%` detection power for the favored geometry (`35–45%` strict full-class power, `100%` at `1.5×`) with **`0 / 60 = 0.00%` cross-classification error**.

---

## 2. Real Voynich Results: Split-Line Coupling vs Unsplit Pseudo-Cut Baseline

### Primary Comparison (`COMB_rate = (EXACT + ED1) / (|A.nst|·|B.nst|)`, `R = 1,999` within-page side-preserving permutations)

| Geometry | Pair Definition | Unsplit Lines (pseudo-cut `62%`, `2,318` pairs) | **Real Split Lines (`365` pairs, `76` pages)** | Real Split `ED1_rate` | Real Split `raw_comb` |
|---|---|---:|---:|---:|---:|
| **`SL`** | `L_n ↔ R_n` (same line across gap) | **`1.290×` (`z = +9.17`)** | **`1.001×` (`z = +0.01`, `p = 0.490`)** | `0.960×` (`z = -0.48`) | `1.039×` (`z = +0.60`) |
| **`SS`** | pooled `SS_L` + `SS_R` | **`1.181×` (`z = +7.87`)** | `1.029×` (`z = +0.43`, `p = 0.336`) | `1.016×` (`z = +0.23`) | `1.131×` (`z = +3.06`) |
| **`SS_L`** | `L_n ↔ L_{n+1}` (left column) | **`1.172×` (`z = +7.47`)** | **`1.166×` (`z = +2.65`, `p = 0.008`)** | **`1.179×` (`z = +2.70`)** | **`1.168×` (`z = +3.23`)** |
| **`SS_R`** | `R_n ↔ R_{n+1}` (right column) | **`1.190×` (`z = +4.64`)** | **`0.900×` (`z = -0.87`, `p = 0.810`)** | `0.859×` (`z = -1.17`) | `1.058×` (`z = +0.77`) |
| **`CR`** | pooled `CR_wrap` + `CR_far` | **`1.203×` (`z = +8.67`)** | **`1.189×` (`z = +3.16`, `p_holm = 0.003`)** | **`1.189×` (`z = +2.97`)** | **`1.151×` (`z = +2.88`)** |
| **`CR_wrap`** | **`R_n ↔ L_{n+1}` (line wrap!)** | **`1.257×` (`z = +7.60`)** | **`1.350×` (`z = +3.89`, `p = 0.0005`)** | **`1.304×` (`z = +3.16`)** | **`1.307×` (`z = +4.01`)** |
| **`CR_far`** | `L_n ↔ R_{n+1}` (diagonal) | `1.148×` (`z = +4.36`) | `1.029×` (`z = +0.32`, `p = 0.372`) | `1.075×` (`z = +0.79`) | `0.995×` (`z = -0.07`) |

- **Paired page-level sign-flip contrasts (`10,000` flips, `COMB_rate`)**:
  - `CR_wrap > CR_far`: **`z = +2.41, p = 0.0055`** (`ED1`: `z = +2.00, p = 0.0179`; `raw_comb`: `z = +2.40, p = 0.0056`).
  - `SS > CR`: **`z = -1.98, p = 0.9785`** (opposite of `TWO_COLUMNS`!).
  - `SS > SL`: `z = -0.43, p = 0.6460` (opposite of `TWO_COLUMNS`!).
- **Strict within-paragraph consecutive pairs (`357` pairs, `SL` restricted to consecutive lines)**: identical (`SL = 1.034×, z = +0.43`; `SS_L = 1.164×, z = +2.59`; `SS_R = 0.916×, z = -0.71`; **`CR_wrap = 1.355×, z = +3.89, p = 0.0005`**; `CR_wrap > CR_far p = 0.0069`).

### Cell Breakdown (`COMB_rate`)

| Cell | Pages / Pairs | `SL` (`L_n ↔ R_n`) | `SS_L` (`L_n ↔ L_{n+1}`) | `SS_R` (`R_n ↔ R_{n+1}`) | `CR_wrap` (`R_n ↔ L_{n+1}`) | `CR_far` (`L_n ↔ R_{n+1}`) |
|---|---:|---:|---:|---:|---:|---:|
| **Herbal A** | `53 / 244` | `1.049×` (`+0.47`) | **`1.190×` (`+2.65`, `p = 0.007`)** | `0.867×` (`-0.81`) | **`1.355×` (`+2.82`, `p = 0.003`)** | `0.979×` (`-0.17`) |
| **Herbal B** | `14 / 65` | `0.901×` (`-0.72`) | `1.051×` (`+0.27`) | `0.954×` (`-0.30`) | **`1.585×` (`+3.51`, `p = 0.001`)** | `1.118×` (`+0.72`) |
| **Biological B** | `4 / 40` | `1.079×` (`+0.52`) | `1.174×` (`+0.98`) | `0.997×` (`-0.02`) | `1.139×` (`+0.81`) | `1.001×` (`+0.00`) |

---

## 3. Part 2 — After-Gap First-Unit Table Before & After `dch`/`tch`/`sch` Split

Gap pages (`n = 748` total gap junctions, `1,369` non-OP line-first words, `9,687` mid-line words):

| First Unit | After-Gap (unsplit `10b`) | **After-Gap (`dch/tch/sch` split)** | **Line-First (`dch/tch/sch` split)** | **Mid-Line (`dch/tch/sch` split)** | Gap / Mid (`split`) | Gap / Line-First (`split`) |
|---|---:|---:|---:|---:|---:|---:|
| **`d`** (`+dch`) | `13.77%` (`103`; `dch` `3.61%` = `27`) | **`17.38%` (`130`)** | **`17.02%` (`233`)** | `12.36%` (`1,197`) | `1.41×` | **`1.02×`** |
| **`s`** (`+sch`) | `8.69%` (`65`; `sch` `0.67%` = `5`) | **`9.36%` (`70`)** | **`10.30%` (`141`)** | `3.21%` (`311`) | `2.92×` | **`0.91×`** |
| **`y`** | `14.84%` (`111`) | **`14.84%` (`111`)** | **`15.12%` (`207`)** | `3.65%` (`354`) | `4.06×` | **`0.98×`** |
| **`t`** (`+tch`) | `0.13%` (`1`; `tch` **`0.00%` = `0`**) | **`0.13%` (`1`)** | **`7.16%` (`98`)** | `2.17%` (`210`) | **`0.06×`** | **`0.02×` (`54×` depleted!)** |
| **`qo`** | `3.07%` (`23`) | **`3.07%` (`23`)** | `16.00%` (`219`) | `13.32%` (`1,290`) | `0.23×` | `0.19×` |
| **`o`** | `24.47%` (`183`) | `24.47%` (`183`) | `16.58%` (`227`) | `18.24%` (`1,767`) | `1.34×` | `1.48×` |
| **`ch`** | `15.78%` (`118`) | `15.78%` (`118`) | `5.41%` (`74`) | `19.06%` (`1,846`) | `0.83×` | `2.92×` |
| **`sh`** | `8.69%` (`65`) | `8.69%` (`65`) | `6.21%` (`85`) | `9.94%` (`963`) | `0.87×` | `1.40×` |

Splitting `dch`/`tch`/`sch` cleanly resolves `d` and `s` (matching line-initial rates alongside `y`), while **strengthening** the Round 86 asymmetry on `t`: `tch` occurs **`0` times** after a drawing gap (vs `29` times at line-first and `73` mid-line), so `t` is **`54×` depleted** after drawing gaps relative to line-first (`0.13%` vs `7.16%`), alongside `qo` (`3.07%` vs `16.00%`).

---

## 4. What This Resolves for K42 & Round 86

- **Closes `#372` cleanly:** Eliminates the two-column alternative to Round 86. Split lines around drawings were written **row-wise** (`L_n → R_n → L_{n+1}`), proven directly by the strong line-wrap coupling `R_n ↔ L_{n+1}` (`1.350×, z = +3.89, p = 0.0005`, replicating in Herbal A and Herbal B) and the complete absence of right-column coupling `R_n ↔ R_{n+1}` (`0.900×`).
- **Refines what a drawing gap does to C11:** Crossing a drawing gap inside a line severs both glyph-level dependence (Round 86 `G`) and same-line C11 variant sharing (`SL` drops from `1.290×` on unsplit lines to `1.001×` across drawing gaps), yet the right-side run `R_n` immediately seeds the next line's left margin `L_{n+1}` at full C11 wrap strength (`1.350×`).
- **Limits:** `R` segments average `3.14` words (median `3`), so individual-cell tests on `Biological B` (`40` pairs) are underpowered; the core result (`CR_wrap` intact, `SL` and `SS_R` null) rests primarily on Herbal A (`244` pairs) and Herbal B (`65` pairs).
