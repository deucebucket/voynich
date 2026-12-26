# Preregistration: Proposal AE-5 — Stability-Based k-Selection for {p, f} Gallows Clustering

Locked before any AE-5 run. Successor to PREREG_AE4_CLUSTERING.md.
Approved 2026-11-27 in NEXT_TASK_AE5_AND_WORKSHOP_POLISH: BIC is
abandoned entirely; k is selected by subsample assignment
stability. Representation, GMM family and control suite unchanged.

## Question and representation

As AE-4. Masks, D_reg features (1,280 dims, standardised, PCA to
30), diagonal GMM (n_init = 2, max_iter = 300, reg_covar = 1e-4).

## Stability statistic (the AE-5 change; no BIC anywhere)

For a dataset Z of n points and a candidate k in 2..6:

- Draw B = 20 independent subsamples of 80% of the points
  (without replacement).
- Fit a diagonal GMM with k components on each subsample.
- For each pair of subsamples, compute the ARI between the two
  fits' predicted labels on the intersection of the pair's index
  sets (ARI is label-permutation invariant; no matching step).
- S(k) = the median of the pairwise ARIs over all 190 pairs.

## Threshold and selection

tau_stab(n) = the maximum, over 30 single-class 'a' calibration
seeds at size n and over k in 2..6, of S(k). Calibration seeds are
disjoint from evaluation seeds. Calibration is size-matched at
n = 80, 120 and 240.

Selected k = the largest k in 2..6 with S(k) >= tau_stab at the
matched n; k = 1 if no k clears it.

## Controls (run first; the Voynich stage refuses unless all
gates pass)

Same control data and jitter family as AE–AE-4.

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

As AE-3/AE-4: embedding once on all kept primary p/f instances;
selection by 30 subsamples of n = 240 under tau_stab(240), modal
k (ties to the smaller k); if modal k >= 2, one full-set GMM fit
at that k for assignments, medoids, overlays, and the AE-2
metadata contingency stage; if modal k == 1, verdict
CONTINUOUS_SPECTRUM.

## Verdicts

STACKED_CLUSTER_VERIFIED / CONTINUOUS_SPECTRUM /
UNTESTABLE_INSTRUMENT (controls), as AE-4. If any gate fails the
Voynich stage does not run and no tuning follows under this
preregistration.

## Seeds

Master seed 172400. Calibration blocks: +3000 (n=80), +3500
(n=120), +3800 (n=240). Evaluation: FPR +4000, 2-shape +5000,
3-shape +6000, hard pair +7000. Voynich subsamples +8000.
