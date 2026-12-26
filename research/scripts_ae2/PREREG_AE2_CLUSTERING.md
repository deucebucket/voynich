# PREREG AE-2: Proposal AE clustering with single-class-calibrated k-selection

Locked 2026-11-27 before any AE-2 run. Successor to PREREG_AE_CLUSTERING
(verdict UNTESTABLE_INSTRUMENT, controls): the D_reg representation
separated known classes under forced k (2-shape ARI 1.000 in 30/30
seeds, 3-shape mean 0.967) but raw BIC selection over-split (2-shape
power 0.267, 3-shape power 0.433, single-class FPR 0.733). AE-2 keeps
the representation and the control suite and replaces only the
k-selection rule, per the tasking in NEXT_TASK_AE2_AND_PROPOSAL_AA.md.

## Representation (unchanged from AE)

Masks from jittered UnifrakturMaguntia textura SVG renders (controls)
or full-page JPG crops at data112 box_page with Otsu binarisation,
speck components < 8 px removed, tight crop (Voynich stage; a mask
fails if ink < 30 px or ink fraction > 0.65). Representation =
scripts130/common130.py make_rep (64x64 canvas, skeleton, distance
transform, orientation field). Features = ori_unit average-pooled
4x4 (4x16x16) + canvas pooled 16x16 = 1,280 dims, standardised, PCA
to 30 components. Clustering = diagonal-covariance GMM, n_init 2,
max_iter 300, reg_covar 1e-4.

## k-selection rule (the AE-2 change)

For a sample of size n, let D(k) = BIC(1) - BIC(k) for k = 2..kmax.
The threshold theta_n is calibrated ONLY on single-class 'a'
controls at the same n: theta_n = the maximum of D(k) over 30
calibration seeds and all k >= 2, i.e. the largest margin pure
jitter noise produced in 30 tries. Selection: the smallest k with
D(k) > theta_n; if no k qualifies, k = 1.

Calibration seed sets and evaluation seed sets are disjoint:
calibration seeds 170800+3000+s; FPR evaluation seeds 170800+4000+s;
2-shape power seeds 170800+5000+s; 3-shape power seeds 170800+6000+s;
hard pair seeds 170800+7000+s (report only). Master seed 170800.

Size matching: theta is calibrated at the n of the sample it will be
applied to. 2-shape (n=80) uses theta_80 from 30 single-class seeds
at n=80; 3-shape (n=120) uses theta_120 from 30 single-class seeds at
n=120; the FPR gate is evaluated at n=80 against theta_80. For the
Voynich stage, theta is calibrated from 10 single-class seeds at
n = n_kept (the number of instances whose masks survive), computed
after mask building and before any Voynich clustering. Mask building
reads no cluster structure, so this ordering does not contaminate
the calibration.

## Control gates (all must pass before the Voynich stage runs)

1. FPR: fraction of 30 fresh single-class 'a' trials (n=80) whose
   selected k >= 2 must be <= 0.05.
2. 2-shape power: fraction of 30 a+o trials (40+40) whose selected
   k == 2 AND ARI >= 0.80 must be >= 0.80.
3. 3-shape power: fraction of 30 a+o+m trials (40 each) whose
   selected k == 3 AND ARI >= 0.80 must be >= 0.80.
Hard pair u vs n (40+40) is report-only, as in AE.
kmax = 4 for controls.

If any gate fails, the verdict is UNTESTABLE_INSTRUMENT (controls)
and the Voynich stage does not run. No rule tuning after the gates:
the rule above is the whole design.

## Voynich stage (only if all gates pass)

All 1,395 data112 primary p/f instances; masks as above; kmax = 6;
selection by the rule with theta calibrated at n_kept (10 seeds).
Outputs: cluster assignments (JSONL with instance metadata),
per-cluster medoid (min mean D_reg to a 50-member sample) and mean
canvas overlay PNGs, sampled silhouette scores for context, and the
mask-validation overlap from AE (median D_reg between clean_patch
reps and JPG/Otsu reps on box-matched aligned records, descriptive).
If selected k >= 2, a descriptive metadata annex tests the frozen
assignments against hand, word-initial position, paragraph-first
line, and letter (G-tests, 10,000 permutations, Holm), as in the AE
script's meta stage; the annex is not gated and decides nothing.

Verdicts: STACKED_CLUSTER_VERIFIED if the calibrated rule selects
k >= 2 (discrete morphological sub-clusters exist under this
representation and rule); CONTINUOUS_SPECTRUM if it selects k = 1
(no discrete sub-types detected; this rules out discrete sub-types
at this representation, not the Round 160c distributional split).
