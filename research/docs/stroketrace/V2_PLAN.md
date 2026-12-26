> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# stroketrace v2: plan and preregistered success criteria

the project owner: [project hypothesis, see Research Questions in the ledger]

This file is committed before any v2 number is measured on the held-out set. Changes after the commit are allowed only in the
"Amendments" section at the end, each dated and with its reason, and only before the held-out scoring run.

v1 is `tools/stroketrace` as merged in PR #419 (report `scripts96/REPORT96_STROKETRACE.md`). v2 is built alongside it in
`tools/stroketrace/v2/`. The v1 book run (`var/stroketrace/watchdog.sh`) and its outputs are not touched.

## 1. Data splits

| Set | Content | Used for |
|---|---|---|
| **H (held-out)** | ≥ 40 new real snippets (target 48), stratified over hands 1-5 and the conditions clean / faded / paint / drawings, from pages that are neither dev pages nor synthetic background pages; list in `data96v2/heldout.json` | one scoring run of the frozen v1 and v2 candidates only |
| **D (dev)** | the 10 v1 snippets (`data96/gt_A.json`, `gt_B.json`) on f1r f4r f17r f26r f54r f57v f66r f78r f88r f103r; the project owner's two regression cases (`data96v2/regression.json`); Trace-it tracings and typed "Mark wrong" corrections from the workshop | tuning, model selection, debugging, regression tests |
| **S (synthetic)** | rendered tiles with exact truth (train / val / test split by seed) | training the segmenter, synthetic direction and attribution tests |

Rules:
- No parameter, threshold, architecture, training run or code path is chosen after looking at any score on H. H is scored once, by
  `tools/stroketrace/v2/eval_heldout.py`, after the v2 code and weights are frozen at a commit recorded in the report.
- Every v2 variant compared on H (the ablation ladder in section 4) is frozen before that run. The run scores all of them in one go,
  and the decision rules below choose what ships. A variant that fails its rule does not ship.
- Trace-it tasks never overlap held-out pages. The project owner's selected cases (f54r) stay in D, because he chose them after seeing v1 fail
  there.
- If a bug in the evaluation code (not the tracer) is found after the H run, it may be fixed and H re-scored. The bug and both
  results go in the report.

### Held-out selection (fixed procedure)

1. `tools/stroketrace/v2/heldout.py candidates` draws 240 × 90 px windows in a seeded order (seed 20261122) from every eligible page.
   A window is kept only if 5-30 % of it is ink and its ink spans ≥ 55 % of its columns. The ink is a flattened-darkness Otsu mask,
   with no tracer involved. Each window gets condition proxies: paint (vellum-relative chroma share), drawings (share of ink in
   components larger than 2.5 line heights in both directions) and faded (ink darkness relative to the page).
