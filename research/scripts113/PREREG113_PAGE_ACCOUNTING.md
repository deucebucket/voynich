> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 113 preregistration: page accounting, drawn objects, unpainted layers

the project owner (verbatim): [project hypothesis, see Research Questions in the ledger].

Written 2026-11-22 and merged before any page is classified, any object is segmented, any validation sample is drawn and any crop is judged by eye. Deviations go in a dated "Deviations" section of the report, never silently. This round is image geometry and colour only. It makes no reading claim and assigns no meanings. Objects are described by visible form only; a form type ("leaf-like part", "container") is not an identification of a plant or a thing. CPU only, at most 4 threads in total (`OMP/MKL/OPENBLAS` set so the sum over workers is at most 4), `nice -n 10`. No GPU (the GPU job scheduler is not installed). Analysis scripts make no network calls; models are downloaded once, beforehand, into their own folder.

**Known before this file (disclosure).** The author has read:
- `data56/objects/README.md` and one `index.json` entry (field layout, counts by section and type: 1,058 entries, none of them herbal plants);
- `docs/stroketrace/V2_REPORT.md`, `tools/stroketrace/v2/paint.py`, `trace2.py` and one stage page file (`f10r`: field layout, `cls` text/other, line geometry);
- `data24/README.md` (round 24 paint map, hue ranges, ink-only method and its known failure modes);
- `ledger/sources/msi/manifest.json`: still 4 of 479 files retrieved (three true-colour JPEGs and the README). One retry of one infrared band on 2026-11-22 returned Drive's "Quota exceeded" page. **So no multispectral band is available**; see section 5.

No page has been classified, no object segmented, no crop looked at for this round.

## Scope

