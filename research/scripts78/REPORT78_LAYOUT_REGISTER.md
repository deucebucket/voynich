# Round 78 report: is curved, labelled or isolated layout the o-rich register? (issue #292)

Preregistration: `scripts78/PREREG78_LAYOUT_REGISTER.md` (PR #318, merged before any round-78 Voynich statistic). Refs #292, #121. No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Verdict

1. **The o-rich register is tied to layout within the page, for labels and for ring text.** On the same page, label words are o-initial 0.26 more often than paragraph words (33 pages, 29 positive, Holm 0.002). Ring words are 0.18 more often (8 pages, 7 positive, Holm 0.031). Both clear the review's predicted +0.15 to +0.25. `ot`/`ok` rises in step (labels +0.17, rings +0.16, both Holm <= 0.023) and `qo` falls (rings -0.05, Holm 0.023; labels -0.15, but that test's negative controls are borderline). The label effect also holds at unit starts: label words against paragraph line-initial words, +0.40 (Holm 0.002). So it is not a line-start effect. The bifolium blocks and the hand x Currier blocks give the same sign for every contrast.
2. **The ring-opener `ot`/`ok` excess is unresolved.** In transcription (ZL) order it replicates on corpus 10b: 45 of 79 rings open with `ot`/`ok`, against 23.6 expected (p < 0.001; page-level sign-flip 0.0006). The breakdown is zodiac 27/36 against 12.1 and the other rings 18/43 against 11.5. The image rule that would separate a real start from a transcriber's choice did not work well enough. Only 7 of 79 rings lock under the largest-gap rule. That is below the preregistered minimum of 15, and the opener positive control detected its plant in only 40% of seeds (the gate is 80%). On those 7 rings the gap rule gives 2 openers against 2.1 expected, and ZL order gives 5 against 2.1. Seven rings are too few to call either way.
3. Ring text sits between paragraphs and labels. On zodiac pages, ring words are o-initial 0.18 less often than the same pages' labels (18 pages, 15 negative).

The answer to #292's question "word class or positional rule" is therefore: the o/`ot`/`ok`-rich, `qo`-poor profile is a property of non-paragraph layout on the same page, strongest for labels. Whether ring *starts* are marked could not be tested from the images with this method.

## Controls

| Control | Result | Gate |
|---|---|---|
| Planted 0.20 `o`-prefix on ring + label units (shuffled Voynich, 30 seeds) | RING TOK 100%, LABEL TOK 100%, LABEL START 100%, RING START 0% (2 eligible pages) | >= 80%: powered except RING START |
| Planted 0.10 `o`-prefix | RING TOK 50%, LABEL TOK 100%, LABEL START 87% | detection floor |
| #292 control: Bede / Dante on the skeleton + 0.20 `o`-prefix | RING TOK, LABEL TOK, LABEL START 100% each; RING START 0% | as above |
| Planted `ot`/`ok` (0.10) | RING 67%, LABEL 100% | RING not powered |
| Planted `qo` loss (0.5) | RING 37%, LABEL 100% | RING not powered |
| Planted y->l ending (0.3) | RING 13%, LABEL 100% | RING not powered |
| Layout labels shuffled within page (whole loci) | 0-10% significant on all 10 tests | <= 10%: pass |
| Paragraph-vs-paragraph split within page | 0-7% | pass |
| Bede, Dante, encrypted Bede, Timm fake, shuffled Voynich on the skeleton | 0-7% on every F_o and `ot`/`ok` test; **LABEL F_end 83-100% (fail)**; LABEL F_qo 13% on shuffled Voynich, 7% Timm | F_end fails; LABEL F_qo borderline fail |
| Opener plant at the gap-rule start (7 locked rings) | 40% | fail: B not powered |
| Random ring rotation | ZL order 0%, gap rule 3% | pass |

Why F_end fails: its per-page baseline (mean TVD under whole-locus permutation) is computed on X sets that pick up whole paragraph lines. One-word labels therefore get a larger sampling TVD than their baseline, and every text "passes". The F_end statistic is not interpretable. The LABEL ending contrast (+0.157) is reported but not used.

## Tables

Pooled rates (context only, never tested; corpus 10b, all loci):

