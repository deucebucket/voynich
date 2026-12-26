> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 125: Currier A vs B — Edges and Cores with an Entropy-Calibrated Ratio (Round 84b)

- **Issue**: `source issue #374` (Review 3, Proposal 5; revises Round 84)
- **Date**: 2026-11-24
- **Scope**: Purely structural and information-theoretic measurement. **No decipherment claims and no assigned meanings.** "Edge" and "core" denote positional substrings of EVA unit sequences.
- **Blind rule**: All positive (`PC-E`, `PC-C`, `PC-B`, `PC-LE`, `PC-LC`, `PC-LS`) and negative (`NC-AA`, `NC-BB`, `NC-L`) controls (`scripts125/1251_controls_pilot.py`) are executed and audited BEFORE computing any real Voynich Currier A vs B numbers (`scripts125/1252_run_voynich.py`).

## 1. Motivation (from Review 3 & Round 84)

Round 84 (`scripts84/REPORT84_AB_EDGES_CORES.md`) classified Currier A vs B as `CORE` using the raw ratio `R_raw = E_IF / E_core = 0.0383 / 0.2130 = 0.18 <= 1/3` under single-glyph edges (`D74`). Review 3 (`review/REVIEW_80_94.md` §5, issue `#374`) identified two defects in that label:
1. **Entropy-scale bias**: Core entropy is `H(C) ~ 9.04 bits`, while single-glyph edge configuration entropy is `H(IF) ~ 3.66 bits`. Because raw excess JS scales with component entropy, `R_raw` structurally favors `CORE` — so strongly that Round 84's own **both-planted control (`PC-B`) misread as `CORE` at `R_raw = 0.12`**.
2. **Decomposition sensitivity**: Under 3-glyph edges (`D74x`), Round 84's own ratio jumped to `R_raw = 1.98` (`BOTH`).

## 2. Primary Metric & Multi-Length Edge Inventories

- **Data**: `voynich_running` `10b` (`Currier A`: `11,336` tokens / `28` bifolium blocks; `Currier B`: `23,184` tokens / `21` bifolium blocks; Herbal stratum: `A = 8,029` tokens / `24` blocks, `B = 3,476` tokens / `8` blocks), loaded identically to Round 84 (`common75.voynich()`). The uncertified Round 84 swap test is **dropped** per `#374`.
- **Three edge-length decompositions (`maxl = 1, 2, 3`)** derived strictly from the Round 74 positional-exclusivity rule (`common84.inventory_x(words, maxl=L, thr=0.70, nmin=100)`):
  - `L = 1` (single-unit edges; also report fixed Round-74 `D74` alongside for exact comparison)
  - `L = 2` (up to 2-unit edges)
  - `L = 3` (up to 3-unit edges, matching Round 84 `D74x`)
  - All three (`L = 1, 2, 3`) are evaluated on **both** pooled Currier A vs B and the Herbal stratum (Herbal A vs Herbal B).
- **Entropy-calibrated excess JS per bit (primary metric)**:
  - For each component `X in {I, F, IF, C, W}`, compute pooled plug-in Shannon entropy `H(X)` (in bits) over the pair's token distribution (plus Miller-Madow `H_MM(X)` as secondary sensitivity).
  - Run **`R = 499` bifolium-block label permutations** (`BlockCounts` from `common84.py`) to obtain `JS_obs(X)`, `JS_null_mean(X)`, `JS_null_sd(X)`, `E_X = JS_obs(X) - JS_null_mean(X)`, `z_X`, and exact permutation p-value `p_perm(X) = (1 + #{null >= obs}) / (R + 1)`.
  - Compute normalized excess JS per bit of component entropy:
    `E_cal(X) = E_X / H(X)`
  - **Primary ratio**:
    `R_cal = E_cal(IF) / E_cal(C) = (E_IF / H(IF)) / (E_C / H(C))`
    (also reporting `R_cal_MM` using `H_MM` and uncalibrated `R_raw = E_IF / E_C` for comparison).

## 3. Classification & Multi-Length Agreement Rule

- Significance gate `differs(X)`: `z_X >= 3.0`, `p_perm(X) < 0.05`, and Holm-significant across the 5 components `{I, F, IF, C, EC}` (`alpha = 0.05` on normal-tail `p` and checked on `p_perm`).
- Single-length classification on `R_cal`:
  - **`EDGE` (Respelling)**: `differs(IF)` AND (`not differs(C)` OR `R_cal >= 3.0`)
  - **`CORE` (Separate tables)**: `differs(C)` AND (`not differs(IF)` OR `R_cal <= 1/3`)
  - **`BOTH`**: `differs(IF)` AND `differs(C)` AND `1/3 < R_cal < 3.0`
  - **`NONE`**: `not differs(IF)` AND `not differs(C)`
- **Multi-length agreement rule (per `#374`)**: Report all three lengths `L = 1, 2, 3`. A stratum's certified verdict (`EDGE`, `CORE`, `BOTH`, or `NONE`) requires the label to **agree in at least 2 of the 3 edge lengths (`L = 1, 2, 3`)**; otherwise the stratum is labelled `INCONCLUSIVE (length-split)`.

## 4. Controls & Gates (Piloted Before Voynich)

Every gate MUST pass BEFORE evaluating real Voynich A vs B:
1. **`PC-E`** (Voynich A halves, edges respelled): MUST read **`EDGE`** (`>= 2/3` lengths, and at `L = 1` / `D74`).
2. **`PC-C`** (Voynich A halves, 50% of core types respelled): MUST read **`CORE`** (`>= 2/3` lengths, and at `L = 1` / `D74`).
3. **`PC-B`** (Voynich A halves, BOTH edges and cores planted): MUST read **`BOTH`** (fixing Round 84's uncalibrated `R_raw = 0.12` failure!).
4. **`PC-LE`** (Latin Bede block-order, endings respelled) → **`EDGE`**; **`PC-LC`** (Latin stems enciphered) → **`CORE`**; **`PC-LS`** (Bede vs Caesar) → **`CORE`**.
5. **`NC-AA`** (Currier A halves), **`NC-BB`** (Currier B halves), **`NC-L`** (Bede block-order unplanted) → ALL MUST read **`NONE`**.
