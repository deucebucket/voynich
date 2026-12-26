> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 61d: blinded visual judgment, do the one-loop gallows f/p contain a figure-8? (issues #181, #169)

Preregistration: `scripts61d/PREREG61d_GALLOWS_BLIND_EYE.md` (PR #299). It was merged before any judge saw an image. No meaning is assigned to any glyph. EVA letters are names for shapes.

## Verdict

**Not interpretable by the preregistered rule. Raw numbers do not support "f/p are an 8 + staff + bar".**

1. **Positive control failed narrowly.** Three blind judges saw an 8 (majority yes) in **70%** of the d + staff + bar/hook composites (42/60). The bar was 80%. The negative controls passed cleanly: o-composites 0% (0/60), stemmed null-script letters 1.7% (1/60).
2. **f/p vs k/t (raw, not interpretable):** majority yes in **11.3%** of f/p (17/150) vs **6.0%** of hand-matched k/t (9/150). D +0.053, within-hand permutation z +1.66, one-sided **p 0.069** (two-sided 0.146). That is short of the preregistered p < 0.01 even if the control had passed. On the soft score (yes 1, unsure 0.5), f/p 0.32 vs k/t 0.13 (p 0.0001). Most of that soft difference comes from "unsure" answers: judges hesitate more on f/p, but rarely say yes.
3. **Size of the gap to a real composite.** Where an 8 was actually drawn on a staff, the judges saw it 70% of the time. In f/p they saw one 11% of the time (Fisher p 1e-16, descriptive). Most f/p, flat-bar forms included, do not look like a composite with an 8 to blind eyes at full scan resolution.
4. **Flat vs hook: no difference.** Flat-bar label 15% (5/33), hook label 18% (2/11), Fisher p 1.0. f vs p: 17% vs 8% (p 0.12, Holm 0.23).
5. **Agreement is good.** Fleiss kappa binary 0.72 (3-way 0.58). Pairwise Cohen 0.70-0.74. On real gallows alone, binary Fleiss 0.51.
6. **Named cases.** f66r m08: 3/3 yes. m16: 2/3 yes. m15: 1/3 yes (2 unsure). f57v ring 3: the d at position 3 is an 8 to all three judges in repeats 1-3 and "unsure" in repeat 4. Position 9 (ZL f) is yes only in repeat 4 (2 yes, 1 unsure). Position 8 is "no" in repeats 1-3 and 3/3 yes in repeat 4. Repeat 4 disagrees with repeats 1-3 at all three positions (see Named cases). The f66r margin marks, which round 56 described as "8-like", are seen as 8s. The ordinary text f/p mostly are not.

No meaning is assigned to any glyph.

## The project owner's words (verbatim, from `scripts61/REPORT61_GALLOWS_EIGHT.md`)

> [project hypothesis, see Research Questions in the ledger]

Add-ons, relayed by the coordinator: [project hypothesis, see Research Questions in the ledger] / [project hypothesis, see Research Questions in the ledger].

## Method (summary; the prereg has the full detail)

- **Set: 495 coded cells.**
  - 150 f/p (f 53, p 97; every round-28 flat-bar or hook-labelled f/p offered first: flat 33, hook 11).
  - 150 k/t matched hand by hand (1: 75, 2: 62, 3: 8, 5: 5), at most 4 per page per class.
  - 60 d-composites and 60 o-composites. Each is a real 1:1 d or o crop at native scale on a pen-drawn staff with a bar (30) or hook (30), using the round-61 geometry.
  - 60 stemmed null-script letters (33 scripts, fewer than two holes).
  - 15 named cases.
- **Resolution and display.** Native full-scan resolution (round-17 darkness maps, about 27 px per x-height). One renderer for every item: grey ink on white, longer side of the ink box 168 px in a 180 px cell. There is no page, EVA or hand information. Each cell carries only a random 4-character code.
- **Judges.** Three fresh `sonnet` subagents. Each saw the 25 sheets in its own random order, and was given only the definition, word for word: "Does this sign contain a figure-8 shape (two stacked loops joined at a waist, possibly crossed by other strokes)? Answer yes / no / unsure, and if yes circle-describe where". They were given no hypothesis and no mention of gallows, merchant marks or the project owner. All three returned 495 answers with no unknown or duplicate codes, so no cleaning was needed.
- **Scoring.** Majority yes = at least 2 of 3 judges say yes.

## Controls

| Control | Required | Result | Pass |
|---|---|---|---|
| PC1 d-composites, majority yes | ≥ 0.80 | **0.70** (42/60); bar 0.73, hook 0.67 | **no** |
| NC1 o-composites, majority yes | ≤ 0.20 | 0.00 (0/60) | yes |
| NC2 stemmed null letters, majority yes | ≤ 0.20 | 0.017 (1/60) | yes |

Votes on the d-composites: 3 yes 38, 2 yes 4, 1 yes 6, 0 yes 12. The contact sheet shows that the misses are mostly composites whose source "d" crop is itself broken or not 8-shaped. Some round-30 1:1 alignments of EVA d give a blotted or partial glyph. The control was left unfiltered, as preregistered. The judges do see an 8 when a clean one is there, and they do not report one in a staffed o or in foreign letters.

## Primary test (raw; not interpretable because PC1 failed)

| | f/p | k/t | D | z | p one-sided | p two-sided |
|---|---|---|---|---|---|---|
| Majority yes | 0.113 (17/150) | 0.060 (9/150) | +0.053 | +1.66 | 0.069 | 0.146 |

The null is a within-hand permutation of the f/p / k/t labels: 10,000 permutations, seed 61420. Even with the controls passed, the preregistered rule (p < 0.01) would give **not supported**.

By hand (majority yes):

| Hand | f/p n | f/p | k/t n | k/t |
|---|---|---|---|---|
| 1 | 75 | 0.067 | 75 | 0.040 |
| 2 | 62 | 0.145 | 62 | 0.081 |
| 3 | 8 | 0.125 | 8 | 0.000 |
| 5 | 5 | 0.400 | 5 | 0.200 |

Votes on real gallows: f/p 0 yes 107, 1 yes 26, 2 yes 9, 3 yes 8. k/t 0 yes 135, 1 yes 6, 2 yes 2, 3 yes 7.

## Secondary (descriptive; Holm over S1-S2)

| Test | Result |
|---|---|
| S1 flat vs hook (f/p) | flat 0.152 (5/33) vs hook 0.182 (2/11), Fisher p 1.0, Holm 1.0 |
| S1 extra: unlabelled f/p | 0.094 (10/106) |
| S2 f vs p | f 0.170 (9/53) vs p 0.082 (8/97), Fisher p 0.115, Holm 0.23 |
| S3 soft score (yes 1, unsure 0.5) | f/p 0.322 vs k/t 0.130, D +0.192, z +5.7, p 0.0001 |
| S5 composites by left element | d bar 0.73, d hook 0.67, o bar 0.00, o hook 0.00 |
| f/p vs d-composites (descriptive, not preregistered) | 0.113 vs 0.700, Fisher p 1e-16 |

Per judge (yes / unsure rate):

| Judge | d-comp | o-comp | null | f/p | k/t | named |
|---|---|---|---|---|---|---|
| J1 | 0.73 / 0.12 | 0.00 / 0.13 | 0.00 / 0.05 | 0.15 / 0.41 | 0.07 / 0.11 | 0.40 / 0.27 |
| J2 | 0.70 / 0.12 | 0.00 / 0.03 | 0.05 / 0.05 | 0.23 / 0.42 | 0.07 / 0.16 | 0.53 / 0.13 |
| J3 | 0.70 / 0.13 | 0.00 / 0.10 | 0.02 / 0.03 | 0.07 / 0.19 | 0.07 / 0.09 | 0.40 / 0.20 |

Agreement: Fleiss kappa 3-way 0.58, binary 0.72; binary on f/p + k/t only 0.51. Cohen binary J1-J2 0.72, J1-J3 0.74, J2-J3 0.70.

The soft-score difference is the one place where f/p and k/t clearly separate. f/p draw "unsure" from J1 and J2 in about 41% of cases, against 11-16% for k/t. Something in the f/p loop region looks partly 8-like to two of the judges. It rarely reaches a firm yes, and the third judge (J3) gives f/p and k/t almost the same yes-rate (0.07 vs 0.07). This matches the raw machine excess of rounds 61-61c (a small, consistent lean, not a recognisable 8).

## Named cases (descriptive)

| Item | ZL | J1 | J2 | J3 | Majority | "where" (yes answers) |
|---|---|---|---|---|---|---|
| f66r m08 | - | yes | yes | yes | **yes** | upper right, crossed / stacked loops / twisted loops |
| f66r m15 | - | unsure | yes | unsure | no | upper right, stacked loops crossed |
| f66r m16 | - | unsure | yes | yes | **yes** | upper right, twisted loops |
| f57v ring 3 pos 3, rep 1 | d | yes | yes | yes | **yes** | whole sign |
| pos 3, rep 2 | d | yes | yes | yes | **yes** | whole sign, classic 8 |
| pos 3, rep 3 | d | yes | yes | yes | **yes** | whole sign |
| pos 3, rep 4 | d | unsure | unsure | unsure | no | - |
| pos 8, rep 1 | m | no | no | no | no | - |
| pos 8, rep 2 | m | no | no | no | no | - |
| pos 8, rep 3 | m | no | no | no | no | - |
| pos 8, rep 4 | m | yes | yes | yes | **yes** | upper right, large 8 |
| pos 9, rep 1 | f | unsure | unsure | no | no | - |
| pos 9, rep 2 | f | no | no | no | no | - |
| pos 9, rep 3 | f | no | no | no | no | - |
| pos 9, rep 4 | f | yes | yes | unsure | **yes** | upper right, diagonal 8 / twisted stacked loops |

ZL codes are those of repeat 1 at each position. Repeat 4 disagrees with repeats 1-3 at all three positions. Its "position 3" crop does not look like the clear d of repeats 1-3, and its "position 8" and "position 9" crops both look like a looped diagonal sign. Either the scribe varied the signs in repeat 4, or the round-26 position table aligns repeat 4 differently. This was not checked here, so the repeat-4 entries should be read with caution. In repeats 1-3, the position-9 sign (ZL f) is not seen as an 8 (0 of 3 majority).

## Figures

- `results61d/judged.png`: the contact sheet. It shows 10 random items each of d-composites, o-composites, null letters, flat-bar f/p, hook f/p, unlabelled f/p and k/t, plus all 15 named cases, with each judge's vote (Y / n / ?).

## Limits

- **Judges are language-model vision agents (sonnet), not human readers.** Their threshold for "figure-8" is their own. They do separate d-composites from o-composites and null letters sharply, so the instrument is not blind to the shape.
- **PC1 missed by 10 points.** The judges do not fail on the 8. The failures come from the unfiltered round-30 d crops, some of which are not clean 8s. A cleaner d pool would probably pass, but that would be a new preregistration.
- **The composites are partly machine-drawn**, with smoother staff strokes than real ink. A judge can tell them from real gallows, but the question asked does not depend on that.
- **Some real crops include neighbouring ink.** The round-30 component rule joins touching glyphs. Example: the first flat-bar f on the contact sheet carries an attached neighbour, and it is a 3/3 yes. This adds noise in both directions to f/p and k/t alike.
- **Resolution** is the native scan, about 27 px per x-height. A finer original would need a new image source.
- **Paths:** the judges could see file paths that name the project. The hypothesis, the groups and the counts were not given.
- **Named cases:** n = 1 each and descriptive. The f57v repeat-4 position alignment is uncertain.

## Reproduce

```
python3 scripts61d/61d0_build.py <packet_dir>     # set, key, cells, judge sheets (seeds 61401-61404, 61411-61413)
# three fresh judges answer <packet_dir>/J{1,2,3}/answers.tsv (prompt in the prereg)
python3 scripts61d/61d1_score.py <packet_dir>     # tests.json, judged_items.json, judged.png
```

Outputs: `results61d/key.json`, `cells.npz`, `answers_J{1,2,3}.tsv`, `tests.json`, `judged_items.json`, `judged.png`, `log_61d1.txt`.
