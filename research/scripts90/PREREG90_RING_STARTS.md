# Round 90 preregistration: ring start points with a validated, stable aligner (issue #333)

Written 2026-11-21 and merged before any round-90 Voynich statistic is computed. Refs #333 (review 2 proposal 10, `review/REVIEW_69_79.md` section 5; detail `review/parts69/PART_C_pictures_shapes_layout_61d_69_71_78.md` sections 5 and 8) and #292. Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Why

In transcription (ZL) order, ring openers are `ot`/`ok`-rich: 45 of 79 rings against 23.6 expected (round 78 on corpus 10b; zodiac 27/36, other wheels 18/43). The ZL start of a ring is the transcriber's choice. If the scribe marked a start (a gap, a drawn sign, a crowded join where the end of the text meets its beginning), and the transcriber followed it, the excess says something about ring text. If the transcriber chose the start by eye from the words (for example "start at the word that looks like an opener"), the excess is made by the transcription. Round 78 tried a largest-gap rule. It locked 7 of 79 rings, and the review showed that the lock is unstable across thresholds (one of 23 rings locks in all four settings, and its start word still changes). Drawings intrude into the text bands, so the largest gap is often a picture.

Round 86 adds a reason to look at gaps and drawn objects together: after a drawing gap inside a line, words take line-start forms. A ring's start may therefore be marked by a gap or by a drawn object.

- **Opener effect real (marked start):** at image-located starts the `ot`/`ok` share is about 0.57 (the ZL-order rate), and the image start agrees with the ZL start far more often than chance.
- **Transcriber artefact:** at image-located starts the `ot`/`ok` share falls to the ring-word base rate (about 0.30), and agreement with ZL is at or near chance.

## Known before this file (disclosure)

- Round 78 numbers above; the review's lock-stability table (`review/parts69/...` section 5); the round-78 band figures (`results78/bands/`) and unrolls (`results78/unrolls/`), which show faint ink, word gaps that are often visible, rule lines, and drawings crossing the bands.
- The round-78 band anchors, centres and line-to-band assignment (`data78/ring_bands.json`) are reused unchanged. They were fixed in round 78 before any opener count.
- No round-90 code has been run on a real ring image before this file. The aligner is developed and tuned on **synthetic rings only** (below). Its frozen parameters are written to `results90/params.json` before the first real ring is aligned, and the real run reads that file.

## Departure from #333 as written

#333 asks for a blind reader (a human or an agent shown only the unrolled strips) to mark word gaps. The round brief for round 90 instead asks for an automated, validated aligner: unwrap each band to a strip, segment it, align the ZL word sequence to it cyclically, and locate the start by image evidence, with a synthetic positive control and a stability gate. That is what is preregistered here. The blind human-read subset is not done in this round and remains open in #333. The issue's other gates are kept: a positive control at >= 80% before any opener count, a stability gate per ring, the random-rotation negative, and "untestable from these images" if fewer than 30 rings lock.

## Data

- Rings: ZL circle loci (`C`, layout RING in `lib78.layout_of`) with at least 5 words, minus f57v:3 and f57v:5 (as in round 78): 79 rings. Words and units from `lib10.load_corpus("voynich_all", version="10b")`.
- Bands, centres, anchors and the line assigned to each band: `data78/ring_bands.json` and `results78/diagrams.json` (unchanged). fRos lines take the best of their rosette's candidate bands (round 78 rule; "best" = lowest alignment cost per word, below). Rings without an assignable band (f69r:43, fRos:36 in round 78) are not scored.
- Direction: `Ca` loci (anticlockwise text) are aligned with the word order reversed, as in round 78.
- Images: `library/manuscripts/voynich/source/` (page JPEGs, as round 78).

## The aligner (`scripts90/lib90.py`)

