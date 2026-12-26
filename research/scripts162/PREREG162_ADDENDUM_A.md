# PREREG 162 Addendum A: instrument fixes after the controls-only run (merged before any Voynich number)

Written after `python3 scripts162/1623_run.py controls` (controls only, `results162/controls_162.json`, log `results162/run1623_log.txt`) and **before** `eval`. No Voynich number of round 162 exists at the time of writing. Two problems were found; both are instrument problems, not results.

## A1. Arm 1 CONT was ill-conditioned (fix, applies to the verdict)

The preregistered CONT is a ratio, mean gain over break pairs / mean gain over within-line pairs, with gain from a between-word model (last unit of a word -> first unit of the next). On the first controls-only block of run-on verse the denominator was 0.016 bits and CONT came out at -14.6: in Old Norse the last letter of a word barely predicts the first letter of the next, so the ratio divides by almost zero (and the break pairs are often word-internal splits, which a between-word model cannot score). The ratio cannot be used.

**New CONT (in `common162.block_metrics`, already used in the controls run):** coupling excess across the line break in bits, under a **space-blind unit bigram** P(g | f) trained (leave-block-out, alpha = 2 toward the unit unigram) on every unit transition inside each written line, within and across words. CONT = mean log2 P(g | f) / P(g) over the block's break pairs (f = last unit before the break, g = first unit after) minus the mean over 30 within-block permutations of the break partners. 0 = no coupling across the break (closure); > 0 = the text runs on across the line (split words and ordinary continuity). The preregistered ratio is kept in the output as `CONT_ratio_prereg` (descriptive only). JOIN, EDGE, CAD and every gate, threshold, block size and seed are unchanged.

With the new CONT all Arm 1 control gates pass under the preregistered rules (PC-RUNON-VERSE power 0.8125 = 13/16 EVAL blocks, group tests p_holm 0.0002 and 0.0002, LV and PR called 0/30 and 0/30; NC-SHUF token 0.000, line 0.033; PC-CLOSED 1.00; NC-SPLIT 0.00). Arm 1 Voynich evaluation proceeds as preregistered.

## A2. Arm 2 negative-control gates were set at the detector's own nominal level (recalibration, reported separately)

Preregistered Arm 2 result (stands, reported as such): **PAR** PC power 1.00, NC-PAR 3/30 = 0.10 > 0.05; **BRK** PC power 1.00, NC-BRK 2/30 = 0.067 > 0.05. Both legs fail their NC gate, so the preregistered Arm 2 verdict is **INSTRUMENT_BLIND** and the preregistered rule does not interpret Voynich.

Cause: the detection rules (max of two z >= 1.96; z_G >= 1.96 or z_W >= 1.96) have a nominal false-positive rate of about 0.05 by construction, and the gate demanded <= 0.05 from 30 draws, i.e. at most 1 hit. A correctly calibrated detector passes that gate only about half the time. In addition, z from a permutation null with a skewed discrete W distribution overstates evidence (one NC block had z_W = 3.66).

**Recalibrated rule (Addendum A, fixed now, before the recalibrated controls are run):**
- PAR: reset detected iff z_LEX >= 2.576 or z_ED1 >= 2.576 (one-sided 0.005 each, family <= 0.01).
- BRK: continuity detected iff the Engine's empirical permutation p (200 permutations) <= 0.005 for G or for W (i.e. the observed value exceeds all 200 permuted values).
- Fresh draws (new seeds): PC 30 blocks (seeds 17220 / 17221 streams), NC **200** blocks; gates unchanged in form: PC power >= 0.80 and NC rate <= 0.05. Same pools, block sizes (535 across-paragraph pairs; 500 breaks) and NC constructions. Script: `python3 scripts162/1623_run.py controls_addA` -> `results162/controls_162_addA.json`. NC-PAR uses `lean_sums`, which is `common82.block_sums` restricted to the six sums PARDROP needs (identical arithmetic).
- Voynich labels under the recalibrated rule: PAR_NO_RESET_CERTIFIED (Voynich max z < 1.645), PAR_RESET_PRESENT (max z >= 2.576), PAR_UNDECIDED otherwise; C1_CLOSURE_CERTIFIED_VS_REAL (Voynich z_G < 1.645 and z_W < 1.645), C1_CONTINUITY_PRESENT (p_G or p_W <= 0.005), C1_UNDECIDED otherwise. Arm 2 verdict names as in the prereg (REAL_LAYOUT_CERTIFIED / REAL_LAYOUT_PARTIAL / INSTRUMENT_BLIND), reported as "Addendum A" next to the preregistered INSTRUMENT_BLIND, never replacing it.

GAP stays DEFERRED (5 real line-internal gaps < 30).
