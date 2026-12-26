# Preregistration: Round 157a, the M5 rerun with repaired slot_balance

Locked 2026-11-26, after Round 157 stopped at Gate 4 and **before any `voynich_EVAL` generation or scoring**. Everything in `PREREG157_PROPOSAL_P_M5_OPEN_STEM_BARCODE.md` and its Addendum A carries over unchanged, except the two items below.

## Changes

1. **Gate 4 (flat FIT-unigram bag).** slot_balance is the mean over 6 draws: 3 bag generation seeds (15703, 15704, 15705) crossed with 2 metric seeds (1573, 1574). The mean must be **< 0.50**. viable_3sd and cpl must still fail, judged on bag seed 15703 as before. The 6 values, their sd and the mean gains are reported.

   *Disclosure:* 8 exploratory FIT-only bag draws (Round 157 report) averaged 0.325. This gate therefore tests stability and level with that prior knowledge. It is not a blind gate on the level.
2. **B1 and all per-arm slot_balance values.** Each is the mean over the 4 EVAL generation seeds of the arm crossed with 2 metric seeds (1575, 1576), giving 8 values. B1 needs **mean ≥ 0.65** and C10+ met. The sd and the mean gains are reported. R145 and k25 are reported from the same 8 evaluations, as means.

Seeds, grid, verdict thresholds (D < 4.0, D < 5.0678, ≥ 2 of 3 blockers, no-regression rule) and output files stay as preregistered. The outputs `controls_157.json` and `eval_157.json` are rewritten as `controls_157a.json` and `eval_157a.json`; the Round 157 file stays as the record of the stop.