1. **Centre refinement.** Starting from the given centre, `lib78.refine_centre` restricted to the band (radius r0 - 70 .. r0 + 70, span 40 px, steps 8, 3, 1).
2. **Band tracking and strip.** `lib78.track_ring` from the anchor gives the band centre radius per angle. The strip is resampled at a constant arc step (about 1.5 px at the band radius; rows = offsets -45..45 px about the tracked radius).
3. **Ink.** Local background per row = a high percentile of brightness in sliding column blocks; ink = darkness relative to that background, thresholded at tau. Text rows = between the rule lines that enclose offset 0 (`lib78.band_rows`). Column profile = ink share in the text rows. A **drawing column** is a column with ink above a set share both in the text rows and in the rows outside both rule lines (an object that crosses the whole band, not a gallows or a descender).
4. **Word widths.** Expected width of a word = the sum of fixed per-glyph width weights over its 10b units (narrow `i`, `e`; wide gallows and benches; fixed in `lib90.GLYPH_W`, not fitted to real rings) plus a gap allowance.
5. **Cyclic alignment.** Dynamic programming over the closed ring. Every word boundary is placed at a column; the cost is lambda x (ink at each boundary) + sum over words of ((log(observed span / expected span)) / sigma)^2, where drawing columns inside a span are not counted as text width. The first boundary is searched over every position of the ring (coarse grid, then refined), and the last boundary must close the circle. The cost is a function of the cyclic word sequence only, so the alignment does not depend on which word ZL lists first (checked by the rotation control below).
6. **Start evidence per boundary i** (between word i-1 and word i), all computed from the image and the alignment, never from the ZL order:
   - GAP: width of the low-ink run at the boundary;
   - CROWD: mean log span ratio of the 3 words after minus the 3 words before (end words compressed where the end meets the start);
   - DISC: absolute change in mean ink density over the 3 words on each side (a new writing session);
   - MARK: a drawing column within 2 bins of the boundary's gap (a drawn sign or a drawn interruption).
   GAP, CROWD and DISC are robust z-scores within the ring (median, 1.4826 x MAD). The start score is S_i = w_g z_GAP + w_c z_CROWD + w_d z_DISC + w_m MARK. **Image start** = argmax_i S_i, reported as the ZL index of the word after the boundary. Single-cue starts (argmax of each cue alone) are reported as secondary.
7. **Alignment validity.** The ring's alignment cost must be lower than the cost of every one of 20 alignments of the same ring with the expected word widths randomly permuted (p < 0.05). This says the ZL word-length profile is actually found on the strip.

Tunable parameters (tau, lambda, sigma, gap allowance, drawing share, binning, cue weights w_g, w_c, w_d, w_m) are tuned on a **tuning set** of synthetic rings (seeds 90000-90099) only. They are then frozen in `results90/params.json`. Validation uses fresh seeds.

## Validation (gates; all on synthetic rings, before any real-ring statistic)

