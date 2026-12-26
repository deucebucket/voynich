# PREREG 169, Addendum A: large pulls and two corrections

Written after the main run (`1691_run.py`, results in `results169/run_169.json`) and before the enlarged
run (`1693_large.py`). It was triggered by README method rule 10 (PR #686), which arrived during the round.
The rule asks for at least 200 null seeds for main statistics, at least 1,000 permutations for p-values, at
least 30 seeds per control, no k-of-n gates, and a power statement for each null. The main-run numbers are
all reported unchanged. This addendum adds runs. It does not replace any run or change any threshold.

## What the main run had, and what is added

| Item | Main run | Enlarged (this addendum) |
|---|---|---|
| Arm B self-simulation null for F_3 (main statistic), every corpus x subset | 30 seeds | **200 seeds** (type- and token-trained) |
| Own-shuffle word-order null (target vs within-page word shuffle) | 30 seeds | **1,000 permutations**, plus an empirical p |
| Glyph-within-word shuffle (arm C) | 30 seeds | 200 seeds |
| PC-RULE / PC-LIST replicates (arm B, F_3, 30 sims each) | 30 | **100** (replicates 0-29 reused, 30-99 new) |
| PC-ORDER / PC-RULE word-order replicates | 30 x 30 shuffles | **100 x 1,000 shuffles** |
| Arm A generator seeds | 30 | 30 (descriptive, see below) |

## Decision rules for the enlarged run (fixed now)

- The arm-B call uses the same thresholds (RULE >= 0.8, LIST <= 0.2), computed with the 200-seed simulation
  mean. If a call differs from the main-run call, both are reported. The 200-seed call is the certified one.
- Gates are evaluated on 100 replicates. A gate passes only if every replicate passes: PC-RULE F_3 >= 0.8
  and PC-LIST F_3 <= 0.2, 100/100 each. With 100/100 the one-sided 95% Clopper-Pearson lower bound on power
  is 0.970, which meets the rule's 90% bar. A gate that misses even one replicate is reported as failing,
  with its count. No k-of-n gate is used.
- Arm A rests on 30 generator seeds per arm, and its pass rule ("30/30 within 0.02") is a tolerance band, not
  a null. Arm A is reported as descriptive. A1 is not certified.

## Correction 1: sign convention of G-ORDER (implementation defect, disclosed)

The prereg says "the word shuffle must raise h2 at z > 3". The main run computed z = (real - shuffle
mean) / sd, so a shuffle that raises h2 gives a negative z. The verdict code then tested z > 3 literally
and scored 0/30. Every PC-ORDER replicate had the shuffle raising h2, with z between -50 and -77. The
enlarged run tests the prereg's stated direction: the shuffle raises h2 with (shuffle mean - real) / sd > 3,
on each of 100 replicates. The literal-code result (0/30) is reported next to it.

## Correction 2: A1 per subset

A1 compares `Gtok(m)` against target_iid of EVAL. In the per-hand and Currier subsets, `Glist` (FIT tokens
resampled) also misses target_iid by more than 0.02. For example, in Currier A `Glist` is 2.785 against a
target_iid of 2.732. So the miss comes from the difference between the FIT and EVAL vocabularies, not from
the chain. A1 per subset keeps its prereg call. The report adds `Gtok(1) - Glist` as a descriptive
comparison. This is not a new criterion.

## Power statements

- Arm B: power to call a planted order-2 rule RULE, and a planted list LIST, is estimated from 100
  replicates each (above).
- Word order: power to detect a planted join dependency (PC-ORDER, p 0.5 copy of the join unit) is estimated
  from 100 replicates. The false-alarm rate is the share of PC-RULE replicates with |z| > 3.
- C separation: the pooled seed sd of f_in on 200 glyph-shuffle seeds sets the smallest difference
  resolvable at 3 sd. Its value is reported next to the 0.05 threshold.
