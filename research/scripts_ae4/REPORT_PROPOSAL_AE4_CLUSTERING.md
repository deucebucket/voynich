# Report: Proposal AE-4 — Per-Step Quantile Calibration for {p, f} Gallows Clustering

Preregistration: PREREG_AE4_CLUSTERING.md (locked before any AE-4
run). Representation, GMM, step rule and control suite as AE-3;
thresholds are per-step 95th percentiles of the single-class step
distributions, per NEXT_TASK_AE4_AND_PROPOSAL_AD.

## Verdict: UNTESTABLE_INSTRUMENT (controls)

Two of three gates failed. The Voynich stage did not run; the
script refused by design. No assignments, medoids or overlays
exist for AE-4.

## Control results (30 fresh seeds per task)

Per-step thresholds at n = 120: theta_2 = 437.9, theta_3 = 363.5,
theta_4 = 129.9, theta_5 = 268.7, theta_6 = 473.5 (compare AE-3's
single pooled maximum of 621.8 at the same n).

| Task | Result | Gate | Outcome |
|---|---|---|---|
| FPR, single 'a', n=80 | 0.067 (k=2 in 2/30) | <= 0.05 | FAIL |
| 2-shape power, a+o, n=80 | 0.900 | >= 0.80 | PASS |
| 3-shape power, a+o+m, n=120 | 0.567 | >= 0.80 | FAIL |
| Hard pair u/n, n=80 (report only) | k=1 in 30/30 | none | as in AE–AE-3 |

Three-shape decomposition (30 trials): k = 3 in 17, with ARI
1.000 in every one; k = 4 in 7 (overshoot past the true count);
k = 2 in 6 (undercount). The power figure counts only exact
k = 3 hits, so both error directions cost it.

## Diagnosis: the calibration bracket is now closed from both sides

AE-3 and AE-4 are the same rule at two threshold placements, and
they fail in opposite directions:

- AE-3 (pooled maximum): never overshoots, FPR 0.000, but the
  threshold sits above a third of genuine step_3 values;
  3-shape power 0.667, all misses by undercount.
- AE-4 (per-step q95): thresholds drop by roughly a third, and
  the errors appear on both sides: 2 false splits in 30
  single-class trials (FPR 0.067), and in three-shape trials 7
  overshoots to k = 4 alongside 6 remaining undercounts.

The step distributions explain why no placement of this
threshold family passes all three gates at once. Under the
single-class null the later steps are heavy-tailed: theta_4 at
n = 120 is only 129.9, yet genuine three-class data still
produces step_4 values above it in 7 of 30 trials once three real
clusters are fitted, because a diagonal GMM continues to gain BIC
by tiling a curved class manifold (the same effect AE's
diagnostics recorded). Meanwhile the genuine step_3 distribution
overlaps the null step_2 distribution enough that a threshold
strict enough for FPR <= 0.05 (at most 1 false split in 30)
removes a third of the true third steps. The signal and the
noise occupy the same range in both tails; moving the threshold
trades one gate against the other.

Across four attempts the consistent facts are: (1) the D_reg
representation separates the known classes perfectly whenever
the true k is fitted or selected (ARI 1.000 in every successful
multi-class trial in AE-3 and AE-4; AE forced-k diagnostic
1.000 / 0.967); (2) every BIC-based selection rule tried (raw
BIC, margin over k = 1, pooled-max steps, per-step quantile
steps) fails at least one preregistered gate on this control
family. A successor would need a different selection principle
rather than another threshold placement (for example stability
of assignments across subsamples, or held-out likelihood);
choosing one is a design decision above this report, and no
further tuning was attempted under this preregistration.

## Evidentiary boundaries

Firmly documented: the per-step thresholds at all three sizes,
the gate outcomes, the full per-trial k and step values
(results_ae4/controls_ae4.json), and the refusal of the Voynich
stage.

Not established: anything about the Voynich crops. The
sub-cluster question remains open after four instrument
attempts, and the Round 160c T2 / T6 distributional split is
untouched by any of them.