**Synthetic rings (`scripts90/lib90.py::render_ring`).** A ring image is rendered with a known centre, a radius drawn from the real band radii, slight ellipticity and waviness (up to 1% of the radius), rule circles, a parchment background with low-frequency stains, noise and blur, and faint ink. Text is written clockwise from a known start angle as pseudo-glyphs. Each unit is a stroke figure whose width is its weight times the x-height times a random factor 0.8-1.25 (so the aligner's weights are only approximately right), with gallows ascenders and some descenders. The text is a real ZL ring line, cyclically rotated by a random r, so the true start is ZL word r. Word gaps are random (about 8% near zero, some uncertain splits inside words). The fill is random, so where the end meets the start there is either a leftover gap of random size or crowding (the last 2-4 words compressed). Distractors: drawing intrusions (full-height blobs the text flows round, Poisson mean 1 per ring), a true drawn start sign in 20% of rings, and extra wide gaps elsewhere (Poisson mean 0.5). The pipeline gets a centre displaced by up to 2% of the radius and an anchor radius off by up to 5 px, exactly like a real run.

Synthetic-to-real calibration: the share of empty columns, the gap-run length quantiles and the drawing-column runs per band are reported for synthetic and real strips side by side (descriptive; flagged in the report's limits if the real values fall outside the synthetic range).

- **V1, recovery:** on 150 validation rings from Voynich ring lines (seeds 90100-90249), the image start is within one word of the true start (cyclic index r-1, r, r+1) in >= 80% of rings.
- **V2, stability:** every ring is re-run 10 times with perturbed settings: the input centre moved by up to 1.5% of the radius in a random direction (before refinement), the anchor radius moved by up to +-4 px, tau multiplied by 0.85-1.18, and the bin size multiplied by 0.85-1.18. A ring is **stable** if the same start word (ZL index) is chosen in >= 8 of the 10 perturbed runs and in the unperturbed run.
- **Locked** = stable and alignment-valid (step 7).
- **V3, locked accuracy:** on the synthetic validation rings, locked rings have the start within one word in >= 90%, and at least 40% of synthetic rings lock.
- **Controls (same renderer, same pipeline, 40 rings each, seeds 90300-90499):** ring-length word sequences from Bede, Dante, substitution-encrypted Bede (`lib10.substitution_encrypt`, seed 1; units = letters, letter weights 1 except narrow `i`, `l` and wide `m`, `w`), the Timm-style fake (`scripts23/sf23/nulls.py::timm_tokens` on the ring skeleton), and ring words shuffled within page (shuffled Voynich). V1 and V3 are reported for each. A control below 70% on V1 is flagged; the gate itself is V1/V3 on the Voynich-word set.
- **Rotation invariance:** for 40 synthetic rings, the ZL word list is given to the aligner rotated by a random k; the located start (as a word position on the strip) must be unchanged in >= 95% of rings.
- **Opener positive control:** a second synthetic set of 150 rings (seeds 90500-90649) in which the true start is an `ot`/`ok` word with probability 0.57 (when the ring has one), otherwise a random word. 30 seeds: draw K locked rings with replacement (K = the number of locked real rings, at least 30) and run test H1. Powered if detected (p < 0.05) in >= 80% of seeds.
- **Opener negative control:** the same draws from the V1 set (true start = random rotation). Pass if H1 is significant in <= 10% of 30 seeds.

If V1, V2/V3 or the opener positive control fail, the round reports "instrument failed" and no opener verdict, only descriptive counts.

## Real rings and tests (`scripts90/902_real_rings.py`, `903_tests.py`)

Every eligible ring with an assigned band is run once unperturbed, 10 times perturbed (V2 settings, seeds 90700+), and 20 times with permuted widths (step 7). Locked rings only enter the tests below. **If fewer than 30 rings lock, the opener question is "untestable from these images"**; the counts below are then reported as descriptive only.

Feature: F_otok = first unit `o` and second unit `t` or `k` (round 78 `lib78.f_otok`); F_o = first unit `o`.

- **H1 (primary):** O = number of locked rings whose image start word is F_otok; E = sum of each ring's own F_otok share (the cyclic-rotation null: the start is a uniformly random word of the same ring). Exact Poisson-binomial one-sided upper p; 20,000 rotation draws for mean, sd, z and ratio O/E.
- **H2 (primary):** the same for F_o.
- **H5 (primary):** agreement of the image start with the ZL start. A = number of locked rings where the image start is ZL word 0; null p_i = 1/n_i per ring (a random rotation); exact Poisson-binomial upper p. Within one word (indices n-1, 0, 1) reported alongside with null 3/n_i.
- **Primary family:** H1, H2, H5, Holm at 0.05.
- **Secondary family (Holm over 2):** H3 = H1 on zodiac rings (pages f70v*, f71*, f72*, f73*, as round 78), H4 = H1 on the other wheels.
- **Context (not tested):** the ZL-order F_otok count on the same locked rings; single-cue starts (GAP only, CROWD only, DISC only, MARK only) with their O/E; f71r's recorded markers (`data78/ring_bands.json`) against the located start; uncertain spaces merged (`lib10.merge_uncertain_spaces`) as a sensitivity run.
- **Page-level check:** sign-flip over pages of (O_p - E_p), exact, reported for H1.

Power at 30 locked rings (binomial approximation, p0 0.30 vs 0.57): 0.91 at alpha 0.05, 0.72 at alpha 0.05/3.

## Decision rule

| Verdict | Rule |
|---|---|
| INSTRUMENT FAILED | any of V1, V3 or the opener positive control fails |
| UNTESTABLE FROM THESE IMAGES | instrument passes, fewer than 30 real rings lock |
| MARKED START | H1 passes Holm, O/N >= 0.45, and H5 passes Holm |
| OPENER AT IMAGE START, START NOT ZL'S | H1 passes Holm, H5 does not |
| TRANSCRIBER ARTEFACT | H1 not significant, O/N <= 0.40, and O/N below 0.57 at one-sided binomial p < 0.05 |
| INCONCLUSIVE | anything else |

Zodiac vs other wheels is reported with the same words ("present" if Holm-significant within the secondary family), never as a separate verdict.

## Outputs

`scripts90/lib90.py` (strip, ink, aligner, evidence, renderer), `scripts90/900_tune.py` (synthetic tuning -> `results90/params.json`), `scripts90/901_validate.py` (V1-V3, controls, rotation, opener controls -> `results90/validation.json`), `scripts90/902_real_rings.py` (-> `results90/real_rings.json`), `scripts90/903_tests.py` (H1-H5, verdict, figure `results90/rings.png` -> `results90/tests.json`). CPU only, at most 2 processes, `nice -n 10`. No network calls. Report `scripts90/REPORT90_RING_STARTS.md`. Then the round-43/78 ring-opener entries (registry `ring-text-copied-between-wheels`, `labels-recur-across-plants`; K03) are updated and the scoreboard regenerated.
