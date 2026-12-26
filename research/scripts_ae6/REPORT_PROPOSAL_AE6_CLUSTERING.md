# Report: Proposal AE-6 — Consecutive Stability Rule with q95 Threshold

Preregistration: PREREG_AE6_CLUSTERING.md (locked before any AE-6
run). Statistic unchanged from AE-5 (median pairwise ARI of 20
80%-subsample diagonal-GMM fits per k). Changes, as specified in
NEXT_TASK_AE6_STABILITY_STOP: tau_stab is the 95th percentile of
the per-seed max S over 30 single-class calibration seeds, and
selection is consecutive from k = 2, stopping at the first k whose
stability falls below tau.

## Verdict: UNTESTABLE_INSTRUMENT (controls)

FPR passed at 0.000. Both power gates failed at 0.000. The
Voynich stage did not run; the script refused by design. No
assignments, medoids or overlays exist for AE-6.

## Control results (30 fresh seeds per task)

Calibrated thresholds: tau_stab(80) = 0.564, tau_stab(120) =
0.802, tau_stab(240) = 0.987.

| Task | Result | Gate | Outcome |
|---|---|---|---|
| FPR, single 'a', n=80 | 0.000 (k=1 in 30/30) | <= 0.05 | PASS |
| 2-shape power, a+o, n=80 | 0.000 | >= 0.80 | FAIL |
| 3-shape power, a+o+m, n=120 | 0.000 | >= 0.80 | FAIL |
| Hard pair u/n, n=80 (report only) | k >= 2 in 19/30 | none | mixed |

Selected k, two-shape trials: 4 in 1, 5 in 4, 6 in 25.
Three-shape trials: 4 in 1, 5 in 12, 6 in 17. Neither task ever
selected its true k.

## Diagnosis: stability separates one-vs-many, but cannot count

The consecutive rule did not stop early; it never stopped. On
two-class data the stability curve stays above the threshold at
every k: typical trial values S(2) = 1.000, S(3) = 0.74–0.80,
S(4) = 0.65–0.77, S(5) = 0.58–0.71, S(6) = 0.60–0.66, against
tau_stab(80) = 0.564. On three-class data S(2) = S(3) = 1.000 and
S(4)–S(6) remain 0.78–0.94 against tau_stab(120) = 0.802 in most
trials.

The reason is structural, and it closes the stability direction
as a counting method for this representation. The calibration
distribution measures how reproducibly pure jitter noise can be
split (per-seed maximum S mostly 0.44–0.53). Genuine data splits
reproducibly at EVERY granularity: a real class divided by size
or stroke weight gives nearly the same partition in every
subsample, so over-split stability (0.58–1.00) sits above the
noise ceiling at all k, not just at the true k. The gap between
the two distributions exists only at the first step, k = 2.
Stability can therefore certify "more than one cluster" against
this control family; it carries no information about how many.

This is the sixth selection rule to fail this control family,
each in a different diagnosed way (AE over-split by BIC, AE-2
could not count past 2, AE-3 undercounted at a pooled-max step
threshold, AE-4 failed in both directions at per-step quantiles,
AE-5 ran away under largest-k, AE-6 runs away under
consecutive-from-2). In all six, the representation separated
the known classes at the true k. The open problem is not the
representation and not any single rule's tuning; it is that
neither BIC margins nor subsample stability, as statistic
classes, count clusters in this representation. A successor
would need a different statistic class (held-out predictive
likelihood is one candidate); whether the AE line continues is
a judgment call for the next tasking, not something this report
prescribes.

## Evidentiary boundaries

Firmly documented: the three calibrated thresholds, all gate
outcomes, per-trial S curves and selected k
(results_ae6/controls_ae6.json), and the refusal of the Voynich
stage.

Not established: anything about the Voynich crops. The
sub-cluster question remains open, and the Round 160c T2 / T6
distributional split is untouched.
