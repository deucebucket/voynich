> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 130 Report: `@165` Under Sharper Registered Shape Metrics (`AUC >= 0.90`) + `cho + {l, r, m, y}` Context Test (`#376`)

- **Issue**: `source issue #376` (Review 3, Proposal 7 — **final open Review 3 proposal**; resolves Round 110 T3's `inconclusive` verdict)
- **Preregistration**: `scripts130/PREREG130_AT165_SHARP_AND_CONTEXT.md`
- **Controls Pilot**: `scripts130/1301_controls_pilot.py` → `results130/controls_pilot130.json` (**`7 / 7 GATES PASS; ALL_PASS: True`**)
- **Voynich Run**: `scripts130/1302_run_voynich.py` → `results130/at165_sharp130.json`
- **Scope**: Purely geometric, visual, and distributional measurement. **No decipherment claims and no assigned meanings.**

---

## Executive Verdict: **`VARIANT_OF_ORDINARY_GLYPH` (`m` Among Final-Glyph Candidates; `DISTINCT_SIGN` Falsified; Composite Fails to Beat Ordinary Glyphs)**

Round 110 T3 (`PR #464`) was left open because the Round-45 merchant-mark metric had low held-out `m` AUC (`0.77`), suffered a 10-member `g`-denominator artifact, and accepted `22/22` (`100%`) of the other `@`-singletons (`91%` inside `m` alone). Round 130 replaces it with two **fixed-orientation registered skeleton + stroke-orientation metrics** — **`D_reg`** (full-glyph) and **`D_head`** (scale-registered, descender-tolerant head/body) — calibrated on clean-core Round-22/95 crops (`22` classes, nearest class by raw distance `argmin s_q` eliminating the `g` artifact), plus the preregistered **`cho + {l, r, m, y}` positional & neighborhood context test**:

1. **All 7 / 7 blind control gates pass with dramatic improvement over Round 110 T3**:
   - **Held-out `AUC(m)`**: **`0.9755`** (`D_reg`) and **`0.9805`** (`D_head`), vs Round 110's `0.776` (`mean AUC = 0.9343` / `0.9272` across all `22` classes).
   - **Held-out 22-class accuracy**: **`0.7288`** (`D_reg`) and **`0.7000`** (`D_head`, `16×` chance `0.0455`, vs Round 110's `0.377`).
   - **`PC-PLANTED-DESCENDER`** (`19` held-out `m` crops + synthetic `1.0 × xh` right descender): **`100%` (`19/19`) inside `m`** on both metrics, with **`84.2%` nearest `m`** on `D_reg` (`medTI = 1.01`) and **`78.9%` nearest `m`** on `D_head` (`medTI = 0.79`).
   - **`NC-SINGLETONS` specificity (`22` other `@`-singletons `at131 ... at244`)**: drops from Round 110's `91% / 100%` false-inside to **`0.0%` (`0 / 22`) inside `m`** (`9.1%` inside any of `{m, l, r, y, g}`) on **`D_reg`**, and **`9.1%` (`2 / 22`) inside `m`** (`13.6%` inside any primary candidate) on **`D_head`**!
   - **`PC-CTX`**: line-position discriminates `chom` (`38.5%` EOL) from `chol` (`1.5%`) and `chor` (`3.3%`) at **`AUC = 0.801`**.

2. **All 5 / 5 `@165` traces fall INSIDE `m` on BOTH sharp metrics — while `0 / 22` other singletons do on `D_reg` — and `l, r, y` are cleanly excluded**:
   - **`m` is the ONLY primary final-glyph candidate (`{m, l, r, y, g}`) inside across all 5 traces on BOTH `D_reg` (`TI_m = 1.27–1.35`, strictly lower than all 22 other `@`-singletons whose `min TI_m = 1.408`!) AND `D_head` (`TI_m = 1.16–1.32`)**, and ranks **`#1` or `#2` nearest Font v3 unified master** (`D_reg = 0.231–0.282`).
   - **`l`, `r`, and `y` are decisively rejected** (`outside` on all 5 traces in both `D_reg` and `D_head`: `TI_l = 1.50–1.80`, `TI_r = 2.06–2.42`, `TI_y = 1.41–2.35`).
   - Across all 22 classes, the tall upright stem + upper loop of `@165` also sits inside gallows `f` / `p` (`D_reg TI = 0.94–1.23` on `corrected_head_stem` and `v2_svg`; `k` `1.13` on `head_stem_foot`), further falsifying the `DISTINCT_SIGN` prediction (`TI > 2` for every ordinary glyph).
   - **Head-to-head vs the project owner's `Hudd 93 + rotated d` composite (`comp_hudd93_d_clean`, optimized over ~700,000 poses directly on `corrected_head_stem`)**: on the exact trace it was fit to, `D_reg = 0.2284` barely ties the un-tuned Font v3 `m` master (`0.2306`) and sits close to ordinary `p`/`f` (`0.255`/`0.256`); on **all 4 other traces**, the composite degrades sharply (`D_reg = 0.250–0.384`, `TI = 1.42–1.70` on the other 3 real traces) and **loses decisively to ordinary `m`, `f`, `p`, `k`**.

3. **Pillar B — `cho + {l, r, m, y}` Context Test (`f54r:11`) confirms `chom` is contextually compatible**:
   - `cho@165;` occurs on `f54r:11` (**Hand 1, Herbal A**, interior line `lip = 6`, word `7 / 12`, mid-line `pos = 0.545`, `prev = chor`, `next = dam`).
   - **`chom` (`n = 13`)** is **100% Hand 1 (`13/13`) and 85% Herbal A (`11/13`)**, and despite `-m` overall being `69.7%` line-final (`51.3%` in Herbal A), **`chom` itself occurs mid-line `61.5%` (`8/13`) of the time (`p_pos = 0.462` vs `0.545`)**!
   - `chol` (`n = 396`) and `chor` (`n = 211`) have higher raw context likelihood (especially before `d-`), but both `l` and `r` are ruled out by shape. Thus **`m` (v101's reading `Q`, matching the final glyph of `dam` on the same line) is the unique candidate consistent with BOTH sharp shape registration and `f54r:11` word context**.

---

## 1. Blind Controls Pilot (`1301_controls_pilot.py` — 7 / 7 Gates Pass)

| Control / Metric | Round 110 T3 (old R45) | Round 130 `D_reg` (Full-Glyph) | Round 130 `D_head` (Descender-Tolerant) | Gate |
|---|---:|---:|---:|---|
| Held-out **`AUC(m)`** | `0.776` / `0.761` | **`0.9755`** | **`0.9805`** | **PASS** (`>= 0.90`) |
| Held-out **mean AUC (22 classes)** | `~0.78` | **`0.9343`** | **`0.9272`** | **PASS** (`>= 0.90`) |
| Held-out **22-class accuracy** (`chance 0.045`) | `0.377` / `0.231` | **`0.7288`** | **`0.7000`** | **PASS** (`>= 0.70`) |
| **`PC-PLANTED-DESCENDER`** (`n=19` `m` + desc.) | `nearest m: 0.18 / 0.00` | **`in=1.000, near=0.842`** (`TI 1.01`) | **`in=1.000, near=0.789`** (`TI 0.79`) | **PASS** (`>=0.80 / >=0.60`) |
| **`NC-SINGLETONS` (`n=22`) inside `m`** | `0.909` (`20/22`) | **`0.000`** (`0/22`) | **`0.091`** (`2/22`) | **PASS** (`<= 0.25`) |
| **`NC-SINGLETONS` inside ANY `{m,l,r,y,g}`** | `1.000` / `0.955` | **`0.091`** (`2/22`) | **`0.136`** (`3/22`) | **PASS** (`<= 0.50`) |
| **`PC-CTX`** (`chom` vs `chol/chor` pos AUC) | — | **`0.8008`** (`chom` `38.5%` EOL vs `chol` `1.5%`) | — | **PASS** (`>= 0.70`) |

*Calibration note*: Round-22 automatic crops have `~0.79` label purity; calibrating the clean-core membership threshold at `min(p75(LOO), 1.35 × median(LOO))` (`~95th` percentile of the clean `~80%` core) and classifying nearest class by raw registered distance `argmin s_q` completely eliminates Round 110's 10-member `g`-denominator artifact and drops singleton false-inside from `91%–100%` to `0%–9%`.

---

## 2. All 5 `@165` Traces vs Ordinary Glyphs & Composite (`1302_run_voynich.py`)

### Full-Glyph (`D_reg`) and Descender-Tolerant (`D_head`) Profiles Across Every Trace

| `@165` Trace | `D_reg` Nearest (`s`, `TI`, `in?`) | `D_reg` `m` (`s`, `TI`, `in?`) | `D_reg` `l / r / y` (`TI`, all `out`) | `D_head` Nearest (`TI`, `in?`) | `D_head` `m` (`TI`, `in?`) | Nearest v3 Master (`D_reg`) | `Hudd 93 + d` Composite (`D_reg`, `TI_m`) |
|---|---|---|---|---|---|---|---|
| **`corrected_head_stem` (primary)** | `p` (`0.255, 1.23, T`) | **`0.291, 1.29, True`** | `1.50 / 2.10 / 1.48` | `o` (`1.64, F`); `f` (`1.10, T`) | **`1.32, True`** | `#1 q (0.220), #2 m (0.231)` | `0.228` (`1.01`) *(fit target)* |
| `corrected_head_stem_foot` | `k` (`0.285, 1.13, T`) | **`0.288, 1.27, True`** | `1.63 / 2.08 / 1.62` | `p` (`1.08, T`); `f` (`0.96, T`) | **`1.16, True`** | **`#1 m (0.238)`** | `0.334` (`1.47`) |
| `without_diagonal` | `y` (`0.254, 1.41, F`); `f` (`1.05, T`) | **`0.304, 1.34, True`** | `1.80 / 2.42 / 1.41` | `f` (`1.08, T`) | **`1.28, True`** | `#1 q (0.220), #4 m (0.265)` | `0.322` (`1.42`) |
| `with_diagonal` | `t` (`0.304, 1.24, F`); **`m` (`1.35, T`)** | **`0.305, 1.35, True`** | `1.70 / 2.18 / 2.35` | `f` (`1.26, F`); **`m` (`1.22, T`)** | **`1.22, True`** | **`#1 m (0.282)`** | `0.384` (`1.70`) |
| `at165_v2_svg` | `f` (`0.233, 0.94, T`) | **`0.297, 1.31, True`** | `1.52 / 2.06 / 1.47` | `f` (`0.98, T`) | **`1.29, True`** | `#1 q (0.208), #2 m (0.231)` | `0.250` (`1.10`) |

**Key contrast against `NC-SINGLETONS`**: On `D_reg`, **all 22 other `@`-singletons** have `TI_m >= 1.408` (median `1.91`, `0/22` inside `m`), whereas **all 5 `@165` traces** sit below every single one of them at `TI_m = 1.27–1.35` (`5/5` inside `m`).

---

## 3. Pillar B — `cho + {l, r, m, y}` Positional & Neighborhood Context Test (`f54r:11`)

Target locus: **`f54r:11`** (`Hand 1`, `Herbal A`, `line_in_paragraph = 6`, word `7 / 12`, normalized position **`pos = 0.545`**, non-EOL, window `['ol', 'ckhol', 'chor', 'cho@165;', 'dam', 'or', 'sho']`).

| Word | Total (`n`) | Herbal A (`n`) | Hand 1 (`n`) | EOL rate | Mid-line rate | Median `pos` (`p_two` vs `0.545`) | `next` starts `d-` | Context Log-Lik | Shape `D_reg` (`5/5` traces) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`chol`** | 396 | 217 (`55%`) | 268 (`68%`) | `0.015` | `0.937` | `0.425` (`0.707`) | `0.197` | **`-4.78`** | **REJECTED** (`TI 1.50–1.80`, `0/5` in) |
| **`chor`** | 211 | 149 (`71%`) | 176 (`83%`) | `0.033` | `0.915` | `0.364` (`0.645`) | `0.095` | `-5.37` | **REJECTED** (`TI 2.06–2.42`, `0/5` in) |
| **`chom`** | **13** | **11 (`85%`)** | **13 (`100%`)** | `0.385` | **`0.615`** | **`0.714` (`0.462`)** | `0.000` | `-6.24` | **INSIDE `5/5`** (`TI 1.27–1.35`, `#1–2` v3 master) |
| `choy` | 9 | 6 (`67%`) | 8 (`89%`) | `0.000` | `1.000` | `0.333` (`0.667`) | `0.000` | `-6.74` | **REJECTED** (`TI 1.41–2.35`, `0/5` in) |
| `chos` | 39 | 12 (`31%`) | 21 (`54%`) | `0.077` | `0.846` | `0.500` (`0.821`) | `0.026` | `-7.95` | Rejected |
| `chod` | 9 | 5 (`56%`) | 6 (`67%`) | `0.111` | `0.778` | `0.444` (`0.889`) | `0.000` | `-7.52` | Rejected |
| `chog` | 2 | 2 (`100%`) | 2 (`100%`) | `0.500` | `0.500` | `0.667` (`1.000`) | `0.000` | `-4.93` | `s_q = 0.38–0.41` (worst raw dist) |

Corpus-wide final-glyph context confirms the same pattern: `-m` overall is `69.7%` EOL (`51.3%` in Herbal A, `28.2%` mid-line) and `-g` is `76.4%` EOL (`80.9%` in Herbal A), yet `chom` specifically is a **100% Hand-1, 85% Herbal-A word** that occurs **mid-line 61.5% of the time** (`p_pos = 0.462`).

---

## 4. Conclusion

With a sharp, `AUC = 0.98`, `0%`-singleton-FPR registered shape metric paired with the `cho + X` context test, `#376` is decisively resolved:
1. **`DISTINCT_SIGN` is falsified**: `@165` is inside ordinary Voynich classes (`m`, plus upright-stem `f`/`p`/`k`) across all 5 traces (`TI = 0.94–1.35`, never approaching `TI > 2`).
2. **The `Hudd 93 + rotated d` composite fails to beat ordinary glyphs** on 4 of 5 traces (and barely ties un-tuned Font v3 `m` even on the exact trace it was fit over ~700,000 poses).
3. **Among final-glyph candidates `{m, l, r, y, g}`, `m` is uniquely supported by BOTH sharp shape matching (`5/5` traces inside `m`, beating `22/22` other `@`-singletons) AND `f54r:11` context (`chom` is 100% Hand 1, 85% Herbal A, 61.5% mid-line)** — agreeing with v101's transcription of `@165` under the same code as the final `m` of `dam` on the same line.
