# Report: Proposal AE-5 — Stability-Based k-Selection for {p, f} Gallows Clustering

Preregistration: PREREG_AE5_CLUSTERING.md (locked before any AE-5
run). Representation and control suite as AE–AE-4; BIC is not used
anywhere. k is selected by subsample assignment stability exactly
as specified in NEXT_TASK_AE5_AND_WORKSHOP_POLISH: for each k in
2..6, S(k) is the median pairwise ARI of B = 20 independent 80%
subsample GMM fits on their pairwise intersections; tau_stab is
calibrated on 30 single-class seeds at matched n; the selected k
is the largest k whose stability clears tau_stab.

## Verdict: UNTESTABLE_INSTRUMENT (controls)

FPR passed cleanly; both power gates failed at 0.000. The Voynich
stage did not run; the script refused by design. No assignments,
medoids or overlays exist for AE-5.

## Control results (30 fresh seeds per task)

Calibrated thresholds: tau_stab(80) = 0.599, tau_stab(120) =
0.719, tau_stab(240) = 1.000.

| Task | Result | Gate | Outcome |
|---|---|---|---|
| FPR, single 'a', n=80 | 0.000 (k=1 in 30/30) | <= 0.05 | PASS |
| 2-shape power, a+o, n=80 | 0.000 | >= 0.80 | FAIL |
| 3-shape power, a+o+m, n=120 | 0.000 | >= 0.80 | FAIL |
| Hard pair u/n, n=80 (report only) | k >= 2 in 29/30 | none | see below |

## Diagnosis: the statistic works; the largest-k rule runs away

The stability statistic itself behaved exactly as the design
intended. On single-class data S(2) is low (trial values mostly
0.02–0.40, calibration maximum 0.599), so no false split cleared
the threshold in 30 fresh trials. On two-class data S(2) = 1.000
in every one of the 30 trials: at the true k the assignments are
perfectly reproducible.

The failure is in the selection rule's direction. The rule takes
the LARGEST k clearing tau_stab, and on multi-class data the
higher k values clear it too: splitting a genuine class into two
halves (for example by glyph size) is itself reproducible across
subsamples, so S(4), S(5) and S(6) also sit above the threshold.
Selected k in the two-shape trials: 4 in 3, 5 in 12, 6 in 15,
never 2. In the three-shape trials: 6 in all 30. Power counts
exact-k selections, so both power figures are 0.000 despite the
underlying statistic separating the classes perfectly at the
true k in all 60 multi-class trials.

Two further observations, stated as facts of this run:

- tau_stab(240) = 1.000: at n = 240 at least one single-class
  calibration seed produced a perfectly stable split at some k.
  A maximum-based calibration at that size would make any
  Voynich-stage selection impossible regardless of the rule's
  direction.
- The hard pair (u vs n) selected k >= 2 in 29 of 30 trials
  under stability, where every BIC rule selected k = 1. The
  textura u/n distinction, near-invisible to BIC, is apparently
  reproducible under subsampling. Report-only; no gate attached.

What would fix the direction (smallest clearing k, or a
stability drop-off rule) is visible in this data, but selecting
it now would be post-hoc tuning of a spent preregistration. The
rule as specified and locked was run exactly; the choice of a
successor rule belongs to the next preregistration.

## Five-attempt summary

AE (BIC): over-splits. AE-2 (margin): cannot count past 2.
AE-3 (pooled-max steps): undercounts. AE-4 (per-step q95):
both directions. AE-5 (stability, largest-k): runaway to the
maximum k. In every attempt the D_reg representation separated
the known classes at the true k; every failure is in the
selection rule, and each rule has now failed in a different,
diagnosed way.

## Evidentiary boundaries

Firmly documented: the three calibrated thresholds, all gate
outcomes, per-trial selected k and S values
(results_ae5/controls_ae5.json), and the refusal of the Voynich
stage.

Not established: anything about the Voynich crops. The
sub-cluster question remains open, and the Round 160c T2 / T6
distributional split is untouched.
