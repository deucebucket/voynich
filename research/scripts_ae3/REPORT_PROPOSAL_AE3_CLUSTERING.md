# Report: Proposal AE-3 — Sequential Step-Rule Clustering of {p, f} Gallows Crops

Preregistration: PREREG_AE3_CLUSTERING.md (locked before any AE-3
run). Representation, GMM and control family unchanged from AE and
AE-2; the k-selection rule is the sequential step rule approved in
NEXT_TASK_AE3_AND_PROPOSAL_AC, with size-matched calibration.

## Verdict: UNTESTABLE_INSTRUMENT (controls)

The Voynich stage did not run. The script refused by design when
the 3-shape power gate failed. No assignments, medoids or overlays
exist for AE-3.

## Control results (30 fresh seeds per task; calibration seeds
disjoint)

Calibrated thresholds (max single-class step over 30 seeds):
theta_step(80) = 397.1, theta_step(120) = 621.8,
theta_step(240) = 1761.7. The steep growth with n confirms the
reason for the size-matching guard.

| Task | Result | Gate | Outcome |
|---|---|---|---|
| FPR, single 'a', n=80 | 0.000 | <= 0.05 | PASS |
| 2-shape power, a+o, n=80 | 1.000 (ARI 1.000 in all 30) | >= 0.80 | PASS |
| 3-shape power, a+o+m, n=120 | 0.667 | >= 0.80 | FAIL |
| Hard pair u/n, n=80 (report only) | k=1 in 30/30 | none | as in AE / AE-2 |

## Diagnosis

The step rule fixes the structural defect that ended AE-2. It can
count past 2: in 20 of 30 three-shape trials it selected k = 3,
and in every one of those 20 the recovery was perfect (ARI 1.000).
It never overcounts, and it never produces a bad three-cluster
fit. The failure is narrower than in either predecessor:

- In the 10 failing trials the rule stopped at k = 2 because
  step_3 did not exceed theta_step(120) = 621.8.
- The step_3 values separate almost cleanly. Passing trials:
  step_3 >= 641.8. Failing trials: step_3 <= 619.7, with seven of
  the ten between 518.5 and 619.7. The threshold sits in the
  narrow gap between the two groups, just above a third of the
  true third-class steps.
- theta_step is a maximum over 30 calibration seeds and over
  steps 2..6 pooled, so it is set by the single noisiest
  single-class step anywhere in the calibration set. At n = 120
  that extreme value (621.8) lands above the typical genuine
  step_3 produced by a real third class.

Across the three attempts the pattern is now consistent. The
D_reg representation separates the known classes whenever the
true k is fitted (AE forced-k diagnostic: ARI 1.000 at k = 2,
mean 0.967 at k = 3; AE-3: ARI 1.000 in all 50 multi-class trials
where the rule selected the true k). Every failure has been in
the selection rule's calibration, not in the features: raw BIC
over-splits (AE, FPR 0.733); a margin-over-k=1 rule cannot count
past 2 (AE-2, 3-shape power 0.000); a pooled-max step threshold
is placed by an extreme order statistic just above the genuine
third step (AE-3, 3-shape power 0.667).

Two candidate repairs exist for a successor preregistration, both
untested and stated here as options, not conclusions: calibrate
the threshold per step (theta for step_k from the single-class
distribution of step_k specifically, instead of the pooled max
over steps 2..6), or replace the maximum with a high quantile of
the calibration distribution. Whether either passes all three
gates at once is an empirical question. No tuning was attempted
under this preregistration.

## Evidentiary boundaries

Firmly documented: the three calibrated thresholds, the gate
outcomes, the per-trial selected k and step values
(results_ae3/controls_ae3.json), and the refusal of the Voynich
stage.

Not established: anything about the Voynich crops themselves. As
in AE and AE-2, the sub-cluster question stays open, and the
Round 160c T2 / T6 distributional split (word position and hand)
is untouched by this result; a clustering null would not have
ruled it out in any case.
