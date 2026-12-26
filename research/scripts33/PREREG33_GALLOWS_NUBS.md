> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 33 preregistration: nubs on gallows legs (Cistercian-like marks?)

Written 2026-11-21, before any measurement. Deviations go in a dated "Deviations" section.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

Context: his Symbol Lab equation "99" (Cistercian 90 + Cistercian 9 = the t gallows) and a build of Cistercian 20 + 300 + 5; issue #181.

## Question

Do Voynich gallows carry small side marks ("nubs": short ticks or bars off the legs) at fixed positions, the way Cistercian numerals place a stroke at a fixed height and side of the staff? Or are bumps random pen artefacts?

## Data

Round-28 gallows crops (`results28/gallows_crops.npz`, ~4,400; re-cropped at full resolution from `library/manuscripts/voynich/source/` with generous margins where needed), EVA letter (k, t, p, f, bench forms), hand, page, word position.

## Measurement

1. Skeletonise each crop; find the leg(s) (long near-vertical strokes) and the loop region; detect side spurs off a leg: skeleton branches of length 3-25% of leg height that are not part of the loops, the hook/bar of round 28, or the bench. Record side (left/right), relative height on the leg (0 top - 1 bottom), length, angle.
2. **Validation first:** eye-label ≥ 150 crops (blind to letter) as nub present/absent with approximate height; the detector must reach precision ≥ 0.8 and recall ≥ 0.7 on a held-out half, else the round reports "feature not validated" and stops (as round 28 did).

## Tests (only if validated)

- **T1 fixed positions:** are nub heights clustered (e.g. near 1/3 and 2/3 of the leg, Cistercian-like) rather than uniform? Statistic: likelihood ratio of a 2-3-component mixture vs uniform on [0.1, 0.9]; null: heights from spurs detected on non-gallows tall strokes (the stems of d, y tails, l) and from a pen-artefact simulation (random ink blobs along the stroke at the observed rate).
- **T2 independence like digits:** co-occurrence of nub positions with loop count / hook / bar (round 28 features): are combinations closer to independent (as digits in a positional numeral) than to a fixed set of whole shapes? Mutual-information vs a permutation null within hand.
- **T3 where they occur:** nub-bearing gallows by word position (paragraph-initial, line-initial, medial), section and hand vs within-page permutation (≥ 1,000).
- Positive controls: (a) Cistercian numerals rendered in pen-like strokes with jitter and noise, at Voynich crop size; the detector + T1 must recover the fixed heights; (b) the same strokes with random blobs only must NOT show clustering.

## Not claimed

No numeric value is assigned to any Voynich glyph. A pass says gallows carry positionally fixed side marks, consistent with a composite (Cistercian-like) design; it does not show they are numbers.
