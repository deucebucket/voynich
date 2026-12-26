# Round 157 Report: Proposal P (M5 open-stem barcode). Stopped at a control gate; EVAL not touched

**Preregistration:** `PREREG157_PROPOSAL_P_M5_OPEN_STEM_BARCODE.md` (#565) and `PREREG157_ADDENDUM_A.md` (#566)
**Script:** `scripts157/1571_m5_open_stem_barcode.py` (seed 11901, the R154 split)
**Output:** `results157/controls_157.json` only. `eval_157.json` does not exist: the script refuses to generate or score `voynich_EVAL` when any gate fails.

## Verdict: `GATE_FAILED_INSTRUMENT` (not a verdict on M5)

| Gate | Result |
|---|---|
| G1 own-half (FIT vs EVAL) | PASS: 14/14 constraints, D = 0.983 |
| G2 prose / shuffled negative controls (R150) | PASS: D = 7.17 / 5.47; both fail C10+ and viable_3sd |
| G3 zero memorisation (Jaccard excess) | PASS: +0.005 (limit ≤ 0.05) |
| G3b R121 leaf-turn detector | PASS: coupled 1.197 (p = 0.003); uncoupled 0.981 |
| **G4 flat FIT-unigram bag** | **FAIL**: fails viable_3sd (D = 5.77) and cpl as required, but **slot_balance = 0.603**; the limit is < 0.50 |
| G5 parameter budget | PASS: 1,352 ≤ 1,500 |

## Why G4 failed: the instrument, not the simulator

slot_balance (R144/R148, through `R150.eval_r144_r145_r148`) is min/max over three permutation-tested context gains: initial, medial and final slot. Tests on FIT only, with no EVAL contact:

| Input | slot_balance by seed | Gains (I / M / F) |
|---|---|---|
| `voynich_FIT`, 5 metric seeds | 0.87, 0.91, 0.89, 0.90, 0.86 | 0.13 / 0.14 / 0.15 |
| `voynich_EVAL`, 5 metric seeds | 0.90, 0.88, 0.89, 0.86, 0.82 | 0.10 / 0.09 / 0.10 |
| Flat FIT word bag, 8 (generation, metric) seed pairs | 0.197, 0.316, 0.209, 0.603, 0.796, 0.000, 0.228, 0.251 (mean 0.325) | about 0.03–0.06 |

On real text the gains are large and the ratio is stable. On text without that context structure the three gains sit near the noise floor, and their min/max ratio jumps between 0.0 and 0.8. **A single-seed slot_balance cannot separate a flat bag from structure.**

**Consequence for Round 154 (reported, not a re-verdict):**
- R154's Gate 4b passed with a bag slot_balance of 0.197. That is one draw (generation seed 15403, metric seed 1543) from a distribution that reaches 0.80.
- R154's per-arm slot_balance values (M4a 0.674, M4b 0.680, M4c 0.427) were each computed on one seed-0 run.
- Their gains (about 0.05–0.16) are above the bag's, so they are probably more stable, but their spread was never measured. **R154's "slot_balance" statements should be read as single-draw values.**

## Diagnostics recorded before the stop (FIT only)

- The **M5a medial classes** were built: 60 cores in 6 k-means classes of sizes 6, 7, 10, 12, 12 and 13.
- The **M5c register** under Addendum A:
  - `sain` (FIT line-start/mid-line ratio 16.8)
  - `dain` (2.5)
  - `sor` (11.0)
  - `sol` (7.4)
  - `sar` (8.1)
  - `tol` (10.0)
  - `dair` (2.7)
  - `dar` (1.3)

  These are the s/d/t prefixed short a/o stems that Round 127 described. The bare stems are *depleted* at line start in FIT: `aiin` 0 of 204, `ain` 0 of 60.

## Next

`PREREG157A_SLOT_BALANCE_REPAIR.md` (this PR) defines the repaired rerun as 157a. Every slot_balance becomes a multi-seed mean with its spread reported. All M5 mechanisms, the grid and the other gates are unchanged.
