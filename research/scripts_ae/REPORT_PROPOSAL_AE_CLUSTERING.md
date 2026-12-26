# Proposal AE — D_reg clustering arm: report

Preregistration: PREREG_AE_CLUSTERING.md, locked 2026-11-27 before any run.
Script: scripts_ae/ae_clustering.py. Results: results_ae/controls_ae.json,
results_ae/diagnostics_ae.json. Master seed 160700.

## Verdict

UNTESTABLE_INSTRUMENT (controls). The calibration controls failed all three
gates, so the Voynich clustering was not run. The run script refuses the
Voynich stage when the control file does not show a full pass, and it did
refuse. No cluster assignments exist for the 1,395 instances, and no medoid
overlays were produced.

## What was tested

The pipeline registers each glyph crop with the Round 130 D_reg
representation (64x64 canvas, skeleton, distance transform, orientation
field), builds a 1,280-dimension feature vector (pooled orientation field
plus pooled canvas), standardises, reduces to 30 principal components, and
clusters with a diagonal-covariance Gaussian mixture, k = 1..6, k chosen by
BIC. Before touching the Voynich instances, the identical pipeline had to
pass three control tasks built from jittered renders of UnifrakturMaguntia
textura letterforms (the Gutenberg Bible textura tradition), 30 seeds each:

- 2-shape power: letters a and o, 40 instances each. A seed passes if BIC
  selects k = 2 and the adjusted Rand index against the true labels is
  at least 0.80. Required pass rate: 0.80.
- 3-shape power: letters a, o, m, 40 each. Pass if BIC selects k = 3 and
  ARI is at least 0.80. Required: 0.80.
- False-positive rate: letter a only, 80 instances. The failure rate is the
  fraction of seeds where BIC selects k of 2 or more. Required: at most 0.05.
- A fourth task, textura u against n, was run for the record only. Those two
  letterforms are near-identical in textura and no gate rested on it.

## Control results

| Task | Required | Observed | BIC k distribution over 30 seeds |
|---|---|---|---|
| 2-shape power (a, o) | pass rate at least 0.80 | 0.267 | k=2: 8, k=3: 6, k=4: 16 |
| 3-shape power (a, o, m) | pass rate at least 0.80 | 0.433 | k=3: 13, k=4: 17 |
| False-positive (a only) | rate at most 0.05 | 0.733 | k=1: 8, k=2: 14, k=3: 7, k=4: 1 |
| Hard pair (u, n), record only | none | 0.033 | k=1: 13, k=2: 4, k=3: 6, k=4: 7 |

Mean ARI at the BIC-chosen k was 0.861 on the 2-shape task and 0.952 on the
3-shape task. The clusters the mixture found were mostly pure; there were
too many of them.

## Diagnostics (run after the gate failed; not part of the gate)

Two checks localise the failure.

1. Forced k. Repeating the identical control sets with the mixture forced
   to the true k instead of BIC selection: 2-shape ARI was 1.000 in all 30
   seeds (minimum 1.000). 3-shape ARI averaged 0.967, at or above 0.80 in
   93% of seeds. The D_reg representation separates the known classes. The
   defect is in the k-selection rule, not in the representation or the
   features.

2. Stroke-branch check. One candidate explanation was the control
   generator's categorical stroke jitter (dilate, erode, or none), which
   could plant three sub-populations inside one letter class. On a
   single-class set of 80 instances clustered at k = 3, the adjusted Rand
   index between cluster labels and the stroke branch was 0.18. The
   over-splitting is not explained by that branch.

The remaining candidate causes were not adjudicated: thresholding an
anti-aliased render makes thin strokes connect or break discretely, which
jumps the skeleton features, and a diagonal Gaussian mixture can also tile
one curved, non-Gaussian class manifold with several components. Either
way, a selection rule that reports two to four clusters in 22 of 30
single-class runs cannot be trusted to count sub-types in the Voynich
material.

## What this does and does not settle

It settles nothing about the Voynich glyphs themselves. The question AE
asked (do discrete morphological sub-clusters exist among the 1,395 p/f
instances) is still open; this instrument, as specified, cannot answer it.
It also does not touch the Round 160c result: the word-position and hand
split was certified on labelled data with its own controls, and the AE
sensitivity half (the 1603 crosscheck) already holds in the ledger.

## Recommended successor

A new preregistration, not an edit to this one. Keep the representation,
features, and control sets. Replace BIC selection with a rule calibrated
directly against the single-class control: for example, select k by a
stability criterion, or set the selection threshold so the same pipeline
scores k = 1 on at least 95% of single-class seeds before it is allowed to
report k of 2 or more on real data. The forced-k results say the rest of
the pipeline is worth keeping.
