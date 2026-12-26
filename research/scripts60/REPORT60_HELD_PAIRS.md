> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 60: do neighbouring figures' objects add up to a merchant's mark? (issues #181, #109)

Preregistration: `scripts60/PREREG60_HELD_PAIRS.md` (merged first, PR #260). Scripts are in `scripts60/` and numbers in `results60/`. No meaning is assigned to any object, mark or glyph.

## Verdict

**Not supported. None of the 12 preregistered tests passes Holm, and several of them could not have detected the effect.**

1. **Part sets (T1 exact, T2 within one part).** Neighbouring objects match a Hudd mark's part set *less* often than random object pairs do. T1: 25 of 171 pairs, against 37.2 ± 4.8 for same-section random pairs (z -2.55) and 47.6 for any-section pairs. Against shuffled marks it is 23.3 (p 0.37). T2: 31 pairs, against 50.2, 59.6 and 30.5. The reason is that neighbours tend to look alike: most blind labels are `none`, and two `none` objects have an empty union. **These two tests are uninformative.** The planted positive control (f = 0.25) was not detected (T1 p 0.16, T2 p 0.41; T1 detection rate 20% at f = 0.25, 100% only at f = 0.5).
2. **Position-aware halves (T3).** 9 pairs match, against 5.3 (same section, p 0.062), 3.8 (any section, p 0.015) and 8.3 (shuffled marks, p 0.30). Holm-adjusted p is 0.18 at best. T3's positive control is strong (planted f = 0.25: 45 matches against 7.6, z +14.7). The same-section null failed its negative control, though: random within-page pairings gave p < 0.05 in 23% of 100 replicates. The exploratory same-page null (added after the debug run, false-positive rate 4%) gives 9 against 8.4, p 0.46. The 9 matches are almost all two neighbouring pharmaceutical jars that were each labelled `staff`. That is a page style, not a split mark.
3. **Shapes (T4).** Neighbour pairs are slightly *farther* from the nearest Hudd mark than random pairs: mean best distance 0.895, against 0.877 (same section, p 0.76), 0.846 (any section, p 0.96) and 0.790 (chimera marks, p 0.96). **This is also uninformative.** The planted control was not detected under the preregistered statistic (p 0.070 and 0.32), even though the planted pairs themselves score 0.38 against 0.90 for real pairs. A pair of clean half-marks scores low with *any* partner, so random pairs that include planted objects also score low. The mean-over-pairs statistic is too blunt for this.
4. **The f76v pair (sprig f76v_05 + red two-lobed object f76v_06).** The blind labels are sprig {staff} and red object {loop}. Their union {staff, loop} exactly equals the part set of Hudd 418 (round-41 labels) and is within one part of 9 marks. On shape it ranks 54th of 172 neighbour pairs and 23,826th of 63,546 possible object pairs (37th percentile). The nearest marks are Hudd 464, 442, 403, b and 445. **Hudd 93 ranks 468th of 488** for this pair (distance 3.30, against 0.69 for the best). Round 41 labelled Hudd 93 as only an initial letter, so its part set cannot meet this pair. The f76v pair was excluded from every test statistic because it generated the hypothesis.
5. **Blind relabelling.** The two blind passes agree only moderately: staff kappa 0.42, loop 0.38 (flagged unreliable), mean 0.40, exact set agreement 83% (pass 2 is mostly `none`). Agreement with the round-56 tags, made by labellers who knew the hypothesis, is low except for `staff` (kappa 0.49). Round 56 has `base2` on 15 objects and blind pass 1 on none, and `orb_o` on 14 against 5, with 1 in common. **The round-56 part tags should not be used as evidence.**

So, with blind labels, one neighbour rule and three nulls, neighbouring figures' held, worn and container objects do not combine into Hudd merchant marks more often than random objects do. The tests are weak, though. Two of the four could not detect a planted 25% effect, and the blind labeller found mark-like parts in only 20% of the objects. This is "no evidence found under these rules", not "ruled out".

## Owner's words

the project owner: [project hypothesis, see Research Questions in the ledger]

He read Hudd mark 93 (a B with a feathered arrow), turned sideways, as a lyre plus wheat. On f76v one woman holds a sprig and the woman next to her holds a red lyre-like object.

## What was done

- **Objects.** 357 entries from `data56/objects`: 195 containers, 130 worn items and 32 held objects. The 264 held stars were left out; the README says 265, but 264 carry the subtype `star`.
- **Neighbour rule (one rule for all pages).** For each object, take the nearest other analysed object on the same page that has a different holder (holder boxes IoU ≤ 0.5). They form a pair if their centres are ≤ 0.20 page widths apart. This gives 172 pairs (bath 98, zodiac 57, pharmaceutical 15, rosettes 2); 171 are tested once f76v is excluded. 0.10 gives 101 pairs and 0.30 gives 216.
- **Blind relabelling.** The 357 crops were shuffled (seed 6001), given random 4-letter codes and placed on grey tiles, 23 sheets of 16 (`results60/sheets/`). The labeller was a fresh agent session told only "a stroke-shape inventory of small drawn objects" plus the round-41 vocabulary in neutral wording. It was given no page, holder, neighbour, merchant marks or hypothesis. A second, different fresh session labelled 71 crops (20%, seed 6002; the prereg said 72, but round(0.2 x 357) = 71) in a new order with new codes. One code was misread (OGMB for QGMB); `601_parse_labels.py` corrects it. It was the only unmatched code.
- **Marks.** Round-41 pass-1 labels for 391 Hudd marks. `pict` and the planet flags were dropped, and a staff code adds `staff`. 383 marks have a non-empty set, and there are 530 half-splits (vertical and horizontal) for T3. The shape test uses all 488 Hudd SVG traces.
- **Statistics.** These are as preregistered. Nulls (a) and (b) use 10,000 random pairs each. Null (c) permutes mark tokens 10,000 times (T1 to T3) or draws 488 of 2,000 chimera marks (T4). T4 is the round-45 combined metric, with calibration constants from `results45/set_tests.json`, over 5 pair geometries x 8 orientations.

## Labels (blind pass 1, 357 objects)

| part | objects | | part | objects |
|---|---|---|---|---|
| none | 285 | | orb_p | 6 |
| staff | 43 | | orb_o | 5 |
| loop | 13 | | streamer | 3 |
| free_cross, cross_top, crescent, bar_c | 2 each | | tri, star | 1 each |

Of the 171 pairs, 33 have a non-empty union and only 11 have parts on both sides.

| own agreement (71 crops) | pass 1 positives | pass 2 positives | kappa |
|---|---|---|---|
| staff | 7 | 2 | 0.42 |
| loop | 3 | 2 | 0.38 (unreliable) |
| any part vs none | 12 | 5 | 0.28 |
| exact set agreement | | | 83% |

## Pairing tests (primary, 171 pairs, Holm over 12)

| test | null | observed | null mean ± sd | z | p | Holm p |
|---|---|---|---|---|---|---|
| T1 exact | (a) same section | 25 | 37.2 ± 4.8 | -2.55 | 0.998 | 1 |
| T1 exact | (b) any section | 25 | 47.6 ± 5.9 | -3.82 | 1.000 | 1 |
| T1 exact | (c) shuffled marks | 25 | 23.3 ± 2.7 | +0.64 | 0.37 | 1 |
| T2 within one | (a) | 31 | 50.2 ± 5.5 | -3.47 | 1.000 | 1 |
| T2 within one | (b) | 31 | 59.6 ± 6.3 | -4.58 | 1.000 | 1 |
| T2 within one | (c) | 31 | 30.5 ± 0.9 | +0.58 | 0.58 | 1 |
| T3 position | (a) | 9 | 5.3 ± 2.0 | +1.83 | 0.062 | 0.68 |
| T3 position | (b) | 9 | 3.8 ± 1.9 | +2.69 | 0.015 | 0.18 |
| T3 position | (c) | 9 | 8.3 ± 0.7 | +0.99 | 0.30 | 1 |
| T4 shape (mean distance, lower = closer) | (a) | 0.895 | 0.877 ± 0.027 | +0.70 | 0.76 | 1 |
| T4 shape | (b) | 0.895 | 0.846 ± 0.027 | +1.85 | 0.96 | 1 |
| T4 shape | (c) chimera marks | 0.895 | 0.790 ± 0.049 | +2.13 | 0.96 | 1 |

The preregistered rule is "supports pairing" only if a test passes under all three nulls. No test does.

Exploratory same-page null (not in the family): T1 25 vs 30.5 (p 0.95), T2 31 vs 38.8 (p 0.98), T3 9 vs 8.4 (p 0.46), T4 0.895 vs 0.906 (p 0.34).

## Controls

| control | result |
|---|---|
| T1 planted f = 0.25 (43 pairs), p under (a) / (b) | 0.16 / 0.43, **not detected**, so T1 is uninformative |
| T2 planted f = 0.25 | 0.41 / 0.64, **not detected**, so T2 is uninformative |
| T3 planted f = 0.25 | 45 vs 7.6 (z +14.7), p 0.0001 under (a), (b) and same page: **detected** |
| T4 planted f = 0.25 | 0.716 vs 0.753 (p 0.070) / 0.728 (p 0.32), **not detected**, so T4 is uninformative; planted pair scores 0.38, real 0.90 |
| Sweep, detection rate at p < 0.01 under (a), 20 replicates (T1 / T2 / T3) | f 0.05: 0 / 0 / 1.0; 0.10: 0 / 0 / 1.0; 0.25: 0.2 / 0 / 1.0; 0.50: 1.0 / 1.0 / 1.0 |
| Negative: random within-page pairings, false-positive rate p < 0.05 under (a), 100 replicates | T1 0.00, T2 0.00, **T3 0.23 (null (a) miscalibrated for T3)**, T4 0.03 |
| Same negative under the exploratory same-page null | T1 0.03, T2 0.04, T3 0.04, T4 0.06 |

T1 and T2 lose power because neighbours resemble each other: most pairs have two `none` objects, so planting at 25% only lifts the count back towards the random-pair level. T3 is miscalibrated under the section null because the labeller tags whole pages alike (every pharmaceutical jar on 88v-89r is `staff`). The same-page null removes that effect.

## Secondary (descriptive, no Holm)

| variant | pairs | T1 obs / null (a) | T2 obs / null (a) | T3 obs / null (a) (p) | T4 obs / null (a) (p) |
|---|---|---|---|---|---|
| coarse vocabulary (orbs and bars merged) | 171 | 27 / 40.3 | 32 / 52.1 | 11 / 5.8 (0.017) | n/a |
| threshold 0.10 | 101 | 8 / 20.9 | 9 / 28.5 | 5 / 2.2 (0.039) | 0.923 / 0.876 (0.91) |
| threshold 0.30 | 215 | 35 / 52.5 | 47 / 68.1 | 11 / 9.0 (0.26) | 0.863 / 0.856 (0.62) |
| bath only | 97 | 10 / 19.7 | 13 / 25.7 | 0 / 0.8 | 0.849 / 0.825 (0.77) |
| zodiac only | 57 | 3 / 4.5 | 5 / 10.7 | 0 / 0.0 | 1.039 / 1.037 (0.52) |
| pharmaceutical only | 15 | 11 / 11.5 | 12 / 12.2 | 8 / 4.2 (0.035) | 0.648 / 0.583 (0.93) |
| pairs with a held object | 12 | 6 / 2.4 (p 0.016) | 6 / 3.1 | 0 / 0.1 | 0.786 / 0.829 (0.33) |
| round-56 tags (not blind) | 171 | 15 / 15.2 | 19 / 29.3 | 5 / 1.4 (0.006) | n/a |

All T3 excesses come from staff + staff pairs on the pharmaceutical pages, and the same-page null absorbs them. The held-object subset (12 pairs, 6 exact matches against 2.4) is one look among many and is not claimed. Its matches are single parts such as {loop} or {orb_p} that equal a one-part mark set.

## The f76v pair

| | |
|---|---|
| blind parts | f76v_05 sprig {staff}; f76v_06 red object {loop} |
| distance apart | 0.19 page widths (a neighbour pair under the rule; excluded from the tests) |
| T1 / T2 / T3 | match / match / match. Exact: Hudd 418. Within one part: 35, 163, 257, 281, 348, 361, 416, 418, 473 |
| T4 score | 0.686; rank 54 of 172 neighbour pairs, 23,826 of 63,546 object pairs (37.5th percentile) |
| nearest marks (shape) | 464 (0.686, B left of A, r180), 442 (0.751), 403 (0.947), b (0.975), 445 (1.109) |
| Hudd 93 | rank 468 of 488 (distance 3.30, B over A, m90); round-41 part set {initial} |

At the part level, {staff, loop} is a common two-part set. Under the same-page null, the part tests as a whole find fewer matches than chance, so this exact match is not unusual. At the shape level, the pair is an ordinary pair.

## Top 20 pair-to-mark matches

The contact sheet is `results60/top20_pairs.png`, with the f76v pair as its last row; metadata is in `results60/top20_pairs.json`. The best scores are pairs of headdresses or crowns (f82r_24 + f82r_31 with Hudd 349, f84r_22 + f84r_23 with Hudd 412), pairs of pharmaceutical jars (101v-102r) and a tub with its headdress (f76v_02 + f76v_03 with Hudd 29). By eye, these are metric coincidences between blobby masks (faces, paint fills) and dense mark traces. None of the top 20 reproduces a mark's structure, and several marks match only through their plate numbers or legends.

## Deviations

- Pass 2 labelled 71 crops, not 72, because round(0.2 x 357) = 71.
- The second pass was done by a different fresh agent session, as preregistered, so kappa measures agreement between two labellers, not one labeller's consistency.
- One misread code was corrected (OGMB to QGMB).
- An exploratory same-page null (d) was added after a quick debug run (1,000 draws) showed the T3 negative-control failure under null (a). It is reported apart from the Holm family.
- Script names: the preregistered `604_shape_test.py` is split into `604_shape_distances.py` (distances) and `605_shape_test.py` (statistics, controls, f76v, Holm); the figure script is `606_report_figs.py`. The shared code is in `lib60.py`.
- The blind sheets are stored as JPEG (quality 80) after labelling, to save space.

## Limits

- The blind labeller is an agent, not a human. Pass 1 found a mark-like part in only 20% of the objects, and the agreement between the passes is moderate (kappa about 0.4). A stricter or looser labeller could change T1 to T3.
- The mark part sets are round-41 labels by a labeller who knew that round's hypotheses, and they cover 391 of 488 marks. Hudd 93 is labelled only as an initial.
- The object masks come from colour difference to the vellum, so they include hands, faces, hair and paint fills. Hudd traces include plate numbers and legends. The shape metric therefore rewards blob-on-blob coincidences, as the contact sheet shows. A better T4 would need clean object traces (337 of 1,058 exist in `data56/objects/svg`) and cleaned marks.
- For foldout spreads, "page width" is the spread's image width.
- Two of the four tests failed their positive control and the third failed its negative control under null (a), so the null result is weak. The rule-based neighbour definition also includes pairs (tub plus headdress, jar plus jar) that the project owner's idea, which is about two figures' held items, does not really cover. Only 12 pairs include a held object.
- No test here can show what an artist meant.

## Files

`scripts60/600_sheets.py`, `601_parse_labels.py`, `602_pairs.py`, `603_parts_test.py`, `604_shape_distances.py`, `605_shape_test.py`, `606_report_figs.py`, `lib60.py`. `results60/blind_key.json`, `labels_pass{1,2}.txt`, `labels.json`, `kappa.json`, `pairs.json`, `parts_test.json`, `shape_dist.npz`, `shape_planted.json`, `shape_test.json`, `controls.json`, `f76v.json`, `holm.json`, `top20_pairs.{png,json}`, `sheets/`, logs.
