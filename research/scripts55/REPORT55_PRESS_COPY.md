> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 55: traced press-copy (issue #84)

**Verdict, preregistered rule: partial / inconclusive. Read in full, the images do not support a traced press-copy.** Every positive control passed. All three ductus tests come out on the direct-writing side. Pen angle and slant are not mirrored. The one test that passes for H-press, a faint mirrored offset between facing pages, shows on 11% of openings against 2.7% of decoy pairs. In an exploratory follow-up that offset is never carried by the text. It comes from the drawings and other non-text parts of the page, which is ordinary set-off between facing leaves, not a pressed and traced text layer. The prereg's rule needs one ductus pass AND one mirror/offset pass for "supported", and needs every test to fail for "not supported". With 5 fails and 1 pass, the formal label is "partial / inconclusive".

Preregistration: `scripts55/PREREG55_PRESS_COPY.md` (PR #250, merged before any round-55 measurement). Code: `scripts55/press55.py`, `550_strokes.py`, `551_ghost_pc.py`, `552_ghost_real.py`, `553_verdict.py`, `554_offset_text_only.py` (exploratory). Numbers: `results55/verdict.json`, `strokes.json`, `ghost_pc.json`, `ghost_real.json`, `offset_text_only.json`. Figures: `results55/fig_t1_ductus.png`, `results55/fig_t2_t3.png`. CPU only, 4 worker processes, no network. No word or glyph is given a meaning.

## The hypothesis (the project owner, verbatim, issue #84)

> [project hypothesis, see Research Questions in the ledger]

Earlier in the issue (verbatim): [project hypothesis, see Research Questions in the ledger]

H-press: a forward original in heavy ink was pressed onto vellum, and the faint mirrored transfer was then traced with a pen. MS 408 is that traced copy. H-direct: the text was written directly with a pen.

## Controls (all passed)

| Control | Requirement | Result |
|---|---|---|
| T1 simulated tracing (page's own skeleton redrawn at constant width and darkness) | lower width modulation than the page on >= 90% of pages | **100%** (48/48) |
| T1 simulated transfer (page blurred sigma 2 px) | higher edge spread than the page on >= 90% | **100%** |
| T2 f116v (Latin hand) mirrored | flagged mirrored on axis and slant | axis 154 -> **26 deg**, slant +1.3 -> **-1.3 deg**: flagged |
| T2 the 48 pages mirrored | axis mirrored and slant sign flipped on >= 90% | axis **100%**, slant **97.9%** |
| T3 planted mirrored ghost (16 hosts x 2 donors) | detected (z > 3 vs 12 decoys) >= 90% at 5%, <= 10% at 0% | **100%** at 5% (median z 17.9); **3.1%** at 0% |

T3 detection by planted contrast: 0% 0.03, 2% 0.56, 5% 1.00, 10% 1.00, 16% 1.00. The decoy false-positive rate is 2.1-2.6% at every level. Round 16's detector found 75% at 8% and needed 16%. The band-pass (difference of Gaussians, sigma 1 and 6 px) before the correlation is what lowered the limit. "Contrast c" means gray x (1 - c x D), where D is the donor's stroke darkness (about 0.3-0.5 on a stroke). A 5% plant therefore darkens the vellum by about 1.5-2.5% under the donor's strokes.

## T1 ductus: stroke evenness, end taper, edge sharpness

48 seeded text pages (seed 20261121) at full resolution, against f116v (the book's own directly written Latin-script notes) and the two simulations. Position index pi = (Voynich - simulation) / (f116v - simulation): 0 means like the simulation, 1 means like f116v.

| Test | Metric | Voynich (mean of pages, sd) | Simulation | f116v | pi | H-press side | p raw | p Holm | Passes for H-press |
|---|---|---|---|---|---|---|---|---|---|
| C1 | M1 width CV along the stroke | 0.164 (0.011) | tracing 0.104 | 0.171 | **0.90** | lower | 0.29 | 1.0 | no |
| C2 | M2 end width / median width | 0.875 (0.070) | tracing 0.957 | 0.925 | 2.58 | higher | 0.79 | 1.0 | no |
| C3 | M3 edge spread (px) | 2.46 (0.31) | transfer 3.48 | 2.54 | 1.08 | higher | 0.94 | 1.0 | no |
| (descr.) | M4 darkness CV along the stroke | 0.073 | tracing 0.006 | 0.091 | | | | | |

- **Width modulation:** Voynich strokes vary in width about as much as the direct Latin hand (0.164 vs 0.171). A constant-width redraw drops to 0.104. Every one of the 48 pages is above its own simulated tracing.
- **End taper:** Voynich stroke ends are thinner than the stroke body (0.875). They are more tapered than the simulated tracing (0.957, higher on 43 of 48 pages) and more tapered than f116v (0.925). At this resolution f116v itself shows no taper beyond its own redraw (0.925 vs 0.905), so the f116v reference is weak for this metric. The Voynich value still lies on the fluent side of both references.
- **Edges:** Voynich edges are as sharp as f116v's (2.46 vs 2.54 px). The simulated transfer is far more diffuse (3.48 px; higher on 48 of 48 pages).
- Darkness varies along the stroke (ink pooling, M4, descriptive) a little less than in f116v (0.073 vs 0.091) and more than ten times as much as in the even redraw (0.006).

Figure: `results55/fig_t1_ductus.png`.

## T2 mirror cues: pen angle and slant

| Test | Measure | Voynich (48 pages) | Mirrored images of the same pages | f116v | p raw | p Holm | Passes for H-press |
|---|---|---|---|---|---|---|---|
| C4 | thick-stroke axis | axial mean **133 deg**; 0 of 48 in the mirror half (0-90) | 47 deg | 154 deg | 1.0 | 1.0 | no |
| C5 | slant (deg, > 0 leans right) | median **+2.1**; 71% lean right; 14 of 48 opposite to f116v | -2.1 | +1.3 | 0.999 | 1.0 | no |

The thick strokes run down to the right, the ordinary orientation for a right-handed broad nib, on every page. This repeats round 16b (134 deg on 167 pages). The hand leans slightly forward, like f116v. Mirroring the images moves both measures to the other side every time (figure `results55/fig_t2_t3.png`, left). As fixed in the prereg, these two tests cannot see a mirror if the tracer's own pen set the shading, or if the original was a right-to-left script with an unknown slant convention. What they do exclude is an untraced transfer, and a tracing of a forward, Latin-type right-handed original.

## T3 offset ghost on facing pages

80 openings of the current binding, both directions (160 hosts). Each host is scored against 12 wrong-leaf decoys, and each decoy against the other 11.

| | Detected (z > 3) | Share |
|---|---|---|
| facing page as partner | 18 of 160 | **11.3%** |
| decoy pairs | 52 of 1,920 | 2.7% |

One-sided Fisher p = 2.4e-6, Holm 1.4e-5: **C6 passes.** Median z over all facing hosts is 0.52, so most openings show nothing. Detected openings: f18v/f19r, f20v/f21r, f15v/f16r, f27v/f28r, f33v/f34r, f35v/f36r, f36v/f37r (both ways), f54v/f55r, f75v/f76r (both ways), f78v/f79r, f80v/f81r, f81v/f82r, f105v/f106r, f106v/f107r, f112v/f113r (both ways).

**Exploratory, not preregistered (`554_offset_text_only.py`):** for the 18 detected pairs the partner template was split into its text regions (round 16 `textish`, dilated) and everything else, with the same host and the same decoys split the same way.

| Template | Detected | Median z |
|---|---|---|
| text only | **0 of 18** | -0.28 |
| drawings and other non-text | 5 of 18 | 1.63 |

The text-only test is weaker on herbal pages, where text is only 6-12% of the page. On the biological and text-only pages (f75-f82, f105-f113) text covers 17-51% of the partner page, and the text-only z is still at or below zero everywhere. The offset that is there comes from drawings, paint edges or stains on the facing page. It does not come from the writing. This matches round 16, which found facing-page offset at coarse scale on f107v-f116r and stroke-scale offset only on f1v/f2r.

## T4 text level

Not run here, as preregistered. Round 49 (`scripts49/PREREG49_READ_ORDER.md`, family B: glyphs reversed in every word; `mirror` = glyph reversal plus right-to-left lines) is the test for reversed glyph order. Its report is **not merged on `origin/main`** at the time of writing (only the prereg, PR #236), so no round-49 numbers are quoted. T4 is pending. Also, a whole-page mirror keeps the reading order of words and lines relative to the original, so the text statistics cannot see H-press in any case.

## Reading

1. **The strokes look written, not traced.** The width swells and thins along the stroke as much as in the book's own Latin notes. The ends taper. The edges are sharp. Darkness varies along the stroke. A tracing done with even pressure, or a pressed transfer, would be measurably flatter or blurrier, and the simulations of both are separated from the real pages on 100% of pages.
2. **Nothing is mirrored.** Pen angle and slant are those of an ordinary right hand writing forwards, on every page.
3. **There is some set-off between facing pages, but not of the text.** This is the normal contact offset of a bound book (paint and drawings rubbing onto the facing leaf). It is not evidence of pressing written pages.
4. A tracer with a broad nib who imitated pressure and taper exactly would pass T1. That variant cannot be excluded by images, but it predicts nothing that differs from direct writing.

## Limits

- **Resolution:** about 13 px per mm. The median stroke segment is 6 px wide (about 0.45 mm), and the 4-px taper window is about 0.3 mm. JPEG compression softens all edges, equally for every condition.
- **One direct-writing control page** (f116v: 51 segments, 42 free ends, a later hand with a different pen). No other Latin manuscript image is local and none was fetched. The f116v bootstrap for M3 resamples pixels and understates its variance. That does not matter here, because Voynich lies on the non-H-press side.
- The simulated tracing is one idealisation (constant width and darkness). A real tracer varies more.
- T3 tests pressing of the book's own leaves against each other. The lost original is not in the book. The detector's limit is 2-5% planted contrast (56% detected at 2%).
- The 48-page sample is about 29% of the 167 text pages. Round 16b's axis result on all 167 agrees.
- Stroke layering at crossings and loop closure direction were not measured. The resolution does not allow reliable stroke order at crossings.

## Deviations

- D1 (before any real pair): the T3 search window in y was widened from 2% to 3% of the page height, so that the preregistered 40-px planted shift fits inside it. The planted shift is applied after the page-centroid alignment, as in round 16. Recorded in `551_ghost_pc.py`.
- D2: the text/non-text split of the offset (`554`) was added after C6 had been seen. It is exploratory and not part of the verdict.
- D3: the shading-axis bootstrap uses 50 draws per page instead of round 16's 200. It sets only the per-page sd, which is not used in any test.
