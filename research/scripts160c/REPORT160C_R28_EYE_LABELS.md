> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 160c: R28 repair, flat-bar vs hooked p/f gallows from blinded eye labels (Proposal Q arm 2)

The preregistration is `scripts160c/PREREG160C_R28_EYE_LABELS.md`, locked 2026-11-26 before any eye label existed. The script is `scripts160c/1601_r28_eye_labels.py`. Results:

- `results160c/controls_160c.json`: the data gate and both controls. Written before the real-label tests.
- `results160c/eval_160c.json`: gate, certified counts, controls and the verdict.
- `results160c/labels_export_160c.jsonl`: the unblinded export, replicated row for row from the workshop store and the queue manifest (the same rows the agent-token `/r28/export` serves).

Everything here is structural. No glyph is given a sound or a meaning.

## Verdict

**UNTESTABLE_INSTRUMENT (power).** The data gate is met and the null control is clean, but the positive control cannot reach its preregistered power bar at the certified-label count, so by the preregistration's own rule H1–H6 were not run on the real labels and no BAR vs HOOK association is certified either way.

## Data gate: met

the project owner labelled all 400 crops in both passes in the workshop view "Gallows labelling (R28)" (808 label records in the store; duplicates resolve last-write-wins, as in the export code; 400 distinct crops per pass, coverage 100%, gate 90%).

Repeat Cohen's kappa over all six classes is **0.773** (gate 0.60). Agreement is 346 of 400 (86.5%). For scale: Round 28's automatic image feature managed kappa 0.35 against eye labels. The eye-labelling instrument itself is reliable; what failed below is the test battery's power, not the labels.

Pass 1 rows against pass 2 columns:

| pass 1 \ pass 2 | bar | hook | loop | none | unclear | not-pf | total |
|---|---|---|---|---|---|---|---|
| bar | 107 | 16 | 0 | 0 | 0 | 3 | 126 |
| hook | 10 | 199 | 0 | 0 | 0 | 0 | 209 |
| loop | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| none | 0 | 1 | 0 | 0 | 0 | 0 | 1 |
| unclear | 0 | 5 | 0 | 0 | 6 | 1 | 12 |
| not-pf | 2 | 7 | 0 | 0 | 9 | 34 | 52 |
| total | 119 | 228 | 0 | 0 | 15 | 38 | 400 |

`loop` was never used in either pass, and no crop was agreed `none`, so the HOOK class below is `hook` alone in practice. Inter-rater kappa is not available: one rater. The preregistration requires it only if a second person labels pass 1.

## Certified labels

A crop is certified where the passes agree, excluding `unclear` and `not-pf`, per the preregistration. That leaves **306** crops: **BAR 107, HOOK 199**. Excluded: 54 disagreements, 34 agreed `not-pf` (mostly the star-drawing misses the queue design anticipated), 6 agreed `unclear`.

## Controls

Both controls ran on the real metadata of the 306 certified crops with simulated labels, 30 seeds each, 10,000 permutations per test (the preregistration fixes 10,000 for the tests and 30 seeds for the controls; the controls use the same permutation count).

| Control | Plant | Rule | Result |
|---|---|---|---|
| NC-NULL | P(HOOK) = 0.30 everywhere | any H1–H6 call at p_holm < 0.05 in at most 10% of seeds | **PASS**: per-test call rates at most 3.3% (H2 and H6 one call each, in one seed) |
| PC-ASSOC | P(HOOK) = 0.30, raised to 0.55 on paragraph-first lines | H1 reaches p_holm < 0.05 in at least 80% of seeds | **FAIL**: 19 of 30 seeds (63%) |

The preregistration's power rule is explicit: if the certified count is below the size at which PC-ASSOC reaches 80%, the verdict is UNTESTABLE_INSTRUMENT (power). That is this case.

## Why the power falls short

The certified set is dominated by paragraph-first lines: **263 of 306** crops sit on one, leaving a contrast group of 43. That is the manuscript's own doing, not a sampling flaw: p/f gallows concentrate at paragraph starts (Round 158 measured the paragraph-start rate at 15.3× the body rate), so a natural sample of p/f instances is mostly paragraph-first instances. The planted PC effect is large (0.30 to 0.55), but the H1 contrast is thin, the null permutes labels within hand × section cells, and Holm across six tests raises the bar further. Together they hold detection to about 63% where the preregistration demands 80%.

## Descriptive only (no test was run)

In the certified labels, the HOOK share is 0.662 on paragraph-first lines (174 of 263) and 0.581 on other lines (25 of 43). This is a description of the certified set. It is not a certified result, and no p-value attaches to it: the battery that would judge it did not pass its power control.

## What a rerun needs

A new preregistration; this one is spent. The labelling pool holds 1,395 p/f instances (Round 112 v1), of which 400 were queued. Labelling more of the pool, with the non-paragraph-first instances oversampled so the H1 contrast group is no longer 43 crops, is the direct fix. A within-cell statistic (a stratified G or CMH-style test) would also match the design better than a marginal G against a stratified null, but changing the statistic is a new preregistration, not a repair of this one.

## Run note

The first control run produced a null mean near 249 for a 2×2 G statistic, which is impossible (it should sit near its degrees of freedom). That was a bug in this script's vectorised expected-count computation for the permuted tables (a summed axis), not in the data. It was caught before any real-label test ran, fixed, and re-verified on synthetic data (null mean 1.02 on null data; a planted contrast detected) before the controls were rerun at the full 10,000 permutations. The gate and kappa numbers come from a separate code path and were identical in both runs.