2. Per (hand, condition) cell, the candidates are listed in seeded order on contact sheets. The first ones that pass the by-eye check
   are taken. The check: the window contains script, and the condition is visibly present (paint touching or covering script; drawing
   ink within the window or touching script; ink clearly paler than the page's normal script; clean = none of these). Rejections are
   logged with a reason in `data96v2/heldout_selection.json`.
3. Targets: 12 snippets per condition (48 in all). Every hand gets ≥ 6 snippets, and every condition gets ≥ 2 hands where the book allows. Hand 4
   (zodiac, astronomical, cosmological) and hand 3 (stars) are included. At most 2 snippets come from any one page.

**As selected (frozen in `data96v2/heldout.json`, 2026-11-22):**
- 46 snippets from 38 pages: clean 13, faded 10, paint 11, drawings 12.
- By hand: hand 1 14, hand 2 11, hand 3 7, hand 4 6, hand 5 8.
- By section: herbal 26, biological 7, stars 6, zodiac 4, cosmological 2, pharmaceutical 1.
- Shortfalls against the targets:
  - Hand 2 has 1 faded snippet. Its script is uniformly dark, and no other hand-2 candidate showed faded script.
  - Hand 3 has 7 snippets (paint 1, drawings 1). Hand-3 herbal pages are few, and most of their windows hold no script.
- Before tracing, the v1 line geometry was used only to place windows on text lines. No traced stroke was read. The candidate file's
  sha256 is recorded in `heldout.json`.

## 2. Ground truth

- **Tracers:** two independent tracer agents (team A, team B), each tracing every H snippet by eye following
  `docs/stroketrace/TRACING_GUIDE.md`. They have no access to tracer output or to each other's files.
- **Adjudication:**
  - Strokes on which A and B agree are kept. Agreement means ≥ 80 % of the length lies within 3 px of the other tracer's centreline,
    and the agreed stroke takes A's polyline.
  - Strokes traced by only one tracer go to an adjudicator agent. It sees the original crop with the disputed strokes drawn in, and
    keeps or drops each one with a reason.
  - Junctions work the same way: matched within 6 px means kept (midpoint), and unmatched junctions are adjudicated.
- **Noise floor:** A vs B agreement (centreline F, stroke and junction recall / precision) is reported per condition.
- **Pen direction:** strokes marked `dir: sure` by a tracer form the real direction set. Direction counts as agreed when both tracers
  mark the stroke sure with the same order, or when one does and the adjudicator confirms it.

## 3. Metrics

These are the v1 definitions (`tools/stroketrace/metrics.py`), unchanged:
- centreline precision, recall and F at τ = 3 px;
- stroke recall and precision at 80 % cover;
- junction recall and precision at 6 px, matched one-to-one.

Stroke F and junction F are the harmonic means.

Each snippet is processed in its 1024 px window, like a page tile, and scored inside its box with a 3 px inset. This is the v1
protocol.

**Uncertainty:** a paired cluster bootstrap over snippets, 2000 resamples (seed 1), gives the 95 % percentile CI of each metric and
of each v2 − v1 difference. Pooled metrics are length- and count-weighted, as in `metrics.pool`. Results are given per condition and
for all of H.

## 4. Changes, in order, and the ablation ladder

| Step | Change | Target metric |
|---|---|---|
| v2.1 | small-loop and leg preservation in the mask/skeleton: no hole filling of small closed loops, junction-aware spur pruning (the project owner's cases) | junction R/P, regression cases |
| v2.2 | per-page paint vs iron-gall ink colour model (Lab a*/b* + multi-contrast stack) applied before skeletonising | centreline precision in paint |
| v2.3 | learned segmenter (small U-Net, CPU, trained on S + D labels) replacing / fused with the logistic fusion | centreline F (all), faded and paint |
| v2.4 | junction linking by direction and width continuity | stroke F, junction F |
| v2.5 | pen direction from nib-width modulation vs angle, end pooling and crossing order | direction coverage / accuracy |
| v2.6 | line geometry rebuilt from traced ink; attribution by stroke continuation | f54r/f4r lines, attribution accuracy |

The H run scores v1 and the cumulative ladder v2.1, v2.1+2, … , as well as the final v2.

### Decision rules (fixed now)

- **Ship rule for a step:** the step ships if, against the ladder rung below it, (a) its target metric improves with the paired 95 %
  CI of the difference excluding 0, and (b) overall centreline F does not drop (the CI lower bound of the difference is > −0.01).
  - For paint precision, the paint-condition snippets are used.
  - A step whose target is not measurable on H (direction, attribution) ships on its own criterion below.
- **Dashboard switch:** the overlay moves to v2 only if the final v2 against v1 on all of H has:
  - a centreline F difference CI lower bound > −0.01;
  - stroke F or junction F improved, with the CI excluding 0;
  - no condition whose centreline F point estimate drops by more than 0.03.
- **Primary success claims** (each reported as passed or failed, with CI), final v2 vs v1 on all of H:
  1. centreline F improves (CI of the difference > 0);
  2. paint-condition centreline precision improves (CI > 0);
  3. stroke F improves (CI > 0);
  4. junction F improves (CI > 0).
- **Pen direction:**
  - Synthetic test tiles (known direction): report coverage and accuracy with a Wilson CI. Success = coverage ≥ 25 % with accuracy
    ≥ 85 %, against v1's 11.6 % / 77.8 %.
  - Real (agreed hand-labelled subset): report coverage and accuracy. Success = Wilson lower bound of the accuracy > 0.5 with ≥ 20
    judged strokes. Otherwise the result is reported as "not established".
- **Line geometry and attribution:**
  - The rebuilt geometry must contain the f54r @165 row (line 11) and place f4r lines 10 and 11 on their rows. This is checked against
    the hand-traced line positions of the D snippets.
  - Origin attribution must beat chance on synthetic overlaps, with the Wilson lower bound of the accuracy > 0.5 among attributed
    cases and coverage reported.
  - The 6 known real cases are reported case by case and are not a criterion (n is too small, and all 6 are downward tails).
  - Without the synthetic result, `origin` stays labelled "not validated" in the outputs.
- **Regression cases (the project owner, f54r):** these are reported v1 vs v2 explicitly. They are not part of H and not a ship criterion, since
  they are dev data. v2 is expected to trace:
  - (1) the down-right leg of the looped glyph on line 10, with ≥ 80 % of its length within 3 px;
  - (2) the small lower-left loop of the p-like glyph on line 11, as a closed or near-closed stroke with ≥ 80 % cover.

## 5. Compute

- CPU only, ≤ 2 threads, nice 10. Any job over 30 min writes checkpoints and a log that keeps advancing, and gets a watchdog.
- GPU only through the project's job scheduler, and only if the CPU segmenter is too slow, in which case this plan is amended first.

## Amendments

**2026-11-22, before the held-out scoring run.** These decisions were made on dev and synthetic data only. The frozen ladder is
`docs/stroketrace/v2_ladder.json`.

1. **Ladder configs.**
   - v2.1 = spur pruning by body width + v1 chaining.
   - End-to-edge bridging is off: it lowered junction and stroke precision on dev and did not help the regression loop.
   - v2.4 = junction-cluster collapse (factor 1.5, at most 10 px) + continuation linking.
2. **v2.3 segmenter.** It is the mean of the U-Net ink head and the v1 fusion, with the skeleton thinned from the U-Net
   centreline-band head inside the ink mask ("mix + centre").
   - It was chosen among four variants by the highest mean of dev F and synthetic-tune F.
   - Real labels were not used for gradient training. Only 10 dev snippets existed, and they are needed for selection.
   - No Trace-it tracings had arrived.
3. **v2.4 targets.** Both stroke F and junction F (as the plan's table names). The rung ships if either passes, with the overall-F
   guard.
4. **Attribution (v2.6).**
   - Origin = the line where the pen started the stroke, from the v2 pen-direction model. The stroke continues out of its origin
     glyph into the other line; this is continuation in time.
   - The end-state continuation rule (free tip vs attached end) was at chance on balanced synthetic tune tiles (0.51). v1's
     proximity rule on v2 traces was also at chance (0.53). The direction rule reached 0.70 (Wilson 0.63-0.77) on tune.
   - It is confirmed or rejected on the synthetic test split.
5. **Real pen-direction labels.** The two tracers marked only 3 strokes "sure", and the adjudicators confirmed those 3. The real
   direction criterion (at least 20 judged strokes) can therefore only come out "not established". This is reported as such, and no
   new labels were collected after seeing any score.

**2026-11-22, after the held-out run (the project owner: [project hypothesis, see Research Questions in the ledger]).** H has had its single run, and it is not re-scored.

A post-run fix ships when it meets three conditions:
- dev centreline F does not drop by more than 0.01;
- synthetic tune centreline F improves;
- The project owner's regression cases are not worse.

The ship decision for v2.3.1 is fixed here, before its synthetic test run:
- **v2.3.1** = v2.3 + the paint model's "dark ink is never paint unless the colour says so" rule + hairline sensitivity (`hair`).
- **Evidence:** dev F 0.893 → 0.891, synthetic tune F 0.872 → 0.892, regression cases unchanged.
- **Not part of it:** the `heavy` skeleton option, which lowered synthetic paint F (0.948 → 0.925), and the combination of `heavy` with `hair`, which lowered dev F to 0.873.
- **Synthetic test, run after this amendment:** it reports v2.3.1 against v2.3 and is not used for selection.

Claims about v2.3.1 on real pages are limited to dev data and the book-wide census, which is a descriptive image measure.

