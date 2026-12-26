> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 150 — Wave-4 Proposal L: Markov-Coupled `R2_barcode_2dom` Stress Test (`viable_3sd` & Multi-Battery Convergence)

**Date:** 2026-11-24  
**Source:** `PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.docx` (Wave-4 Proposal L)  
**Scope:** Strictly structural, distributional, and codicological generative modeling on `corpus10b`. Zero decipherment claims, zero assigned meanings, zero translations.  
**FIT / EVAL Firewall:** All slot codebooks, within-word slot transitions, C4 mid-line `m/g` exclusions, R127 `C3b` line-start registers, and hyperparameters are fitted/calibrated **strictly on `voynich_FIT`** (`17,581` tokens from R119's exact equal-token stratified bifolium split, `SEED = 11901`). `voynich_EVAL` (`17,489` tokens) is touched ONLY at final scoring.

---

## 1. Motivation & Exact Gaps from Round 119
In Round 119, `R2_barcode_2dom` (2-domain faceted attribute slot-code over Culpeper materia medica tuples, `< 1,500` FIT params) ranked **`#1`** across all prose, homophonic, slot-table, and cipher simulators (`D = 5.7941`, `3/14` constraints, `11/25` metrics, `100%` Herbal A/B separation, clearing `C10+`), yet missed `viable_3sd` on specific physically diagnosed gaps:
1. `cpl` (`1.58` vs `1.20`, `z = +34.35`) — over-strong vertical `copy_p = 0.12` + small-entry with-replacement sampling.
2. `phi_ex` (`z = -19.64`) & `R_ls` (`0.36` vs `0.45`, `z = -16.71`) — R119 used `e1="SPELL"`, which R127 subsequently falsified (`0/6`) in favor of a hybrid `ch/sh` spelling + short `a/o`-stem line-start register (`C3b`).
3. `mg_excl` (`z = -18.09`) — `R2_barcode_2dom` allowed `m/g` into mid-line suffix draws.
4. `h2` (`3.08` vs `2.61`, `z = +17.23`), `wl` (`4.01` vs `4.27`, `z = -8.69`), `qo_o` (`z = +17.41`), `ch_sh` (`z = +3.54`) — independent `pre × core × suf` concatenation broke within-word slot transitions (`qo->k->e->dy`, `ch->e->dy`, `a->i->i->n`).
5. `nwce_pp` (`0.991` vs `0.976`, `z = +7.05`) & `lab_att` (`z = +6.20`) — zero within-line Markov facet persistence and running-text-coupled labels instead of C9 distinct-register labels.

---

## 2. Mechanistic Ablation Ladder (All `<= 1,500` Active FIT Parameters)
- **`M0_R2_barcode_2dom`:** Exact R119 Rank `#1` baseline.
- **`M1_slot_coupled_C4`:** Adds FIT-learned within-word `(pre -> core -> suf)` slot coupling (still encoding real 3-facet Culpeper `(humoral, organ_sym, prep)` tuples with zero prose syntax, domain-split A/B, strict parameter budget `<= 1,500`), C4 mid-line `m/g` exclusion, and C9 independent-register label sampling.
- **`M2_plus_R127_C3b`:** Replaces `e1="SPELL"` with FIT-calibrated R127 `HYBRID_C3B` (`spell_any` on conserved `ch/sh` stems + `set_scribe` short `a/o`-stem line-start register).
- **`M3_markov_leaf_turn` (Full Proposal L):** Adds physically verified **R121 leaf-level (`fNr -> fNv`) attribute-state carryover** (shared leaf topic/session catalog across recto→verso, reset across open-spread facing pages `fNv -> f(N+1)r`), FIT-calibrated vertical edit rate (`copy_p` targeting `cpl ≈ 1.20`), and gentle within-line Markov facet persistence (`p_persist` targeting `nwce_pp ≈ 0.976, wo_res1 ≈ 0.018`).

---

## 3. Blind Control Gates (Must Pass Before Evaluating `M1..M3` on `voynich_EVAL`)
1. **`GATE_SANITY_R119`:** Re-verify `voynich_FIT` vs `voynich_EVAL` on R119's exact `sd_half` achieves **`14/14` constraints, `25/25` metrics, `D <= 1.1`**.
2. **`GATE_NEG_CONTROLS`:** `R2_prose_culpeper` fails `C10+` and `viable_3sd`; `shuffled_voynich` fails `C10+`, `R80/82 (cpl)`, and `viable_3sd`.
3. **`GATE_R121_DETECTOR`:** Leaf-turn detector (`turn_whole` vs `facing_whole` within `(quire, hand, currier)`) detects planted leaf-turn carryover (`turn_whole > 1.05, facing_whole < 1.03`) and reads null (`|ratio - 1| < 0.03`) on uncoupled leaf-reset tokens.

---

## 4. Multi-Battery Evaluation & Pre-Specified Verdicts
Every model (`M0..M3`, `voynich_EVAL`, `R2_prose_culpeper`, `shuffled_voynich`) is scored on:
1. **R119 `R107_v2`:** `n_constraints_met / 14`, `n_metrics_met / 25`, `D`, `core_5_met`, `viable_3sd`, `herbal_ab_acc`, `C/I/G` shares.
2. **R144 / R148 Proposal J:** `slot_balance` (`min(I, M, F) / max(I, M, F)` on unseen held-out words' PPMI context).
3. **R145 / R148 Proposal K:** `U1+S1 (dH, OFC)`, `U2+S3 (dH, OFC)`, `WP_null`, and `K=25` word-cluster `dH2`.
4. **R121 Codicology:** `turn_whole` (`fNr <-> fNv`) vs `facing_whole` (`fNv <-> f(N+1)r`) within `(quire, hand, currier)`.

**Verdicts:**
- **`VIABLE_3SD_ACHIEVED`:** `M3` (or `M1/M2`) achieves `viable_3sd == True` on `voynich_EVAL` while passing R144/R145/R148/R121 checks.
- **`MAJOR_GAP_CLOSURE_NOT_YET_VIABLE`:** `M3` cuts `D < 3.5` (from `5.79`) and passes `>= 8/14` constraints (including `h2`, `cpl`, `R_ls`, `C10+`), while remaining specific `> 3 SD` gaps are isolated cleanly.
- **`PARTIAL_OR_NO_IMPROVEMENT`:** `M3` stays `D >= 3.5` or `< 8/14` constraints.
