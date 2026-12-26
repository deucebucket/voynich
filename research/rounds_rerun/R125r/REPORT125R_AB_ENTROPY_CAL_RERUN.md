# Rerun 125r: Currier A/B edges vs cores, entropy-calibrated ratio, rule 10 (C8)

- Preregistration: `PREREG125R_AB_ENTROPY_CAL_RERUN.md` (PR #696, merged before any Voynich number).
- Scripts: `rounds_rerun/R125r/`. Results: `results125r/eval_125r.json` (validated with `lib_r10.results.load`).
- Built on `lib_r10`: transcriptions ZL, IT, RF, v101; edge lengths L = 1, 2, 3 each reported separately (the original majority-of-three rule is dropped); EDGE/CORE cut-offs calibrated from planted controls; 30 seeds per control; ≥1,000 permutations.
- No meanings.

## Verdict: BLIND

One gate fails: the Timm-style generator reads something other than NONE in 5, 4 and 5 of 30 seeds at L = 1, 2, 3 (limit 10%). Every other control passes.

## Controls

- Planted edge, core and both controls: detected 27-30/30.
- Negative controls: 29-30/30 correct.
- Language plants: 30/30.
- Calibrated cut-offs: c_CORE 0.016 / 0.369 / 0.447 and c_EDGE 9.42 / 7.85 / 5.05 at L = 1 / 2 / 3. The original fixed cut-offs (1/3 and 3) were too narrow.
- Planted "both" size curve: a 50% plant is needed at L = 1, 25% at L = 2 and L = 3.

## Voynich

- Currier A vs B reads BOTH at every edge length, pooled and in herbal, in ZL, IT, RF and v101. Calibrated-ratio values 0.44 / 1.05 / 1.62, z 9 to 21. The Timm false positives reach at most z 5.8.
- Hand held fixed:
  - Hand 2: BOTH at every edge length, but only at the permutation floor (z 6-7, Holm 0.036 within its own family).
  - Hand 1: label changes with edge length (CORE, CORE, EDGE in ZL; z 0.3 to 4.2 by component; IT and RF give NONE at L = 1).
  - Herbal B, Hand 2 vs Hands 3+5: nothing (z near 0; descriptive). Deviation: that stratum has 3 blocks on the Hands 3+5 side, not 2, so its floor is 1/56.

## Grade and constraint impact

Partial Support. The A/B difference is large and replicates across four transcriptions, but the instrument is not certified (Timm gate), and within a hand the label is not stable. C8 stays at risk, as in rerun 134r.
