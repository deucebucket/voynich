# R160c: blinded BAR / HOOK gallows crop labels

**What was labelled.** 400 crops of the p/f gallows glyph (308 `p`, 92 `f`) drawn from the Round 112 glyph instances (sampling seed 28028). For each crop the owner chose one of six classes: `bar`, `hook`, `loop`, `none`, `unclear`, `not-pf`. These are human visual judgements of crop shape. They are not readings and carry no meaning.

**Why.** Round 28's automatic image feature for flat-bar versus hooked p/f failed validation (kappa 0.35 against eye labels; 0.60 needed). Round 160c repairs the instrument by using human eye labels.

**Procedure as documented.**
- Preregistration: `research/scripts160c/PREREG160C_R28_EYE_LABELS.md` (locked 2026-11-26, before any label existed). Report: `research/scripts160c/REPORT160C_R28_EYE_LABELS.md`. Evaluation: `research/results160c/eval_160c.json`.
- Tool: the workshop view "Gallows labelling (R28)". Crops were blinded: page, hand, Currier class and section stayed server-side.
- One rater (the owner), two passes in different seeded orders. All 400 crops were labelled in both passes (808 label records; duplicates resolve last-write-wins).
- Blind flag: yes for both passes. The columns `page`, `line`, `hand`, `hygiene_flag` and `detector_conf` were attached after labelling from the export; they were not shown to the rater.
- Determination that a human made these labels: the report states the owner labelled all 400 crops in the workshop view, and the export keys are rater-prefixed (`<rater>.p1`, `<rater>.p2`).

**Counts.** Pass 1: hook 209, bar 126, not-pf 52, unclear 12, none 1. Pass 2: hook 228, bar 119, not-pf 38, unclear 15. `loop` was never used. Agreed in both passes: 346 of 400 (86.5%). Certified set (agreed, excluding `unclear` and `not-pf`): 306 crops (BAR 107, HOOK 199).

**Agreement.** Repeat Cohen's kappa over all classes: reported 0.773 (`eval_160c.json`, po 0.865, pe 0.4050); recomputed from this CSV by `export_human_labels.py`: po 0.8650, pe 0.4050, kappa 0.7731. Inter-rater kappa is not available (one rater).

**Used by.** Round 160c (verdict `UNTESTABLE_INSTRUMENT (power)`: the data gate was met, the positive control did not reach its power bar).

**Source.** `research/results160c/labels_export_160c.jsonl` (400 rows).

**File.** `gallows_crop_labels_R160c.csv`, one row per crop: `blind_id`, `instance` (round 112 instance id), `page`, `line`, `gallows_unit` (p or f), `eva_word` (transcription token containing the crop), `hand`, `hygiene_flag` (automatic crop-hygiene class from Round 112), `detector_conf` (automatic score), `box_x0..box_y1` (pixel box on the page image), `label_pass1`, `label_pass2`.

**Transformation.** Renamed `box_px` to four columns, and `labels.<rater>.p1/.p2` to `label_pass1/2` (the rater prefix is the owner). Rows sorted by `blind_id`. No columns dropped; the source has no free text.
