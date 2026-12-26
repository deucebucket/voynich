> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 124: Reading Order Around Drawings — Are Split Line Halves One Line or Two Columns?

- **Issue**: `source issue #372` (Review 3, Proposal 3; falsifier of Round 86's reading)
- **Date**: 2026-11-24
- **Scope**: Purely structural, geometric, and statistical measurement. **No decipherment claims and no assigned meanings.**
- **Blind rule**: All synthetic and prose controls (`scripts124/1241_controls_pilot.py`) are executed and audited (including power at Voynich's `1.19×` C11 effect size) BEFORE computing any real Voynich coupling numbers (`scripts124/1242_run_voynich.py`).

## 1. Motivation (from Review 3 & Round 86)

Round 86 (`scripts86/REPORT86_GAP_CLOSURE.md`) showed that glyph-to-glyph MI (`G`) drops to line-break level across a ZL3b drawing gap (`<->`) and that words after a gap partially resemble line-initial forms (`EI = 0.66`). Round 86 interpreted this as *"the uninterrupted run of writing, run after run in line order."*

Review 3 (`review/REVIEW_80_94.md` §5, issue `#372`) noted a direct falsifier: **Round 86 cannot distinguish a line written across a drawing (with a pen-stop restart) from two separate vertical columns (left block written top-to-bottom `L_1 -> L_2 -> ...`, then right block written top-to-bottom `R_1 -> R_2 -> ...`)**, because glyph-to-glyph MI across the gap is broken either way.

Because C11 (Round 80/82/121) couples consecutive written lines via shared exact and one-edit non-stop word variants (`~1.19×` at lag 1), the spatial orientation of C11 across split lines directly distinguishes the two writing orders.

## 2. Split-Line Dataset & Geometry (Layout Metadata Only)

- **Corpus**: `voynich_running` `10b` (`35,070` tokens, `4,130` paragraph lines) + Round 86 ZL3b drawing-gap mapping (`common86.gap_map`).
- **Once-split lines**: All paragraph lines cut **exactly once** by a mapped drawing gap (`514` lines; `101` multi-split lines excluded from the primary `L`/`R` geometry and checked in a secondary sensitivity note).
- **Consecutive split-line pairs**: `365` pairs of consecutive paragraph lines on the same page where both lines `n` and `n+1` are once-split (`357` within the same paragraph), spanning `77` pages with `>= 2` once-split lines.
- **Segment length asymmetry**: `L` has median `5` (mean `5.24`) words; `R` has median `3` (mean `3.14`) words. Because `L` is `1.67×` longer than `R`, all primary metrics use **length-normalized C11 rates** `(EXACT + ED1) / (|A.nst| * |B.nst|)` (validated in Round 121) evaluated against an exact **side-preserving within-page permutation null**.

## 3. Coupling Geometries & Statistics

Using the Round 80/82/121 C11 instrument (`C80.stoplist` top-10 stop words, `C82.Line` non-stop types `nst`, `C82.ed1` one-edit distance), compute length-normalized `COMB_rate = (EXACT + ED1) / (|A.nst|*|B.nst|)` (primary), plus `ED1_rate` and `EXACT_rate` separately, for:
1. **`SL` (Same-Line)**: `(L_n, R_n)` across all once-split lines on eligible pages (`>= 2` once-split lines).
2. **`SS` (Same-Side)**: `(L_n, L_{n+1})` (`SS_L`) and `(R_n, R_{n+1})` (`SS_R`) across all consecutive once-split line pairs on the same page, pooled as pair-weighted mean `SS` and also reported separately as `SS_L` and `SS_R`.
3. **`CR` (Crossed)**: `(R_n, L_{n+1})` (`CR_wrap`, adjacent under row-wise line wrap) and `(L_n, R_{n+1})` (`CR_far`, lag-3 diagonal under row-wise order), pooled as `CR` and reported separately.

### Null & Paired Page Contrasts
- **Within-page side-preserving permutation null (`R = 1,999`)**: Within each page, permute the order of `L` segments among `L` positions and independently permute the order of `R` segments among `R` positions. This preserves every page's exact vocabulary, side-specific edge forms (`L` vs `R`), and segment lengths while breaking spatial alignment.
- For each geometry `X in {SL, SS, CR}`, compute `obs`, `null_mean`, `ratio = obs / null_mean`, `excess = obs - null_mean`, `z`, and upper-tail `p` (Holm-corrected over the 3 primary geometries).
- **Direct paired page-level contrasts (`10,000` sign-flips across pages with valid pairs)**:
  - `Delta_SL_SS = excess_SL(pg) - excess_SS(pg)` (two-sided and one-sided `p(SS > SL)` and `p(SL > SS)`)
  - `Delta_SS_CR = excess_SS(pg) - excess_CR(pg)` (one-sided `p(SS > CR)`)
  - `Delta_SL_CR = excess_SL(pg) - excess_CR(pg)` (one-sided `p(SL > CR)`)

## 4. Preregistered Classification Rule

| Class | Criteria (evaluated on primary `COMB_rate` and verified on `ED1_rate`) |
|---|---|
| **`TWO_COLUMNS`** | `p_holm(SS) < 0.05` AND `p_sign(SS > SL) < 0.05` AND `p_sign(SS > CR) < 0.05`. |
| **`ROW_ACROSS`** | `p_holm(SL) < 0.05` AND `p_sign(SS > SL) >= 0.05` AND (`p_sign(SL > CR) < 0.05` OR (`p_holm(SS) < 0.05` and `p_sign(SS > CR) >= 0.05`, matching line-level C11 where `SS` and `CR` are both lag-1 line pairs)). |
| **`BOTH_AMBIGUOUS`** | Both `p_holm(SL) < 0.05` and `p_holm(SS) < 0.05`, with neither `TWO_COLUMNS` nor `ROW_ACROSS` satisfied cleanly. |
| **`UNRELATED`** | Neither `SL` nor `SS` reaches `p_holm < 0.05`. |

## 5. Part 2 — After-Gap First-Unit Table with `dch`/`tch`/`sch` Split

Per `#372`: split `dch -> d+ch`, `tch -> t+ch`, `sch -> s+ch` **before** computing Round 86's after-gap first-unit table (`after-gap` vs `line-first non-OP` vs `mid-line` on gap pages). Report exact counts and shares before and after the split, specifically testing whether the Round 86 depletion of `t` (`0.1%` after-gap vs `5.1%` line-first) is an artifact of merged `tch` or persists after splitting.

## 6. Controls & Power Pilot (Executed Before Voynich)

1. **`PC-ROW-LA` & `PC-ROW-IT`** (`15` seeds each): Natural prose (`latin_bede`, `italian_prose`) laid onto the exact Voynich split-line skeleton **row-wise** (`L_1 -> R_1 -> L_2 -> R_2`). Must classify as `ROW_ACROSS` (`>= 80%` power).
2. **`PC-COL-LA` & `PC-COL-IT`** (`15` seeds each): Natural prose laid onto the exact Voynich split-line skeleton **column-wise** (contiguous split-line blocks filled `L_1..L_m` top-to-bottom, then `R_1..R_m` top-to-bottom). Must classify as `TWO_COLUMNS` (`>= 80%` power).
3. **`PC-ROW-C11`** (`20` seeds): Voynich-calibrated synthetic C11 (`~19%` lag-1 variant coupling) planted **row-wise** (same-line `L_n <-> R_n` + adjacent-line `Line_n <-> Line_{n+1}`). Measures exact power at Voynich's `1.19×` C11 strength.
4. **`PC-COL-C11`** (`20` seeds): Voynich-calibrated synthetic C11 (`~19%` lag-1 variant coupling) planted **column-wise** (`L_n <-> L_{n+1}` and `R_n <-> R_{n+1}` only). Measures exact power to detect two-column writing at Voynich's `1.19×` C11 strength.
5. **`NC-SHUF-SEG`** (`20` seeds): Real Voynich `L` and `R` segments shuffled independently within page. Must classify as `UNRELATED` (`<= 10%` false-positive rate).
