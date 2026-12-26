> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 96: stroketrace, a page ink tracer (issues #153, #181)

the project owner (verbatim): [project hypothesis, see Research Questions in the ledger]

Tool: `tools/stroketrace/` (README there; PR #401). Ground truth: `data96/`. Results: `results96/`. Commands: `scripts96/run_all.sh`.
This round measures geometry only. It makes no reading, meaning or decipherment claim.

## Accuracy first

The centreline match tolerance is 3 px, about half a stroke width (pages ~13 px/mm, strokes 4-8 px).
- **F** is the harmonic mean of centreline precision and recall. Precision is the share of the traced centreline within 3 px of the truth; recall is the share of the true centreline within 3 px of the trace.
- **Mean distance** is the mean distance of the matched points, in px.
- **Stroke recall and precision:** a true (or traced) stroke counts when at least 80% of its length is matched.
- **Junctions** are matched one to one within 6 px.

All numbers below are for the code merged in PR #401 plus this PR's grouping changes. Validation was re-run after two skeleton bugs were fixed (edge walker cutting corners at crossings; staircase pixels counted as junctions), so no number comes from superseded code.

### Synthetic (known strokes on real vellum), test tiles only

**Test set:** 64 test tiles (8 per family x condition), with 4523 true strokes and 2018 true junctions.

**Families:**
- **pen:** pseudo-handwriting pen paths with exact centrelines, junctions, line membership and pen direction.
- **master:** the v2 glyph masters set as words. The truth is the skeleton of the master traced at 4x, so it is a proxy.

**Backgrounds:** 57 ink- and paint-free windows from f2r, f9v, f13r, f21r, f25r, f46r, f49v, f75r and f107r. None of these pages is used for the real ground truth.

**Conditions:**
- **clean:** ink colour ratio measured on the background pages.
- **under paint:** real paint colours sampled from those pages, laid over the ink as a textured wash with sharp-edged, darker-rimmed patches.
- **faded:** ink opacity 0.25-0.5 with blotchy drop-outs.
- **near drawings:** long, wider curves crossing the text.

**Rendering:** a 4x supersampled round pen, optical blur, sensor noise and JPEG.

The tracer uses the learned fusion with hysteresis 0.70 / 0.40, both picked on the train tiles.

| Condition | Centreline F | Precision | Recall | Mean dist (px) | Stroke recall | Stroke precision | Junction recall | Junction precision |
|---|---|---|---|---|---|---|---|---|
| clean | 0.926 | 0.957 | 0.896 | 0.65 | 0.801 | 0.906 | 0.383 | 0.687 |
| faded | 0.775 | 0.745 | 0.808 | 0.75 | 0.649 | 0.581 | 0.278 | 0.291 |
| under paint | 0.898 | 0.884 | 0.911 | 0.65 | 0.823 | 0.814 | 0.426 | 0.612 |
| near drawings | 0.920 | 0.963 | 0.881 | 0.66 | 0.736 | 0.914 | 0.386 | 0.574 |
| all | 0.880 | 0.885 | 0.875 | 0.68 | 0.754 | 0.771 | 0.369 | 0.513 |

By family, the master glyphs score F 0.897 (junction recall/precision 0.490/0.713) and the pen paths F 0.864 (0.203/0.266).

The pen family counts every place where two strokes come within half their widths as a junction. The skeleton often merges such places into one node, or misses them. Junctions are the weakest output.

Figure: `results96/examples/synth_examples.jpg` (per family and condition: image | truth | trace).

### Real (hand-traced snippets)

**Snippets:** 10 snippets from 10 pages, covering hands 1, 2, 3 and 5 and 6 sections. They contain 147 traced strokes and 43 junctions.

**Tracers:** two independent tracer agents traced at 9x zoom on a 5 px grid, with no access to the tool or its output.
- **A:** f54r lines 10-12, f4r lines 10-11, f1r, f17r, f26r and f66r. A checked stems against intensity profiles.
- **B:** f66r, f103r, f57v, f78r and f88r. B refined its by-eye points with its own darkness-weighted centring.

**Processing:** each snippet is processed in a 1024 px window, exactly like a page tile, and scored inside its box.

| Condition (snippets) | Centreline F | Precision | Recall | Mean dist (px) | Stroke recall | Stroke precision | Junction recall | Junction precision |
|---|---|---|---|---|---|---|---|---|
| clean (f54r, f66r, f103r) | 0.890 | 0.957 | 0.832 | 0.95 | 0.695 | 0.898 | 0.455 | 0.500 |
| faded (f1r, f57v) | 0.895 | 0.946 | 0.848 | 1.23 | 0.762 | 0.810 | 0.5 (2 junctions) | 0.5 |
| under / at paint (f17r, f4r) | 0.754 | 0.660 | 0.880 | 0.85 | 0.696 | 0.347 | 0.500 | 0.273 |
| near drawings (f26r, f78r, f88r) | 0.822 | 0.818 | 0.827 | 1.02 | 0.614 | 0.702 | 0.571 | 0.211 |
| all | 0.839 | 0.837 | 0.842 | 1.00 | 0.680 | 0.669 | 0.488 | 0.333 |

Per snippet (F):

| Snippet | F |
|---|---|
| f4r | 0.924 |
| f54r | 0.904 |
| f1r | 0.903 |
| f66r | 0.896 (0.880 against tracer B) |
| f57v | 0.883 |
| f103r | 0.862 |
| f78r | 0.860 |
| f26r | 0.838 |
| f88r | 0.727 |
| f17r | 0.427 |

f17r is text under green paint. Most of its second line is hidden, both for the tracer agent and for the tool. Its paint texture is traced as ink, which is why its precision is low.

**Noise floor of the ground truth:** the two tracers traced f66r independently. Scoring B against A gives F 0.932, mean distance 0.84 px, junction recall/precision 0.83/0.83 and stroke recall/precision 0.73/1.00. The tool reaches 0.88-0.90 on clean snippets, close to the level at which this ground truth stops telling methods apart.

### Ensemble gain (the project owner's multi-contrast request)

The tiles and the downstream tracer are the same for every method; only the ink step differs. "Best single" is the single view + threshold with the highest mean centreline F on the synthetic TRAIN tiles: Otsu on the flattened image at gamma 0.5. It was fixed before any test or real score was computed.

| Condition | Synthetic: best single | Synthetic: vote fraction | Synthetic: learned fusion | Synthetic: gain | Real: best single | Real: vote fraction | Real: learned fusion | Real: gain |
|---|---|---|---|---|---|---|---|---|
| clean | 0.935 | 0.934 | 0.926 | -0.009 | 0.901 | 0.905 | 0.890 | -0.011 |
| faded | 0.638 | 0.602 | 0.775 | **+0.137** | 0.870 | 0.887 | 0.895 | +0.025 |
| under paint | 0.881 | 0.879 | 0.898 | +0.017 | 0.630 | 0.586 | 0.754 | **+0.124** |
| near drawings | 0.932 | 0.930 | 0.920 | -0.012 | 0.762 | 0.820 | 0.822 | +0.060 |
| all | 0.829 | 0.811 | 0.880 | **+0.051** | 0.785 | 0.784 | 0.839 | **+0.054** |

- **The plain vote does not help.** Keeping "pixels that are stable across many views" is no better than the best single view, on synthetic tiles or on real ones.
- **The gain comes from the learned weighting.** It has 51 inputs: 24 views, 26 binary votes and the vote fraction. It is an L2 logistic regression (C = 0.05) fitted on ~380k labelled pixels from synthetic train tiles only, and it was never fitted on a real page.
- **Where the gain is:**
  - Faded ink on synthetic tiles: +0.137 F, through precision (0.745 vs 0.504).
  - Ink at or under paint on real snippets: +0.124 F, through precision (0.660 vs 0.491).
  - On clean text the learned fusion is about 0.01 worse than one good threshold on both test sets.
- **Not the comparison:** after the fact, some single views score higher on real snippets than the pre-chosen one. Otsu on green-channel darkness reaches 0.798 overall, and Otsu on the DStretch darkness axis 0.817 near drawings. They were not chosen in advance, so they do not replace the pre-chosen baseline.
- **The weights are not simple.** Correlated views get large opposite weights (unsharp 1.5 px -3.9, gamma 4 +3.7, gamma 0.5 -3.6). The gain held on real snippets the model never saw, but individual weights should not be interpreted.
- **Pixel ink-mask F1** (synthetic, where the true mask exists): 0.796 learned vs 0.791 best single; faded 0.397 vs 0.360.

**Before/after images of hard spots** (original | flattened | vote fraction | learned fusion | trace), in `results96/validation/real/`:
- `enhance_f1r_faded.jpg`: faded line.
- `enhance_f54r_L10-12.jpg`: f54r lines 10-12, @165.
- `enhance_f17r_paint.jpg`: line under green paint.
- `enhance_f4r_L10-11.jpg`, and one per other snippet.

All 31 views can be browsed per page in the workshop's Filters view (see Dashboard).

### Foreign (interline) strokes

| Test | Result |
|---|---|
| Synthetic: descender tails extended into the next line (56 cases on 16 pen test tiles) | 93% traced; 84% flagged as crossing. Origin of flagged strokes: 36% correct, 30% uncertain, 34% wrong |
| Synthetic: interline-join count per tile | 61 found vs 56 true over 16 tiles; exact count on 78% of tiles |
| Real: 6 hand-judged foreign strokes (f54r @165 tail and stem, f4r `odal` tail, 2 on f103r, 1 on f88r), page line geometry | 0 of 3 checkable flagged. Round 17's line list for f54r lacks line 11 (the @165 row), and its f4r band "10" lies between the real rows 10 and 11 |
| Real: same strokes, line positions taken from the hand tracing | 5 of 6 flagged. The f88r tail stops ~10 px short of line 2 and is not joined. Of the 5 flagged, 4 get the same origin line as the hand judgement and 1 is uncertain: f54r tail -> line 10 (conf 0.94), f54r stem -> 11 (0.90), f4r tail -> 10 (0.52), f103r -> L1 (0.96); f103r s6 uncertain |

**Read with care:**
- All six real cases are tails running down from the upper line, so "always the upper line" would also get 4 of 4.
- On the synthetic cases the origin heuristic is no better than chance.
- **The origin attribution is NOT validated.** Treat `origin` as a pointer for checking by eye, not as a finding.
- The usable part is flagging: that a stroke joins two lines.

### Pen direction

Direction is reported only where both stroke ends are free and one end clearly tapers.
- **Synthetic:** determinable for 11.6% of matched strokes with a known direction, and correct for 77.8% of those.
- **Real pages:** determinable for 5.7% of strokes. There is no real ground truth for direction.

Everything else is "not determinable".

## Book run

- **Pages:** 204 folio images, excluding covers, flyleaves and binding views. Processing is resumable, CPU only, with 2 workers under heavy machine load (~2-4 min per page).
- **Order:** pages with transcription-matched line geometry run first.
- **Done at this PR:** 138 pages with the final code, including all 92 pages with matched geometry, about 1.01 million strokes.
- **Still running:** the remaining pages (automatic line geometry, large foldouts) run on under a systemd user watchdog (`var/stroketrace/watchdog.sh`, timer `stroketrace-watchdog`). It relaunches the resumable run and stops itself when the run is complete. Per-page outputs (`results96/stroketrace/{pages,svg,overlay}/`) are git-ignored and are rebuilt with `scripts96/run_all.sh`.
- **Overlays:** they reach the dashboard through the next `tools.workshop_sync` run (group `overlays`).

## Interline joins, book-wide

**Join definition:** a join is a connected ink component made only of text strokes (no drawing ink attached). It must hold non-crossing strokes assigned to each of two adjacent lines, so the ink of both rows is actually connected. Its bounding box must be at most 2.2 line pitches tall and 3 wide, with at most 30 strokes.

**Line centres:** each line's centre is refined locally from the traced ink (150 px windows, shift capped at 0.35 pitch).

**Scope:** joins are counted only on the 92 pages whose line geometry is matched to transcription line ids (round 17/22 for 90 pages, verified boxes for f1r and f3r).

| | Pages | Line pairs | Joins counted | Joins per 100 line pairs |
|---|---|---|---|---|
| all matched pages | 92 | 1100 | 497 | 45.2 |
| hand 1 | 68 | 720 | 227 | 31.5 |
| hand 2 | 19 | 268 | 207 | 77.2 |
| hand 3 | 2 | 87 | 40 | 46.0 |
| hand 5 | 3 | 25 | 23 | 92.0 |
| herbal | 86 | 882 | 364 | 41.3 |
| biological | 3 | 111 | 88 | 79.3 |
| stars | 2 | 87 | 40 | 46.0 |
| text only | 1 | 20 | 5 | 25.0 |

**Precision of the count:** 40 joins drawn at random were judged by eye on the original crops (`results96/join_check.json`, sheets `results96/examples/join_sample2_*.jpg`). 31 are real contacts between the ink of two rows: precision 0.78, Wilson 95% interval 0.62-0.88.
- **Real contacts:** mostly tails of y / 8 / 9-like letters landing on the loop of a gallows below, and q stems reaching the next row.
- **False ones:** 3 paint or drawing meshes, 1 stain, 1 single-row gallows, 2 descenders passing between letters without touching, 2 faint marks.

**Corrected estimate:** about **35 real joins per 100 line pairs** (0.78 x 45.2; range about 28-40 from the precision interval). This is a lower bound on true contacts, because joins broken by faint ink, or on rows the geometry misplaces, are missed (recall on real pages is not measured).

**Comparison with the by-eye census of round 30** (`results30/canon/README.md`), which measured two pages only:
- f66r (hand 5): 30 per 100.
- f76r (hand 2): 112 per 100.

The book-wide figure has the same order and the same hand contrast (hand 2 above hand 1). Note that f66r and f76r themselves have only automatic geometry and are not in the pooled count.

**Before the fixes:** the raw component count before these definitions was 1886 joins (171 per 100). Most of those were tall letters or descenders reaching into the neighbour's band without touching it, and meshes traced over painted vases and stains inside text blocks (f40r). That number is not a join count.

## Dashboard

**Ink trace overlay layer** (`inktrace`), through the workshop's generic overlay-layer route (workshop PRs #383, #384):
- Toggle and opacity per layer.
- Colours: text red, crossing magenta, other ink blue.
- Tapping a stroke shows its id, class, line, glyph, confidence, crossing lines, origin and pen direction.
- **Corrections:** "Mark wrong" in the tap popup posts a page note tagged `overlay-correction` with the stroke id and an optional comment.
- Posted by `tools/workshop_sync` (group `overlays`) from `results96/stroketrace/overlay/*.json`.

**Filters view** (each page under every filter of the ensemble):
- `tools/stroketrace/filters.py` renders all 31 views of the ensemble as full-page layers. The groups are original, colour, decorrelation, contrast, binarised and ink, plus multispectral where available.
- The workshop renders them on demand, caches them per page + renderer version + image hash, and tiles them (workshop PR #399).
- The screen (workshop PRs #409, #410) has a thumbnail strip, swipe to flip, a split compare slider, pinch zoom synced across layers, and strokes on/off.
- URL: `<local workshop URL>/#/m/voynich/p/f4r/filters`.
- Screenshots: `docs/workshop-ops/filters-view/` on the workshop branch.

## Extra photographs (the project owner's point 4)

- **Searched** without bypassing any access control.
  - The Yale IIIF images used here are already full size (2682 x 3740 for f4r).
  - The archive.org copies are the same 2014 capture, re-encoded, so they add nothing.
  - No freely downloadable "2004 Beinecke" set was found.
- **The 2014 Lazarus Project / RIT multispectral set** (10 folios: 1r, 8r, 17r, 26r, 47r, 70v1, 71r, 93r, 102v1, 116v) is listed in `ledger/sources/msi/manifest.json` (another agent; `ledger/msi_2014.md`).
  - Only 3 true-colour JPEGs (8r, 71r, 116v) could be retrieved. Drive's quota error blocked the band TIFFs.
  - `tools/stroketrace/extra.py` registers the 3 JPEGs to the Yale pages: SIFT + RANSAC homography, 1777 / 2595 / 1199 inliers, median residual 2.4 / 1.4 / 2.3 page px.
  - They appear as "multispectral" layers in the Filters view (f116v: 32 layers). Each carries the credit: The Lazarus Project and The Chester F. Carlson Center for Imaging Science at Rochester Institute of Technology; Beinecke Rare Book & Manuscript Library MS 408, folio.
  - They are kept out of git, because no licence is stated.
- **Not done: fusing them into the ink probability.**
  - A true-colour photograph of the same page adds little over the Yale image.
  - The narrow bands (UV, IR, fluorescence) are what would help, and they are not on disk yet. When they arrive, `extra.py` registers them the same way.
  - Using them in the fusion needs retraining with band inputs, and synthetic tiles cannot supply those.

## Feed-forward

- **Font v3:** per-glyph strokes with widths are in `pages/<id>.json`; on the 90 pages with matched geometry, `glyph` is the round-22 glyph id.
  - Strokes with conf >= 0.6 that are not bridged can serve as cleaner masters.
  - Crossing strokes are flagged, so foreign ink can be excluded instead of erased by hand.
- **Interline joins:** see the census above. Each join's page position is in `joins` in the page file, with the crossing strokes and their (unvalidated) origin pointers.
- **Opener gallows (round 93):** roof length and attachments can be measured from the strokes inside the gallows glyph boxes. Not done here, because gallows identity comes from round-22 classes, not EVA.
- **Ink gaps (round 81):** horizontal gaps between centrelines are a cleaner gap measure than darkness profiles. Not rerun here.

## Limits

1. **Line geometry is the weak link for grouping.** Round 17 lines are straight bands. Some are misplaced on pages with drawings: f54r lacks line 11, f4r's band 10 sits between rows, and f40r's bands lie between rows. The local refinement corrects drift, but not a band that sits half a pitch off.
   - Where the geometry is wrong, line, glyph and crossing flags are wrong, even when the trace itself is good. On f54r the whole @165 row is classed as other ink.
   - Pages with `auto` lines have detector ids, not line numbers.
2. **Paint texture is traced as ink.** This holds for dark red-brown and green paint (f40r vase, f17r, leaf fills) and sharp paint rims on synthetic tiles. Under-paint precision on real snippets is 0.66.
   - Text and drawings are in the same ink, and are separated only by line bands and stroke length.
3. **Ghosts are traced.** Offset images and show-through dark enough to pass the threshold are traced; the pale smear on f26r that the tracer agent marked as ghost was traced. A dark-textured vellum corner on a faded synthetic tile became a mesh of false strokes.
   - There is no ghost class. `conf` is lower for such strokes, but it is not calibrated.
4. **Junctions are the weakest output** (real precision 0.33). A thick crossing often becomes two nearby nodes or a short spur.
5. **Strokes are often fragments.** Real stroke recall and precision are 0.68 / 0.67, so a traced "stroke" is often part of a pen stroke. Strokes are chained only through junctions with turns under 45 degrees.
6. **The real ground truth is small:** 147 strokes in 10 snippets, traced by eye. On clean text the two tracers agree to F 0.93, about the score the tool reaches on clean snippets.
7. **The join census rests on one judge.** Its precision comes from one by-eye judgement of 40 joins by the agent that built the tool. Recall on real pages is not measured.
8. **No U-Net was trained** (it was optional). The learned fusion is a logistic regression on hand-designed views, trained on synthetic tiles only.
