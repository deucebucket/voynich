# Report: Proposal AE-2 — Clustering with Single-Class-Calibrated k-Selection

Preregistration: scripts_ae2/PREREG_AE2_CLUSTERING.md (r160c worktree),
locked before any run. Script: scripts_ae2/ae2_clustering.py.
Results: results_ae2/controls_ae2.json.

## Verdict: UNTESTABLE_INSTRUMENT (controls)

The calibrated selection rule fixed the false-positive problem and
the 2-shape problem, and failed the 3-shape gate completely. The
Voynich stage did not run (the script refused by design), so the AE
question — whether the {p, f} gallows form discrete morphological
sub-clusters — remains open. The Round 160c distributional split
(word position and hand) is untouched by this result.

## What changed from AE

Same D_reg representation (1,280 features, PCA to 30), same
diagonal-covariance GMM, same jittered UnifrakturMaguntia textura
control suite. The only change is k-selection: instead of raw BIC
argmin, a k >= 2 model must beat k = 1 by a BIC margin larger than
theta, where theta is the largest margin produced by pure jitter
noise across 30 single-class 'a' calibration seeds at the same
sample size. Calibrated thresholds: theta = 251.1 BIC units at
n = 80; theta = 751.2 at n = 120. The noise margins are large and
grow steeply with n, which is itself why raw BIC argmin over-split
so badly in AE.

## Gate results (30 seeds each, disjoint calibration/evaluation seeds)

1. FPR (single-class 'a', n = 80): 0.033. PASS (gate <= 0.05).
   29 of 30 fresh seeds select k = 1; one seed selects k = 4.
2. 2-shape power (a + o, 40 + 40): 1.000. PASS (gate >= 0.80).
   k = 2 selected in 30 of 30 seeds, ARI >= 0.80 in all.
3. 3-shape power (a + o + m, 40 each): 0.000. FAIL (gate >= 0.80).
   k = 2 selected in 30 of 30 seeds; k = 3 never selected.
Hard pair u vs n (report only): k = 1 in 30 of 30 seeds, consistent
with AE's finding that textura u and n are near-identical forms.

## Why the 3-shape gate failed

The rule selects the smallest k whose margin over k = 1 exceeds
theta. In every a/o/m trial the 2-cluster margin already exceeds
theta_120 (one letter separates strongly from the other two), so
the rule stops at k = 2 and never tests whether a third cluster is
also supported. The rule is a one-sided test for "more than one
cluster", not an estimator of the number of clusters. This is a
design flaw in the preregistered rule, not an implementation bug:
the code implements the locked rule exactly, and the gate did its
job. Under the standing discipline the rule is not tuned and
re-run under this preregistration.

## Recommendation: AE-3 with a sequential step rule

Keep the representation, controls, and calibration principle.
Replace the margin-over-k=1 rule with a sequential step rule:
step_k = BIC(k-1) - BIC(k); select k = 1 plus the number of
consecutive steps, starting at step_2, that exceed a step
threshold calibrated on the single-class controls (the maximum
step margin over 30 single-class seeds and steps 2..kmax, size
matched). On the AE-2 evidence this directly addresses the
failure mode: 2-shape data should show one large step then noise;
3-shape data two large steps then noise; single-class data none.
Whether AE-3 runs is the judge's call in the loop.

## Files

- scripts_ae2/PREREG_AE2_CLUSTERING.md — locked preregistration
- scripts_ae2/ae2_clustering.py — full pipeline (controls stage ran;
  voynich and meta stages refused/skipped by design)
- results_ae2/controls_ae2.json — calibration margins, thresholds,
  per-trial selections and ARI for all four control tasks
