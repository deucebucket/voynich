> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 66: bath section, water and items along the pipe network (issues #125, #173)

Preregistration: `scripts66/PREREG66_BATH_FLOW.md` (merged before any measurement, PR #274). Scripts `scripts66/660_grids.py` to `665_figure.py` (`lib66.py` shared). Data `data66/` (networks, blind networks, tile tags, briefs). Results `results66/` (`figures.json`, `agreement.json`, `kappa.json`, `tests.json`, `controls.json`, `page_profiles.json`, `networks_summary.json`, `networks.png`, `log_664.txt`). Redo of round 24b, which was uninformative because a "region" there was a paint fragment, not a pool.

## Verdict

**The project owner's [project hypothesis, see Research Questions in the ledger] is not supported; the water colour runs the other way, and the one "worse" trend (duller paint) is explained by page height, not by the flow.** The networks are reliable by the preregistered gate (blind reader on 4 pages: figure-hop Spearman 0.68, direction agreement 0.84; gates 0.6 / 0.7).

- **Colour vs flow.** Around figures further downstream the water is *bluer* (F1 pooled within-page Spearman +0.36) and *lighter* (F2 -0.31), the opposite of the preregistered prediction (one-sided p = 1.0 for both). In the opposite direction these are large (p 0.0001, z +4.3 and -3.8; exploratory, not preregistered), and they survive partialling out height (P1 +0.24, P2 -0.23, opposite-direction p 0.006 / 0.005, exploratory). By the preregistered rule F1 and F2 are labelled uninformative, because a planted "greener/darker downstream" gradient was detected in only 19% / 55% of runs; the cause is that the real data run strongly the other way (the same gradient planted in the reverse direction is detected in 100% of runs).
- **Duller downstream / lower** holds: F3 chroma vs hops -0.42, H3 vs height -0.44 (both Holm p = 0.0014, planted controls detect 100%, shuffled-position false positives 7% / 5%). But with height partialled out it vanishes (P3 -0.06, p 0.25, while a flow-only planted gradient is found by P3 in 99% of runs). Page-wide, the water in the bottom third of the page is duller than in the top third on 13 of 16 pages, whether or not it is downstream. This is the pattern expected from fading or thinner paint toward the foot of the leaf (or painting order), not from the network.
- **Items downstream.** Fewer items with more hops (F4 -0.13, p 0.045) and lower on the page (H4 -0.18, p 0.005); neither survives Holm (0.49, 0.061); nothing beyond height (P4 -0.007, p 0.49). The secondary count from data56 objects and the project owner's notes agrees in direction (F4 -0.18, p 0.014; H4 -0.14, p 0.029; not in the family). Item controls detect the planted gradient (F4 97%, H4 99.5%), so this is a weak, uncorrected trend with page height, not a flow effect.
- **Headwear vs water clarity.** None: W1 hue +0.02 (p 0.34), W2 darkness -0.04 (p 0.19). Headscarves alone (48 figures on 7 pages, secondary): +0.16 bluer (p 0.11).
- No meaning is assigned to any figure, pool, colour or item.

## The project owner's words (verbatim, issue #125)

> [project hypothesis, see Research Questions in the ledger]

## 1. Networks

Four pass-1 reader sessions (agents, not told the hypothesis) drew every bath page with drawings (f75r-f84v, 19 pages; f76r has none) on gridded full-resolution views, following `data66/NETWORK_BRIEF.md`: 232 figures (216 in water), 182 edges. Edge direction by the preregistered rule: drawn flow cue 52, source 23, gravity 85, undirected 22, so 47% of edges were directed by gravity alone. Figure `results66/networks.png` shows all 19 networks (pools outlined, pipes with flow arrows, figures coloured by hop distance).

| page | figures (in water) | edges | figure hop values |
|---|---|---|---|
| f75r | 14 (12) | 4 | 0-2 |
| f75v | 29 (29) | 23 | 2-3 |
| f76v | 5 (4) | 4 | 0-1 |
| f77r | 4 (4) | 15 | 1-3 |
| f77v | 7 (6) | 16 | 0-3 |
| f78r | 15 (15) | 10 | 4-5 |
| f78v | 9 (9) | 1 | 1 |
| f79r | 7 (6) | 8 | 0-6 |
| f79v | 4 (4) | 10 | 0-5 |
| f80r | 16 (7) | 5 | 0-3 |
| f80v | 12 (10) | 7 | 0-3 |
| f81r | 13 (13) | 1 | 0-1 |
| f81v | 16 (16) | 3 | 1 |
| f82r | 15 (15) | 12 | 0-1 |
| f82v | 8 (8) | 21 | 0-1 |
| f83r | 5 (5) | 14 | 0 |
| f83v | 4 (4) | 15 | 0-1 |
| f84r | 33 (33) | 10 | 1-3 |
| f84v | 16 (16) | 3 | 1-2 |

**Blind second reader** (fresh session, not shown pass 1) on the seeded 4 pages (seed 6601: f77r, f79v, f80v, f82v), `results66/agreement.json`:

| page | water nodes matched (of pass 1 / of pass 2) | joined-pair F1 | direction agreement (pairs) | figures compared | hop Spearman |
|---|---|---|---|---|---|
| f77r | 5 of 5 / 5 of 6 | 0.92 | 0.91 (11) | 4 | -0.27 |
| f79v | 5 of 6 / 5 of 7 | 0.95 | 0.89 (9) | 4 | 0.78 |
| f80v | 5 of 5 / 5 of 7 | 1.00 | 0.83 (6) | 10 | 0.99 |
| f82v | 7 of 8 / 7 of 7 | 0.96 | 0.75 (12) | 7 | 1.00 |
| **pooled** | | | **0.84** | 25 | **0.68** |

Both gates pass (0.68 >= 0.6, 0.84 >= 0.7), so flow results are claimable. f77r is the weak page (its long top pipe is nearly level, so most of its edges are undirected in one pass or the other).

## 2. Per-figure measures

- Colour: 204 of 232 figures have >= 150 water pixels in their window (box + 25%). Pooled within-page SDs: hue 25.5 degrees, darkness 3.4, chroma 1.8 (Lab units).
- Items (blind tiles, pass 1, 232 tiles): headwear crown/band 107, none 105, scarf 11, cap 5, unclear 4; held cup 10, rod 6, ring 6, plant 4, cross 1, other 5; hands unclear on 60. Items per figure: 0 (87), 1 (123), 2 (16), 3 (2), missing 4.
- Second tagger on the seeded 20% (46 tiles), `results66/kappa.json`: headwear kappa 0.56 (full) and 0.56 (binary), both *moderate*; items Spearman 0.55; any-held kappa 1.0 but on only 7 tiles where both passes saw the hands. Headwear presence agrees with data56 worn-item links on 147 of 228 figures (64%).

## 3. Tests (within-page permutation 10,000, seed 6604; Holm over 14)

Stat = figure-weighted mean of per-page Spearman (F, H), partial correlation of ranks given height (P, Freedman-Lane null), mean-rank difference headwear minus none (W). "p" is one-sided in the preregistered "worse downstream" direction; "p opposite" is exploratory.

| test | outcome vs predictor | pages / figures | stat | p | Holm | p opposite (expl.) | 30-seed shuffle z |
|---|---|---|---|---|---|---|---|
| F1 | hue vs hops (pred. greener) | 13 / 162 | +0.361 | 1.000 | 1 | 0.0001 | +4.9 |
| F2 | darkness vs hops (pred. darker) | 13 / 162 | -0.313 | 1.000 | 1 | 0.0001 | -4.2 |
| F3 | chroma vs hops (pred. duller) | 13 / 162 | -0.418 | 0.0001 | **0.0014** | 1.0 | -5.2 |
| F4 | items vs hops (pred. fewer) | 15 / 178 | -0.134 | 0.045 | 0.49 | 0.96 | -1.6 |
| H1 | hue vs height | 16 / 196 | +0.213 | 0.997 | 1 | 0.003 | +2.4 |
| H2 | darkness vs height | 16 / 196 | -0.245 | 1.000 | 1 | 0.0006 | -4.1 |
| H3 | chroma vs height | 16 / 196 | -0.443 | 0.0001 | **0.0014** | 1.0 | -6.5 |
| H4 | items vs height | 18 / 223 | -0.181 | 0.005 | 0.061 | 0.995 | -2.8 |
| P1 | hue vs hops given height | 12 / 149 | +0.238 | 0.994 | 1 | 0.006 | +3.3 |
| P2 | darkness vs hops given height | 12 / 149 | -0.232 | 0.996 | 1 | 0.005 | -3.3 |
| P3 | chroma vs hops given height | 12 / 149 | -0.064 | 0.25 | 1 | 0.75 | -0.6 |
| P4 | items vs hops given height | 14 / 165 | -0.007 | 0.49 | 1 | 0.51 | -0.2 |
| W1 | hue, headwear vs none (pred. bluer) | 16 / 192 | +0.020 | 0.34 | 1 | 0.66 | +0.5 |
| W2 | darkness, headwear vs none (pred. lighter) | 16 / 192 | -0.041 | 0.19 | 1 | 0.81 | -0.8 |

Height grows downward, so "+" for hue vs height means lower figures sit in bluer water. Raw mean hue by hop: 0 hops 203 degrees, 1: 175, 2: 182, 3: 225, 4: 168, 5: 158; the within-page trend is not visible in these pooled raw means because pages differ in palette (f75v and f84r, where lower pools are bluer, carry much of it).

**Secondary (not in the family):** data56 + the project owner item count vs hops -0.18 (p 0.014), vs height -0.14 (p 0.029); blue share vs hops +0.23 (opposite-direction p 0.003), vs height +0.11; scarf vs none: hue +0.16 (p 0.11), darkness -0.10 (p 0.21), 48 figures; crown/band vs none: hue -0.01 (p 0.57), darkness -0.05 (p 0.14); items in water vs not in water +0.03 (p 0.62, 6 pages). Fixed page effects OLS (199 figures, 19 pages): hue +4.2 degrees per hop (se 3.3); darkness -1.08 per hop (se 0.41); chroma -0.31 per hop (se 0.22) with height -2.19 (se 0.78); items -0.008 per hop (se 0.073) with height -0.44 (se 0.27).

## 4. Controls (`results66/controls.json`)

| control | result | preregistered requirement | status |
|---|---|---|---|
| planted "worse downstream" colour gradient (hops), detection F1 / F2 / F3 | 19% / 55% / 100% | >= 80% | F1, F2 fail; F3 passes |
| planted gradient (height), H1 / H2 / H3 | 95% / 59% / 100% | >= 80% | H2 fails |
| same plant with A = 0 (real data plus noise), "false positive" F3 / H3 | 100% / 100% (all others 0%) | <= 10% | fails as worded; see below |
| shuffled positions within page (negative), all 14 tests | 0-10% (max P3 10%, H2 9%) | <= 10% | pass |
| fading control (a): height-only colour plant, P1 / P2 / P3 pass rate | 1% / 0% / 39% | <= 10% | P3 fails |
| fading control (a): height-only items plant, P4 pass rate | 19% | <= 10% | fails |
| fading control (b): flow-only plant (hops residual on height), P1 / P2 / P3 / P4 power | 74% / 40% / 99% / 94.5% | reported | |
| items planted (hops / height), F4 / H4 | 97% / 99.5% (P4 63%) | >= 80% | pass |
| items simulated with no gradient, F4 / H4 / P4 | 4.5% / 5.5% / 5% | <= 10% | pass |
| full render check (5 runs, RGB recoloured + full classify) vs pixel shortcut, Spearman | hue 0.93-0.95, darkness 0.92-0.95, chroma 0.93-0.94 | >= 0.9 | pass |
| exploratory: reverse plant (bluer/lighter downstream), F1 / F2 / P1 / P2 | 100% / 100% / 100% / 100% | not preregistered | |

Reading the controls:
- The planted colour runs are built on the real pages, so they carry the real gradient. Where the real data run opposite to the plant (hue, darkness), a planted "worse downstream" gradient of 1 within-page SD with t = 0.5 z + noise cannot overturn it, hence 19% / 55%. Under the preregistered rule F1, F2 and H2 are **uninformative for the predicted direction**. The reverse plant shows the measurement itself is sensitive (100%).
- For the same reason the A = 0 runs are not a null: they reproduce the observed data, so their 100% "false positive" rate for chroma restates the real F3/H3 effect. This was a design error in the preregistration; the shuffled-positions control is the proper false-positive check and passes for all 14 tests.
- P3 and P4 partly pick up a pure height gradient (39% and 19% > 10%), so a P3 or P4 pass would not have been accepted as "flow beyond height". Neither passes; P1 and P2 (1%, 0%) are clean.

**Page-wide fading descriptive** (`results66/page_profiles.json`, all water pixels on the page, 16 pages with water in both the top and bottom thirds): bottom third duller than top third on 13 of 16 (median chroma -1.8), darker on only 5 of 16 (median darkness -1.9, i.e. lighter), bluer on only 4 of 16 (median hue -32 degrees; page tops often hold blue canopies and sources). So dullness falls with height on almost every page regardless of the network, while the figure-level "bluer downstream" is specific to the pools the figures sit in.

## 5. What this means for the project owner's reading

- [project hypothesis, see Research Questions in the ledger]: as colour, no. The pools further down the pipes, and lower on the page, are bluer and lighter, not greener or darker. They are duller (less saturated), but the dullness follows height on the leaf, not the pipe network, which is what fading or thinner paint toward the foot of a leaf would produce.
- [project hypothesis, see Research Questions in the ledger]: a weak trend that lower figures carry fewer items (uncorrected p 0.005, Holm 0.061; also in the independent data56 count); it does not follow the flow once height is accounted for and does not pass the family correction.
- [project hypothesis, see Research Questions in the ledger]: figures with headwear do not sit in bluer or lighter water (W1, W2 null); headscarves proper are few (11 pass-1 tags; 48 figures in the scarf-vs-none comparison) and show a non-significant bluer tendency.

## Limits

- Readers and taggers are agent sessions, not experts; one pass-1 reader per page group, one blind reader on 4 pages (25 figures compared); f77r disagreed (hop Spearman -0.27).
- 47% of edges are directed by gravity, so hops and height are partly the same variable by construction; only P separates them, and P3/P4 leak height (fading control).
- Copper green (verdigris) darkens and browns with age; blue may have faded or flaked; ink outlines and the figures' bodies sit inside every window. Colour is what survives on the scan. Darkness and dullness are not read as "worse water".
- Many figures share a hop value (the lower pool of f75v holds 19 figures); several pages have one pool and enter only through height.
- Items are a few strokes per figure; 60 of 232 figures have hands not visible; headwear kappa is only moderate (0.56) and any-held agreement rests on 7 tiles.
- Page images include facing-leaf strips (readers were told to ignore them). The classifier's 60 px page-mask erosion removes water near the leaf edge (e.g. the left part of f84r's lower pool).
- Painter's habit (painting top to bottom, reloading the brush, a different hand for lower pools) and the manuscript's colour programme (blue lower pools on f75v and f84r) fit these results as well as any reading; this test does not separate them.

## Deviations (2026-11-21)

1. A debugging dry run of `664_tests.py` (placeholder item tags, reduced permutation counts) was made before the final run, so the colour statistics had been seen before the final run. No preregistered rule was changed. Added after the dry run, and labelled exploratory: the opposite-direction p per test (`p_opposite_exploratory`) and the reverse-direction planted control.
2. Items: a figure whose hands are unclear but whose headwear is readable counts its held objects as 0 (items missing only if both are unclear, 4 figures). The preregistration did not state this case.
3. Hops: under the preregistered root rule, a node whose only edges are undirected counts as a root (hop 0) even if it is also reachable from a source (e.g. f78r junctions N3/N4). Kept as written; on the pages checked it affects junctions, not the pools the figures sit in.
4. Blind agreement on "joined pairs": two matched nodes count as joined if a path links them through unmatched nodes only (readers split pipes into different junction/outlet chains); direction is compared on those paths.
5. The colour plant shifts only pixels already classed as water (green/blue); a shifted pixel can then leave the water class by the classifier's thresholds. Overlapping windows are measured independently in the shortcut; the full render applies them in sequence.
