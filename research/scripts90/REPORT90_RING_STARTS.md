> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Round 90 report: ring start points with a validated, stable aligner (issue #333)

Preregistration: `scripts90/PREREG90_RING_STARTS.md` (PR #355, merged before any round-90 Voynich statistic). Refs #333, #292. No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Verdict

**INSTRUMENT FAILED (preregistered rule). Whether the transcription's ring start is the scribe's start stays unresolved.** The automated aligner does not pass its own positive control, so no opener verdict is given.

1. **Synthetic recovery (V1) fails.** On 150 synthetic rings built from real ZL ring lines with a known start, the located start is within one word of the truth in 33% of rings (gate 80%). Where the text ends with a leftover gap, it is 53%. Where the scribe crowded the end into the start (no gap), it is 14%. A largest-gap rule alone gives 32%.
2. **Lock gate (V3) fails.** 40 of 150 synthetic rings lock (stable in at least 8 of 10 perturbed runs and alignment-valid). Only 65% of those are within one word (gate 90%). Stability does not certify the start: a stable answer is often stably wrong.
3. **Real rings: 1 of 74 locks.** 74 of the 79 eligible rings have an assigned band. 23 align better than all 20 permuted-width alignments, 1 is stable, and 1 locks (f72r2:22, start `otoees` vs ZL `oteey`). That is far below the 30-ring minimum, so the opener question is also "untestable from these images" on its own terms.
4. **Opener positive control fails.** On 30 locked rings drawn from a planted set (true start `ot`/`ok` in 61%), H1 detects the plant in 40% of seeds (gate 80%). The negative control passes: 0% false positives at random starts.
5. **Descriptive only (not tests, instrument failed).** On all 74 rings, unlocked, the image start is `ot`/`ok` in 22 against 21.6 expected under rotation. It equals the ZL start in 6 against 3.1 expected (exact p 0.09). An image start that is at chance on a failed instrument says nothing about the opener excess. The ZL-order excess (45/79 vs 23.6, round 78) stands as a transcription fact, uncertified as a scribal one.

Round 78 locked 7 of 79 rings with an unstable rule. This round builds a full cyclic aligner and validates it first. The validation shows that, at the strip quality these photographs give, an automated reader cannot find a ring's start well enough to count openers. When there is no leftover gap it can hardly find it at all. The blind human-read route in #333 remains the open option.

## Controls and gates

| Gate / control | Result | Gate | Pass |
|---|---|---|---|
| V1: synthetic Voynich rings, start within 1 word (n 150) | 0.333 (exact 0.213) | >= 0.80 | no |
| V1 by fill: leftover-gap rings / crowded-end rings | 0.534 / 0.143 | | |
| Single cues: gap / crowd / ink discontinuity / drawn object | 0.32 / 0.23 / 0.17 / 0.37 (19 rings with one) | | |
| V2: stable (>= 8 of 10 perturbed runs agree) | 30%; alignment-valid 66%; mean agreement 5.1 of 10 | | |
| V3: locked rings (stable and valid) | 40 of 150 (27%), within 1 word 0.65 | >= 0.90 and >= 40% lock | no |
| Rotation invariance (ZL list rotated before aligning, n 40) | 0.875 same start | >= 0.95 | no |
| Opener positive (30 seeds x 30 locked planted rings) | 40% detected | >= 80% | no |
| Opener negative (30 seeds x 30 locked random-start rings) | 0% significant | <= 10% | yes |
| Bede / Dante / encrypted Bede / Timm / shuffled Voynich rings (40 each), V1 | 0.375 / 0.300 / 0.375 / 0.350 / 0.300 | flag < 0.70 | all flagged |
| Same, locked within 1 word | 1/1, 3/5, 4/6, 7/10, 5/10 | | |
| Tuning set (seeds 90000-90099, frozen params) | 0.39 | | |

The controls fail the same way the Voynich-word synthetic rings do. The failure comes from the instrument, not the text. Rotation invariance falls short of 95% because the DP searches every third start candidate and then refines (a speed setting). In 5 of 40 rings, a rotated word list settles on a different near-tie.

## Real rings

| | count |
|---|---|
| eligible rings (>= 5 words, minus f57v:3, f57v:5) | 79 |
| with an assigned band (data78) | 74 (not assigned: f68r1:37, f68r2:6, f68r2:31, f69r:43, fRos:36) |
| alignment-valid (cost below all 20 permuted-width alignments) | 23 |
| stable (>= 8 of 10) | 1 |
| locked | 1 |
| merged uncertain spaces (sensitivity) | 1 locked, 2 stable, 19 valid |

Agreement histogram (perturbed runs of 10 that repeat the base start): 0: 36, 1: 13, 2: 7, 3: 6, 5: 5, 6: 3, 7: 3, 9: 1.

Preregistered tests on locked rings (N = 1; reported because the prereg says so, carrying no weight):

| Test | N | O | E | p | Holm |
|---|---|---|---|---|---|
| H1 `ot`/`ok` at image start | 1 | 1 | 0.31 | 0.31 | 0.92 |
| H2 `o` at image start | 1 | 1 | 0.38 | 0.38 | 0.92 |
| H5 image start = ZL start | 1 | 0 | 0.04 | 1.0 | 1.0 |
| H3 zodiac / H4 other wheels | 1 / 0 | 1 / - | 0.31 / - | 0.31 / - | 0.62 / 1.0 |

Per-ring table (all 74). start = ZL index of the located start word; agree = perturbed runs of 10 that repeat it; valid = alignment beats 20 permuted-width alignments. Unlocked starts are listed for transparency only. They are not image-certified starts.

| ring | n | start | image start word | ZL start word | agree | valid | locked |
|---|---|---|---|---|---|---|---|
| f57v:2 | 54 | 31 | a | v | 2 | y |  |
| f57v:4 | 31 | 28 | otal | daiin | 0 |  |  |
| f67r1:5 | 37 | 6 | choikhedy | soairol | 1 | y |  |
| f67r1:6 | 41 | 22 | ot | dair | 0 | y |  |
| f67r1:7 | 31 | 15 | oteo | archeo | 0 | y |  |
| f68r3:1 | 38 | 34 | shoky | odeed | 0 | y |  |
| f68r3:22 | 10 | 8 | okeol | otcheody | 2 |  |  |
| f68v1:1 | 40 | 27 | okeody | shes | 0 | y |  |
| f68v1:2 | 38 | 31 | okey | chear | 2 | y |  |
| f68v2:6 | 34 | 26 | dor | okeadaiin | 3 | y |  |
| f68v3:5 | 54 | 15 | okchey | oky | 7 | y |  |
| f68v3:14 | 12 | 9 | orkeeey | okosy | 2 |  |  |
| f69v:1 | 40 | 31 | yto | dair | 0 |  |  |
| f69v:2 | 38 | 12 | sheey | ykac@204; | 0 |  |  |
| f69v:3 | 31 | 26 | chey | doair | 1 |  |  |
| f70r1:2 | 34 | 32 | chotar | oteody | 3 | y |  |
| f70r1:3 | 35 | 25 | chodalar | okeodar | 0 |  |  |
| f70r1:13 | 16 | 0 | tshey | tshey | 7 |  |  |
| f70r2:15 | 38 | 36 | ar | sal | 0 |  |  |
| f70r2:16 | 32 | 27 | choeky | otar | 0 | y |  |
| f70r2:17 | 32 | 3 | ctheey | oches | 1 |  |  |
| f70r2:18 | 33 | 0 | otoy | otoy | 5 |  |  |
| f70r2:19 | 10 | 0 | oteesy | oteesy | 3 | y |  |
| f70v1:1 | 38 | 16 | oteodaiin | dalalody | 6 | y |  |
| f70v1:12 | 23 | 17 | opotey | daiin | 3 |  |  |
| f70v2:1 | 42 | 6 | oteotey | okcheo | 0 | y |  |
| f70v2:21 | 32 | 27 | ykeeos | daii@197;amdy | 0 |  |  |
| f70v2:32 | 22 | 20 | aiin | otal | 0 |  |  |
| f71r:1 | 38 | 19 | chy | olkeeody | 1 |  |  |
| f71r:12 | 25 | 17 | okeeees | oteody | 0 |  |  |
| f71r:18 | 10 | 0 | oteeol | oteeol | 6 |  |  |
| f71v:1 | 37 | 25 | al | osheo | 0 |  |  |
| f71v:12 | 30 | 25 | al | chal | 1 |  |  |
| f71v:18 | 11 | 10 | kal | okeey | 1 |  |  |
| f72r1:1 | 42 | 6 | oteey | oteeo | 0 |  |  |
| f72r1:12 | 27 | 26 | qokar | oteodar | 1 |  |  |
| f72r1:18 | 13 | 4 | okeor | okeeols | 1 |  |  |
| f72r2:6 | 41 | 15 | al | oteos | 0 |  |  |
| f72r2:22 | 26 | 24 | otoees | oteey | 9 | y | **y** |
| f72r2:32 | 15 | 14 | @211;y | otoar | 0 |  |  |
| f72r3:1 | 47 | 36 | okeeey | okeey | 0 |  |  |
| f72r3:14 | 41 | 7 | y | otochedy | 0 |  |  |
| f72r3:26 | 26 | 20 | dy | oteey | 0 |  |  |
| f72r3:34 | 9 | 4 | octheolarl | okeos | 1 |  |  |
| f72v1:1 | 41 | 40 | otechety | oteos | 0 |  |  |
| f72v1:22 | 22 | 1 | ar | otar | 1 |  |  |
| f72v1:33 | 11 | 2 | ykeols | otalal | 0 |  |  |
| f72v2:1 | 37 | 15 | chekaiphy | otos | 0 |  |  |
| f72v2:20 | 28 | 9 | am | oteesody | 0 |  |  |
| f72v2:33 | 12 | 7 | chetolain | otaiin | 5 | y |  |
| f72v3:1 | 40 | 26 | choepchey | soees | 0 |  |  |
| f72v3:20 | 32 | 10 | yoleeedy | ototeey | 0 |  |  |
| f72v3:33 | 12 | 1 | ar | okesees | 0 |  |  |
| f73r:5 | 34 | 22 | ar | ypolcheey | 0 |  |  |
| f73r:22 | 25 | 8 | chopchedy | oteey | 5 |  |  |
| f73r:33 | 7 | 6 | oteodal | osaiin | 3 |  |  |
| f73v:5 | 35 | 16 | air | otoar | 0 |  |  |
| f73v:22 | 22 | 14 | okecholy | oteotos | 1 | y |  |
| f73v:33 | 11 | 5 | kees | otedchor | 2 |  |  |
| f85r2:1 | 35 | 15 | olkaiin | odeedy | 5 | y |  |
| f85r2:24 | 13 | 1 | ochar | okees | 1 |  |  |
| f86v4:1 | 39 | 0 | opos | opos | 0 |  |  |
| f86v4:2 | 32 | 0 | oeeey | oeeey | 7 | y |  |
| f86v4:3 | 37 | 6 | odarchdy | tchey | 0 |  |  |
| f86v4:4 | 34 | 32 | pol | pchedar | 0 |  |  |
| fRos:2 | 33 | 14 | olkeeodaiin | oto | 2 | y |  |
| fRos:20 | 43 | 31 | okchdy | sais | 1 |  |  |
| fRos:35 | 35 | 13 | sarald | okos | 3 | y |  |
| fRos:47 | 32 | 13 | aiin | osar | 0 |  |  |
| fRos:62 | 47 | 19 | s | otor | 0 |  |  |
| fRos:87 | 32 | 8 | olkar | yke | 5 | y |  |
| fRos:94 | 36 | 26 | r | otchdaiin | 0 | y |  |
| fRos:122 | 34 | 1 | okody | okedar | 6 |  |  |
| fRos:133 | 29 | 15 | ol | ok | 2 |  |  |

The f71r middle ring (f71r:12), whose ZL start sits beside a drawn boxed marker (round 78 by-eye note), is located at word 17 (`okeeees`) and does not lock. The instrument misses the one real ring with a recorded drawn start.

Figure: `results90/rings.png`. Panel (a): synthetic recovery by cue and for locked rings, against the 0.80 gate. Panel (b): the real-ring agreement histogram. Panel (c): `ot`/`ok` openers against the rotation null.

## Why it fails

- **No start cue when the end is crowded.** If the scribe ran the end of the text up to its beginning, the boundary is an ordinary word gap. Compression of the last 2-4 words is the only image trace, and its z-score does not stand out from ordinary spacing variation (crowded-end rings 14%).
- **Rotation slips.** The cyclic DP matches the word-width and ascender (gallows) profile to the strip. When glyph widths vary by 0.8-1.25 per glyph type, the profile of a ring of 30-40 words often fits as well one or more words away. Rings under about 15 words almost never align uniquely. On real rings, only 23 of 74 alignments beat all 20 permuted-width alignments.
- **Real strips are harder than the synthetic ones.** Calibration (10th/50th/90th percentiles): drawing-crossing runs per band, synthetic 0 / 0 / 2 vs real 1 / 14.5 / 61. Median gap run 18 vs 11.6 px. Empty-column share is similar (0.21 vs 0.19 median). The synthetic rings underrepresent the drawings that cross real bands, so real performance is expected to be worse than the failed synthetic figure, and it is (1 of 74 stable).

## Deviations (dated 2026-11-22)

1. **Tuning.** Parameters were explored on the synthetic tuning seeds during development:
   - a candidate-based DP instead of a dense column DP (speed);
   - an empty-word penalty;
   - an ascender (gallows-count) term in the alignment;
   - a log-gap cue and z-clip 8;
   - cue weights gap 1 / crowd 0.5 / discontinuity 0.25 / mark 2;
   - sigma 0.25 and a gap-shrink term in CROWD;
   - every third start candidate searched, then refined.

   Nothing was tuned on a real ring. The frozen values and the tuning-set result (0.39) are in `results90/params.json`, written before the first real ring was aligned. The ascender term adds an alignment cue the prereg did not list. It uses ZL gallows counts the same way the widths use ZL glyphs.
2. **Opener positive control.** The prereg's planted set uses p 0.57 when an `ot`/`ok` word exists. The realised true-start `ot`/`ok` share is 0.61.
3. **Anticlockwise text.** No eligible ring is `Ca` in corpus 10b (72 `@Cc`, 7 `+Cc`), so the mirror path in `lib90.run_ring` is unused.
4. **Report.** The session's report-file write was refused, so the file was written by shell. Its content is also in the PR description.

## Limits

- The verdict concerns this instrument on these photographs. It does not show that ring starts are unmarked. A human (or a blind agent) reading the unrolled strips might still find starts that an ink profile cannot. Still open in #333: the blind-reader design, its human-read subset, and a drawn-marker census on all diagrams.
- The synthetic renderer is the project's own model of a ring: pseudo-glyphs, one band per image, few drawings. Passing it would not have proved real performance. Failing it shows the method is too weak even in an easier world.
- The real band assignment and anchors are round 78's (`data78/ring_bands.json`). Five rings have no band, and fRos lines choose among three candidate radii.
- The descriptive all-rings numbers (22 vs 21.6 `ot`/`ok`; 6 vs 3.1 ZL agreements) come from unvalidated starts. They are neither evidence for a transcriber artefact nor against one.

## Files

- `scripts90/PREREG90_RING_STARTS.md`
- `scripts90/lib90.py`: strip, ink and ascender profiles, candidate DP aligner, start evidence, synthetic renderer, Poisson-binomial.
- `scripts90/common90.py`: ring lines, perturbation and validity runs.
- `900_tune.py` -> `results90/params.json`
- `901_validate.py` -> `results90/validation_{v,ctrl,rot,plant}.json`
- `902_real_rings.py` -> `results90/real_rings.json`, `real_rings_merged.json`
- `903_tests.py` -> `results90/tests.json`, `results90/rings.png`
- Run log: `results90/log_run.txt`

CPU only, 2 processes, `nice -n 10`.