- **Pages.** Every image the workshop serves for the Voynich manuscript: the 213 files of `library/manuscripts/voynich/source/` (covers, flyleaves, edges and spine included; foldouts are the composite images the workshop shows, e.g. `85v-and-86r-foldout`). The project owner's [project hypothesis, see Research Questions in the ledger] is the folio-panel count; the image count is 213. Every number is per workshop image.
- **Frame.** Accounting and segmentation work at 0.5x of the full image (data24's scale). Unpainted layers and the dashboard layers are written at full size. Polygons are stored in full-size page pixels.

## 1. Page accounting

**Marked pixels (the denominator).** Inside the page mask (`tools/stroketrace/enhance.page_region`, not eroded), a pixel is *marked* if either:
- its lightness drop from the local vellum field (data24's normalised-convolution field) is > 28 L units ("dark"), or
- its chroma difference from the vellum is >= 9 (data24's calibrated pigment threshold) ("chromatic");

after removing marked components smaller than 12 px (0.5x). Everything else in the page mask is vellum and is not in the denominator. Outside the page mask (backdrop, colour chart, ruler) is excluded and its area reported.

**Classes** (one per marked pixel, each with a confidence 0..1):

| class | rule (fixed here) |
|---|---|
| `text` | within 2 px (0.5x) of a stroketrace v2 stroke with `cls == "text"` and a `line` id; the pixel carries that line id. Confidence = the stroke's `conf`. Pages the v2 book run has not reached at the final run use v1's strokes (`results96/stroketrace/pages/`), recorded as `trace = "v1"`. |
| `label_text` | dark, not `text`, in a *text-like cluster*: components whose stroke width is within 0.6-1.6x the page's text stroke width, height <= 1.6 line pitch (book median pitch where the page has no lines), grouped at a gap of <= 0.8 pitch into a cluster of 2-60 components with a bounding box at most 14 pitch long and 2.2 pitch high (any orientation: the cluster's principal axis is used, so ring and radial text count). Confidence from the component features (logistic score, fixed weights below). |
| `drawing_ink` | dark, not text or label text, and either: part of a component longer than 3 pitch (skeleton length), or within 3 px of a paint zone's rim, or inside a segmented object polygon (section 2). |
| `paint:<colour>` | chromatic and not dark-ink by the v2 colour model (`paint_posterior` >= 0.5 inside a paint zone, or chroma >= 9 with lightness drop <= 28). Colour from data24's hue ranges: `green`, `blue`, `red_brown`, `yellow_ochre`, `other`. Red ink lettering stays `red_brown` paint unless it is text-like (then `label_text` or `text`); this is data24's known limit and is reported. |
| `margin_addition` | text-like cluster in the margin band (outside the convex hull of the page's text lines and objects, and within 12% of the page edge), plus the top-right foliation zone (top 8%, right 30%). Subtype `folio_number` for the foliation zone. Later writings from `data24/later_writings.json` are matched to these by page only (their positions are prose), reported as a count, never as a pixel claim. |
| `stain_damage` | marked components with diffuse edges: mean gradient magnitude along the boundary < 0.35 of the page's ink-edge median and area >= 400 px, or chromatic-but-dull (chroma 9-14) components touching the page-mask edge; holes in the page mask surrounded by vellum are `damage`. |
| `unaccounted` | any marked pixel whose best class confidence is < 0.6. |

Conflicts resolve in table order (text first). `label_text` logistic weights (fixed): z = 2.0 - 2.5·|log(width ratio)| - 1.5·max(0, height/pitch - 1.0) + 0.8·[cluster has >= 3 components] - 1.2·[inside a paint zone]; confidence = sigmoid(z).

**Output per page:** marked pixel count, share per class, **% accounted = 1 - unaccounted share**, list of unaccounted components (box, area, mean colour) for review.

**Targets.**
- A1: overall % accounted (pixel-weighted over all 213 images) >= 98 %, and median page >= 98 %.
- A2 (certifies A1): a by-eye sample of 400 marked pixels (seed 113; 10 pixels from each of 40 pages drawn stratified by section, pixels drawn uniformly among the page's *accounted* marked pixels), judged by two blind passes that see only a 96x96 crop (0.5x) with the pixel marked and the class list. Pipeline class accuracy against the adjudicated label >= 85 %, and Cohen's kappa between the passes >= 0.6. Paint colour counts as correct when the passes agree it is paint of that colour group.
- If A2 fails, A1 is reported but labelled not certified.

## 2. Drawn objects (AI-assisted)

**Segmenter.** Segment Anything (ViT-B), `facebook/sam-vit-base` (Apache-2.0), loaded from safetensors through `transformers` (no pickle, no remote code). CPU, at most 4 threads.

**Prompts.** On each page, the drawing mask = `drawing_ink` ∪ paint pixels, closed at 5 px. Tiles of 1024 px (full-size frame, 25 % overlap) that contain drawing mask get prompts: one positive point per drawing-mask cell of a 64 px grid (cell must be >= 20 % drawing mask), batched. SAM's three candidate masks per point are kept if predicted IoU >= 0.80 and stability >= 0.85 (stability = IoU between the mask at logit thresholds +1 and -1). Masks are then cut to the drawing mask dilated by 4 px (crisp outlines from the v2 ink and paint), deduplicated by IoU >= 0.7 (keep the higher score), and organised into a containment tree (a mask >= 85 % inside a larger one is its part).

**Objects and parts.** A root of the tree with area >= 0.15 % of the page is an *object*; its children of area >= 0.02 % are *parts*. Text and label-text pixels are removed from the masks before areas are measured.

**Types** (form only):
- object: `plant` (herbal and pharmaceutical whole-plant drawings), `figure` (human-like figure), `star`, `tube_pool` (tube, pipe, pool, basin), `container`, `ring_rosette` (circle, ring, rosette, wheel diagram), `animal` (animal-like form), `other`;
- part: `root`, `leaf`, `flower`, `stem`, `other_part`.

Type = argmax of a zero-shot image classifier (CLIP ViT-B/32, `openai/clip-vit-base-patch32`, MIT, safetensors) over fixed prompts "a pen drawing of a <form>" on the crop with the background whitened, multiplied by fixed section priors (table in the script, set here: herbal/pharma raise plant parts and containers; bath raises figure and tube_pool; zodiac/rosettes raise ring_rosette, star, figure). Plant parts also get a position prior: within a plant, the lowest 25 % of the plant's height raises `root`. Confidence = the normalised posterior. Objects below 0.6 go to the Explore task "What is this?".

**Per object:** id, page, polygon (outer contour, Douglas-Peucker 1.5 px, full-size pixels), bbox, type + confidence (+ the top-3), parts, ink and paint pixel counts and paint colours, the masks (PNG, 0.5x, git-ignored), crop and unpainted crop, and `labels`: `label_text` clusters whose box overlaps the polygon dilated by 1 pitch, and `text` lines that pass within 1 pitch, by id.

**Reconciliation with data56.** A data56 entry *matches* an object or part if IoU(boxes) >= 0.3, or >= 60 % of the data56 box is inside the object's polygon box and the object is at most 6x its area (a part of a big object is preferred when one qualifies). Reported: data56 recall overall and per data56 type; type agreement under the fixed map (container -> container; tube_pipe -> tube_pool; star -> star; ring -> ring_rosette; held_object, worn_item, coloured_mark, red_mark, other_object, margin_sign -> any, agreement not scored); new objects (no data56 match); disagreements (matched with a mapped type that differs) listed.

**Targets.**
- S1: by-eye check of 150 objects (seed 113; stratified: 50 data56-matched, 70 new, 30 low-confidence), two blind passes. Each pass sees the crop with the polygon and answers (a) outline: `good` / `partial` (misses > 25 % or adds > 25 %) / `merged` (two or more elements) / `not_an_object`; (b) form type from the list. Targets: `good` >= 70 %; type accuracy of high-confidence (>= 0.6) objects against the adjudicated type >= 75 %; kappa between passes >= 0.6 on outline and on type.
- S2: data56 recall >= 70 % of the 1,058 entries (margin signs and marks included; per type reported).

## 3. Unpainted layers

Per page, at full size:
- **Ink-only.** Paint pixels (paint class of section 1, upsampled, closed 7 px, dilated 3 px) are replaced by a vellum estimate: the local vellum colour field (normalised convolution of unmarked vellum, sigma 40 px) plus vellum texture (the high-pass residual of the nearest unpainted vellum, copied from a patch offset outside the paint region, matched in mean). Ink pixels inside paint regions (v2: darker than the local paint by `dark_dL`, or `text`/`drawing_ink` with paint posterior < 0.5) are kept, recoloured to the page's ink colour with darkness = their lightness drop below the local paint. Outside paint regions the image is unchanged.
- **Hidden (never recovered).** Paint pixels where the paint's own lightness drop from vellum is >= 35 L units, or chroma >= 30, are marked *paint may hide ink*: no ink can be separated there at the v2 margin. In the ink-only layer they are drawn as vellum with a faint diagonal hatch and they are listed per page (share of paint area). They are never presented as recovered ink.
- **Paint-only.** Paint pixels on white, ink removed (ink pixels inside paint filled from the local paint median).
- **Per-colour paint.** One layer per colour group present on the page (>= 0.2 % of the page mask).

**Targets.**
- U1 (positive control, synthetic). 240 crops of 512x512 (full size, seed 113) from 30 pages with data24 paint share < 1 % and text lines present. Truth ink = the dark-mark mask of the clean crop. Each crop gets one synthetic wash (shapes: smoothed random blobs covering 30-80 % of the crop; colour sampled from real paint pixels of painted pages, per colour group; opacity uniform 0.25-0.85; multiplicative blend with paper-texture noise; darker rim 2-5 px). The unpaint pipeline runs blind (it is not told the wash). Ink is re-extracted from the ink-only output with the same rule. Score: centreline F at 3 px tolerance (v1/v2 metric, `tools/stroketrace/metrics.py`) of re-extracted vs truth ink, pixels marked *hidden* counted as misses. **Target: F >= 0.793** (v2's held-out paint-condition centreline F). Reported by opacity bin, with the round-24 ink-only method on the same crops as the baseline.
- U2 (negative control). On the 30 pages with paint share < 1 %, ink-only equals the original in >= 99 % of page-mask pixels.
- U3 (by eye). 20 painted pages (seed 113, drawn from pages with paint share >= 5 %, stratified by section), two blind passes, original beside ink-only, 3 crops per page: paint removed (yes/mostly/no), ink kept crisp (yes/mostly/no), any invented ink-like mark (yes/no). Target: "yes" or "mostly" on both of the first two for >= 80 % of crops, and invented marks on <= 5 %.

## 4. Dashboard (after the analysis, not a test)

- Filters/page view image layers (the `tools.stroketrace.filters` renderer, version bumped): `Ink only (unpainted)`, `Paint only`, one per paint colour, `Page accounting` (class colours, legend in the layer info), plus `Hidden by paint` (the hatch mask).
- Overlay layer `Drawn objects`: object polygons (closed polylines) with type, confidence and object id in `info`; tapping one opens an object card (type, confidence, crop, unpainted crop, labels).
- Explore task "What is this?": low-confidence objects, quick form-type taps, answers exported for the next version (dev data, never validation data).
- Symbol Lab set `voynich_drawn_objects` updated from the new catalogue (crops plus unpainted crops); data56 provenance kept per item.

## 5. Multispectral bands

Not available (quota). The ink-vs-paint check on the MSI folios (f1r, f8r, f17r, f26r, f47r, f70v1, f71r, f93r, f102v1, f116v) is therefore **not run**. If bands land before the report is written they are registered with `tools/stroketrace/extra.register` and used only as a descriptive check (infrared: share of ink-only ink pixels that are dark in IR; share of hidden pixels with IR-dark marks), reported as exploratory.

## Pass rules

A1 is reported only with A2's outcome. S1 and S2, U1-U3 are independent. A failed target is reported as failed. Nothing is tuned on the validation samples; parameter changes after any validation sample is seen are deviations, and the changed configuration is not re-scored on the same sample.
