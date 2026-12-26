> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 33: nubs on gallows legs (Cistercian-like marks?)

Preregistration: `scripts33/PREREG33_GALLOWS_NUBS.md`. Issue #181. PR #198, tag `round-33`.

## Verdict

**Feature not validated.** By the prereg stop rule the round ends here; the Cistercian controls and T1-T3 were not run.
- Nubs are rare by eye: 5 of 212 readable crops (2.4%), all on the left of the left leg, 4 of 5 on k.
- The automatic detector found none of them (tuning half precision 0.00, recall 0.00). By chance all 5 eye nubs fell in the tuning half; the held-out half had none (precision 0.00, recall undefined). Required: precision ≥ 0.8, recall ≥ 0.7.
- Eye heights (0 top, 1 bottom): 0.30, 0.40, 0.40, 0.70, 0.75; five values cannot answer T1.
No numeric value is assigned to any glyph.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

## Eye labels

280 round-28 crops (seed 20261133, all eight gallows units), shown blind to letter; 68 unreadable, 212 readable. Crop 2425 (k crossbar overshoot past the left leg) counted as a nub, flagged.

| By | Nubs / readable |
|---|---|
| Unit | k 4/105, t 1/71, p 0/7, f 0/3, cth 0/11, ckh 0/8, cph 0/4, cfh 0/3 |
| Hand | 1: 1/113, 2: 3/74, 3: 1/16, 5: 0/9 |
| Word position | initial 1/60, medial 4/150, final 0/2 |
| Line position | initial 0/27, medial 4/161, final 1/24 |
| Paragraph-first line | yes 0/38, no 5/174 |
| Section | herbal 4/165, biological 0/31, stars 1/16 |

The five: 1736 k hand 2 f34v:4 qokedar (left, 0.40); 404 t hand 3 f115v:32 teeodaiin (left, 0.70); 2583 k hand 2 f46r:3 chekhy (left, 0.30); 2051 k hand 2 f39v:3 okain (left, 0.75); 2425 k hand 1 f44r:4 ykchey (left, 0.40, crossbar overshoot).

## Bench crossing (exploratory, added 2026-11-21 after the project owner's f10v note)

Eye judgement on the same sample, no test.

| Unit | Bar crosses legs | Height median (range) | Extends past legs |
|---|---|---|---|
| cth | 11/11 | 0.80 (0.65-0.85) | both 9, left only 1, right only 1 |
| ckh | 8/8 | 0.80 (0.75-0.85) | both 8 |
| cph | 4/4 | 0.80 (0.75-0.85) | both 4 |
| cfh | 3/3 | 0.85 (0.80-0.85) | both 3 |

Both sides in 24 of 26. By hand: hand 1 20 crossings, median 0.80 (0.65-0.90); hand 2 8, median 0.80 (0.75-0.85). Two non-bench crops (2400 p, 2583 k) show a crossing from a neighbouring ch or misalignment. Four bench crops (1213, 1862, 4413, 3212) were relabelled after unblinding (flagged `relabel_after_unblind`; first pass 22/26). Six crops show a long stroke through the leg at mid height (0.45-0.55) running left: 1862, 4413 (cfh), 4394, 3212, 2900 (cph), 2400 (p), i.e. 5 of 7 readable cph/cfh; it resembles round 28's flat left bar of p/f drawn long. Descriptive only.

## Validation

Detector: skeleton side branches below the loop zone and above the foot, 3-25% of leg length, reaching ≥ 2 stroke widths, not a crossbar, not touching the border, not the bench stroke.

| Half | Readable | Eye nubs | Detected | TP | FP | Missed | Precision | Recall |
|---|---|---|---|---|---|---|---|---|
| Tuning | 102 | 5 | 3 | 0 | 3 | 5 | 0.00 | 0.00 |
| Held-out | 110 | 0 | 4 | 0 | 4 | 0 | 0.00 | undefined |

Tuning grid (loop zone 0.30/0.40/0.45 × reach 1.5/2.0/2.5) found 0 nubs throughout (2-13 FP): eye nubs are ~1 stroke width on legs 6-7 px wide. An edge-profile route found 2-3 of 5 but flagged 57-89 of 97 clean crops (precision ≤ 0.05), rejected. Frozen: loop zone 0.40, reach 2.0.

## Not run (stop rule)

Cistercian positive control, random-blob negative control, T1, T2, T3.

## Deviations (2026-11-21)

1. Round-28 crops used as cut (~12% margin); no re-crop.
2. One labeller; no agreement figure.
3. All 5 nubs in the tuning half by chance; halves not redrawn to keep the blind split.
4. Edge-profile route tried and rejected (`tune-edge` mode kept).
5. Bench-crossing feature added at the project owner's request; four bench fields re-entered after unblinding.
6. Cistercian renderings not used: data32 digit-2 strokes are ~33% of staff length, above the 25% spur limit; a rerun must shorten them.

## Limits

Resolution: legs ~60 × 6-7 px, nubs a few pixels; higher-resolution scans are needed for automatic measurement. Blind to letter is not blind to shape. Five positives support no rate comparison. Standard text controls do not apply. Says nothing about whether gallows are numerals.

Files: `scripts33/332_spur_detector.py` and others; `results33/` (nub_examples.png, eye_labels.txt, eye_breakdown.json, validation_tune.json, validation_heldout.json).
