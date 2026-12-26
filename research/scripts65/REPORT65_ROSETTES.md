> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 65: the Rosettes foldout, connection graph, labels, ring texts, castle (issue #121)

Preregistration: `scripts65/PREREG65_ROSETTES.md` (PR #272, merged before the graph was recorded at full resolution and before any statistic). Scripts: `scripts65/650_crops.py` (gap crops), `lib65.py` (the by-eye connector record, ZL parsing), `651_graph.py` (T0/T1), `652_labels.py` (T2), `653_rings.py` (T3), `654_figure.py`. Results in `results65/`. No meaning is assigned to any rosette, connector, label, glyph or drawing, and no place, building, date or region is identified.

## Verdict

1. **Graph.** The nine rosettes are joined by 12 drawn connectors forming 10 edges, and every edge joins orthogonal neighbours of the 3 x 3 layout (10 of the 12 orthogonal pairs, none of the 8 diagonal pairs). The graph is the 8-cycle around the centre plus the centre joined up (4-5) and down (5-6): connected, planar as drawn (0 crossings), degree sequence 3,3,2,2,2,2,2,2,2, centre degree 2, cyclomatic number 2. The centre is **not** joined left and right (2-5, 5-8): there, rays of rosettes 2 and 8 converge on their rims at the crossing of the folds, facing the centre, with nothing drawn across. Route consistency: 12 of 12 connectors attach at both ends to a rosette (one, 6-9, crosses a damaged fold and its continuity is inferred); none branches. **Direction cues all point at the centre:** both funnels (4-5, 6-5) narrow toward rosette 5, and six further features leave a rosette and end free in the gap facing the centre (five-tube bundle from 1, open-mouthed pipes from 7 and 9, a tuft on a stalk from 3, the converging rays of 2 and 8). Counting these spurs as edges turns the graph into a wheel (centre degree 8).
2. **Scheme fits** (Jaccard to template, random-layout null A, random-neighbour-graph null B). Hub / Jerusalem-centred map 0.13 (p_A 1.0, p_B 0.99); T-O 0.18 (p_A 0.28); four-rivers cross / round-city cross 0.17 (p_A 0.56); nine-spheres spiral 0.80 (p_A 0.0002, p_B 0.003); neighbour grid 0.83 (p_A 0.0001, p_B 0.0001). Only GRID and SPHERES pass Holm; GRID has the highest fit and so meets the preregistered "specifically supported" rule, but what it measures here is only that **connectors join orthogonal neighbours and never diagonal ones** (10 of 10 edges orthogonal; chance under null B 0.0004), a pattern partly set by the folded 3 x 3 sheet. The spiral path is contained in the graph (8 of 10 edges) but so are the RING (0.80) and GRID templates, so it is not preferred over them. The centre-based readings (Jerusalem-centred map, T-O, four rivers) do not fit the primary graph (centre degree 2); null A cannot test the hub template at all (positive-control detection 0.00; minimum p for a one-special-node pattern is about 1/9), and under null B the hub fit is p 0.99 (primary) and p 0.10 (spur-as-edge wheel). **No map, heavens or paradise reading is supported over another.**
3. **Labels along connections: not supported, informative null.** Connected rosettes do not share label words or one-glyph variants more than unconnected ones (D = -0.0006; graph-relabel null p 0.52; own-shuffle p 0.54, 30-seed z -0.13; spurs-as-edges p 0.76). The planted shared vocabulary (2 one-glyph variants per edge) was detected 96.5% of the time (1 per edge: 58%; 3: 100%).
4. **Ring texts.** The nine rosette rings (340 words) are richer in `o`-initial words than the other 71 rings of the book (0.62 vs 0.36; permutation p 0.0002, Holm 0.0014, z +4.2), on every rosette (each ring at the 80th-97th percentile of the other rings), and have fewer `-y` finals (0.21 vs 0.36, p 0.009, Holm 0.053, misses). They do not differ in word length, TTR, `ot`/`ok` share, `qo` share, top-30 share or ring openers (6 of 9 open `ot`/`ok`, other rings 58%). Controls: planted herbal-A register detected 98.5% (`qo`) and 100% (`o`); negative false-positive rate 0.04-0.085. Rosette labels also lean `o`-initial (0.64 vs 0.53 for other labels, z +2.5, descriptive) with no `qo`; their recurrence elsewhere in the book is at the level of length-matched labels from other pages (58% vs 58%).
5. **Castle (descriptive).** On the left rim of the top-right rosette (ZL circle 7), drawn radially with its top outward: two crenellated wall lines (front about 9 merlons, rear about 6-7) and three towers, one with a tall conical roof. By eye every merlon is drawn as two horns with a V notch: a **swallowtail** ("Ghibelline") outline (moderate confidence); no flat-topped merlon seen. Small stepped square blocks also sit on the 4-7 causeway near the fold. Prior research drew dating and regional arguments from these merlons (table below); those are other people's arguments and are not tested here. Swallowtail merlons are attested before 1450 and outside Italy, so the detail alone neither dates nor places the drawing.

## Owner's words (verbatim, issue #121)

> [project hypothesis, see Research Questions in the ledger]

## Material and naming

- `library/manuscripts/voynich/source/0158-85v-and-86r-foldout.jpg` (7925 x 7268) is the nine-rosette side; `0155`-`0157` are the other side (ZL f85r1, f85r2, f86v4, f86v6, f86v5, f86v3: text pages and single wheels). **The castle is on 0158, not on ZL page f86v3**; the issue's "~f86v3 corner" uses an older numbering (Stolfi calls the rosette side f85v2; Newbold/Brumbaugh numbered parts as f86v/f85r). ZL transcribes the whole nine-rosette side as one page `fRos` with Petersen circle numbers 1 4 7 / 2 5 8 / 3 6 9 (top row first).
- **How ZL codes the page** (issue test 2; corrects the quick label count): `fRos` has 137 `L0` label loci (157 words), 11 `Cc` circle-text loci (340 words), 11 `Pb` paragraph-block loci (39 words), 1 `Ca`. 120 of the labels carry a `<!circle:n>` tag: circle 1: 11, 2: 13, 3: 27, 4: 13, 5: 24, 6: 12, 7: 11, 8: 4, 9: 5 (139 label words). The ZL page header gives hand `$H=4` (the neighbouring f85/f86 pages: `$H=2`).
- Ring-text assignment by ZL locus order: fRos.2 -> 1, .20 -> 4, .35 -> 7 (+ spiral .36), .47 -> 2, .62 -> 5, .87 -> 8, .94 -> 3, .122 -> 6, .133 -> 9. Image check: each of the nine rosettes has exactly one ring of text along its outer circle; word-level matching to the image was not attempted, so the assignment rests on the locus order and ZL's own comment ("Start of circle 3").
- Gap crops: `results65/crops/` (20 crops, one per neighbour pair). Full connector record with notes: `results65/graph.json`.

## T0 records

### Connectors (edges) and spurs

| id | rosettes | kind | ends | direction cue | note |
|---|---|---|---|---|---|
| C1 | 1-4 | band | merges / merges | none | causeway with two facing funnels joined by a blue-banded tube; side band to the top-margin fan |
| C2 | 4-7 | band | merges / merges | none | two banks across the fold; stepped square blocks near the fold; meets ring 7 at the castle |
| C3, C4 | 1-2 | 2 S-pipes | merges / merges; merges / tip | C4 narrows to ring 2 | |
| C5 | 2-3 | 4 fan bands | merges / merges | none | knots either side of a four-pointed diamond |
| C6 | 7-8 | 2 banks | merges / merges | none | scalloped field with three hanging spires between them |
| C7 | 8-9 | 2 bands | merges / merges | none | crossing hourglass |
| C8 | 4-5 | funnel | merges / tip | narrows to 5 | dotted fan from rosette 4's centre |
| C9 | 5-6 | funnel | tip / merges | narrows to 5 | knotted collar on ring 5, hatched tent over rosette 6 |
| C10, C11 | 3-6 | 2 bands | merges / merges | none | crossing at the fold |
| C12 | 6-9 | band | merges / merges | none | **uncertain**: crosses the damaged fold, continuity inferred |
| S1 | 6 -> (9) | band | fades at fold | | |
| S2 | 1 -> (5) | 5-tube bundle | open ends | faces 5 | |
| S3 | 7 -> (5) | scaled pipe | open mouth, tassel | faces 5 | |
| S4 | 9 -> (5) | banded tube | open mouth | faces 5 | |
| S5 | 3 -> (5) | stalk + tuft | dark mouth | faces 5 | |
| S6 | 2 -> (5) | converging rays | knot on rim at fold crossing | faces 5 | contact with 5 not visible |
| S7 | 8 -> (5) | converging rays | rim at fold crossing | faces 5 | |

Page corners: hill/fan with a faint radiating disc (top left), stepped hatched block (top right), Brumbaugh's "clock" with its own text (bottom left), faint radiating strokes (bottom right).

### Ray and petal counts (issue test 6, #113; by eye)

| rosette | count |
|---|---|
| 1 | empty oval centre; dense cell rings, uncountable |
| 2 | scalloped petal lobes with hatched rays, about 7-9 visible, partly in the fold |
| 3 | lobed outline with wing/peanut/ribbon forms; five-lobed flower at the centre; no regular count |
| 4 | about 16 blue rays (15-17) alternating with as many starred tan wedges; 9-10 ring compartments (round 39: about 15 / about 10; round 56: eight) |
| 5 | about 30 short open tubes on the outer ring, in clusters; four vessels in the inner field |
| 6 | 8 blue petals + 8 starred tan wedges (round 39: 8); about 12 outer compartments, matching ZL labels 6:1-6:12 |
| 7 | star-filled disc with a text spiral; about 6 scalloped wing fans; the castle |
| 8 | small circles, over 60, uncountable |
| 9 | five-armed blue star in a boxed frame |

## T1 graph structure and scheme fits

![graph](../results65/graph.png)

Primary graph, 10 edges: 1-2, 1-4, 2-3, 3-6, 4-5, 4-7, 5-6, 6-9, 7-8, 8-9. All orthogonal neighbours (10 of 12; 0 of 8 diagonals). Degrees: 4 and 6 have 3, all others 2. Centre degree 2, corners 2.0, mid-edges 2.5. One component, cyclomatic number 2, 0 straight-line crossings, diameter 4. Betweenness: nodes 4 and 6 0.32, centre 0.13.

| scheme | template | Jaccard | null A mean | p_A | Holm | null B mean | p_B | positive control (detection) | negative control FP (null A) |
|---|---|---|---|---|---|---|---|---|---|
| HUB (Jerusalem-centred map, central place) | centre to all 8 | 0.13 | 0.14 | 1.0 | 1.0 | 0.30 | 0.99 | **0.00 (null A blind to it)** | 0.00 |
| T-O | 2-5, 5-8, 5-6 | 0.18 | 0.10 | 0.28 | 0.85 | 0.18 | 0.71 | 0.68 | 0.015 |
| CROSS (four rivers / round city) | centre to midpoints or corners | 0.17 | 0.13 | 0.56 | 1.0 | 0.23 | 0.95 | 0.81 | 0.055 |
| SPHERES (spiral from centre) | 5-4-7-8-9-6-3-2-1 | 0.80 | 0.21 | 0.0002 | 0.0008 | 0.38 | 0.003 | 1.00 | 0.265 |
| GRID (neighbour map) | 12 orthogonal pairs | 0.83 | 0.18 | 0.0001 | 0.0005 | 0.38 | 0.0001 | 1.00 | 0.60 |
| RING (disclosed, outside family) | 8-cycle | 0.80 | 0.15 | 0.0001 | - | 0.29 | 0.0003 | - | - |
| SPHERES any Hamiltonian path (secondary) | | 0.80 | 0.23 | 0.0003 | - | 0.42 | 0.006 | - | - |

(10,000 draws each; null A = random placement of the same graph; null B = 10 random edges from the 20 neighbour pairs.)

Reading. GRID and SPHERES "fit better than random layouts", and GRID meets the preregistered "specifically supported" rule (Holm pass, p_B < 0.05, highest Jaccard). The negative control shows what that rule is worth here: null A gives a 60% false-positive rate for GRID and 27% for SPHERES on random neighbour graphs, so it only says "the connectors run between neighbours"; null B removes that and what remains is that **all 10 edges are orthogonal and none diagonal**. GRID's two missing edges are 2-5 and 5-8, exactly where the converging rays of 2 and 8 stop at the fold crossing. SPHERES fits because the spiral is a Hamiltonian path inside the ring-plus-spokes graph; it is not better than RING or GRID and is not preferred. Strict graph without the uncertain 6-9 edge (9 edges): SPHERES 0.89 (p_A 0.0001, p_B 0.0005) beats GRID 0.75; that graph is a single Hamiltonian path (9-8-7-4-1-2-3-6-5) plus 4-5, so the ranking depends on the one edge that crosses the damaged fold. Spurs counted as edges (16 edges, a wheel, centre degree 8): HUB 0.50 (p_A 0.11, p_B 0.10), GRID 0.75 (p_B 0.015), SPHERES 0.50 (p_B 0.37); the hub reading is not significant even when every inward-pointing feature is counted.

Scheme sources (general references; templates are simplifications; not opened for this round): Hereford Mappa Mundi (c. 1300) and Ebstorf map (c. 1300), Jerusalem at the centre; Isidore, *Etymologiae* XIV.2, T-O scheme; Genesis 2:10-14, four rivers from one source; Sacrobosco, *De sphaera* ch. 1, concentric spheres to the ninth; the Cambrai and Hague round Jerusalem plans (cross in a circle).

## T2 labels along connections

| quantity | value |
|---|---|
| label words per circle (1-9) | 16, 14, 29, 13, 28, 13, 15, 6, 5 |
| D (edges minus non-edges, near-pair rate) | -0.00058 |
| null 1, graph relabel (10,000) | mean -0.00001, sd 0.0055, p 0.52 |
| null 2, own-shuffle (10,000) | mean -0.00001, sd 0.0045, p 0.54 |
| own-shuffle, 30 seeds x 1,000 | mean 0.000015, sd 0.0045, z -0.13 (ratio meaningless, null mean about 0) |
| spurs as edges | D -0.0044, p 0.76 |
| positive control, planted one-glyph variants per edge | k=1: 0.58, **k=2: 0.965**, k=3: 1.00 |

Informative null by the preregistered rule (k=2 detection 0.965 >= 0.8).

Label shape vs all other ZL label words (round 18, #106): rosette labels (139) `o`-initial 0.64 vs 0.53 (1,033 other labels; z +2.5), `qo`-initial 0.00 vs 0.009 (z -1.1), `-y` final 0.47 vs 0.40 (z +1.6), mean units 5.36 vs 4.96. They follow the book-wide o-rich, qo-poor label class. Recurrence (issue test 5): 57.6% of rosette label words occur elsewhere in the book (null of length-matched other-page labels 58.4% ± 3.6, p_low 0.43); 28.1% occur as labels on other pages (null 32.2% ± 3.8, p_low 0.16). Ordinary.

## T3 ring texts vs the rest of the book

Nine rings, pooled (340 words), vs 71 other rings (>= 5 words, `data/eva_words.jsonl`, round-43 set); group-label permutation over whole rings, 10,000 draws, two-sided.

| measure | rosettes | other rings | diff | p | Holm | 30-seed z |
|---|---|---|---|---|---|---|
| mean units per word | 4.26 | 4.39 | -0.12 | 0.53 | 1.0 | -0.37 |
| TTR (mean per ring) | 0.92 | 0.92 | -0.002 | 0.75 | 1.0 | -0.05 |
| **`o`-initial** | **0.62** | **0.36** | **+0.26** | **0.0002** | **0.0014** | **+4.18** |
| `ot`/`ok`-initial | 0.33 | 0.27 | +0.06 | 0.23 | 1.0 | +1.21 |
| `qo`-initial | 0.019 | 0.019 | 0.000 | 0.90 | 1.0 | +0.01 |
| `-y` final | 0.21 | 0.36 | -0.14 | 0.009 | 0.053 | -2.54 |
| top-30 ring words | 0.28 | 0.28 | +0.01 | 0.80 | 1.0 | +0.22 |

Per rosette (29-47 words each), `o`-initial percentile among the other rings: 1: 0.94, 2: 0.89, 3: 0.83, 4: 0.83, 5: 0.96, 6: 0.96, 7: 0.80, 8: 0.85, 9: 0.97. The `o` excess is a property of the whole page, not of particular rosettes; the page is also a different hand in ZL's header (`$H=4`), which was not separated here. The spiral of circle 7 (16 words) and the clock text are in `results65/t3_rings.json`. Ring openers: 6 of 9 rosette rings begin `ot`/`ok`; other rings 58% (round 43 found the opener habit).

Controls: planted herbal-A paragraph text in place of the nine rings detected 98.5% (`qo`) and 100% (`o`); nine random other rings relabelled as "rosette" gave false-positive rates 0.04-0.085 (limit 0.10). Orientation only: the data10 language controls cut into 30-word rings have mean units 3.96-6.26 and TTR 0.90-0.96 (no `o`/`y` analogue). data10 holds 4 language controls, not 5; the encrypted Latin and Timm generator live in round-2 `data/corpora2.json` and were not used.

## T4 castle

![castle](../results65/castle_2x.png)

`results65/castle.png` (crop as drawn), `results65/castle_2x.png` (rotated so the top is up, 2x), `results65/stepped_blocks.png` (the blocks on the 4-7 causeway).

Description (one pass, by eye): two crenellated wall lines one behind the other, front about 9 merlons (8-11), rear about 6-7; each merlon drawn as two horns with a V notch (an "M" outline) in both walls; no flat-topped merlon seen (confidence moderate: a fast pen zigzag gives the same outline). A tall tower with a conical pointed roof, a smaller tower at the left end with a blue dot on top, a tower with a pale cap at the right end; paired short strokes in rows below each wall (windows or loops); blue wash on the rear wall; a blue dot below. The castle sits where causeway C2 from rosette 4 meets ring 7. The stepped blocks on C2 have square steps, not swallowtails. Stolfi's notes are reported (search snippet only) to say the big castle has both "Ghibelline" and square merlons, and a forum post puts "Guelph" merlons on its left wall; this round did not see square merlons on the walls (the short end walls are drawn as towers); the disagreement is noted, not resolved.

### Who argued what (sources)

| source | claim | opened for this round? |
|---|---|---|
| N. Pelling, *The Curse of the Voynich* (2006), as summarised by Pelling in ["Voynich nine-rosette page part 1: Milan, swallow-tail merlons"](https://ciphermysteries.com/2017/04/16/voynich-nine-rosette-page-part-1-milan-swallow-tail-merlons) (2017) | The rosette page is a circular city with a castle, Milan; swallowtail merlons meant "it must have been drawn after 1450" (Sforza rebuilding of the Porta Giovia castle). In 2017: "might have been too hasty"; swallowtails are on Milan's city walls in earlier images (Galvano Fiamma 1330s; Anovelo da Imbonate); the castle (built 1358-1372) may have had them by the 1395 Visconti investiture, "I just don't know". In comments: never claimed they occur only in northern Italy, only that they were most common there. Cites Vercelloni, Boucheron, Welch, Corio, Decembrio. | yes (first 100k characters) |
| Pelling, ["Is the nine-rosette sea-side castle Nice?"](https://ciphermysteries.com/2010/05/19/is-the-nine-rosette-sea-side-castle-nice) (2010) and comments | Two sets of swallowtail merlons on the foldout (the castle and a long low wall); Zandbergen comments he has no construction date; a commenter believes the first Russian swallowtails were on the Moscow Kremlin (unverified). | search snippet only |
| Koen G, voynich.ninja thread ["15thc perception on swallowtail merlons?"](https://www.voynich.ninja/archive/index.php/thread-3643.html) (from 3 Sept 2021) | Two explanations: generic architecture vs a portrait of a real building; did "Ghibelline" merlons still signal politics in the 15th century (Milan around 1447-50); the division obsolete by the end of the 15th century; swallowtails in a siege-weapons manuscript and in a country where they historically did not occur. The thread became a collection of examples (a pre-1450 list incl. Castelgrande Bellinzona, Sasso Corbaro, Montebello; a 2026 post proposes Rocca di Angera, and the thread concludes the castle is too generic to match one building). | first page opened; later posts login-gated or snippets only |
| voynich.ninja forum post (2016), via search | 15th-century swallowtail merlons occur in modern Germany, Switzerland and Austria, not only Italy. | snippet only |
| J. Stolfi, notes on f85v2 (ic.unicamp.br) | The big castle has both "Ghibelline" and square merlons. | 403, snippet only |
| Wikipedia, ["Merlon"](https://en.wikipedia.org/wiki/Merlon) | Ghibelline merlons end "in a swallow-tailed form"; Guelph = rectangular; a medieval European variant (example Saint-Pierre castle, Aosta valley); no dates, no non-Italian sites named. | yes |
| Medievalists.net, "Crenellations crowning castles" (2017) | Fishtail merlons in the Valle d'Aosta (Fénis); Guelph merlons rectangular. | snippet only |

Net, from the opened sources: the swallowtail-equals-post-1450 argument was withdrawn by its author; swallowtails are attested in Milan images of the 1330s; their use in the Alps and north of them is claimed but not verified here from primary sources. Nothing here dates or places the manuscript.

## Limits

- The graph is one reader's single pass, no blind second reading. Edge C12 (6-9) crosses a stained fold; the SPHERES vs GRID ranking flips without it.
- The templates are the author's simplifications of each reading. Null A cannot detect a one-special-node pattern (HUB positive control 0.00; minimum p about 1/9), so the hub reading is judged on null B and on the degree data.
- The 3 x 3 layout is fixed by the folds; "neighbours joined" is partly forced, and "never diagonal" is the part null B tests.
- Rings were assigned to circles by ZL locus order, not by reading the image word by word. The `o` excess is page-wide and coincides with a different hand in ZL (`$H=4`); scribe and position were not separated.
- The label test uses equality or one-glyph variants only; meaning-level links cannot be seen.
- The castle reading is moderate confidence at the scan's resolution; most literature claims are blog and forum claims, several seen only as search snippets.
- The thumbnail of the whole page had been seen before the preregistration (disclosed there).
