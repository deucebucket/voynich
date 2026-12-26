# ADDENDUM 121r-A: INV reference at the controls' permutation count

Written 2026-11-29 after the control stage finished and before the power stage, the assembly and any verdict.

The prereg's INV gate says the within-page shuffled Voynich must give a turn_whole and facing_whole "identical
(1e-12) to the Voynich cell". The control runs use 1,000 permutations (section 4); the Voynich cells use 5,000 (full
book) and 2,000 (hands). The ratio divides by the null mean, which depends on the number of draws, so a control run
can only be identical to the Voynich value computed with the same count. A first look at the control file compared
against the 5,000 / 2,000-draw cells and found 0/30 identical; the cause is this mismatch, not the detector
(the page tables of the shuffled control and of the Voynich were checked to be identical: same page order, same
strata, same word multiset on every page).

Change: the INV reference is the fixed detector on the Voynich cell tokens with 1,000 permutations and seed 150 (the
controls' settings), computed by a new `voy1000` job in `r121r_run.py`. INV compares turn_whole, facing_whole and
the observed turn rate. The original-function demonstration uses the same 1,000-draw reference. Nothing else changes.
