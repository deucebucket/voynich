> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 16: ghost text (issue #79)

**The project owner's words:** [project hypothesis, see Research Questions in the ledger]

**Short answer.** Not crazy: ink and paint from the other side of the leaf are measurably present on about two thirds of the pages. But what comes through is mostly paint, it is faint, and it does not line up with the places where the transcribers were unsure. Nothing here supports the idea that ghosts were read as text or traced by a retoucher. The stroke-scale detector is only reliable down to a 16% ghost, so weaker text ghosts cannot be ruled out page by page.

Code: `scripts16/` (package `ghost16/`, stages `160`-`169`, `run_all.sh`). Numbers: `results16/*.json`, `results16/tables.md`. CPU only, 4 worker processes. No word is given a meaning anywhere.

## 1. Pass/fail criteria (written first)

`results16/criteria.json` was written by `160_criteria.py` before any real pair was measured. In brief:

| Item | Criterion |
|---|---|
| Positive control | at 8% planted contrast, page detection >= 90% with false positives <= 10% at 0%, and line AUC >= 0.80 at 16% |
| Line mapping | use a page only if the image line count equals the transcription line count; mapping trusted only if line length ranks with glyph count (median within-page Spearman >= 0.5) |
| H1 (unsure readings follow ghosts) | supported at z >= 3 on the within-page shuffle and same direction at page level; not supported if every line-level \|z\| < 2 |
| H2 (retouched folios) | supported at permutation p < 0.01 on the ink-overlap (tracing) statistic |
| Offset search | report non-neighbour partners at robust z >= 6 |

## 2. Method

1. **Darkness maps** (`ghost16/prep.py`), at half the Yale resolution. Fine = pen strokes (grey closing removes them from the background). Coarse = paint and stains (background against a 60 px parchment level).
2. **Registration** (`register.py`): the partner is flipped left-right, placed by page-mask centroid, then shifted to the peak of a masked FFT cross-correlation (search +-2% of height, +-8% of width), then +-3 px. Translation only. A block-wise affine step was tried and dropped because block peaks were noise at real ghost contrast.
3. **Ghost statistics** (`ghost.py`): the host's darkness outside its own strong ink (4 px halo) regressed on the partner's blurred darkness. `alpha` is the share of the partner's darkness that appears on the host.
4. **Null for a page**: the same host against 12 wrong-leaf pages put through the same search. A page counts as detected at z > 3 on the fine or the coarse correlation.
5. **Lines** (`lines.py`): glyph-sized ink components, run-length smoothed, projected onto the deskewed vertical axis, peaks picked. Per line: coverage (share of the band under partner ink), excess darkness there, and density = coverage x excess.
6. **Tests** (`stats.py`, `164_tests.py`): flags shuffled among the lines of each page (1000 seeds); page-level Spearman with 1000 permutations; retouched folios against 10000 random page subsets.

Pairs: 86 leaves both ways (172 host pages) for show-through; 80 openings of the current binding both ways (160) for offset. Foldout images (folios 67-72, 85-86, 88-90, 94-95, 100-102) are left out of the pair tests because they have no simple mirror geometry.

## 3. Positive control

A page from a different leaf is mirrored, moved by a hidden shift (up to 40 px, plus up to 0.15 deg rotation), blurred, and multiplied into a host page at contrast alpha. 16 hosts x 2 donors = 32 trials per level.

| Planted contrast | Page detected | Registered within 3 px | Recovered alpha (fine) | Line AUC |
|---|---|---|---|---|
| 0% | 0.00 | 0.00 | 0.003 | 0.51 |
| 1% | 0.00 | 0.13 | 0.003 | |
| 2% | 0.00 | 0.22 | 0.003 | |
| 4% | 0.13 | 0.41 | 0.009 | 0.53 |
| 8% | 0.75 | 0.84 | 0.032 | 0.69 |
| 16% | 1.00 | 1.00 | 0.070 | 0.95 |
| 32% | 1.00 | 1.00 | 0.147 | 0.97 |

**Verdict against the stated criterion: FAIL at 8% (75% detected, 90% needed). The line-level part passes (AUC 0.95 at 16%). False positives: 0 of 32.**

- **Detection limit: 16% planted contrast**, which the estimator reports as alpha_fine of about 0.07. At 8% (reported alpha 0.03) three pages in four are caught.
- The coarse (paint-scale) statistic is weak on this control (72% even at 32%), because unrelated pages share broad darkness: decoy alpha_coarse has a median of 0.06.
- This is the second version. Version 1 planted the ghost on the top half only and searched a wider window; it detected 13% at 8% and 72% at 16% (`positive_control_v1_failed.json`). After seeing that, I narrowed the search window, widened the own-ink halo from 2 to 4 px, and planted the page-level ghost on the whole page. The criteria were not changed.

**What this means for everything below:** a null result is only informative for stroke ghosts of about 16% contrast or more. Weaker ones are below the limit.

## 4. How much show-through and offset there is

| Pair | Host pages | Detected | Fine z>3 | Coarse z>3 | Decoy false positives | Median alpha fine | Median alpha coarse |
|---|---|---|---|---|---|---|---|
| Other side of the leaf (show-through) | 172 | 67% | 43% | 50% | 2.6% | 0.022 (decoys 0.004) | 0.24 (decoys 0.06) |
| Facing page today (offset) | 160 | 10% | 1% | 9% | 2.6% | 0.004 (decoys 0.004) | 0.09 (decoys 0.06) |

- **Show-through is real and common.** About a quarter of the verso's paint-scale darkness shows on the recto. Pen strokes come through at about 2%: interquartile range 1.0% to 3.5%. Only 4 of 172 pages reach the 0.07 level the control detects reliably (f10v 0.11, f10r 0.09, f19v 0.08, f28v 0.07).
- **Offset between facing pages is close to absent.** 16 of 160 hosts are flagged, against 4 expected by chance. Ten of them are the text-only pages f107v-f116r at coarse scale only, which looks like stains or water damage shared by neighbouring leaves, not ink. Stroke-scale offset is detected on one opening (f1v/f2r, z 3.1-3.2, alpha 0.03).

## 5. Line mapping accuracy

- 147 simple pages have only paragraph lines. The image line count equals the transcription count on **71 (48%)**, and is within one on 106 (72%). Those 71 pages (958 lines) are the only ones used at line level.
- Sanity check on the 71: detected line length against transcription glyph count, median within-page Spearman **0.59** (shuffled lines: 0.00). Passes the 0.5 bar.
- The two detector parameters (peak height 0.40, minimum run 130 px) were tuned on count agreement: 12% before tuning, 48% after. The Spearman check is independent of that tuning.
- Failures are mostly herbal pages where the plant splits or adds rows, and titles that share a row with a text line (f1r: 28 transcription lines, 25 rows).

## 6. H1: do unsure readings sit where the ghosts are?

Flags on the 71 used pages: 9 lines with `?`, 0 illegible, 176 with alternates, 369 with uncertain spaces. **Illegible cannot be tested: the transcription has no such line.**

Line level, within-page shuffle, fine ghost density, show-through pairs:

| Flag | Pages | Flagged lines | Mean flagged | Mean unflagged | z |
|---|---|---|---|---|---|
| `?` | 6 | 9 | 0.00019 | 0.00073 | -0.43 |
| alternates | 65 | 176 | 0.00051 | 0.00078 | -1.16 |
| uncertain space | 70 | 369 | 0.00069 | 0.00075 | -1.13 |

- All 33 line-level tests (two pair types, three measures, all pages or detected pages only) have \|z\| < 2. The largest is 1.55.
- Page level (167 pages, no line mapping needed): the `?` rate falls as stroke show-through rises (rho -0.25, z -3.3), and the alternates rate falls with paint show-through (rho -0.26, z -3.3). Both are the wrong direction for the hypothesis. Uncertain spaces rise slightly with stroke show-through (rho 0.14, z 1.8), which does not reach the bar.

**Verdict: not supported.** Flagged lines carry, if anything, less ghost than their neighbours.

## 7. H2: the retouched folios

Testable: f1r, f3v, f26v, f57v, f73r. Not testable: f67r2, f71r, f72v1, f72v3 (foldouts).

| Measure (show-through pair) | Mean rank of the 5 | z | p |
|---|---|---|---|
| alpha fine | 40th percentile | -0.77 | 0.78 |
| alpha coarse | 48th | -0.13 | 0.55 |
| strong ink lying on mirrored verso ink (tracing) | 33rd | -1.37 | 0.91 |

- Per folio, the share of pen-strength ink sitting on mirrored verso ink is at chance: f1r 1.03x, f3v 1.00x, f26v 0.95x, f57v 0.92x, f73r 1.28x (z 2.3).
- Across all pages, 13 of 172 have overlap z > 3, led by f4v (2.6x) and f4r (2.2x). None is on Stolfi's list. On f4 the drawing outlines of the two sides coincide, which is the likely cause.

**Verdict: not supported** (n = 5, low power). The retouched folios show no more ghosting than other pages, and their dark ink does not follow the verso's ink.

One exploratory result, not in the criteria: the darkness of text strokes varies more on the listed folios than on other pages (mean rank 81st percentile, p = 0.007; `f1r_marks.json`). That agrees with what Stolfi saw (dark over faint) but says nothing about its cause; uneven iron-gall ink gives the same picture.

## 8. Lines that look ghost-contaminated

Top lines by density, on pages with detected show-through and agreed line counts (full list of 40 in `results16/tables.md`; crops in `results16/examples/`):

| Line | Verso | Excess darkness | Coverage | Flags |
|---|---|---|---|---|
| f22v:12 | f22r | 0.015 | 43% | |
| f19r:9 | f19v | 0.015 | 41% | uncertain space |
| f19r:10 | f19v | 0.012 | 52% | |
| f19r:11 | f19v | 0.014 | 43% | |
| f11r:6 | f11v | 0.015 | 40% | uncertain space |
| f11r:2 | f11v | 0.014 | 35% | uncertain space |
| f21r:3 | f21v | 0.014 | 34% | uncertain space |
| f19v:11 | f19r | 0.011 | 42% | alternates |

- The excess is 1% to 2% of parchment brightness. In the one crop I opened (`results16/examples/f19r_line9_rv_f19v.jpg`) the ghost is the verso's green leaf paint lying behind the text, and the glyphs are clear. I did not open the other nine.
- No line was found where a verso pen stroke could pass for a glyph. None of the top 40 carries a `?`.

## 9. f1r in detail (the project owner: [project hypothesis, see Research Questions in the ledger])

`168_f1r.py`, `results16/f1r_marks.json`, picture `results16/examples/f1r_marks.jpg` (black = own strong ink, orange = own weaker ink, red = under a verso mark, blue = broad stain, green = faint and unexplained). 45% of the leaf is darker than clean parchment by the thresholds used; this is a dirty page.

| Class | Share of marked pixels | Note |
|---|---|---|
| Own ink | 10.4% | 2.6% pen-strength, 7.8% weaker |
| Under a mirrored f1v mark | 45.3% | 37.2% expected by chance, so about **8% attributable to show-through** (z 3.6). Page level: alpha coarse 0.28 (z 6.3), alpha fine 0.04 (z 2.6). It is the f1v plant's paint |
| Broad stain, nothing behind it | 10.2% | 81% of it lies in the outer 15% border, which is 49% of the leaf: edge staining |
| Faint, unexplained | 34.0% | specks, creases, faded strokes; not separable here |

- **Offset from the facing page** (the inside front cover today): not detected (z 1.9 fine, -0.4 coarse).
- **Retouching:** cannot be separated by this method. f1r's dark ink does not sit on verso ink (1.03x chance). Its stroke darkness is more varied than on 84% of pages.
- The class shares depend on thresholds I chose. Treat them as rough.

## 10. Offset-partner search (Stolfi's f66v lead)

`165_offset_search.py`: each page's faint broad darkness against every other page's mirrored paint, rotation -45 to 45 deg, scale 0.95 to 1.05, any shift; 231 image tiles including foldouts.

- **The planted control failed.** A known page's paint, mirrored and rotated 32 deg, was recovered as the top partner at z >= 6 in 0 of 8 trials at 10% contrast and 2 of 8 at 20%. The planted angle was found in most trials (33 deg), but the donor did not stand out from other pages.
- Built-in check: for 38 tiles the top partner at z >= 6 is the other side of the same leaf.
- 12 tiles have a non-neighbour top partner at z >= 6. Six of them point at f66r or f58r, mostly at 0 deg and at the edge of the scale range. These look like hub artefacts (two pages that correlate with many hosts), not offsets.
- **f66v:** best partner is its own other side (z 3.7, -3 deg). Nothing near 32 deg.

**Verdict: no evidence, and no power.** This search cannot confirm or refute the f66v imprint. It needs colour (pigment hue) and a region-level detector instead of whole-page correlation.

## 11. Caveats

1. The control fails the 8% bar. Typical stroke show-through here (2%) is far below the 16% limit, so page-by-page nulls say little about faint text ghosts. The pooled statistics (sections 4, 6) do have power: they detect the 2% average.
2. Registration is translation only. Leaves that are cockled or photographed at a slight angle lose stroke-scale signal away from the page centre.
3. Line-level tests cover 71 of 147 pages, biased toward text-only pages and away from herbal pages with large plants, which are the pages with the most paint show-through.
4. Only 9 lines with `?` are on the used pages. That test has almost no power.
5. The uncertainty flags are one transcription team's judgement, and the transcribers worked from other images.
6. Within-page shuffling ignores line position; flags and ghosts could both depend on height on the page.
7. Greyscale only. Colour would separate green paint ghosts from brown ink.
8. Offsets from the original (pre-rebinding) order are not tested, except by the search in section 10, which had no power.
9. Not tested: the nine foldout images, and four of Stolfi's nine folios.
10. A ghost that a retoucher traced exactly, with ink as dark as the main text, would count as own ink here. The overlap test in section 7 is the only check on that, and it is null.

Not done, by instruction: README status row and CHANGELOG entry (this round wrote only `scripts16/`, `results16/`, and two lines in `.gitignore`).
