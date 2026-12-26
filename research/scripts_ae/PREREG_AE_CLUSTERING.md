# PREREG — Proposal AE unsupervised clustering arm (locked 2026-11-27, before any run)

Source task: NEXT_TASK_WAVE6_Z_AND_AE.md Part A (Gemini-issued 2026-11-27), under
PREREG_WAVE6_TEST_PROPOSALS Proposal AE. The sensitivity half of AE is already
settled (1603 crosscheck, Holds, ledger row 79). This prereg covers the remaining
arm: D_reg visual stacking and clustering.

## Question
When all 1,395 Round 112 primary {p, f} gallows instances are registered with the
project's D_reg representation (scripts130/common130.py make_rep: 64x64 canvas,
skeleton, distance transform, orientation field) and clustered WITHOUT reading
any metadata, do discrete morphological sub-clusters emerge, and do they line up
with the word-position / hand structure certified in Round 160c (Proposal AB)?

## Pipeline (fixed before the run)
1. Masks: crops cut from the full-page source JPGs at each instance's data112
   box_page (the same coordinate space the R28 manifest boxes use, verified
   against the tiles), binarised by Otsu threshold, speck components < 8 px
   removed, tight-cropped to the ink bbox. No clean filter: every instance is
   attempted; masks with < 30 ink pixels or > 0.65 ink fraction are recorded
   as failed and excluded with the counts reported.
   Amendment (2026-11-27, before any run, reason recorded): the first draft of
   this prereg specified aligned-record crops via the scripts95 machinery, but
   the aligned-record set holds only 180 p/f records, not the full 1,395 — it
   cannot supply the masks. It is used instead as a validation overlap: for
   those 180 records, the D_reg distance between the clean_patch mask rep and
   the JPG/Otsu mask rep of the box-matched instance is reported (median) as a
   mask-quality check on the cheaper route.
2. Representation: common130.make_rep per mask (fixed orientation, no rotation
   search — D_reg is fixed-orientation by design).
3. Features: orientation field average-pooled 4x4 (4x16x16) concatenated with
   the pooled canvas mask (16x16) = 1,280 dims; per-dimension standardisation;
   PCA to 30 components.
4. Clustering: Gaussian mixture, diagonal covariance, k = 1..6, chosen by BIC.
   K-means silhouette for k = 2..6 reported alongside, not gated on.
5. Medoids: per cluster, the member minimising summed d_reg_pair distance to
   up to 50 sampled fellow members (seed 160700). Overlays: per-cluster mean of
   registered canvases plus the medoid canvas, rendered to PNG.

## Controls (run first; the Voynich stage does not run unless they pass)
Synthetic Gothic cursive controls from the UnifrakturMaguntia textura SVG
letterforms in data45 (Gutenberg Bible textura tradition): each instance is a
fresh jittered render (scale 0.85-1.15, rotation +/-2.5 deg, blur, threshold
jitter, stroke erode/dilate jitter), passed through the identical
mask -> rep -> feature -> GMM pipeline.
- 2-shape power: letters a + o, 40 instances each, 30 seeds. A seed passes if
  BIC selects k = 2 and ARI >= 0.80. Required power >= 0.80.
- 3-shape power: letters a + o + m, 40 each, 30 seeds. Pass if BIC selects
  k = 3 and ARI >= 0.80. Required power >= 0.80.
- False-positive rate: letter a only, 80 instances, 30 seeds. FPR = fraction of
  seeds where BIC selects k >= 2. Required FPR <= 0.05.
- Hard pair (reported, not gated): textura u vs n, 40 each, 30 seeds.
If any gated control fails, the verdict is UNTESTABLE_INSTRUMENT (controls)
and the Voynich clustering is not run.

## Metadata (read only after clustering is frozen)
Cluster x {hand, word_initial (word_pos = 0), paragraph_first (corpora10b pi
flag via the Round 160c AB join), letter (p vs f)}: G-tests with 10,000
label permutations, Holm across the four tests. Descriptive only; the gate
below does not depend on them.

## Gate
- STACKED_CLUSTER_VERIFIED: controls pass, BIC selects k >= 2 on the Voynich
  instances, and the cluster medoid overlays separate cleanly by eye
  (distinct shapes, not one shared blur) — the visual call is Carl's, made on
  the rendered overlays and stated in the report.
- NO_DISCRETE_CLUSTERS: controls pass and BIC selects k = 1.
- BORDERLINE_DEPENDENT: controls pass, k >= 2 selected, but the medoid
  overlays do not separate cleanly by eye.
- UNTESTABLE_INSTRUMENT (controls): any gated control fails.

## Seeds and outputs
Master seed 160700. Outputs in results_ae/: controls_ae.json, eval_ae.json,
assignments_ae.jsonl, overlay PNGs, REPORT_PROPOSAL_AE_CLUSTERING.md.
A clustering null rules out discrete sub-types only; it does not touch the
distributional word-position/hand split certified in Round 160c.
