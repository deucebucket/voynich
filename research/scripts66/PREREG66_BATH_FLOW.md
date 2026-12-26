> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 66 preregistration: bath section, water and items along the pipe network (issues #125, #173)

Written and merged before any network is drawn, any figure is tagged and any statistic is computed. No meaning is assigned to any figure, pool, pipe, colour, item, label or glyph. "Holds" below means only that a number differs from the stated nulls and passes the stated controls.

Disclosure: before writing this the author had seen downscaled views of f78r and f84r (one green tub above another green tub on f78r; on f84r a green upper and middle pool and a pale blue lower pool), the round-24b report (uninformative: its positive control failed because a "region" was a paint fragment, not a pool) and the project owner's workshop notes on f76v, f77r and f77v. No colour or item value per figure has been computed.

## Owner's words (verbatim, issue #125)

the project owner: [project hypothesis, see Research Questions in the ledger]

the project owner: [project hypothesis, see Research Questions in the ledger]

the project owner: [project hypothesis, see Research Questions in the ledger]

the project owner: [project hypothesis, see Research Questions in the ledger]

the project owner (round 24b rule): [project hypothesis, see Research Questions in the ledger]

the project owner (workshop note 8, f77r): [project hypothesis, see Research Questions in the ledger]

## Material

- Pages: f75r, f75v, f76v, f77r, f77v, f78r, f78v, f79r, f79v, f80r, f80v, f81r, f81v, f82r, f82v, f83r, f83v, f84r, f84v (the 19 bath/biological pages with drawings; f76r is text and margin marks only). Images: `library/manuscripts/voynich/source/*-<page>.jpg` (the images the workshop serves). Coordinates are normalised to the full image (x / width, y / height).
- Objects: `data56/objects/index.json`, section `bath` (394 entries: 117 pipe features, 107 worn items, 75 containers, 30 held objects, with boxes and holder boxes).
- Paint: the round-24 classifier `scripts24/paintlib24.py` (`classify`, thresholds unchanged; green = hue 100-205, blue = 205-300, chroma >= 9, half resolution, page mask eroded 60 px).
- The project owner's workshop tags: `var/workshop.db`, table `annotations`, opened read-only (`?mode=ro`), author `owner` (notes on f76v, f77r, f77v).

## 1. Networks (by eye, pass 1)

One agent session per group of pages reads each page on gridded full-resolution crops and writes `data66/network_<page>.json`. The reader is told to record pools, pipes and figures; it is not told the hypothesis and records no colour or item.

**Nodes.** `pool` (an outlined body of water or tub holding one or more figures, or painted water with an outline), `vessel` (a barrel, bucket or small tub holding one figure), `source` (a canopy, cloud, dome or other structure from which a pipe or stream issues), `offpage` (a pipe or stream end that runs into the page edge or gutter), `outlet` (an open pipe end or spout from which a stream, drops or nothing issues, not inside a pool), `junction` (a point where a pipe branches). Each node: id, type, box, and for pools the outline polygon (at least 6 points).

**Edges.** A pipe, tube or drawn stream joining two nodes; also a stream falling from an outlet into a pool. Each edge: endpoints, the two attachment points (x, y), and the direction rule used.

**Direction rule (fixed now), applied in order:**
1. *Drawn flow cue.* A stream, drops or lines drawn issuing from an opening run from the opening toward where they go (outlet to receiving node).
2. *Source.* An edge attached to a `source` node runs away from it.
3. *Gravity ([project hypothesis, see Research Questions in the ledger]).* Otherwise the edge runs from the attachment point that is higher on the page to the lower one, if the vertical difference is at least 0.02 of the page height.
4. *Undirected.* Otherwise (nearly level, no cue).
The rule used is recorded per edge, so the share of edges directed by gravity alone is reported.

**Hops.** Roots are nodes with no incoming directed edge that have at least one edge (sources, offpage inlets, top pools). Hop distance of a node = length of the shortest path from any root, following directed edges forward and undirected edges either way (each edge 1 hop). A page's network components are treated separately; an isolated pool with no pipe has hop 0 and is flagged `isolated`.

**Figures.** Every drawn human figure on the page: box (whole figure, not its tub), head point, body centre, and `node`: the pool or vessel she stands, sits or lies in, or the outlet whose stream reaches her, or `none` (not in water). A figure's hop distance is her node's hop distance; `none` figures have no hop value. Height = body-centre y (0 top, 1 bottom).

**Second blind reader.** A fresh agent session, not shown pass 1, draws the networks of 20% of the pages (4 pages: a seeded draw, seed 6601, from the pages with at least one pipe edge in pass 1) with the same instructions. Agreement: (a) pools matched by box IoU >= 0.3: node recall and precision; (b) on matched nodes, edge agreement (F1 of node pairs joined) and direction agreement (share of edges joined in both passes with the same direction); (c) each pass-1 figure is placed in pass 2's network by its body centre (the pass-2 pool/vessel containing it, else the pass-2 node of her pass-1 node match): Spearman of the two passes' figure hop distances, and exact agreement. **If the figure-hop Spearman is below 0.6 or the direction agreement below 0.7, the networks are called unreliable and no flow result (tests F and P) is claimed**, whatever its p.

## 2. Per-figure measures

**Water colour (automatic).** Window = the figure box enlarged by 25% of its width and height on each side, clipped to the page mask. Water pixels = paint classes green or blue (half resolution) inside the window. If fewer than 150 water pixels: colour missing for that figure. Measures:
- `hue` = mean hue angle of the water pixels, degrees (green 100-205, blue 205-300; higher = bluer; the project owner's [project hypothesis, see Research Questions in the ledger]). Continuous, chosen over the blue share because round 24b found the green/blue split nearly saturated (almost all water classifies green). `blue_share` = blue / (green + blue) is reported as a secondary measure;
- `darkness` = minus the mean lightness difference from the local vellum (dL) over water pixels (higher = darker relative to the surrounding vellum; using dL, not absolute L, removes page-level vellum tone);
- `chroma` = mean chroma difference from the local vellum (C) over water pixels (lower = duller).
The prediction ([project hypothesis, see Research Questions in the ledger] downstream) is one-sided: lower hue (greener), higher darkness, lower chroma with more hops and with lower position.

**Items (by eye, blind to position).** Each figure is cut out (box plus 15% margin) at full resolution and shown on a neutral tile with a random 4-letter code, in random order (seed 6602), with no page, position or neighbour context. Pass-1 tagger: a fresh agent session not told the hypothesis. Vocabulary (fixed now):

| attribute | values |
|---|---|
| headwear | `none`, `scarf` (cloth, veil, headscarf, hood, wrapped cloth), `crown` (crown, tall crown, wreath, beaded or plain hair band), `cap`, `unclear` |
| held | list of held objects, each one of `cross`, `ring`, `cup` (cup, jar, vessel), `star`, `plant` (sprig, wheat, leaf), `rod` (rod, club, tube, staff), `instrument`, `other`; empty if none; `unclear` if the hands cannot be seen |
| worn_other | list of other worn items: `necklace`, `ring`, `belt`, `garment` (a garment covering the torso), `other`; empty if none |

`items` = (headwear not `none`/`unclear` ? 1 : 0) + number of held objects + number of worn_other items. `headwear` binary = any of scarf, crown, cap vs none (unclear dropped).

A second fresh session tags a seeded 20% of the figures (seed 6603) from the same tiles: Cohen's kappa for headwear (binary and full), any-held (binary) and Spearman for items. An attribute with kappa below 0.4 is flagged unreliable and a positive result that depends on it is not claimed.

**Secondary item count (sensitivity, not in the family).** data56 worn_item / held_object entries whose holder box overlaps the figure box (IoU >= 0.3) or whose own box centre lies inside the figure box, plus the project owner's notes pinned inside the figure box tagged with an item word (headscarf, crown, cross, ring, cup, jar, wheat, lyre, instrument). Agreement with pass 1 (headwear presence) is reported.

## 3. Tests

Unit: figure. Pages enter a test when they have at least 4 figures with the outcome present and at least 2 distinct predictor values.

**Statistic (F, H).** Pooled within-page Spearman: per page, Spearman rho between predictor and outcome; pooled = figure-weighted mean over entering pages. **Null:** permute the outcome among the figures of each page (10,000 draws, seed 6604). One-sided p in the predicted direction.

- F1 hue vs hops (predicted negative); F2 darkness vs hops (+); F3 chroma vs hops (-); F4 items vs hops (-).
- H1 hue vs height (-; height grows downward); H2 darkness vs height (+); H3 chroma vs height (-); H4 items vs height (-).

**Flow beyond height (P), the fading / paint-loss control.** Height alone could produce any of these trends (paint loss or fading toward the bottom of a leaf, vellum staining, painting order). P1-P4 = F1-F4 with height partialled out: per page, rank outcome, hops and height; residualise outcome and hops on height (OLS on ranks); statistic = figure-weighted mean of the per-page correlation of the two residuals. **Null (Freedman-Lane):** permute the outcome residuals (from outcome on height) within page, add back to the height fit, recompute, 10,000 draws. One-sided in the F direction. A flow effect is only called "more than height" if P passes.

**Headwear vs water clarity (W).** W1: within page, mean rank of hue for figures with headwear minus without (predicted positive); W2 same for darkness (predicted negative). Pooled = weighted mean over pages with both groups (weight = harmonic mean of the two group sizes). Null: headwear labels permuted within page (10,000).

**Family:** F1-F4, H1-H4, P1-P4, W1-W2 = 14 tests, Holm at 0.05. A colour test whose positive control (section 4) detects below 80% is reported as uninformative, not as a negative.

**Secondary (not in the family):** items vs hops with the data56/the project owner item count; scarf vs crown separately (if each has at least 10 figures); a mixed-effects check (linear model with page intercepts, outcome on hops and height, reported as coefficients only); figures with node `none` vs in-water (items, permutation within page); per-page tables.

## 4. Controls

- **Positive, colour (planted downstream gradient, rendered through the measurement).** On the real pages, real networks and real figure windows: every water pixel in a figure's window gets its hue, dL and C shifted by amount A x t, with t = 0.5 z + sqrt(0.75) e (z = the figure's within-page standardised hops for F, standardised height for H; e standard normal per figure). Directions: hue toward green (lower), dL down (darker), C down (duller). A = the observed pooled within-page standard deviation of each measure across figures (hue in degrees, dL and C in their own Lab units); the three shifts are planted together. Pixels are then re-classified with the same thresholds (chroma >= 9, hue bounds) and the figure measures recomputed by the same code. 100 planted runs and 100 runs with A = 0 (noise only), 2,000 null draws each. Required: detection at one-sided p < 0.05 in at least 80% of planted runs and false positives at most 10% of unplanted runs, per measure and predictor. Five planted runs are also rendered at full image level (RGB recoloured inside windows, full `classify` rerun) to check that the pixel-level shortcut gives the same measures (Spearman >= 0.9 between the two).
- **Positive, items.** Simulated item counts on the real figures: headwear and each held/worn slot drawn with logistic probability, log-odds decreasing by 0.7 per within-page SD of hops (or height), intercept at the observed rate; then tags are flipped at the observed pass-1 / pass-2 disagreement rate. 200 runs, 2,000 null draws: detection >= 80% required.
- **Negative (shuffled positions).** Figures' (hops, height) pairs are permuted among the figures of each page (positions shuffled, measures kept), 100 replicates, 2,000 null draws: false-positive rate at p < 0.05 must be at most 0.10 for every test, else that test is reported as miscalibrated.
- **Fading control (flow vs plain height).** (a) A height-only gradient (planted as above with z = height, on colour and items) must not make P1-P4 pass more than 10% of the time; (b) a hops-only gradient (z = hops residualised on height within page) is planted and P1-P4 detection is reported (power for the partial test). (c) Descriptive: the per-page row profile of water hue, blue_share, darkness and chroma over all water pixels (not only around figures), top third vs bottom third, to show any page-wide fading gradient.
- Natural-text controls (Bede, Dante, encrypted Latin, Timm, shuffled Voynich) do not apply to drawing measures; the own-shuffle null is the within-page permutation, and its 30-seed summary (mean, sd, z, ratio) is reported for each family statistic.

## 5. Outputs

`scripts66/660_grids.py` (gridded crops for the readers), `661_networks.py` (validate networks, hops, agreement, overlays), `662_tiles.py` (figure tiles, blind keys), `663_measure.py` (colour per figure, items merge, data56/the project owner links), `664_tests.py` (F, H, P, W and controls), `665_figure.py` (`results66/networks.png`). Data: `data66/network_<page>.json`, `data66/network_blind_<page>.json`, `data66/tags_pass1.json`, `data66/tags_pass2.json`. Results: `results66/figures.json`, `results66/agreement.json`, `results66/tests.json`, `results66/controls.json`. Report `scripts66/REPORT66_BATH_FLOW.md`, verdict first.

## Limits stated in advance

- Readers are agent sessions, not experts; one pass-1 reader per page group, one blind reader on 4 pages.
- Direction by gravity makes hops partly a function of height by construction; only P separates flow from height, and P has less power.
- Copper green (verdigris) darkens and browns with age; blue may have faded or flaked; paint over figures and under ink outlines is partial. Colour is what survives on the scan, not what was painted. Darkness is never read as "worse water" on its own.
- Pools hold several figures, so many figures share one hop value (ties); many pages have one pool (no hop variance) and only enter the height tests.
- Items are drawn at a few strokes per figure; "no item" may be a small item not drawn or not visible.
- A pass fits the project owner's reading but also an artist's habit (painting top to bottom, re-loading the brush, a different painter for lower pools); this test cannot separate them.
