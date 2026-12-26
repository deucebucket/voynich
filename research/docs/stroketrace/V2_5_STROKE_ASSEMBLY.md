> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# stroketrace v2.5: where the tracer loses centreline after the ink mask, and a fix (development data only)

the project owner's complaint: the tracer misses parts of obvious letters (legs, loops; `data96v2/owner_2026-11-22_missed_parts.webp`,
`data96v2/owner_2026-11-22_missing_leg_and_loop.png`). The filter study (`FILTER_STUDY_2026-11-26.md`) showed the ink
mask already holds about 99 % of the hand-traced centreline, so the loss is downstream of ink detection.

**Status: NOT validated on held-out data.** Everything here uses development snippets (`data96/gt_A.json`, `gt_B.json`,
`data96v2/regression.json`) and synthetic tiles only. The frozen held-out set (`data96v2/gt_heldout.json`) was not read,
scored or inspected. v2.5 is added as a named ladder rung; the shipped rung and the workshop default stay v2.3.1.

## 1. Loss accounting (`python3 -m tools.stroketrace.v2.loss --cfg RUNG`)

Each dev snippet is re-traced stage by stage with the rung's exact parameters. For every hand-traced centreline point
(1 px resampled, inside the scoring box), the share within 3 px (the metric's tau) of each stage's pixels; 13 snippets
(the 10 dev snippets, f66r traced by both teams, plus the project owner's two f54r cases), 6,084 GT points. `mskel` is the plain
mask skeleton, shown for reference; the v2.3 rungs use the centre-ridge skeleton (`skel`). In v2.5 the `bridged`
stage also includes the end extension.

| Stage (3 px reach) | v2.3 | v2.3.1 (shipped) | v2.5 |
|---|---|---|---|
| ink mask | 0.988 | 0.995 | 0.995 |
| (mask skeleton, reference) | 0.922 | 0.939 | 0.939 |
| skeleton used (centre ridge) | 0.907 | 0.909 | 0.913 |
| graph | 0.900 | 0.901 | 0.911 |
| after spur pruning | 0.887 | 0.888 | 0.905 |
| after bridging (+ end extension in v2.5) | 0.887 | 0.888 | 0.920 |
| chained strokes | 0.887 | 0.888 | 0.920 |
| final strokes | **0.876** | **0.878** | **0.909** |
| GT points missed by the final trace | 753 | 744 | 551 |

The same at 2 px (the filter study's reach): mask 0.988, skeleton 0.811, final 0.776 for v2.3.1; final 0.810 for v2.5.

**Where the missed points were lost.** Each point the final trace misses is charged to the first stage at which it falls
out of 3 px reach, and tagged by where it lies (near a GT junction <= 6 px, near a GT stroke end <= 6 px, on a closed GT
stroke, faint = ink probability < 0.5, other).

| First lost at | v2.3.1 | v2.5 | of which (v2.3.1 → v2.5) |
|---|---|---|---|
| ink mask | 29 | 29 | unchanged |
| skeleton | 520 | 430 | stroke ends 189 → 134, loops 121 → 104, faint 52 → 54, junctions 29 → 26, other 129 → 112 |
| graph construction | 43 | 11 | loops 21 → 1 (small loops dropped inside a junction cluster) |
| spur pruning | 78 | 32 | junctions 38 → 14, ends 28 → 16 |
| bridging, chaining, min-length / speck filters | 0 | 0 | none: the length and area filters lose nothing on dev |
| smoothing / resampling | 74 | 49 | ends 33 → 10 |

By location (all stages): ends 338 → 218, loops 165 → 124, junctions 79 → 50, faint 194 → 172, other 174 → 148.

**Diagnosis.**
1. The largest loss is the skeleton itself (520 of 744 missed points on v2.3.1). Thinning retracts each free end by
   about half a stroke width, and the U-Net centre head (thresholded at 0.5) fades at tapering tails. Hand tracers draw
   to the tip. Stroke ends are the single biggest category.
2. Spur pruning removes real short legs next to crossings (78 points, half of them at junctions): v2's rule measures a
   spur's own length, so a leg whose length is mostly inside the crossing blob is cut.
3. The min-length / area / speck filters and bridging lose nothing on dev. Gap bridging is not the problem.
4. What remains after v2.5 is mostly loops whose counter is filled or blotted (the skeleton runs through the ink blob,
   not round the outline the tracer drew), faint drawing lines the mask only partly holds (f26r), and skeleton paths that
   sit 3+ px off a thick stroke's traced line. These are not fixed.

Per snippet (share of GT within 3 px of the final trace):

| Snippet (tracer) | GT pts | mask | skeleton | v2.3.1 final | v2.5 final | missed |
|---|---|---|---|---|---|---|
| f1r_faded (A) | 416 | 1.000 | 0.940 | 0.904 | 0.909 | 40 → 38 |
| f26r_drawing (A) | 561 | 0.986 | 0.711 | 0.665 | 0.692 | 188 → 173 |
| f66r_clean (A) | 602 | 1.000 | 0.907 | 0.874 | 0.904 | 76 → 58 |
| f17r_paint (A) | 228 | 0.991 | 0.912 | 0.855 | 0.908 | 33 → 21 |
| f54r_L10-12 (A) | 894 | 1.000 | 0.919 | 0.883 | 0.927 | 105 → 65 |
| f4r_L10-11 (A) | 836 | 1.000 | 0.950 | 0.934 | 0.947 | 55 → 44 |
| f66r_clean (B) | 519 | 1.000 | 0.975 | 0.952 | 0.967 | 25 → 17 |
| f103r_dense (B) | 598 | 1.000 | 0.953 | 0.931 | 0.955 | 41 → 27 |
| f57v_ring (B) | 316 | 0.953 | 0.851 | 0.813 | 0.873 | 59 → 40 |
| f78r_pool (B) | 611 | 1.000 | 0.962 | 0.949 | 0.980 | 31 → 12 |
| f88r_jar (B) | 376 | 0.989 | 0.830 | 0.782 | 0.870 | 82 → 49 |
| owner_f54r_leg | 74 | 1.000 | 0.973 | 0.905 | 0.932 | 7 → 5 |
| owner_f54r_loop | 53 | 1.000 | 0.962 | 0.962 | 0.962 | 2 → 2 |

Overlays (missed GT points coloured by the stage that lost them; left v2.3.1, right v2.5):
`results96v2/v25/overlay_*_v231_vs_v25.jpg` (the project owner's two f54r cases, f54r lines 10-12, f66r, f88r).

## 2. Changes (each a config flag; all off by default)

Code: `tools/stroketrace/v2/assembly.py`, wired in `trace2.build_strokes` / `trace_image`. The new parameters live in
`trace2.ASM_DEFAULTS`, outside `V2_DEFAULTS`, so the book run's `params_hash` for the shipped rung is unchanged
(checked: same hash before and after).

| Flag | What it does | Kept? |
|---|---|---|
| `end_extend` (`end_ext_w`) | continues every free stroke end along its tangent through mask pixels, up to `end_ext_w` x local half-width + 1 px (undoes thinning retraction; never leaves the ink) | yes, 0.6 |
| `prm.centre_t` | threshold of the U-Net centre map that builds the ridge skeleton (was 0.5) | yes, 0.4 |
| `leg_prune` (`leg_w`, `leg_p`) | junction-aware pruning: a spur v2 would cut is kept if its protrusion past the junction's ink blob (length + end half-width - junction half-width) is >= `leg_w` x its body width and its mean ink probability >= `leg_p` | yes, 1.0 / 0.7 |
| `ridge_fill` | adds the mask-skeleton branches the centre ridge misses | **no**: dev centreline precision -0.05 to -0.07 at every setting (it traces ink nobody traced: drawing hatching, blobs) |

Not attempted: loop-closure bridging. On dev the regression loop is already covered (0.96) and the remaining loop losses
are filled counters, which a gap bridge cannot fix.

## 3. Selection (`V2_5_SELECTION.md`, committed before the grid was scored)

Grid: 45 candidates (`end_ext_w` {0.6, 1.0, 1.5} x `centre_t` {0.3, 0.4, 0.5} x leg pruning {off, `leg_w` {0.5, 1.0} x
`leg_p` {0.5, 0.7}}), all on v2.3.1 with `end_extend`. Rule: eligible if, on dev AND on synthetic tune, centreline precision
>= v2.3 - 0.02 and stroke precision >= v2.3 - 0.03, and both the project owner targets cover >= 0.8; pick the highest mean of dev
and tune centreline F; ties within 0.002 by stroke F, then simplicity.

Outcome (`python3 -m tools.stroketrace.v2.study25 --select ...`): 12 of 45 eligible. The binding constraint was
synthetic-tune stroke precision (>= 0.906): the higher-scoring candidates with `centre_t` 0.3 or `leg_w` 0.5 failed it.
**Pick: `v25/e0.6_c0.4_l1.0_p0.7`** (score 0.9098, tied with its `leg_p` 0.5 twin, chosen on stroke F), added to
`docs/stroketrace/v2_ladder.json` as rung **`v2.5`**.

Selection optimism, A-vs-B cross-validation on dev (pick on one tracer team's snippets by the dev part of the rule,
score on the other team's): out-of-fold centreline F 0.915, precision 0.916, recall 0.913, stroke F 0.834 (picks
`e0.6_c0.3_l0.5` and `e1.5_c0.3_l0.5`), against v2.3's 0.889 / 0.926 / 0.856 / 0.787 on the same snippets. The
gain does not come from choosing on the scored snippets.

## 4. Final comparison (scored once, after the pick)

`results96v2/v25/final_comparison.json`. Dev: 10 snippets (f66r scored on tracer A, as `evalset` does). Synthetic:
200 fresh tiles (`test25`, seed 2505, from an asset file rebuilt by `tools/stroketrace/v2/assets2.py`; those tiles are
not bit-identical to the 2026-11-22 synthetic sets, so compare these numbers with each other, not with `V2_REPORT.md`).
95 % CIs: paired cluster bootstrap, 2000 resamples, seed 1 (`eval_heldout.bootstrap`).

| Dev (n = 10) | v2.3 | v2.3.1 | v2.5 | v2.5 - v2.3 [95 % CI] | v2.5 - v2.3.1 [95 % CI] |
|---|---|---|---|---|---|
| centreline F | 0.889 | 0.891 | 0.907 | +0.018 [+0.010, +0.028] | +0.017 [+0.007, +0.028] |
| centreline precision | 0.926 | 0.926 | 0.922 | -0.004 [-0.013, +0.004] | -0.004 [-0.013, +0.004] |
| centreline recall | 0.856 | 0.858 | 0.894 | +0.038 [+0.028, +0.053] | +0.035 [+0.023, +0.051] |
| stroke F | 0.787 | 0.786 | 0.824 | +0.037 [-0.004, +0.093] | +0.039 [-0.003, +0.095] |
| stroke precision | 0.857 | 0.854 | 0.847 | -0.010 [-0.046, +0.026] | -0.007 [-0.044, +0.030] |
| stroke recall | 0.728 | 0.728 | 0.803 | +0.075 [+0.022, +0.150] | +0.075 [+0.022, +0.150] |
| junction F | 0.532 | 0.532 | 0.569 | +0.037 [-0.017, +0.132] | +0.037 [-0.017, +0.132] |

| Synthetic test25 (n = 200) | v2.3 | v2.3.1 | v2.5 | v2.5 - v2.3 [95 % CI] | v2.5 - v2.3.1 [95 % CI] |
|---|---|---|---|---|---|
| centreline F | 0.886 | 0.888 | 0.903 | +0.016 [+0.014, +0.019] | +0.015 [+0.012, +0.017] |
| centreline precision | 0.963 | 0.962 | 0.949 | -0.014 [-0.016, -0.011] | -0.012 [-0.015, -0.010] |
| centreline recall | 0.821 | 0.825 | 0.860 | +0.039 [+0.036, +0.043] | +0.036 [+0.033, +0.039] |
| stroke F | 0.850 | 0.852 | 0.877 | +0.027 [+0.022, +0.032] | +0.025 [+0.020, +0.030] |
| stroke precision | 0.926 | 0.923 | 0.900 | -0.027 [-0.033, -0.021] | -0.024 [-0.030, -0.018] |
| stroke recall | 0.785 | 0.791 | 0.855 | +0.070 [+0.064, +0.077] | +0.065 [+0.059, +0.071] |
| junction F | 0.498 | 0.500 | 0.502 | +0.004 [-0.004, +0.012] | +0.002 [-0.006, +0.009] |

Precision guard (task: centreline precision may drop <= 0.02, stroke precision <= 0.03): met on dev and on test25 at
the point estimates. On test25 the stroke-precision CI reaches -0.033, so the guard is not met with confidence there.

## 5. The project owner's regression cases (f54r lines 10-11, dev data)

| Case | v2.3 / v2.3.1 | v2.5 |
|---|---|---|
| missing leg (`leg` cover within 3 px) | 0.812 (passes by 0.012) | **0.938** |
| missing loop (`small_loop` cover) | 0.962 | 0.962 |
| loop traced as ONE closed stroke | no | no |

In the overlays (`results96v2/v25/overlay_f54r_leg_v231_vs_v25.jpg`) the leg now runs out to its tip. v2.3.1 stopped
about a half stroke width short at the leg tip and at the loop's top, which is the end retraction in section 1. The
loop is covered all round, but it is still made of several strokes meeting at the crossing, not one closed stroke (as
in V2_REPORT limitation 7). In the f54r lines 10-12 snippet the small "o" (dropped by the graph stage in v2.3.1) is now
traced, and the right side of the leg-glyph's loop is still partly missed. The project owner's `missed_parts` photo is from an
unrecorded page and is not scored.

## 6. Cost

On one full page (f54r) the CLI run went from 47 s to 60 s (`--rung v2.5`): 3,118 → 3,322 strokes.

## 7. What is needed to ship v2.5 as the dashboard default

v2.5 was chosen and measured on development and synthetic data only. The one-time held-out set has been spent, and
re-scoring it would break the single-run rule in `V2_PLAN.md`. Before any switch:

1. **A fresh held-out set**, frozen before scoring:
   - Option A: about 20 new snippets traced by two independent tracers under `TRACING_GUIDE.md` and adjudicated as in
     V2_PLAN section 2. Use pages that are neither dev, held-out, nor synthetic-background pages; stratify over hands
     and over clean / faded / paint / drawings.
   - Option B: the project owner's own corrections (Trace-it line traces, typed "Mark wrong" edits, `apply_line_edits.py`). Use only
     those made after this commit, on pages not used here. Freeze the list and its sha256 before scoring.
2. **One preregistered run** of v2.3.1 vs v2.5 on that set with `eval_heldout.py`-style paired bootstrap. Ship rule as
   in V2_PLAN: centreline F CI lower bound > -0.01, stroke F or centreline recall CI lower bound > 0, no condition drop
   > 0.03, and stroke precision not lower by more than 0.03 at the CI lower bound (the synthetic CI above nearly reaches
   this).
3. Only then point `shipped` in `v2_ladder.json` at v2.5 and re-run the book with `cli2`.

## Reproduce

```
python3 -m tools.stroketrace.v2.assets2 --images library/manuscripts/voynich/source --out var/st25/assets.pkl
python3 -m tools.stroketrace.v2.gendata --assets var/st25/assets.pkl --out var/st25/synth --split tune   --n 200 --seed 404
python3 -m tools.stroketrace.v2.gendata --assets var/st25/assets.pkl --out var/st25/synth --split test25 --n 200 --seed 2505
python3 -m tools.stroketrace.v2.loss --images library/manuscripts/voynich/source --cache var/st25/cache --cfg v2.3.1 --out results96v2/v25/loss_v2.3.1.json --png DIR
python3 -m tools.stroketrace.v2.study25 --images ... --cache var/st25/cache --synth var/st25/synth --out results96v2/v25/grid_dev_tune.json --sets dev,tune --cv --configs v2.3 v2.3.1 GRID
python3 -m tools.stroketrace.v2.study25 --select results96v2/v25/grid_dev_tune.json
python3 -m tools.stroketrace.v2.study25 ... --out results96v2/v25/final_comparison.json --sets dev,test25 --base v2.3 --also-ref v2.3.1 --configs v2.3 v2.3.1 v2.5
python3 -m tools.stroketrace.v2.cli2 run --images DIR --out OUT --rung v2.5      # a page run with the v2.5 rung
```
