> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 126: Is Line and Drawing-Gap Closure a Distance Effect? Glyph, Word-Pair, and Twin Dependence by Ink Gap Width

- **Issue**: `source issue #370` (Review 3, Proposal 1; falsifier of K42 / C1 as *"lines are units of composition"*)
- **Date**: 2026-11-24
- **Scope**: Purely physical, geometric, and statistical measurement. **No decipherment claims and no assigned meanings.**
- **Blind rule**: All positive (`PC-SPLIT`), negative (`NC-OLLANTA`, `NC-PERM-LINE`), and collider (`NC-COLLIDER`) controls (`scripts126/1261_controls_pilot.py`) are executed and audited BEFORE computing any real Voynich bin-curve statistics (`scripts126/1262_run_voynich.py`).

## 1. Motivation (from Review 3 & Round 81 / 86)

Constraint **C1 (K42)** — no cross-boundary dependence at line breaks (`G ~ 0`, `P ~ 0`, `W ~ 0`) — and **Round 86** (dependence at drawing gaps `<->` drops to break level) have been interpreted as showing that the written line (or uninterrupted run) is a unit of composition. Review 3 (`review/REVIEW_80_94.md` §5, issue `#370`) raised a critical physical falsifier: **a drawing gap and a line break are first of all wide physical gaps.** If cross-space dependence inside a line decays monotonically as the ink gap widens, and drawing gaps + line breaks simply lie on the extrapolated tail of that distance curve, then C1 is a **continuous spatial / word-splitting distance effect**, not evidence that lines are independent compositional units.

## 2. Data & Ink-Gap Alignment

- **Source alignment**: Identical to Round 81 (`scripts81/811_ink_gaps.py`, 90 pages from Round 22 `transcription_auto.json` + `reference.json` aligned to corpus `10b` via space-free M2M aligner so neither space labels nor ink gaps enter alignment).
- **Junction classes** (non-joined, `g > -1.0`):
  - `S`: certain in-line word spaces (primary curve: **5 equal-count quintile bins `Q1` narrowest → `Q5` widest**).
  - `U`: uncertain (comma) in-line spaces (placed at the narrow end of the same curve).
  - `D`: ZL3b drawing gaps (`<->`, placed at the wide end of the same curve).
  - `BRK`: line breaks (`last word of line n → first word of line n+1` on the same 90 pages, placed at the far-right end of the same curve).
- **Primary & Secondary Gap Definitions**:
  - **Primary (`g_res`, kerning/shape-residualized)**: `g_res = g - median(g | left_unit) - median(g | right_unit) + median(g)` computed within `S` junctions (removes additive flanking-glyph overhang/kerning bias).
  - **Secondary (`g_raw`)**: raw piece-width-normalized ink gap `g`.
- **Two measurement pools**:
  - **`all_measured`** (all non-joined `S` junctions across the 90 pages — high power for `G`, `P`, `W`, `C10`, and `TWIN`).
  - **`anchored`** (strict 1:1 M2M anchored `S` junctions — highest alignment certainty, matching the Review 3 exploratory pilot).

## 3. Instruments Evaluated Across the 5 Ink-Gap Bins (`Q1..Q5`) + `U`, `D`, `BRK`

For every bin, compute observed statistic vs **`R = 499` within-page permutations** of right-hand units/words within that bin (`excess = obs - null_mean`, `z`, upper-tail `p`):
1. **`G` (Boundary Glyph MI, bits)**: `MI(last_unit(w_left), first_unit(w_right))` — Round 70 / 86 primary measure.
2. **`P` (Interior Glyph MI, bits)**: `MI(penultimate_unit(w_left), second_unit(w_right))` — immune to direct boundary-glyph kerning colliders!
3. **`W` (Leave-One-Page-Out Word-Pair Attestation Rate)**: fraction of `(w_left, w_right)` pairs attested as ordinary within-line `S` pairs on *other* pages — direct word-level C10 measure!
4. **`TWIN` (Adjacent Same-Line Twin Rate)**: fraction of `(w_left, w_right)` pairs that are exact repeats or 1-edit variants (`C82.ed1`, non-stop) — tests whether same-line twin pairs concentrate in narrow spaces or hold uniformly across ink gaps!
5. **Monotone Decay Test across `Q1..Q5`**:
   - Spearman rank correlation `rho(bin_idx, excess)` across `Q1..Q5` (and continuous Spearman/slope test via permutation of `g_res` within `(page, line)` — `R_trend = 499` permutations of which bin each junction falls into within its own page/line!).
   - Direct contrast **`Delta_Q1_Q5 = excess(Q1) - excess(Q5)`** with exact permutation `p(Q1 > Q5)`.
   - **Extrapolation check**: compare `Q5` (widest 20% of certain spaces) directly against `D` (drawing gaps) and `BRK` (line breaks) (`Delta_Q5_BRK` and `Delta_Q5_D`).

