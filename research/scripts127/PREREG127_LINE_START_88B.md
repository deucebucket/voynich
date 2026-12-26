> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 127: Round 88b — Line-Start Families with Corrected Carving and Preregistered Prefix Set

- **Issue**: `source issue #371` (Review 3, Proposal 2; revises Rounds 72 & 88; falsifier of the *"selected set"* reading)
- **Date**: 2026-11-24
- **Outputs**: `results88b/` (`controls_pilot88b.json`, `voynich88b.json`) and `scripts127/` (`PREREG127_LINE_START_88B.md`, `1271_controls_pilot.py`, `1272_run_voynich.py`, `REPORT127_LINE_START_88B.md`).
- **Scope**: Purely structural and statistical measurement. **No decipherment claims and no assigned meanings.**
- **Blind rule**: Prefix-set selection and model calibration run strictly on FIT; all positive (`PC-SPELL`, `PC-SET`) and negative (`NC-SHUF`, `NC-NAT`, `NC-TIMM`) controls (`scripts127/1271_controls_pilot.py`) are executed and audited BEFORE evaluating real Voynich EVAL, FULL, Currier A, and Currier B (`scripts127/1272_run_voynich.py`).

## 1. Motivation (from Review 3 & Round 88)

Rounds 72 and 88 defined the family of a stem `X` as `{X} U {u + X : u in PFX}` with `PFX = (s, d, t, o, sh)` on raw `lib10` units. Review 3 (`review/REVIEW_80_94.md` §5, issue `#371`) caught two defects in that carving:
1. `lib10` merges `d+ch`, `t+ch`, `s+ch` into single units (`dch`, `tch`, `sch`), so `dchedy`, `tchedy`, `schedy` were never counted in the `chedy` family (producing the artifactual `chedy` ratio `0.11`).
2. `y` was omitted from `PFX` despite being `~17.5%` of line starts vs `~3.6%` mid-line (`~4.8×` enriched), while `o` and `sh` were included despite being depleted at line start.

## 2. Corrected Carving & FIT-Only Preregistered Prefix Selection

- **Unit re-carving**: Before any prefix, stem, or family calculation, split `dch -> (d, ch)`, `tch -> (t, ch)`, `sch -> (s, ch)` whenever they occur as a word's first unit (and also verify sensitivity when split anywhere inside the word).
- **Preregistered FIT prefix-selection rule (per `#371`)**: On eligible non-paragraph-initial lines of the **FIT** quire half only, compute each first unit `u`'s line-start share `p_LS(u)` and mid-line share `p_MID(u)` (length-matched and raw). Select `PFX_FIT = tuple(sorted(u : count_LS(u) >= 15 and p_LS(u) / p_MID(u) > 1.5))`. (Also exclude gallows if any pass only via rare openers; note `eligible(c)` already excludes paragraph-initial lines `pi=True`.)

## 3. Calibrated Scribe Models (Fitted on FIT Only, `30` Seeds Each)

1. **`SPELL-ANY` (primary spelling-rule model per `#371`)**: Allowed to act on **any** non-prefixed eligible line-start word (not only top-10 bare stems!). For frequent stems `x` observed in FIT (`S40`), applies the FIT-calibrated stem-specific prefix rate `pi(x)` and prefix distribution `dist(x)`; for all other non-prefixed line-start words, applies a residual background prefix rate `r_bg` calibrated on FIT so the total line-start prefix rate `R_prereg` matches FIT exactly.
2. **`SPELL-TOP10` (Round 88 reference)**: Acts only on the top-10 FIT stems (retained for comparison with Round 88).
3. **`SET` (selected-set model)**: Replaces an eligible line-start word with probability `set_q` by drawing from FIT's excess prefixed line-start word types `V` (breaking stem conservation).

## 4. Evaluation Measures & Decision Rule

Evaluated on **EVAL** (held-out quires), **FULL**, **Currier A**, and **Currier B** (`length-matched = True`, `30` shuffle/op nulls + `30` seeds per model):
- `R_prereg`: total excess line-start prefix rate.
- `M2 (z_S)`: prefixed-stem distribution `G` z-score vs operation null.
- `M3 (z_Cs)`: top-18 stem family conservation `G` z-score vs within-page shuffle null (near `0` under pure spelling rule; large positive under selected set).
- `M4 (D)`: standard deviation of `log((O_fam + 0.5)/(E_fam + 0.5))` across the top-18 stems (low `~0.25–0.38` under spelling rule; high `> 0.6` under selected set).
- `M5 (B18)`: number of top-18 stems whose family ratio `O_fam / E_fam_LM` lies inside `[0.7, 1.4]`.

| Verdict | Criteria (evaluated on held-out **EVAL**, replicated on **FULL**, **Currier A**, **Currier B**) |
|---|---|
| **`SPELLING_RULE`** | `B18 >= 14 / 18`, `D < 0.45`, and `z_Cs` falls within `SPELL-ANY`'s `[mean - 2 sd, mean + 2 sd]` spread (and strictly below `SET`'s spread). |
| **`SELECTED_SET`** | `D > 0.60`, `B18 <= 10 / 18`, and `z_Cs` falls far outside `SPELL-ANY`'s spread (`> mean + 3 sd`) and inside or above `SET`'s spread. |
| **`HYBRID / INTERMEDIATE`** | Sits strictly between `SPELL-ANY` and `SET` (e.g., `z_Cs` significantly above `SPELL-ANY` yet well below `SET`, or `D` in `[0.40, 0.60]`, or EVAL vs FULL / Currier A vs B diverge). |
| **`NULL / NO_EXCESS`** | No significant prefix excess (`E z < 3.0`, `R_prereg < 0.05`). |

## 5. Controls Piloted Before Voynich EVAL/FULL

- **Positive (`30` seeds each, `30` nulls)**:
  - `PC-SPELL-10` (planted stem-dependent spelling rule on 10 stems + background rate on shuffled Voynich) → MUST read `SPELLING_RULE`.
  - `PC-SET` (planted selected-set vocabulary on shuffled Voynich) → MUST read `SELECTED_SET`.
- **Negative**:
  - `NC-SHUF` (`10` seeds of within-page shuffled Voynich) → MUST read `NULL / NO_EXCESS`.
  - `NC-NAT` (natural line-broken texts: `latin_bede`, `italian_prose`, `italian_dante` laid on Voynich line lengths) → MUST read `NULL / NO_EXCESS`.
  - `NC-TIMM` (`5` seeds of `sim37.f3_timm`) → MUST read `NULL / NO_EXCESS`.
