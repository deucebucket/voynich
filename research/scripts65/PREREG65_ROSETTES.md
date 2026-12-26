> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 65 preregistration: the Rosettes foldout, connection graph, labels, ring texts, castle (issue #121)

Written and merged before the connection graph is recorded from full-resolution crops and before any statistic is computed. No meaning is assigned to any rosette, connector, label, glyph or drawing. "Fits a scheme" below means only that the drawn connection graph is closer to that scheme's template graph than the stated nulls; it does not mean the drawing depicts that thing.

Disclosure: before writing this, the author looked at a downscaled view (1400 px) of the nine-rosette side (`0158-85v-and-86r-foldout.jpg`), at the round-56 object list for the foldout (tube/pipe descriptions such as "S-curved pipe ... running from ring above to ring below", "two scalloped blue-edged bands crossing in an hourglass shape between the two right rosettes", "funnel down to the star rosette"), and at the ZL `fRos` locus list (circle numbers of labels, ring loci). On the thumbnail the connectors appear to run between neighbouring rosettes, mostly around the outside of the 3 x 3 layout, with links from the centre rosette upward and downward. The scheme fits (T1) are therefore not blind to the rough shape of the graph; the templates and nulls below are fixed before the edges are recorded at full resolution, and the "perimeter ring" pattern that the thumbnail suggested is reported only as a disclosed descriptive comparison outside the primary family.

## Owner's words (verbatim, issue #121)

the project owner: [project hypothesis, see Research Questions in the ledger]

## Material

- **Page images** (`library/manuscripts/voynich/source/`, the images the workshop serves): `0158-85v-and-86r-foldout.jpg` (7925 x 7268 px) is the nine-rosette side, the object of this round. `0155`, `0156`, `0157` are the other side of the same foldout (ZL pages f85r1, f85r2, f86v4, f86v6, f86v5, f86v3: text pages and single wheels); they are used only to check where the castle is and for the naming note below, not for the graph.
- **Naming.** Beinecke calls the nine-rosette side "85v and 86r"; ZL transcribes it as one page `fRos` with Petersen circle numbers in a 3 x 3 grid:

  ```
  1 4 7
  2 5 8
  3 6 9
  ```
  (1 top left, 5 centre, 9 bottom right, as seen on `0158`). This round uses the ZL numbers as node names. Grid cell of node k: column (k-1) div 3, row (k-1) mod 3.
- **Objects:** `data56/objects/index.json`, rosettes section (100 entries: 37 tube_pipe, 8 ring, 6 star, 36 other_object, ...), used as a checklist of drawn features; boxes give where to crop.
- **Labels:** ZL `ledger/sources/voynich_nu_transliterations/ZL3b-n.txt`, loci of `fRos` of type `L0` whose text starts with a circle tag `<!c:n>` (120 labels: circle 1: 11, 2: 13, 3: 27, 4: 13, 5: 24, 6: 12, 7: 11, 8: 4, 9: 5). Untagged labels (around Brumbaugh's "clock", the Roman-numeral blocks I-VIII) are not assigned to a circle and are left out of T2.
- **Ring texts:** the `fRos` loci of type `Cc`. Each is assigned to the circle whose tagged labels surround it in the ZL locus order: fRos.2 -> 1, fRos.20 -> 4, fRos.35 -> 7, fRos.47 -> 2, fRos.62 -> 5, fRos.87 -> 8, fRos.94 -> 3 (ZL comment "Start of circle 3"), fRos.122 -> 6, fRos.133 -> 9; the spiral fRos.36 (circle 7) and the short clock ring fRos.113/114 are reported separately. This assignment is checked by eye on the image (ring position and start mark) before T3 is run; any change is listed in the report. Rest of the book: `data/eva_words.jsonl` lines with `line_type == circle` (as in round 43), at least 5 words, page not `fRos`.
- **Round 39** (`scripts39/REPORT39_WHEELS.md`): only 2 of 9 rosettes were counted (bottom-middle 8 blue petals; top-middle about 15 rays). **Round 43** (`results43/rings_main.json`): fRos rings were treated as one wheel; measures reused here: ring opener `ot`/`ok`, rare-word sharing.

Glyph units: the round-43 regex (`cth ckh cph cfh ch sh qo`, `@nnn;` as one unit, else single letters). Uncertain readings `[a:b]` take the first option; `{...}` ligature braces are dropped; `?` stays as a unit; commas (uncertain spaces) are treated as word breaks.

## T0. Records (by eye, one pass, before any statistic)

**Connectors.** Every gap between two rosettes that are grid neighbours (12 orthogonal pairs and the 8 diagonal pairs through a shared corner) is cropped at full resolution (`results65/crops/`) and inspected. A **connector** is a drawn band, pipe, funnel, channel or bundle that leaves the outer ring of one rosette. For each connector: the rosette(s) it touches, its kind (pipe, band, funnel, bundle, other), and the treatment of each end (`merges` into the rosette's outer ring, `open` mouth, `tip` narrowing to a point, `fades`, `unclear`). An **edge** of the graph is a connector whose two ends each touch or enter the outer ring of a different rosette. A connector with only one attached end is a **spur** (not an edge in the primary graph; counted as an edge to its nearest rosette in a sensitivity graph). Several connectors between the same two rosettes make one edge (multiplicity kept). A **direction cue** is recorded where one end is narrower than the other (funnel) or ends in an open mouth: the edge is directed toward the narrow end; edges without a cue are undirected. **Route consistency** (issue test 4): the share of connectors whose two ends both attach, and whether any connector branches to three rosettes.

**Ray / petal counts** (issue test 6, #113): for each rosette, the number of rays, petals, spokes or compartments of its central figure and of each drawn ring of repeated cells where countable; "uncountable" otherwise. Descriptive only.

**Castle.** The crenellated structure (round-56 object `85v-and-86r-foldout_06`, top-right rosette, circle 7; also `_14`, "battlemented line shape") is cropped at full resolution and at 2x; recorded: number of merlons, merlon shape (`swallowtail` = top cut by a V or notch into two horns; `square` = flat-topped; `pointed`; `unclear`), tower or wall, other parts (gate, windows, roof, side structure). Then a literature table: who described this detail and what dating or region they drew from it, with the source and whether the source was opened for this round.

## T1. Graph structure and scheme fits

**Descriptive properties** of the primary graph G (undirected, simple): number of edges; degree sequence; degree of the centre (node 5) vs mean degree of the corners (1, 3, 7, 9) and of the edge-midpoints (2, 4, 6, 8); connected or not; cyclomatic number (E - V + components); the number of pairs of edges that cross when drawn as straight segments between grid cells (0 = the layout is planar as drawn); diameter; betweenness of the centre; which edges are orthogonal neighbours, diagonal neighbours or longer.

**Scheme templates** (graphs on the 3 x 3 grid; each with its 8 symmetries of the square unless stated). The schemes are the readings named in the issue; the template is the simplest connection graph each would draw on a 3 x 3 layout. Sources (general references, read before; named so the template can be checked):
- **HUB, Jerusalem-centred world map or city with a central place.** The centre joined to all 8 others. Basis: Jerusalem at the centre of the Hereford Mappa Mundi (c. 1300, Hereford Cathedral) and the Ebstorf map (c. 1300, destroyed 1943; facsimiles); routes and regions arranged about the centre.
- **T-O world map.** The T: middle row bar plus the stem from the centre to one side, edges 2-5, 5-8, 5-6 (and symmetries). Basis: Isidore of Seville, *Etymologiae* XIV.2 (the three parts of the world), the T-O diagrams of Isidore manuscripts; east at top, the T bar = the Don and Nile, the stem = the Mediterranean.
- **CROSS, paradise with four rivers from one source.** The centre joined to the four edge-midpoints (2, 4, 6, 8). Variant: the centre joined to the four corners. Basis: Genesis 2:10-14 (one river out of Eden parted into four heads); the four-rivers schema of medieval paradise images. The same cross is the plan of the round crusader-period Jerusalem maps (two crossing streets in a circle; e.g. the Cambrai and Hague maps), so CROSS also stands for "round city plan".
- **SPHERES, nine heavens.** The nine spheres are concentric (Sacrobosco, *De sphaera*, ch. 1: Moon to Saturn, the fixed stars, the ninth sphere / primum mobile). On a 3 x 3 layout the nesting order becomes a single chain; template: the spiral Hamiltonian path from the centre outward, 5-4-7-8-9-6-3-2-1 (and symmetries; 8 variants). Secondary variant: any Hamiltonian path along orthogonal neighbours (all of them enumerated).
- **GRID, islands or places joined to their neighbours** (the plain "map" reading): all 12 orthogonal-neighbour edges.
- Disclosed descriptive comparison, not in the family: **RING**, the 8-cycle around the centre (1-4-7-8-9-6-3-2-1).

**Fit.** Jaccard similarity |G ∩ T| / |G ∪ T| between edge sets, maximised over the template's variants.

**Null A, random layout (primary):** the nine rosettes with their edges are placed at random on the nine grid cells (uniform random permutation of node positions; 10,000 draws, seed 6501); the fit is recomputed. p_A = (1 + #{null >= observed}) / (1 + draws). This asks whether the drawing's placement of the joined rosettes matches the scheme better than the same graph placed at random.

**Null B, random neighbour graph (secondary):** |E(G)| edges drawn uniformly without replacement from the 20 grid-neighbour pairs (12 orthogonal + 8 diagonal); 10,000 draws. This asks whether, given that connectors join neighbours, the specific pattern matches the scheme better than other neighbour graphs of the same size.

Also reported for each scheme: the best variant, the template edges present and missing, and G's edges outside the template.

**Family and decision.** Primary family: the five schemes (HUB, T-O, CROSS (best of its two variants), SPHERES-spiral, GRID) under null A; Holm at 0.05. A scheme is said to **fit better than random layouts** if it passes Holm and its positive control (below) is detected. Because null A rewards any template made of neighbour pairs when G is made of neighbour pairs, a scheme is called **specifically supported** only if it also has p_B < 0.05 and has the highest Jaccard of the five. Otherwise the graph is described, and no scheme is preferred. Null B results, the SPHERES any-path variant, RING, the directed graph and the sensitivity graph with spurs are secondary.

**Positive control (scheme fit).** For each template: take a random variant, remove one random template edge and add one random non-template neighbour edge; use it as G; detection = p_A < 0.05 (2,000 null draws); 200 replicates. Required: detection at least 0.8 for that scheme's null result to be called informative. **Negative control:** random neighbour graphs of |E(G)| edges as G (200 replicates, 2,000 null draws): false-positive rate of p_A < 0.05 for each scheme, reported (it is expected to be high for GRID, which is why null B is also reported).

## T2. Labels along connections

Unit: label words (each word of a circle-tagged `L0` locus). Two words are **near** if they are equal or at unit edit distance 1 (one substitution, insertion or deletion of a glyph unit), counting only words of at least 3 units. Pair score s(i, j) = number of near word pairs between circles i and j / (n_i n_j). Statistic D = mean s over the edges of G minus mean s over the non-edges (all 36 pairs of circles).

- **Null 1 (primary): graph relabel.** The circle label sets stay as they are; the graph's node names are permuted at random (10,000 draws, seed 6502). One-sided, upper.
- **Null 2 (own-shuffle):** label words are permuted across circles keeping each circle's count (10,000 draws); also the required 30-seed summary (30 seeds x 1,000 draws: mean, sd, z, observed / null mean).
- **Positive control:** along each edge of G, k words are planted: a word of one end circle, with one glyph unit substituted by a random unit from the label alphabet, replaces a random word of the other end circle. k = 1, 2, 3 per edge; 200 replicates; detection = p (null 1, 2,000 draws) < 0.05. A null result is called informative only if detection at k = 2 is at least 0.8.
- **Decision:** connected rosettes **share label vocabulary more than unconnected ones** if null-1 p < 0.05 and the positive control is detected. Null 2 is secondary.

Secondary, descriptive (issue tests 2, 3, 5): (a) label word shape: share of rosette label words beginning with `o`, with `qo`, ending in `y`, mean units, against all other label words of the book (loci `L*` outside `fRos` in ZL), with two-proportion z (round 18 found labels o-rich and qo-poor book-wide; this asks whether the rosettes follow); (b) recurrence elsewhere: the share of rosette label words that occur anywhere else in the book (ZL, outside `fRos`) and as labels elsewhere, against the same share for label words of other pages with the same unit-length mix (1,000 resamples); (c) how ZL codes the page: number of loci by type, as a correction of the quick label count in the issue.

## T3. Ring texts per rosette vs the rest of the book

For each of the nine rings (assignment above) and for the nine pooled: words, mean units per word, type/token ratio, share of words starting `o`, starting `ot`/`ok`, starting `qo`, ending `y`, share of words in the top-30 word types of the book's ring texts, and whether the first word starts `ot`/`ok` (round 43 opener).

- Per ring: the percentile of each measure among the rings of the rest of the book (rings with at least 5 words).
- Pooled: the rosette rings vs the rest-of-book rings as groups; statistic = difference in pooled share (or mean). **Null (own-shuffle):** ring labels (rosette / other) permuted over whole rings, keeping the number of rosette rings at 9; 10,000 draws, seed 6503; two-sided; plus the 30-seed summary (mean, sd, z, ratio). Holm at 0.05 over the 7 pooled measures. A measure is said to **differ** for the rosette rings if it passes Holm.
- **Positive control:** the nine rosette rings are replaced by word sequences of the same lengths drawn at random from Currier-A herbal paragraph text (a register known to differ in `qo` and `o` rates); detection = p < 0.05 for the `qo` share and the `o` share, 200 replicates, 2,000 draws each; required detection at least 0.8. **Negative control:** nine random other-book rings relabelled as "rosette" (200 replicates): false-positive rate at p < 0.05, at most 0.10.
- Natural-text controls (Bede, Dante, encrypted Latin, Timm generator, shuffled Voynich) do not apply to a comparison of one set of Voynich rings with another; the own-shuffle and the planted register are the controls. For orientation only, the same measures are reported for the five `data10` control texts cut into 30-word "rings".

## T4. Castle (descriptive)

No test. The crop, the description from T0, and the literature table: who argued what about the swallowtail ("Ghibelline") merlons on this foldout, with what dating or region, and what the general architecture literature says about where swallowtail merlons occur (inside and outside Italy) and when. Each source is listed with whether it was opened for this round. No dating or origin is claimed by this round.

## Outputs

`scripts65/` (scripts, this file, the report `REPORT65_ROSETTES.md`), `results65/` (`graph.json` with every connector record, `graph.png` figure, `castle.png` and `castle_2x.png` crops, `crops/`, `t1_schemes.json`, `t2_labels.json`, `t3_rings.json`, `controls.json`). Fixed seeds: 6501 (T1), 6502 (T2), 6503 (T3), 6504 (controls).

## Limits stated in advance

- The graph is read by eye by one person in one pass; connectors that run under text or through a fold are the least certain and are flagged. No blind second reading is planned (the edge count is small; a disagreement table would rest on a handful of items); this is a limit.
- The 3 x 3 layout is set by the folds of the foldout, so "neighbours are joined" is partly forced by the page; null B is there for that reason.
- The templates are simplifications chosen by the author; other templates for the same schemes are possible. The result is a statement about these templates.
- Nine nodes: every permutation test has a small, discrete null; p-values have a floor (null A has 9! = 362,880 layouts, many giving the same fit).