## 4. Controls & Gates (Piloted Before Voynich)

1. **`PC-SPLIT` (Positive distance / split-word control, `15` seeds)**: Start from within-page word-shuffled Voynich (true across-space `G = 0`), randomly split `20%` of words (`len >= 3` units) at an internal position into two pseudo-words separated by a narrow synthetic gap drawn from real `N` (internal) gaps while true word spaces draw from real wide `S` gaps. Must detect strong **monotone decay** (`Q1 > Q5`, `p_trend < 0.05`, `>= 90%` power on `G`, `P`, `W`).
2. **`NC-OLLANTA` (Negative uniform-space print control)**: Real **Ollanta 1875** print (`4` pages from Round 22/81). Because print spaces are uniform, `G`, `P`, `W` across `Q1..Q5` MUST show **no significant monotone decay** (`p_trend >= 0.05` and flat `Q1 ≈ Q5`).
3. **`NC-PERM-LINE` (Negative within-line gap-permutation control, `20` seeds)**: Real Voynich `S` junctions with `g_res` randomly permuted within each line. Preserves Voynich's true overall `G`, `P`, `W` while destroying any link to gap width. Must have `<= 10%` false-positive rate for monotone decay (`Q1 > Q5`).
4. **`NC-COLLIDER` (Explicit collider control, `20` seeds)**: Real Voynich `S` junctions with `(w_left, w_right)` randomly paired within page (destroying true linguistic dependence), then assigned synthetic ink gaps drawn from the empirical pair-conditioned distribution `g | (left, right)` (falling back to additive `med_L + med_R` when pair count `< 5`). Quantifies the exact collider bias induced by conditioning on `g_res`; real Voynich `Delta_Q1_Q5` MUST exceed `NC-COLLIDER`'s 95th percentile!

## 5. Preregistered Decision Rule

| Verdict | Criteria |
|---|---|
| **`DISTANCE_DECAY` (C1 / K42 closure is a continuous distance effect)** | (a) `G_excess` decays monotonically across `Q1..Q5` (`Q1 > Q5`, `p_trend < 0.01`, exceeding `NC-COLLIDER` 95th pct), **AND** (b) `P` or `W` (collider-immune word/interior measures) also decays from `Q1` to `Q5` (`p_trend < 0.05`), **AND** (c) `Q5` sits near `D` and `BRK` (no sharp step remaining between `Q5` and `D`/`BRK`, or `Q5` already `< 25%` of `Q1`). |
| **`PARTIAL_DISTANCE_PLUS_STEP` (Narrow-space / split-word excess + residual unit step)** | `G` decays strongly across `Q1..Q5` (`Q1 > Q5`, exceeding `NC-COLLIDER`), **BUT** `Q5` (widest in-line spaces) STILL retains significant coupling cleanly above `D` and `BRK` (`Q5` `z >= 3.0` and `Q5 > BRK` `p < 0.05`), OR decay sits exclusively in `G` (boundary glyphs / split fragments) while `W`/`TWIN` stay flat across `Q1..Q5`. |
| **`UNIT_OF_COMPOSITION` (Flat in-line + step at gaps/breaks)** | `Q1..Q5` is flat on `G`, `P`, `W` (`p_trend >= 0.05` or within `NC-COLLIDER`), with a sharp drop only at `D` and `BRK`. |
