# stroketrace: page ink to vector strokes

A generic tool. It turns a page photograph into pen strokes: centrelines with a width profile,
grouped into text lines and glyphs, with strokes that run from one text line into another flagged
and attributed to the line they most likely come from. Nothing in the code refers to a particular
manuscript; line geometry, glyph boxes and page ids are inputs.

CPU only. Python 3 with numpy, OpenCV (`cv2`), Pillow, scipy, scikit-learn (training only). Each
worker is single-threaded; `--workers` (default 3) sets the process count.

Accuracy figures, validation design and limits: `scripts96/REPORT96_STROKETRACE.md`. Read them before
using any number this tool produces.

## Pipeline

| Stage | Module | What it does |
|---|---|---|
| 1. Multi-contrast ensemble | `enhance.py` | Flattens the vellum (per channel: grey closing wider than a stroke, median at 1/4 resolution, divide). Builds 24 "inkness" views: flattened R, G, B and grey darkness, Lab L/a/b, HSV V/S, three PCA components, decorrelation stretch (DStretch-style distance and darkness axis), CLAHE at clip 1/2.5/5, unsharp masks at two radii, gamma 0.5/2/4, black top-hats at 2 and 3 stroke widths. 26 binary votes: Otsu on each of the 18 non-colour views, Sauvola at 3 windows x 2 k, Niblack at 2 windows. Fusion: (a) vote fraction, (b) L2 logistic regression over all views + votes + vote fraction (`fusion_model.json`, C = 0.05, trained on synthetic train tiles only). Pages are processed in 1536 px tiles with 96 px overlap. |
| 2. Mask | `trace.py` | Hysteresis on the fused probability (seed 0.70, grow 0.40, picked on synthetic train tiles), small components dropped, pinholes filled, 3x3 median. |
| 3. Centrelines | `skeleton.py` | Zhang-Suen thinning (lookup-table, vectorized). Graph of end points, junction clusters and pixel-path edges; closed loops kept. Spur pruning (end edges shorter than 1.6 x local width). Gap bridging: free end pairs within min(16 px, 2.6 x width), both tangents within 40 degrees of the gap, mean ink probability along the gap >= 0.12. Strokes: edges chained through junctions by good continuation (smallest turn first, at most 45 degrees). |
| 4. Stroke attributes | `trace.py` | 1 px resampled centreline, width = 2 x distance-to-background, simplified polyline (0.7 px), mean/10th-percentile ink probability, bridged flag, free ends, closed flag, connected-component id. Isolated faint fragments (< 10 px, mean p < 0.75) are dropped. |
| 5. Pen direction | `trace.py` | Only for strokes whose two ends are free: an end whose width falls below 0.72 x the body width over its last ~15% is read as the pen lift, the other end must be blunt (>= 0.9). Otherwise `not determinable`. |
| 6. Grouping | `lines.py`, `geometry.py` | Line bands in a deskewed frame (x' = x cos t + y sin t, y' = -x sin t + y cos t + ty). Text vs other ink, line, glyph (box overlap), cross-line strokes (>= 4 px in the x-height core of two lines), origin attribution, interline joins. Geometry sources in order: a line manifest matched to transcription ids + deskew parameters; verified normalized line boxes; automatic detection (`tools/glyphs/lines.detect`, ids `auto:k`). |
| 7. Output | `export.py`, `cli.py` | Per page JSON, SVG (Catmull-Rom cubic Beziers, stroke width = median width), workshop overlay JSON. |

### Origin attribution of a cross-line stroke

Scored per candidate line L: the share of the stroke's x-height-core length lying in L's core
(strokes are chained through junctions by good continuation, so a tail usually carries part of its
parent glyph's stroke), + 1 if the stroke end lying in the other line is a free end (a tail tip) and
the end in L is not, + 0.5 if the end in the other line is thinner than the end in L by more than
0.12 of the body width. Highest score wins; margin < 0.35 gives `uncertain`; confidence =
1 - exp(-2 x margin). The rule is a heuristic; its measured accuracy is in the report.

### Confidence

`conf` = mean fused ink probability along the centreline, x 0.8 if the stroke contains a bridged
gap, x min(1, length / 10 px). It ranks strokes; it is not a calibrated probability of being right.

## Use

```
python3 -m tools.stroketrace.cli run --images DIR --out OUT \
    [--manifest LINES.json --deskew-dir NPZDIR] [--boxes BOXES.json] [--transcription GLYPHS.json] \
    [--method learned|vote] [--pages P1 P2 ...] [--workers 3]
python3 -m tools.stroketrace.census OUT OUT/census.json [--meta LINES.jsonl]
python3 -m tools.stroketrace.validate_synth --pages BG1.jpg BG2.jpg ... --out DIR [--per 16] [--workers 3]
python3 -m tools.stroketrace.validate_real --gt GT_A.json GT_B.json --images DIR --out DIR \
    --conditions COND.json --synth DIR/synth_metrics.json [--manifest ... --deskew-dir ... --boxes ...]
python3 -m tools.stroketrace.gt grid PAGE.jpg x0 y0 x1 y1 OUT.png [--zoom 9] [--stretch]
python3 -m tools.stroketrace.gt check GT.json SNIPPET PAGE.jpg OUT.png
```

`run` is resumable: a page whose `pages/<id>.json` exists with the same parameter hash is skipped.
Image files are `NNNN-<page id>.<ext>`; files whose name contains cover, flyleaf, head, tail,
fore-edge or spine are skipped. Pages with transcription-matched geometry are processed first.

## Output (per page, in OUT)

| File | Content |
|---|---|
| `pages/<id>.json` | `summary`, `geometry` (source, theta, ty, lines), `junctions`, `joins` (upper, lower, component, position, crossing strokes and their origins), `strokes`: id, `pts` [[x, y]...] (simplified centreline, page px), `w` (width at each point), length, mean_w, conf, cls (`text`/`other`), line, glyph, cross, lines_touched, origin, origin_conf, origin_why, direction, bridged, free_ends, closed, comp |
| `svg/<id>.svg` | one `<path>` per stroke, page pixel frame, `class` text / cross / other, `data-line`, `data-glyph`, `data-conf` |
| `overlay/<id>.json` | `{manuscript, page, layer: "inktrace", body}` for the workshop overlay-layer route (posted by `tools/workshop_sync`, group `overlays`); item info: conf, len, line, glyph, origin, crosses, pen |
| `run_summary.json` | pages ok / skipped / errors, wall time |

## Ground truth format (validation)

`{"snippets": [{"id", "page", "image", "box": [x0, y0, x1, y1], "strokes": [{"id", "cls", "line", "glyph",
"pts": [[x, y], ...]}], "junctions": [[x, y]], "ghost": [...], "foreign": [{"stroke", "from_line",
"into_line", "note"}], "notes"}]}`, page pixel coordinates. `gt.py grid` draws the zoomed grid
crops to trace from (original pixels, optional plain linear stretch, never the tracer's own
enhancement); `gt.py check` draws a tracing back over the crop.

## Limits (short; details in the report)

- Same-ink drawings and text are separated only by line geometry and stroke length; ink of drawings
  that touches text joins its component, and such components are excluded from join counts.
- Offset images and show-through that are dark enough are traced as ink (class `other` when they
  are away from text lines); `conf` is lower but there is no separate ghost class.
- Without transcription-matched geometry (`auto` lines) line ids are detector ids, not line numbers.
- Pen direction is reported for a small share of strokes only (both ends free and one clearly tapered).
- Junction positions are where the skeleton's branches meet, which is biased toward the inside of
  thick crossings.
