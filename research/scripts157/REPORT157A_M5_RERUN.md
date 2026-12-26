> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Round 157a Report: the M5 rerun (Proposal P) with multi-seed slot_balance

**Preregistration:**
- `PREREG157_PROPOSAL_P_M5_OPEN_STEM_BARCODE.md` (#565)
- `PREREG157_ADDENDUM_A.md` (#566)
- `PREREG157A_SLOT_BALANCE_REPAIR.md` (#567)

All three were locked before any `voynich_EVAL` contact.

**Scripts:** `1571_m5_open_stem_barcode.py` (the M5 generator and pipeline); `1572_m5_rerun_157a.py` (the multi-seed slot_balance patch only).
**Outputs:** `results157/controls_157a.json`, `results157/eval_157a.json`. Runtime 775 s.

This round is generative modelling only. It makes no claims about meaning or decipherment.

## Verdict: `NULL_NO_IMPROVEMENT` (preregistered rule), with a new simulator record of D = 4.059

| Arm (held-out `voynich_EVAL`, 4 seeds, mean vector) | D ↓ | Constraints | Metrics | ttr (z) | R_ls z | phi_ex z | slot_balance mean ± sd (8 evals) | C10+ | Blockers closed |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| R154 M4c (previous record) | 5.068 | 4/14 | 12/26 | 0.292 (−6.4) | +6.2 | −0.5 | 0.427 (1 eval) | ✓ | — |
| **M5a**, medial-class order | 4.950 | 4/14 | 12/26 | 0.297 (−6.2) | −5.2 | −5.7 | **0.690 ± 0.229** | ✓ | **B1** |
| **M5b**, + open stem bank | 4.684 | 4/14 | 13/26 | **0.383 (−2.7)** | −7.3 | −14.6 | 0.600 ± 0.175 | ✓ | **B2** |
| **M5c**, + line-start register | **4.059** | 4/14 | 13/26 | 0.371 (−3.2) | −5.0 | **+2.2** | 0.624 ± 0.174 | ✓ | none |

The verdict is judged on M5c. D is 4.059, **above** the 4.0 breakthrough line but below the 5.068 record. M5c closes **0 of 3 blockers**:
- **B1** fails: slot_balance 0.62 < 0.65.
- **B2** narrowly fails: ttr z = −3.22.
- **B3** fails: R_ls z = −5.0, even though phi_ex is now inside at +2.2.

PARTIAL_IMPROVEMENT needs ≥ 2 closed blockers, so the preregistered verdict is NULL. The no-regression checks hold:
- R121 full-book leaf turn: 1.263 (z = +11.6, p = 0.002); facing 1.011 (p = 0.37).
- Herbal Currier A/B separability: 1.00.

## Controls (all PASS before EVAL)

| Gate | Result |
|---|---|
| G1 own-half | 14/14 constraints, D = 0.983 |
| G2 prose / shuffled negative controls | D = 7.17 / 5.47; both fail C10+ and viable_3sd |
| G3 memorisation | Jaccard excess +0.002 |
| G3b R121 detector | coupled 1.150 (p = 0.003); uncoupled 1.015 |
| G4 flat bag | D = 5.77; fails viable_3sd and cpl. slot_balance over 6 draws: **0.476 ± 0.196** (0.603, 0.307, 0.626, 0.683, 0.446, 0.191). This passes < 0.50 narrowly; see the caveats |
| G5 parameters | 1,352 ≤ 1,500 |

FIT calibration locked these values: lam 1.0, θ 20, d 0.6, p_open 0.30, q_reg 0.25, s_spell 0.6 (D_fit = 4.269, the best of 8 configurations).

## What each mechanism did (descriptive)

1. **Medial-class order (M5a)** got the trade-off R154 identified. C10+ holds and slot_balance stays at 0.69 (R154 M4c, which steered order by outer classes, scored 0.43). D also improved over M4c (4.95 against 5.07). This supports R154's inference that Voynich's mild within-line order runs on medial or whole-stem classes rather than on onset and ending classes. Note the slot_balance sd of 0.23 (see the caveats).
2. **The open stem bank (M5b)** raised ttr from 0.297 to 0.383, the first simulator inside ±3 SD. The costs: slot_balance fell to 0.60, phi_ex worsened (−14.6), and `later_rarer` and `qo_o` moved negative (minted cores weaken paradigm sharing).
3. **The s/d/t + a/o register (M5c)** repaired phi_ex (from −14.6 to +2.2) and gave the largest single D gain (4.68 to 4.06). R_ls stayed low (0.425 against 0.452, z = −5.0), and ttr slipped just outside (−3.22).

**The largest remaining errors in M5c:**

| Metric | z |
|---|---:|
| F1 | +16.2 |
| later_rarer | −7.9 |
| mg_excl | +7.2 |
| qo_o | −6.4 |
| h2 | +5.5 |
| nwce_pp | +5.5 |
| R_ls | −5.0 |
| closure | +4.9 |

F1, the share of the most frequent units, has stayed the largest error since R150.

## Caveats (instrument)

- **slot_balance stays noisy even when averaged.**
  - Within one arm, 8 evaluations have an sd of 0.17–0.23.
  - The flat bag (mean 0.48 ± 0.20) and M5c (0.62 ± 0.17) are less than one sd apart.
  - Real Voynich is 0.82–0.90, with gains of 0.09–0.15; the simulators' gains are 0.06–0.10.
  - So B1's 0.65 threshold sits inside the metric's noise, and G4's slot_balance part has weak power.
  - The **robust** part of the slot result is the size of the gains, not the min/max ratio. R144/R148 slot_balance needs redesign (for example gains relative to their own null sd) before it gates another round.
- **The per-seed spread of D is large.** M5c ranges from 4.11 to 5.57 across seeds. The reported D comes from the 4-seed mean battery vector, the same method as R154, so the record comparison is like for like. No single seed is below 4.0.
- Round 157 (the first attempt) stopped at G4 under the single-seed metric (report `REPORT157_PROPOSAL_P_M5.md`). This rerun changes only how slot_balance is aggregated.

## What the null rules out, narrowly

Within ≤ 1,500 FIT parameters on the R154 frame, these three mechanisms together do not get under D 4.0 and do not close all three R154 blockers at once:
- medial-class order;
- a Pitman–Yor open stem bank;
- a FIT s/d/t + a/o line-start register.

Each closes one blocker on its own (M5a: B1; M5b: B2; M5c: phi_ex), and the next mechanism reopens another. This does not rule out higher-order lexicalized slot systems or architectures that are not barcodes.
