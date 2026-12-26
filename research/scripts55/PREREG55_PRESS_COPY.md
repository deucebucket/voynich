> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 55 preregistration: traced press-copy (issue #84)

Written 2026-11-21, before any round-55 measurement. Refs #84. Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. Every test below is about the physical making of the page (stroke shape, mirror orientation, ink transfer), not about what the text says.

## The hypothesis (the project owner, verbatim, issue #84, latest clarification)

> [project hypothesis, see Research Questions in the ledger]

Earlier wording in the same issue (verbatim): [project hypothesis, see Research Questions in the ledger]

- **H-press (the project owner):** a forward original in heavy ink was pressed onto fresh vellum. The faint mirrored transfer was then traced over with a pen. MS 408 is that traced mirror copy.
- **H-direct:** the pages were written directly with a pen, the way the book's own Latin-script notes were.

## What is already known (not re-measured here)

Round 16b (`scripts16/REPORT16b_MIRROR_COPY.md`, `results16/mirror_master.json`), 167 text pages:
- thick-stroke (shading) axis 134 deg, the ordinary right-hand orientation (mirror would be 46 deg); f116v Latin 154 deg; mirrored pages are recognised 24 of 24;
- left margin straighter than right on 84% of pages; horizontal strokes thin toward the right on 80% of pages.
- Round 16 (`REPORT16_GHOST_TEXT.md`): facing-page offset close to absent, but its detector only works from a 16% planted ghost (8% gave 75%, below its 90% bar).

Round 16b pointed out that under the TRACED version a tracer's own pen sets the shading axis, so the axis does not reject H-press. This round adds what round 16 did not run: stroke evenness and taper, edge sharpness, slant, and a facing-page offset detector that must work at 5%.

## Data

- Page images: `library/manuscripts/voynich/source/` (Yale full-size JPEGs, about 2972 x 3766 px for a leaf of about 16 x 23 cm, so about 13 px per mm; a pen stroke is about 4-8 px wide). Page inventory, facing openings and foldout exclusions as in round 16 (`scripts16/ghost16/pages.py`, `config.py`).
- **Voynich text pages:** simple pages with at least 6 paragraph lines in `data/eva_lines.jsonl`, f116v excluded (round 16b rule). For the stroke tests (T1, T2) a seeded sample of **48** of them (`numpy.random.default_rng(20261121)`, without replacement), to keep CPU time bounded.
- **Direct-writing control (fluent hand):** f116v, whose writing is mostly Latin-script marginalia written directly (round 16b). No other Latin manuscript image is in the project, and none is fetched. The zodiac month names and the f1r margin letters have no coordinates in the repo and are not used.
- Text-level (T4): round 49 (`scripts49/PREREG49_READ_ORDER.md`, family B: glyphs reversed in every word, and `mirror` = glyph reversal + right-to-left lines). Round 49 numbers are quoted only if round 49's report is merged on `origin/main` when this report is written; this round does **not** rerun them.

## Tests

All image measurements reuse round 16's darkness preprocessing (`ghost16.prep`, `ghost16.mirror.text_ink_fullres`, `ghost16.mirror.ridge_samples`, `ghost16.mirror.shading_axis`) so definitions match.

### T1 ductus: pressure evenness, end taper, edge sharpness

Per page, at full resolution, on the text ink mask: the ink is thinned to a 1-px skeleton (Zhang-Suen), split at junctions into stroke segments; segments of at least 15 px are kept.

- **M1 width modulation:** per segment, coefficient of variation of the stroke width (2 x distance transform) along the skeleton, excluding 3 px at each end. Page value = median over segments.
- **M2 end taper:** per free end (a skeleton endpoint, not a junction) of a segment of at least 15 px: mean width over the last 4 skeleton px divided by the segment's median width. Page value = median. Lower = more tapered (hairline entry/exit).
- **M3 edge spread:** at ink-boundary pixels, half the local peak darkness (7 x 7 max) divided by the darkness gradient magnitude (px). Page value = median. Higher = more diffuse edge.
- **M4 darkness modulation:** per segment, CV of darkness along the skeleton (ink pooling). Page value = median. Descriptive only, not in the verdict.

Reference conditions, computed on every sampled page with the same code:
- **SIM-TRACE (simulated tracing):** the page's own skeleton redrawn at constant width (the page's median segment width) and constant darkness (the page's median skeleton darkness), blurred by sigma 0.8 px, put back on the page's own background. This is "thin even strokes": no pressure, no taper.
- **SIM-TRANSFER (simulated pressed transfer, for M3):** the page blurred by sigma 2 px (round 16b's crude transfer).
- **DIRECT:** f116v, and its value under a 200-draw segment bootstrap.

**Positive controls T1 (must pass for T1 to count):** on at least 90% of the 48 pages, SIM-TRACE has lower M1 than the page, and SIM-TRANSFER has higher M3 than the page.

**Position index** per metric: pi = (Voynich - SIM-TRACE) / (DIRECT - SIM-TRACE), using the page medians, so pi near 0 = like the even tracing, pi near 1 = like the direct Latin hand. For M3, SIM-TRANSFER replaces SIM-TRACE.

**Confirmatory tests C1 (M1), C2 (M2), C3 (M3):** H-press predicts Voynich is more even than direct writing (M1 lower), less tapered (M2 higher), more diffuse (M3 higher). One-sided p = share of 2000 bootstrap draws (pages resampled for Voynich, segments resampled for f116v) in which the Voynich mean is NOT on the H-press side of the f116v value. A test **passes for H-press** only if Holm-adjusted p < 0.05 **and** pi < 0.5 (Voynich at least halfway from the direct hand to the simulation).

### T2 mirror cues: pen angle and slant

- **Shading axis** theta_thick (round 16b estimator) per page.
- **Slant:** ridge samples with stroke direction 55-125 deg (near-vertical) on the text ink, axial mean direction phi; slant = 90 - phi (deg). Positive = leaning right (top to the right, '/'), negative = leaning left.
- **Mirror rule (fixed now):** a direct right-handed broad nib writing left to right gives a thick axis in (90, 180) deg (backslash half) and a forward or upright slant. A left-right mirror sends theta to 180 - theta and slant to -slant. A page is **axis-mirrored** if theta_thick is in (0, 90); **slant-mirrored** if its slant is on the opposite side of zero from f116v's slant.
- **Positive controls T2 (must pass):** f116v mirrored left-right must be axis-mirrored and slant-mirrored (both); and the mirrored versions of the 48 sampled pages must flip the sign of the slant on at least 90% of pages, and land axis-mirrored on at least 90%.

**Confirmatory tests C4 (axis), C5 (slant):** one-sided binomial test that more than half of the 48 pages are mirrored by the rule (H-press with the original written by an ordinary right-handed left-to-right hand, or a tracer who copied the transfer's shading). Passes for H-press if Holm-adjusted p < 0.05.

Caveat fixed now: if the tracer's pen sets the shading, C4 cannot see a mirror, and if the original was a right-to-left script (the forced prediction in the issue, from the straight left margin) its slant convention is unknown, so C5 cannot either. A fail on C4/C5 therefore rejects only the untraced-transfer and "forward Latin-type original" variants.

### T3 offset ghost on facing pages

Pressed pages in a stack, or pages closed while the ink was wet, leave a faint mirror image of one page on the facing page.

Detector (new; replaces round 16's, which failed at 8%):
1. Host signal: round 16 fine darkness (`d_fine`, half resolution), own strong ink plus a 4 px halo removed, band-passed (difference of Gaussians, sigma 1 and 6 px), clipped at the 99.5th percentile.
2. Partner template: the facing page's fine darkness, flipped left-right, blurred sigma 1.5, band-passed the same way, scaled to unit variance on its page mask.
3. Translation search by masked FFT cross-correlation in round 16's window (plus or minus 2% of height, 8% of width, after page-centroid alignment); statistic = peak correlation.
4. Null per host: the same host against 12 wrong-leaf partners (round 16's seeded decoys) through the identical search. Detection = z > 3 against the decoys.

- **Positive control T3 (must pass):** 16 hosts x 2 wrong-leaf donors. The donor's darkness, flipped, shifted by a hidden offset (up to 40 px each way at half resolution) and rotated up to 0.15 deg, blurred sigma 1.5, is multiplied into the host image as gray x (1 - c x D) at contrast c = 0, 2%, 5%, 10%, 16%. The donor is then given as the "facing" page. **Pass = detection >= 90% at c = 5% and false positives <= 10% at c = 0.** Parameters of steps 1-3 may be tuned on this control only (synthetic plants, recorded in the report) before the real facing pairs are measured.
- **Real test C6:** the facing openings of the current binding (round 16 list, foldouts excluded), both directions. One-sided Fisher exact test: share of facing hosts detected vs share of decoy pairs detected (each decoy scored against the other 11 decoys of its host). Passes for H-press (offset present) if Holm-adjusted p < 0.05.

### T4 text level

Not rerun. Round 49 family B (glyph order reversed in every word; `mirror`) is the test. If its report is merged, its numbers are quoted; if not, T4 is recorded as pending. Note that a whole-page mirror keeps the reading order of words and lines relative to the original, so text statistics alone cannot see H-press (issue #84 comment).

## Multiple testing and verdict

Holm over C1-C6 at alpha 0.05. A test whose positive control fails is reported as **uninformative** and left out of the Holm family.

- **H-press supported:** at least one ductus test (C1-C3) passes for H-press AND at least one of C4-C6 passes.
- **H-press not supported on the image evidence:** every informative test fails for H-press and the positive controls of T1 and T3 pass.
- **Partial / inconclusive:** anything else, stated test by test.

## Limits fixed now

- One direct-writing page (f116v), a later hand with a different pen; the comparison is "like the book's own direct writing", not "like all medieval hands".
- 13 px per mm: a 4-px taper window is about 0.3 mm, so only coarse taper is visible; JPEG compression softens edges (affects M3 equally for all conditions on the same image set).
- A careful tracer with a broad nib could reproduce width modulation; T1 can only show that strokes are or are not as even as a constant-width redraw.
- The original (if any) is not in the book, so T3 tests pressing of the book's own pages against each other, not the original-to-copy transfer.
- CPU only, 4 worker processes, no network.
