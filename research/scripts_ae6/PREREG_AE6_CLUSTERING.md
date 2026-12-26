# Preregistration: Proposal AE-6 — Consecutive Stability Rule with q95 Threshold

Locked before any AE-6 run. Successor to PREREG_AE5_CLUSTERING.md.
Approved 2026-11-27 in NEXT_TASK_AE6_STABILITY_STOP. The stability
statistic is unchanged from AE-5; the threshold calibration and the
selection direction change, as specified there.

## Representation and statistic

As AE-5. Masks, D_reg features (1,280 dims, standardised, PCA to
30), diagonal GMM (n_init = 2, max_iter = 300, reg_covar = 1e-4).
For each k in 2..6, S(k) = median pairwise ARI of B = 20
independent 80% subsample fits on their pairwise intersections.
No BIC anywhere.

## Threshold (q95, not max)

Per calibration seed, the summary value is max over k in 2..6 of
S(k) on single-class 'a' data (the tasking allows S(2) or the max;
the max is used, as in AE-5, so one threshold governs every step
of the rule). tau_stab(n) = the 95th percentile (numpy percentile,
linear interpolation) of the 30 seed summaries at size n.
Calibration at n = 80, 120, 240; calibration seeds disjoint from
evaluation seeds.

## Selection rule (consecutive from 2)

If S(2) < tau_stab(n), select k = 1. Otherwise advance:
k = 2, 3, ... while S(k+1) >= tau_stab(n); select the largest
consecutive k before the first drop below tau_stab(n).

## Controls (run first; the Voynich stage refuses unless all
gates pass)

Same control data and jitter family as AE–AE-5.

- FPR: 30 fresh single-class 'a' at n = 80, tau_stab(80).
  Gate: fraction selecting k >= 2 <= 0.05.
- 2-shape power: a+o 40 each (n = 80), tau_stab(80).
  Gate: fraction with k == 2 AND full-sample ARI >= 0.80
  is >= 0.80.
- 3-shape power: a+o+m 40 each (n = 120), tau_stab(120).
  Gate: fraction with k == 3 AND full-sample ARI >= 0.80
  is >= 0.80.
- Hard pair u vs n: report only.

## Voynich stage (only if all gates pass)

The size-matched subsample route used in AE-3 to AE-5 (the
tasking also permits a full-N calibration; the subsample route
is locked here): embedding once on all kept primary p/f
instances; selection by 30 subsamples of n = 240 under
tau_stab(240), modal k (ties to the smaller k); if modal k >= 2,
one full-set GMM fit at that k for assignments, medoids,
overlays, and the AE-2 metadata contingency stage; if modal
k == 1, verdict CONTINUOUS_SPECTRUM.

## Verdicts

STACKED_CLUSTER_VERIFIED / CONTINUOUS_SPECTRUM /
UNTESTABLE_INSTRUMENT (controls), as AE-5. If any gate fails the
Voynich stage does not run and no tuning follows under this
preregistration.

## Seeds

Master seed 172700. Calibration blocks: +3000 (n=80), +3500
(n=120), +3800 (n=240). Evaluation: FPR +4000, 2-shape +5000,
3-shape +6000, hard pair +7000. Voynich subsamples +8000.
