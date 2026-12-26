> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# v2.5 stroke assembly: selection rule (written before the candidate grid is scored)

Committed before the v2.5 candidate grid is scored on development data and synthetic tune tiles, and before any
score on the fresh synthetic test25 tiles. The frozen held-out set (`data96v2/gt_heldout.json`) is not used at any
step; v2.5 is therefore NOT validated on held-out data (see `V2_5_STROKE_ASSEMBLY.md`).

## What was seen before this rule

Exploration on dev (10 snippets + the project owner's two f54r regression cases) and on 200 synthetic tune tiles (seed 404):
the loss accounting (`tools/stroketrace/v2/loss.py`) and single-flag runs of `ridge_fill`, `leg_prune`,
`end_extend` and the centre-ridge threshold `centre_t`. `ridge_fill` lowered centreline precision on dev by
0.05-0.07 at every setting tried and is not in the grid. No test25 tile has been scored.

## Candidate grid (family `v25`)

All on top of the shipped rung v2.3.1 (`prob mix, graph v21, paint, centre, hair, edge_gap_px 0`), with `end_extend` on:

- `end_ext_w` in {0.6, 1.0, 1.5}
- `centre_t` in {0.3, 0.4, 0.5}
- `leg_prune` off, or on with `leg_w` in {0.5, 1.0} x `leg_p` in {0.5, 0.7}

45 candidates, named `v25/e{end_ext_w}_c{centre_t}_l{leg_w|off}_p{leg_p}`.

## Rule

Reference: v2.3 (the task's reference rung); v2.3.1 (shipped) is reported alongside.

1. **Eligible** if all of these hold, each on dev (pooled over the 10 snippets) AND on synthetic tune (pooled over
   200 tiles):
   - centreline precision >= v2.3's minus 0.02;
   - stroke precision >= v2.3's minus 0.03;
   and both the project owner regression targets (`leg`, `small_loop`) have cover >= 0.8.
2. **Pick** the eligible candidate with the highest mean of dev centreline F and synthetic-tune centreline F (the
   same criterion that chose v2.3).
3. **Ties** (within 0.002 of the best mean): highest mean of dev and tune stroke F; then the candidate with fewer
   changes from v2.3.1 (leg_prune off before on; centre_t nearer 0.5; end_ext_w nearer 1.0).
4. If no candidate is eligible, nothing is picked and v2.5 is not added as a rung.

## Final comparison (after the pick, scored once)

The picked config, v2.3 and v2.3.1 on dev (12 snippets incl. regression) and on 200 fresh synthetic tiles
(`test25`, seed 2505, never scored before the pick): pooled metrics and paired cluster-bootstrap 95 % CIs
(2000 resamples, seed 1; `eval_heldout.bootstrap`). Also reported: the A-vs-B cross-validated dev score of the
grid (pick on one tracer team's snippets by the same rule's criterion, score on the other's), as an estimate of
selection optimism. These numbers describe v2.5; they do not make it the dashboard default.
