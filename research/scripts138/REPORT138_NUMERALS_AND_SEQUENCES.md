> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Report 138: "Where Are the Numbers?" — Five-Arm Audit of Quantity Slots, `daiin`, Zodiac 30-Label Sequences, Margin Sequences, and Quire-Order Gallows (`#170`)

- **Issue**: `source issue #170`
- **Preregistration**: [`PREREG138_NUMERALS_AND_SEQUENCES.md`](PREREG138_NUMERALS_AND_SEQUENCES.md)
- **Scripts**: [`common138.py`](common138.py), [`1381_controls_pilot.py`](1381_controls_pilot.py), [`1382_run_voynich.py`](1382_run_voynich.py)
- **Results**: [`results138/controls_pilot138.json`](../results138/controls_pilot138.json), [`results138/numerals_and_sequences138.json`](../results138/numerals_and_sequences138.json)
- **Scope**: Purely distributional, structural, and sequential measurements. **No decipherment claims and no assigned meanings.**

---

## Executive Verdict: `NO_HIDDEN_NUMERAL_SYSTEM_FOUND (ONE LAYOUT REGULARITY ON f76r/f75v MARGIN SPACING)`

All **`5 / 5`** blind positive and negative controls passed BEFORE any real Voynich numeral test was executed (`PC-NUM-SLOT`: **`100%`** recall `6/6` and **`100%`** power at `p < 0.01` on 3%-rate planted Zipfian quantity words; `NC-NUM-SHUF`: `FPR = 0.10`; `PC-ZOD-NUM`: Roman `1..30` and base-10 positional wheels both recovered at `p = 0.0020`; `NC-ZOD-SHUF`: `FPR = 0.04 / 0.00`; `PC-QUIRE-SEQ`: **`100% / 100%`** power on 70%-faithful 7-cycle openers and ledger vocabulary coupling).

Across all **five preregistered Voynich arms**, **no numeral system, closed-class quantity slot, day-number sequence, or diary/ledger opener sequence is detected**:

