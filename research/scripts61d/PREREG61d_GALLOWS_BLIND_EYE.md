> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 61d preregistration: blinded visual judgment, do the one-loop gallows f/p contain a figure-8? (issues #181, #169)

Written and merged before any judge sees any image. No meaning is assigned to any glyph. EVA letters are names for shapes.

## Why

Rounds 61, 61b and 61c tried to test the project owner's idea that the one-loop gallows f and p (especially the flat-bar forms) are built from an 8 (EVA d) plus a staff plus a bar or hook. Every automatic shape method failed its own positive control. In round 61c, real-d composites were recognised as d only 28% of the time at 64 px (the bar was 80%). Yet all three rounds showed a raw f/p > k/t "d-like" excess (61c: held-out f/p d-called 19.3% vs k/t 10.4%, same hands, z +3.0). The conclusion was that the machine cannot see the 8 at that resolution. This round asks blinded judges to look instead.

## What was run before this was written

- `scripts61d/61d0_build.py` (seeds 61401-61404, 61411-61413) built the judging set and the judge sheets. Outputs: `results61d/key.json` (code -> item, never shown to a judge) and `results61d/cells.npz` (the rendered cells). No judge has been run. No yes/no answer exists.
- Rendering check: the coordinator looked at a quality sheet of 10 d-composites, 6 o-composites, 16 null letters and 10 k/t crops, to fix the display. Two changes were made after that look, and they apply to every item alike: a display floor of 0.22 on darkness, and pen strokes on the composites that are slightly thinner and darker. **No f/p crop and no named case was looked at.**

## The judging set (495 items)

Every crop is cut at the native resolution of the full-scan darkness map. That is the round-17 deskewed full-resolution map of the Yale IIIF images, about 27 px per x-height, so a gallows is about 60-80 px tall. Each item becomes a darkness patch and goes through one renderer: grey ink on white, with the ink box scaled so its longer side is 168 px in a 180 px cell. Page, line, EVA and hand are stripped. Each item is labelled only by a random 4-character code.

| Group | n | Source |
|---|---|---|
| f/p | 150 (f 53, p 97) | round-28 gallows records (units f, p; ligatures cph/cfh excluded), round-30 gallows component rule, kept at native scale. Every f/p record with a flat-bar or hook label (round-28 eye label `bar`/`hook`, or v101 `u`/`w` for f) was offered first. The rest were filled in a seeded random order. At most 4 per page. Hands: 1 = 75, 2 = 62, 3 = 8, 5 = 5. Styles in the sample: flat 33, hook 11, unlabelled 106 |
| k/t | 150 | round-28 k/t records, matched hand by hand to the f/p counts, at most 4 per page, seeded |
| d-composites | 60 (30 bar, 30 hook) | real 1:1 EVA d crops (round-30 aligned records, one clean component, 0.5-1.6 x-heights) at native scale. The round-61 composite geometry places the real d on a staff (2.2-2.8 x-heights, slightly bowed) with its centre 0.10-0.60 core widths right of the staff. A left bar or hook sits at the core's lower edge. Staff and bar/hook are pen-like strokes: the core's own stroke width and ink level, pressure taper, a smooth random density field, 0.6 px blur |
| o-composites | 60 (30 bar, 30 hook) | the same, with real 1:1 EVA o crops |
| null letters | 60 | the round-61 null-script pool (font-rendered letters of 38 scripts), restricted to letters with a stem by the round-61 stem rule and fewer than two enclosed holes. At most 2 per script (33 scripts). Each is scaled to 1.6-2.6 x-heights, with a blurred edge and the same density field |
| named cases | 15 | f66r margin marks m08, m15, m16 (round 56, full-resolution JPG). f57v ring 3 positions 3, 8, 9 in all four repeats (round-26 ring crops; position = seq_index + 1, ZL codes d, f, @169 at those positions in repeat 1) |

Each judge gets the same 495 coded cells in its own random order (seed 61410 + j), 20 per sheet, 25 sheets.

## Judges

Three independent, fresh subagents (model `sonnet`), J1, J2 and J3, run in parallel. Each one receives only:
- the directory with its own 25 sheets,
- the instruction to look at every coded cell and write one line per code to `answers.tsv` (`code<TAB>answer<TAB>where`),
- this definition, word for word:

> "Does this sign contain a figure-8 shape (two stacked loops joined at a waist, possibly crossed by other strokes)? Answer yes / no / unsure, and if yes circle-describe where"

Nothing else is given: no hypothesis, no mention of gallows, merchant marks or the project owner, no group names and no counts. Judges are told not to open any other file.

**Missing answers.** A judge that returns answers for fewer than 90% of codes is replaced once by a fresh judge with the same sheets. Answers other than yes/no/unsure (after lower-casing) are read as `unsure`.

## Scoring

- Per item, **majority yes** Y = 1 if at least 2 of the 3 judges answer `yes`. If an item has only 2 answers, Y = 1 if both say yes. An item with fewer than 2 answers is dropped.
- Soft score (sensitivity only): yes = 1, unsure = 0.5, no = 0, averaged over the judges.

## Positive and negative controls (required before reading any f/p number)

| Control | Required |
|---|---|
| PC1 d-composites, majority-yes rate | ≥ 0.80 |
| NC1 o-composites, majority-yes rate | ≤ 0.20 |
| NC2 null letters, majority-yes rate | ≤ 0.20 |

All three must pass for the f/p comparison to be interpretable. If any fails, the f/p numbers are still reported, as raw numbers that cannot be interpreted.

## Primary test

**P1: f/p vs k/t.** D = majority-yes rate(f/p) - majority-yes rate(k/t). The null is a within-hand permutation of the f/p / k/t labels: 10,000 permutations, seed 61420, one-sided p = P(D_perm ≥ D_obs), with the (1 + count) / (1 + N) convention. A two-sided p is also reported.

## Verdict rule (controls passed)

- **Supported (f/p show a visible 8):** P1 p < 0.01 **and** f/p majority-yes rate ≥ 0.50.
- **Partial (an 8 is seen in a minority of f/p, more often than in k/t):** P1 p < 0.01 and f/p rate < 0.50.
- **Not supported:** P1 p ≥ 0.01.

If the controls fail, the verdict is **not interpretable**, and the raw numbers are reported.

## Secondary (descriptive, own family, Holm over S1-S2)

- **S1: flat vs hook.** The majority-yes rate of flat-labelled f/p (n 33) vs hook-labelled f/p (n 11), two-sided Fisher exact.
- **S2: f vs p.** The majority-yes rate of f vs p, two-sided Fisher exact.
- **S3: soft score.** P1 repeated with the soft score (same permutation scheme).
- **S4: agreement.** Fleiss kappa over the three judges, both 3-way (yes/no/unsure) and binary (yes vs not-yes). Pairwise Cohen kappa (binary). Per-judge yes-rates per group.
- **S5: bar vs hook composites.** Control yes-rates split by the drawn left element.

## Named cases (descriptive)

The three votes and the "where" text for f66r m08/m15/m16 and for f57v ring 3 positions 3, 8 and 9 in each repeat. They are compared with the f/p and d-composite rates. No test.

## Outputs

`scripts61d/61d1_score.py` writes `results61d/answers_J{1,2,3}.tsv` (copied from the packet), `results61d/tests.json` and the contact sheet `results61d/judged.png`. The contact sheet shows the controls, a sample of f/p and k/t with their votes, and every named case. The report is `scripts61d/REPORT61d_GALLOWS_BLIND_EYE.md`.

## Limits known in advance

- The judges are language-model vision agents, not people. Their sense of a "figure-8" may differ from a human reader's.
- The composites are partly drawn by machine. Their staff and bar strokes are smoother than real ink, so a judge could tell a composite from a real gallows. The question asked does not depend on that.
- The judges see file paths, which name the project. The hypothesis is still not given.
- Native resolution is about 27 px per x-height, the same scan as rounds 61-61c. If the 8 is below what the scan resolves, no method on this scan can see it.