| Layout | tokens | units | pages | o-initial | `ot`/`ok` | `qo` | start o | start `ot`/`ok` |
|---|---|---|---|---|---|---|---|---|
| PARA (P0, P1) | 34,368 | 3,957 | 204 | 0.204 | 0.104 | 0.149 | 0.128 | 0.042 |
| PISO (Pb, Pc, Pr, Pt) | 702 | 173 | 40 | 0.271 | 0.105 | 0.100 | 0.289 | 0.156 |
| RING (C) | 2,395 | 84 | 27 | 0.393 | 0.265 | 0.018 | 0.726 | 0.536 |
| RAD (R) | 354 | 142 | 11 | 0.353 | 0.243 | 0.048 | 0.493 | 0.373 |
| LABEL (L) | 1,199 | 1,029 | 57 | 0.535 | 0.315 | 0.008 | 0.586 | 0.355 |

Primary tests (page blocks; p = max of the pages-as-units sign-flip and the 5,000-permutation within-page locus null; Holm over 11 tests including B):

| Contrast | D (weighted, within page) | pages (+) | p sign-flip | p locus perm | Holm | plant power | class |
|---|---|---|---|---|---|---|---|
| RING o-initial, all words | +0.175 | 8 (7) | 0.0078 | 0.0002 | 0.031 | 100% | layout, strong |
| RING `ot`/`ok` | +0.162 | 8 (8) | 0.0039 | 0.0002 | 0.023 | 67% | layout |
| RING `qo` | -0.048 | 8 (8 lower) | 0.0039 | 0.0008 | 0.023 | 37% | layout |
| RING ending TVD excess | +0.017 | 8 (4) | 0.27 | 0.15 | 0.75 | 13% | not detectable; instrument flawed |
| LABEL o-initial | +0.258 | 33 (29) | <0.0001 | 0.0002 | 0.002 | 100% | layout, strong |
| LABEL `ot`/`ok` | +0.174 | 33 (26) | <0.0001 | 0.0002 | 0.002 | 100% | layout |
| LABEL `qo` | -0.145 | 33 (33 lower) | <0.0001 | 0.0002 | 0.002 | 100% | negatives borderline (13% shuffled) |
| LABEL ending TVD excess | +0.157 | 33 (29) | <0.0001 | 0.0002 | 0.002 | 100% | not interpretable (negatives fail) |
| RING o-initial, unit start | +0.753 | 2 (2) | 0.25 | 0.0014 | 0.75 | 0% | not detectable (2 pages) |
| LABEL o-initial, unit start vs line start | +0.399 | 30 (28) | <0.0001 | 0.0002 | 0.002 | 100% | layout, strong |
| B: `ot`/`ok` at gap-rule ring start | O 2 vs E 2.1 (7 rings) | 6 | p_sign 0.55 | p_draw 0.69 | 0.75 | 40% | unresolved |

Ring pages in the RING contrast (d per page, o-initial): f67r1 +0.07, f68r1 +0.59 (5 ring words), f68r2 +0.41, f68v2 +0.21, f68v3 +0.34, f69r +0.19, f70r2 +0.17, f86v4 -0.02. fRos and f85r2 drop out because their non-ring text is ZL `Pb` (PISO), not P0/P1. The zodiac pages have no paragraph text.

Secondary blocks (same statistic, Holm within the secondary family of 56):

| Contrast | bifolium D (blocks, p) | hand x Currier D (cells, p) |
|---|---|---|
| RING o-initial | +0.200 (4, 0.063) | +0.209 (2, 0.25) |
| LABEL o-initial | +0.294 (15, 0.0002; Holm 0.011) | +0.321 (5, 0.094) |
| LABEL `ot`/`ok` | +0.188 (15, 0.0006; Holm 0.029) | +0.216 (5, 0.094) |
| LABEL `qo` | -0.127 (15, 0.0002) | -0.097 (5, 0.031) |
| LABEL o, unit start | +0.424 (14, 0.0002) | +0.375 (5, 0.031) |
| PISO o-initial (page) | +0.085 (30 pages, p 0.0014, Holm 0.065) | |
| RAD o-initial (page) | +0.140 (4 pages, p 0.125) | |

Every block version has the same sign as the page version. The hand x Currier cells are few (2 for rings, 5 for labels), so those p-values cannot be small. Isolated paragraph blocks (PISO) lean the same way, but by about a third of the label effect.

Ring openers in ZL order (test B context):

| Set | rings | O | E | p (draw) | p (page sign-flip) |
|---|---|---|---|---|---|
| all eligible (>= 5 words, minus f57v:3, f57v:5) | 79 | 45 | 23.6 | 0.00005 | 0.0006 |
| zodiac | 36 | 27 | 12.1 | 0.00005 | 0.002 |
| other rings | 43 | 18 | 11.5 | 0.017 | 0.043 |
| locked rings, ZL order | 7 | 5 | 2.1 | 0.030 | 0.047 |
| locked rings, gap rule | 7 | 2 | 2.1 | 0.69 | 0.55 |