1. **Arm 1 — Closed-class quantity/number-word slot search (`NO_NUMERAL_CLASS — RECOVERS -r/-s BEFORE aiin BOUNDARY PHENOMENON`)**:
   - The tightest `6`-word right-context cluster in Voynich running text (`z = +17.31, p = 0.0099`), `stars` recipes (`z = +11.45`), and `herbal+pharma` (`z = +2.67`) is NOT a quantity-word class before recipe units — in all three strata it recovers the orthographic/phonotactic **`-r / -s` word-boundary cluster preceding `aiin / ain / ar`**: `['lkar', 'lor', 's', 'r', 'ches', 'sar']` -> `aiin (100×), ar (29×), ain (27×)` (analogous to `latin_bede`'s `['gente', 'genti', 'prouinciam', 'gentem', 'regem', 'regi']` -> `'anglorum'` at `z = +10.79`).
2. **Arm 2 — `daiin` as candidate number / quantity word (`RULED_OUT_AS_RECIPE_QUANTITY_OR_TALLY`)**:
   - **Dialect confound removed**: Inside **Currier A** (`111` pages), `herbal` (`48.08 / 1k`) and `pharmaceutical` (`41.04 / 1k`) do **not** differ (`chi2 = 1.93, p_page_perm = 0.345`). Inside **Currier B** (`83` pages, `chi2 = 21.87, p = 0.0296`), **`stars` (the recipe section!) has the LOWEST `daiin` rate (`11.02 / 1k`)** while `herbal B` is nearly double (`21.00 / 1k`) — opposite to a recipe quantity word like `ana`.
   - **`i`-stroke family (`dan, dain, daiin, daiiin, daiiiin`)**: `daiin` (`ii`) outnumbers `dain` (`i`) in **every single section (`7/7`) and every single Davis hand (`5/5`)**, while `daiiiin` (`iiii`) is **`0`** everywhere — incompatible with monotonic `1 > 2 > 3 > 4` tallies.
   - **Vs `119` blind herbal plant counts (`results59/counts.json`)**: **`0 / 6`** features survive Holm correction (`leaves rho = +0.010, p_holm = 1.0`; `flowers +0.020, p_holm = 1.0`; `knots +0.032, p_holm = 1.0`; `roots -0.220, p_holm = 0.098`).
3. **Arm 3 — Zodiac 30-figure ring labels as incrementing day numbers `1..30` (`FALSIFIED`)**:
   - **Zero decade (`lag-10`) or pentad (`lag-5`) periodicity** (`all_12`: `lag10 = 0.0686` vs `0.0821` null `p = 0.879`, `lag5 = 0.0571` vs `0.0830` `p = 0.983`; `full_6`: `lag10 = 0.0856` vs `0.0739` `p = 0.281`, `lag5 = 0.0428` `p = 0.981` — vs `0.80–1.00` in Roman/base-10 controls).
   - **Zero cross-folio rotational alignment across the `6` full ~30-label zodiac wheels**: `obs = 0.1734` vs `0.1751` null (`z = -0.33, p = 0.645`).
   - Only a tiny local adjacent edit-distance dip (`0.694` vs `0.710, p = 0.026`; less than `1/20`th of Roman `0.392` or base-10 `0.353`), reflecting ordinary Voynich local label near-copying.
4. **Arm 4 — Margin sequences (`f49v`, `f66r`, `f75v`, `f76r`) (`NO_CROSS_PAGE_SEQUENCE_CARRYOVER; HYPER-REGULAR LINE SPACING ON f76r/f75v`)**:
   - **Facing-page `f75v` (`s l l o r s`) vs `f76r` (`s d q s o l k r s`) LCS**: `obs = 4` vs `3.321` null (`p = 0.355` — **NULL**). Across all `6` pairwise comparisons of `{f49v, f66r_syms, f75v, f76r}`, **`0 / 6`** survive Holm (`f66r_syms | f76r` raw `p = 0.046 -> p_holm = 0.275`).
   - **`f49v` (`26` marks paired 1-to-1 with lines)**: Mark equals line's first glyph only `1 / 26` (`null = 1.04, p = 0.688`), occurs in first word `8 / 26` (`null = 6.99, p = 0.362`), first-char MI marginal (`p = 0.045`, non-Holm).
   - **Genuine physical layout finding — hyper-regular line spacing (ignoring paragraph breaks)**: On `f76r`, the `9` margin marks sit at paragraph-line indices `[3, 5, 7, 10, 13, 16, 20, 23, 28]` (`gaps = [2, 2, 3, 3, 3, 4, 3, 5]`, `CV = 0.297` vs `0.743` random-subset null, **`p_reg = 0.0032`**) with **`0 / 4`** at paragraph starts. On `f75v`, the `6` marks sit on `5` consecutive lines `[1, 2, 3, 4, 5]` (`CV = 0.000` vs `0.662`, **`p_reg = 0.0002`**), **`0 / 5`** paragraph starts.
   - **`f66r` left-margin `15` short words**: `9 / 15` recur in main text (`qokal = 191`, `saiin = 122`, `qor = 21`, `dary = 17`, `ykeol = 14`, `ykaly = 4`, `doly = 3`, `rary = 2`, `saly = 2`); `6 / 15` (`rals, salf, fary, qotesy, qolsa, raral`) are margin-only.
5. **Arm 5 — Paragraph-opener gallows sequence in quire order & ledger coupling (`DEAD_NULL`)**:
   - **Quire-order opener MI**: `lag-1` `0.0357` vs `0.0314` (`z = +0.53, p = 0.271`); `lag-7` `0.0376` vs `0.0339` (`z = +0.42, p = 0.314`); `lag-12` `0.0355` vs `0.0355` (`z = 0.00, p = 0.467`).
   - **Ledger-style vocabulary coupling (`687` paragraphs across `6` `(section, currier)` strata)**: `same - diff Jaccard = -0.00080` vs `-0.00124` null (`z = +0.46, p = 0.313`). Paragraphs opening with the same gallows do not share account/topic vocabulary.

---

## 1. Blind Controls Pilot (`scripts138/1381_controls_pilot.py`)

| Control | Setup | Observed | Gate | Status |
|---|---|---|---|---|
| **`PC-NUM-SLOT`** | `20` seeds planting `6` Zipfian numerals before `8` unit nouns at `3%` rate in `12k` shuffled Voynich | Mean recall **`1.000`** (`6/6`), power **`1.000`** (`20/20` at `p < 0.01`) | `>= 5/6` recall & `p < 0.01` in `>= 90%` | **PASS** |
| **`NC-NUM-SHUF`** | `30` pure shuffled Voynich corpora | `3 / 30` at `p < 0.05` (`FPR = 0.100`) | `FPR <= 0.10` | **PASS** |
| **`PC-ZOD-NUM`** | `12` rotated Roman `1..30` wheels + `12` rotated positional base-10 wheels | Roman `adj = 0.392 (p = 0.002)`, `lag10 = 0.800 (p = 0.002)`; Base-10 `adj = 0.353 (p = 0.002)`, `lag10 = 1.000 (p = 0.002)` | Both `p < 0.005` | **PASS** |
| **`NC-ZOD-SHUF`** | `50` shuffled copies of real zodiac wheels | `FPR = 0.040` (`adj_edit`) / `0.000` (`lag10`) | `FPR <= 0.10` | **PASS** |
| **`PC-QUIRE-SEQ`** | `20` seeds: `70%`-faithful cyclic quire openers + ledger-topic vocab coupling | `power_seq = 1.000`, `power_ledger = 1.000` | Both `>= 0.95` at `p < 0.01` | **PASS** |

---

## 2. Detailed Voynich Tables (`scripts138/1382_run_voynich.py`)

### Arm 1: Closed-Class Right-Context Slot Clusters

| Corpus | `n` tokens | Score (obs / null, `z`) | Winning `6`-Word Cluster | Top-4 Right Neighbours |
|---|---:|---|---|---|
| `voynich_running_all` | 35,070 | `0.1766 / 0.0759` (`z = +17.31`) | `lkar, lor, s, r, ches, sar` | `aiin (100), ar (29), ain (27), ol (21)` |
| `voynich_stars_recipes` | 11,643 | `0.1772 / 0.0840` (`z = +11.45`) | `lor, s, r, sar, otar, lkar` | `aiin (38), ain (13), ar (12), shey (6)` |
| `voynich_herbal_pharma` | 13,889 | `0.1142 / 0.0907` (`z = +2.67`) | `r, s, dar, kor, d, dor` | `aiin (58), chol (16), ar (15), chey (13)` |
| `latin_bede_benchmark` | 35,070 | `0.2020 / 0.0944` (`z = +10.79`) | `gente, genti, prouinciam, gentem, regem, regi` | `anglorum (21), nordanhymbrorum (7), orient. (5), de (3)` |

### Arm 2: `daiin` Within-Dialect Section Rates & `i`-Stroke Counts

- **Currier A (`111` pages)**: `herbal = 48.08 / 1k`, `pharmaceutical = 41.04 / 1k` (`chi2 = 1.93, p_page_perm = 0.345`).
- **Currier B (`83` pages)**: `herbal = 21.00 / 1k`, `cosmological = 18.87 / 1k`, `biological = 12.94 / 1k`, `text_only = 11.05 / 1k`, `stars = 11.02 / 1k` (`chi2 = 21.87, p_page_perm = 0.0296`).
- **`i`-stroke family (`dan : dain : daiin : daiiin : daiiiin`)**: `H1` `15:99:489:12:0`; `H2` `0:57:160:5:0`; `H3` `1:51:133:3:0`; `H4` `0:1:12:0:0`; `H5` `0:2:16:0:0`. `daiin > dain` holds in `7/7` sections and `5/5` hands.
- **Vs `119` blind plant counts**: `flowers rho = +0.020`, `knots +0.032`, `leaves +0.010`, `petals -0.015`, `stems -0.108` (all `p_holm = 1.000`), `roots -0.220` (`p_holm = 0.0985`).

### Arm 3, 4 & 5 Summary

- **Arm 3 (Zodiac 30-label wheels)**: `all_12` `adj_edit = 0.6944` vs `0.7102` (`p = 0.026`), `lag10 = 0.0686` vs `0.0821` (`p = 0.879`), `lag5 = 0.0571` (`p = 0.983`); `full_6` `cross_folio_rot = 0.1734` vs `0.1751` (`z = -0.33, p = 0.645`).
- **Arm 4 (Margin sequences)**: `f75v | f76r` `LCS = 4` vs `3.321` (`p = 0.355`); `f76r` marked-line spacing `gaps = [2,2,3,3,3,4,3,5]` (`CV = 0.297` vs `0.743, p_reg = 0.0032`, `0/4` para starts); `f75v` `gaps = [1,1,1,1]` (`CV = 0.000, p_reg = 0.0002`, `0/5` para starts); `f49v` mark-to-line first glyph `1/26` (`p = 0.688`).
- **Arm 5 (Quire-order gallows openers)**: `MI lag 1/7/12` `z = +0.53 / +0.42 / 0.00` (`p = 0.271–0.467`); ledger vocab coupling across `687` paragraphs `diff = -0.00080` vs `-0.00124` (`z = +0.46, p = 0.313`).
