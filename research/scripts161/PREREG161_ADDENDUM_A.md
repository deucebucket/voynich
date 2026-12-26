# Round 161 Addendum A (instrument fixes after the controls-only smoke test)

Locked 2026-11-26 after a controls-only smoke run (`results161/smoke_161.json`, from `1611_proposal_t.py --smoke`) and **before** any Arm 1 or Arm 2 evaluation: no Timm & Schinner battery, no inventory metric and no Voynich-vs-control comparison has been computed. The smoke run computed only the control families of the prereg (and the PC-OWN-HALF battery already published in R119/R154: 14/14, D = 0.983).

## What the smoke test showed

| Gate | Result | Status |
|---|---|---|
| Harness integrity (shipped seed 19 byte-identical) | identical | pass |
| PC-OWN-HALF | 14/14, D 0.983 | pass |
| NC-SHUF-LINE | line-coupling FPR 0/30; **C10+ FPR 10/30 (0.33)**: wo_res1 z mean −2.07, range −2.48 … −1.26 | **fail (C10+ part)** |
| NC-SHUF-SECTION | C10+ FPR 0/30, line FPR 0/30 | pass |
| PC/NC-LAG2, PC/NC-L1PF, PC/NC-R121 | power 1.00 / FPR 0.00 each | pass |
| PC-ARM2 FLOR (11,299 tokens), NC-PROSE × FLOR | power 1.00; FPR 0.00, 0.00 | pass |
| **PC-ARM2 HP** | power 0.00: HP has 38,899 tokens, more than all of `voynich_running` (35,070), so every "size-matched" Voynich draw is the whole corpus and the reference sd is 0 | **fail (by construction)** |
| NC-PROSE × HP | FPR 0.00, 0.00 | pass |

## Fix 1: HP is scored at the EVAL size

The HP corpus is scored on 30 random whole-folio subsamples of HP (folios in random order, added until ≥ 17,489 tokens = the `voynich_EVAL` size; seeds 16800–16829). The size-matched Voynich reference (seeds 16120–16149) and PC-ARM2 (16150–16179) for HP are drawn at N = 17,489. The HP value of each metric is the **median over the 30 HP subsamples**; z is computed from that median. The cpl interval for the DIVERGES rule is the 2.5–97.5 percentile range over the 30 HP subsamples (this replaces the folio bootstrap for HP; FLOR keeps the folio bootstrap). The HP own-shuffle null is a within-page token shuffle of subsample s with seed 16200 + s. NC-PROSE for HP is reflowed onto the line and page lengths of the first HP subsample. FLOR is unchanged.

## Fix 2: C10+ is not certified against within-line shuffling

At the battery's ±2 SD criterion, wo_res1/wo_res2 cannot separate Voynich EVAL from a within-line word shuffle in a third of seeds (Voynich's within-line word order is mild: wo_res1 0.018 against sd_half 0.0069). By the round rules, C10+ is **INSTRUMENT_BLIND as a pass criterion** in this round. The metric definition is not changed (it must match R107). Consequences, fixed now:

- **Arm 1:** D is unchanged (a distance, not a pass). For TS_COMPETITIVE, C10+ cannot count as met: the ≥ 12/14 criterion is applied with C10+ forced to "not met". The plain battery count is also reported.
- **Arm 2a:** REAL_LEDGER_MATCH becomes cpl ∈ [1.10, 1.30] **and** |z_closure| ≤ 3 (the certified parts). z(wo_res1) is still reported. It still counts toward REAL_LEDGER_DIVERGES (|z| > 3 with Holm p < 0.01), because the failed control concerns false *acceptance* of shuffled text, and Voynich subsamples show no false divergence (PC-ARM2 FLOR 30/30 inside). PC-ARM2 and NC-PROSE are re-run under this MATCH rule.
- **NC-SHUF-LINE** now gates on its line-coupling FPR only (0/30 in the smoke run). Its C10+ FPR is reported as the documented limitation.

## Clarification 3: S4 aggregation

S4 (R121 leaf turn) is applied per seed with the prereg condition (turn_whole > 1.05, p ≤ 0.02, facing p > 0.05); S4 passes if ≥ 50% of seeds meet it (the same aggregation as S5).

Nothing else changes. The verdict names, seeds and all other thresholds are as preregistered.