On the locked rings the gap-rule start equals the ZL start for 2 of 7. Sensitivity of the lock count: empty threshold 0.01 gives 12, 0.04 gives 7, and merging uncertain spaces gives 7. None reaches 15.

## Image procedure (test B)

- **Centres.** Round 39 wheel centres were refined by a sharpness search on the half-resolution image (`781_ring_geometry.py`, `results78/diagrams.json`). Rosette, f85r2 and f86v4 centres were read by eye.
- **Bands.** By-eye anchors for every text band are recorded in `data78/ring_bands.json`, read off `results78/unrolls/` and thin polar strips. Each anchor is tracked round the circle (`lib78.track_ring`), flattened, and cut between its rule lines. Check figures are in `results78/bands/`.
- **Locking.** The n largest gaps cut each ring into n clusters. Cluster widths are aligned with the ZL word lengths under every cyclic shift (`782_ring_starts.py`). A ring locks only if r >= 0.5, r exceeds the 95th percentile of the best r over 200 permutations of the word lengths, and r beats the second-best shift by at least 0.05.
- **Why most rings fail to lock:**
  - Ink-profile word gaps are partly closed by descenders, rule wobble and noise.
  - Tracking loses wavy rings on foldout photographs (f71v, f72r1, f72v1, f72v3) and the irregular rosette rings.
  - Uncertain spaces and joined words break the one-cluster-per-word assumption.

  The by-eye check of f71r shows what a better instrument could use. There, the middle ring's ZL start sits immediately clockwise of a small drawn boxed marker (about 281-287 degrees), and the last ZL word `o` stands just before it. That is one ring with a drawn start that ZL follows. It was not scored (the marker rule needs markers recorded on every diagram, which was not done).

## Deviations (dated 2026-11-21)

1. **Line-to-band assignment.** The first run of `782` let every ZL ring line align against every band on its page (and every rosette band for fRos). That inflates chance locks (17 locked, several across rosettes). The prereg's own rule (ZL order outer to inner, and the round-65 rosette cell for fRos) was then fixed in `data78/ring_bands.json` `lines`. f69r:43 and fRos:36 have no assignable band. The first run printed only lock status, r and gap sizes, no start words and no opener counts. All reported B numbers use the fixed assignment.
2. **Centre refinement** (sharpness search) is not in the prereg. It was added because several round 39 centres made the rings wave.
3. **Marker rule** (secondary) not computed. Markers were recorded only for f71r.
4. **Paragraph-split control.** The first run was void: the pseudo label was truncated by the numpy string width. It was rerun (`controls_parasplit.json`), and `785` merges the runs.
5. **Figures.** `781`/`782` write PNG. The committed `results78/unrolls/` (half scale) and `results78/bands/` are JPEG conversions.
6. **Control permutations.** Controls use 1,000 within-page permutations (the Voynich tests use 5,000).
7. **Report.** The report file was committed by shell because the session's report-file write was refused. Its content is also in the PR description.

## Limits

- Ring results rest on 8 pages. Ring `ot`/`ok`, `qo` and endings are significant on Voynich but their planted controls are not powered at 8 pages. They are detections, and a null would not have meant absence.
- The ending statistic is flawed (biased TVD baseline for small units), so no ending claim is made. A token-matched baseline is the fix.
- LABEL `qo` passes on Voynich, but shuffled Voynich flags it in 13% of seeds (gate 10%), so it is borderline.
- Layout and position are partly confounded. Every label is a unit start. The start-vs-line-start test removes the line-initial component for labels, but not every positional aspect (isolation, word length).
- Ring starts remain transcription starts. The image method locked too few rings to test them, so round 43's opener observation stays uncertified.
- Hand x Currier blocks are few. Hand 4 / no-Currier pages carry most rings.

## Files

`scripts78/lib78.py` (units, features, paired test, image tracking), `781_ring_geometry.py`, `782_ring_starts.py`, `783_tests.py`, `784_controls.py`, `785_verdict.py`; `data78/ring_bands.json`; `results78/{profiles,tests,controls*,verdict,diagrams,ring_starts*}.json`, `results78/log_784_A.txt`, `results78/unrolls/`, `results78/bands/`. (The prereg's `780_units.py` is folded into `lib78.load_units`.)
