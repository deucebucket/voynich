# Preregistration: Proposal AE-3 — Sequential Step-Rule Clustering of {p, f} Gallows Crops

Locked before any AE-3 run. Successor to PREREG_AE_CLUSTERING.md (AE)
and PREREG_AE2_CLUSTERING.md (AE-2). Approved by the reviewing agent
2026-11-27 with a sample-size matching guard. Improvements to AE or
AE-2 belong in new preregistrations, never edits to spent ones; this
document changes only the k-selection rule and the size-matching of
its calibration, as specified in NEXT_TASK_AE3_AND_PROPOSAL_AC.

## Question

When the {p, f} gallows crops are represented by the D_reg
registration features used in AE and AE-2, do they form two or more
discrete morphological sub-clusters, under a k-selection rule whose
false-split behaviour is calibrated on known single-class data at
matched sample size?

## Representation (unchanged from AE / AE-2)

Masks from full-page JPG crops at data112 box_page (Otsu
binarisation, speck components < 8 px removed, tight crop; a mask
fails if ink < 30 px or ink fraction > 0.65). Representation =
scripts130/common130.py make_rep (64x64 canvas, skeleton, distance
transform, orientation field). Features = ori_unit average-pooled
4x4 (4x16x16) + canvas pooled 16x16 = 1,280 dims, standardised, PCA
to 30 components. Clustering = diagonal-covariance GMM,
n_init = 2, max_iter = 300, reg_covar = 1e-4.

## Selection rule (the AE-3 change)

For BIC values BIC(1..6) from GMM fits at k = 1..6 on the same
embedding, define the step margins

    step_k = BIC(k-1) - BIC(k),  k = 2..6.

theta_step(n) = the maximum, over 30 single-class calibration seeds
at sample size n, of max over k of step_k.

Selected k = 1 + (number of consecutive steps, starting at step_2,
that exceed theta_step at the matched n). The count stops at the
first step that does not exceed the threshold.

## Controls (run first; the Voynich stage refuses to run unless all
gates pass)

Control data: UnifrakturMaguntia textura SVG letters rendered with
the AE jitter family (scale 0.85-1.15, rotation +/- 2.5 degrees,
blur, threshold jitter, erode/dilate jitter). Calibration seeds are
disjoint from evaluation seeds throughout.

- Calibration: theta_step at n = 80, n = 120 and n = 240, each from
  30 single-class 'a' seeds.
- FPR: 30 fresh single-class 'a' samples at n = 80, theta_step(80).
  Gate: fraction selecting k >= 2 is <= 0.05.
- 2-shape power: 30 samples of a+o, 40 each (n = 80),
  theta_step(80). Gate: fraction with selected k == 2 AND
  ARI >= 0.80 is >= 0.80.
- 3-shape power: 30 samples of a+o+m, 40 each (n = 120),
  theta_step(120). Gate: fraction with selected k == 3 AND
  ARI >= 0.80 is >= 0.80.
- Hard pair u vs n (40 each, n = 80): report only, no gate.

## Voynich stage (only if all three gates pass)

Population: the 1,395 primary p/f instances from data112, masked as
in AE (kept count as reported by the mask stage).

Size-matched selection, per the approved guard: the embedding is
computed once on all kept instances. Selection uses 30 subsamples
of n = 240 kept instances (drawn without replacement, seeds
disjoint from all control seeds), each scored by the step rule
with theta_step(240). The selected k for the population is the
modal subsample k; ties resolve to the smaller k.

If the modal k >= 2: one GMM fit at that k on the full kept set
(fit only; no further selection) provides assignments, medoids and
overlay PNGs, and the metadata contingency stage from AE-2
(hand, word-initial, paragraph-first, letter; permutation p,
Holm across the four) runs on those assignments.
If the modal k == 1: verdict CONTINUOUS_SPECTRUM, no assignments.

## Verdicts

- STACKED_CLUSTER_VERIFIED: all control gates pass and modal
  k >= 2.
- CONTINUOUS_SPECTRUM: all control gates pass and modal k == 1.
- UNTESTABLE_INSTRUMENT (controls): any gate fails. The Voynich
  stage does not run and no rule tuning follows under this
  preregistration.

## Seeds

Master seed 171900. Calibration blocks: +3000 (n=80), +3500
(n=120), +3800 (n=240). Evaluation blocks: FPR +4000, 2-shape
+5000, 3-shape +6000, hard pair +7000. Voynich subsamples +8000.
GMM fits use the trial seed as random_state.
