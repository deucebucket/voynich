> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 69: bath figures as separate groups, not stages of a flow (issues #125, #36, #173)

Preregistration: `scripts69/PREREG69_BATH_GROUPS.md` (merged before any group statistic, text location or blind reading, PR #286). Scripts `scripts69/690_group_sheets.py` to `695_lackfit_exploratory.py` (`lib69.py` shared). Data `data69/` (reader briefs, blind group partitions, text lists, text boxes). Results `results69/` (`groups.json`, `agreement.json`, `textpos_check.json`, `assign.json`, `tests.json`, `controls.json`, `lackfit_exploratory.json`, `log_693_*.txt`, `groups.png`).

## Verdict

**The pools are real units of the drawing. Nothing shows that they are separate written entries.** the project owner's model is partly supported on the drawing side and untested on the text side.

- **Groups are well defined.** There are 70 groups (26 pools, 44 single-figure vessels) holding 215 of the 232 figures. A blind reader on 4 seeded pages agrees with them: figure-weighted ARI 0.90, gate 0.6. Round 66's blind networks give ARI 1.0, 1.0, 0.46 and 1.0 on their 4 pages.
- **Within-group coherence is mixed.** Posture (box shape) clusters by pool more than within-page shuffles allow (C9: eta² 0.61 vs null 0.43, Holm p 0.0045). It also clusters beyond plain closeness on the page (spatial partial p 0.0005). Water colour clusters very strongly (C5-C7, Holm <= 0.003), but this is expected from the measurement, because figures in one pool share the same painted water. The attributes the project owner's reading turns on do not cluster by group under the preregistered test:
  - headwear: C1 p 0.60, C2 p 0.37;
  - items: C4 p 0.12;
  - size: C8 p 0.14;
  - held objects: weak, C3 p 0.028, Holm 0.31, and its positive control reaches only 40%.
- **Group vs flow.**
  - Hops plus height capture only 1-19% of the between-group variance (in sample). Most of what differs between pools is not ordered along the flow.
  - Out of sample, the group model beats flow plus height only for water hue: leave-one-out R² 0.38 vs -0.07, page-bootstrap interval of the difference 0.10 to 0.72. For every drawn attribute the interval includes 0.
  - The "3 nearest figures on the page" model does as well as group membership or better (hue 0.45, posture 0.14 vs group 0.09). Closeness on the page explains as much as pool membership.
  - The preregistered decision gives "group-as-entry" for hue only, "flow-sequence" for none, and "undecided" for all five drawn attributes.
  - The preregistered "group beyond flow and height" permutation test (G) is miscalibrated: on simulated pure-flow data it rejects 11.5-41% of the time for 7 of 8 attributes. An exploratory nested F test with a hops and height slope per page is calibrated (2-8% false positives). It finds group structure beyond flow and height for held objects, items, size, posture and colour, but not for headwear (p 0.14). Part of this is pool vs single vessel.
- **Text next to groups.** No sign that text beside one group differs from text beside another on the same page. Paragraphs: T1 -0.022, p 0.67. Labels: L1 -0.011, p 0.24. Groups with similar figures on different pages do not have similar adjacent text: M1 partial Spearman -0.014, p 0.50. These tests are underpowered, though: the planted "distinct vocabulary per group" controls reach only 62% (T1), 3.5% (L1) and 0% (M1), below the 80% bar. By the preregistered rule T1, L1 and M1 are **uninformative**, not negatives.
- No meaning is assigned to any figure, group, pool, item, colour, label or word.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

> (round 66, issue #125) [project hypothesis, see Research Questions in the ledger]

## 1. Groups

Rule (preregistered): figures sharing one round-66 pass-1 pool or vessel node form a group. The 17 figures in no enclosure (node `none` or an outlet) are left out. Group sizes: 49 groups of 1, then groups of 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 16 and 19. 17 pages have at least 2 groups; f78v and f81v have one pool each.

Blind reader (fresh agent, page shown only with numbered figure boxes, seed 6901: f79v, f80r, f81r, f83v), `results69/agreement.json`:

| page | figures in groups | pass-1 sizes | blind sizes | ARI |
|---|---|---|---|---|
| f79v | 4 | 1,1,1,1 | 1,1,1,1 | 1.00 |
| f80r | 7 | 3,1,1,1,1 | 4,1,1,1 | 0.59 |
| f81r | 13 | 7,6 | 7,6 | 1.00 |
| f83v | 4 | 1,1,1,1 | 1,1,1,1 | 1.00 |
| **figure-weighted** | 28 | | | **0.90** (gate 0.6: pass) |

On f80r the blind reader put a figure that pass 1 placed in a separate small basin into the lower pool. Round-66 blind networks, with each figure placed by her body centre: f77r 1.0, f79v 1.0, f80v 0.46, f82v 1.0.

## 2. Within-group coherence (C; within-page group-label permutation, 10,000, seed 6904)

Eta² is pooled over pages: between-group sum of squares divided by within-page total. With many single-figure groups the null eta² is high, so read the statistic against the null mean.

| test | attribute | pages / figures | eta² | null mean | p | Holm | ICC(1) | 30-seed z | planted detect | shuffled FP |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 | headwear present | 17 / 186 | 0.291 | 0.300 | 0.60 | 1 | -0.10 | -0.2 | 85% | 3.5% |
| C2 | headwear type | 17 / 186 | 0.313 | 0.308 | 0.37 | 1 | | 0.4 | **40%** | 4% |
| C3 | holds something | 17 / 137 | 0.760 | 0.660 | 0.028 | 0.31 | 0.47 | 2.3 | **40.5%** | 4.5% |
| C4 | items count | 17 / 186 | 0.473 | 0.429 | 0.12 | 1 | 0.17 | 1.0 | 84.5% | 5.5% |
| C5 | water hue | 15 / 169 | 0.946 | 0.427 | 0.0001 | **0.002** | 0.92 | 13.3 | 97.5% | 5.5% |
| C6 | water darkness | 15 / 169 | 0.831 | 0.531 | 0.0001 | **0.002** | 0.75 | 6.0 | 94.5% | 3.5% |
| C7 | water chroma | 15 / 169 | 0.797 | 0.611 | 0.0002 | **0.003** | 0.69 | 2.7 | 93.5% | 4.5% |
| C8 | figure size | 17 / 190 | 0.561 | 0.515 | 0.14 | 1 | 0.34 | 0.5 | 95% | 7% |
| C9 | posture (log box h/w) | 17 / 190 | 0.609 | 0.430 | 0.0003 | **0.0045** | 0.40 | 3.2 | 90.5% | 6.5% |

C2 and C3 are uninformative as negatives, because their planted control is below 80%. All shuffled-membership false-positive rates are 7% or less.

**Secondary: same group beyond closeness on the page.** This is a pair-level partial Spearman of attribute similarity against "same group", given the distance between body centres (2,000 permutations). Hue +0.21 (p 0.0005), darkness +0.30 (0.0005), chroma +0.15 (0.003), size +0.08 (0.003), posture +0.10 (0.0005); headwear -0.03 (1.0), holds +0.09 (0.79), items -0.04 (1.0). Within a page, posture, size and colour go with the pool beyond distance; headwear and items do not.

## 3. Group-as-entry vs flow-sequence

Leave-one-figure-out R² within page (`results69/tests.json` -> `figs.models`). Every model has page intercepts. "group" is the mean of the other members of her group. "knn" is the mean of the 3 nearest other figures on the page. "share" is the in-sample R² of hops plus height divided by the group model's in-sample R².

| attribute | group | knn | flow+height | flow | height | group - flow+height, 95% | share | G p (Holm) | G flow-data FP | lack-of-fit F p, page slopes (expl.) |
|---|---|---|---|---|---|---|---|---|---|---|
| headwear | -0.088 | -0.179 | -0.015 | -0.003 | -0.006 | -0.175 to 0.002 | 0.03 | 0.55 (1) | 18.5% | 0.14 |
| holds | 0.004 | -0.187 | 0.005 | 0.020 | 0.026 | -0.070 to 0.080 | 0.07 | 0.021 (0.25) | 1% | 3.5e-7 |
| items | -0.050 | -0.147 | -0.002 | 0.000 | 0.017 | -0.111 to 0.016 | 0.06 | 0.13 (1) | 11.5% | 0.0003 |
| hue | 0.379 | 0.452 | -0.070 | -0.047 | -0.026 | **0.099 to 0.715** | 0.01 | 0.0001 (0.002) | 27% | 2e-32 |
| darkness | 0.216 | 0.241 | 0.074 | 0.077 | 0.074 | -0.033 to 0.351 | 0.18 | 0.0001 (0.002) | 25% | 5e-28 |
| chroma | 0.055 | 0.079 | 0.082 | 0.074 | 0.094 | -0.171 to 0.132 | 0.19 | 0.0096 (0.12) | 27% | 9e-17 |
| size | 0.038 | -0.009 | -0.002 | 0.012 | -0.004 | -0.088 to 0.234 | 0.07 | 0.13 (1) | 40.5% | 2e-12 |
| posture | 0.092 | 0.142 | 0.022 | -0.028 | 0.005 | -0.059 to 0.237 | 0.10 | 0.0004 (0.006) | 30% | 1e-8 |

Model-discrimination controls (200 simulated runs each, `results69/controls.json`):

- **Entry data** (group effects independent of flow): G detects 78.5-94% for every attribute except holds (40%). The group model wins out of sample in 67-93% of runs.
- **Flow data** (y = 0.6 x hops standardised within page + noise): flow+height is at least as good as the group model in 91-96% of runs. The decision rule tells the two apart, but G rejects 11.5-41% of these runs (preregistered limit 10%), so **G is miscalibrated** for every attribute except holds.
- **Height data:** G false positives are 1.5-17%.

The cause is a mismatch between the simulation and the test: the simulated slope per hop differs by page, while G removes one pooled slope, so the leftover differences sit at group level. A version with one hops and height slope per page (exploratory, still a permutation test) was no better (17-34%). An exploratory nested-model F test (`695_lackfit_exploratory.py`; full model = group intercepts + per-page height slopes, reduced = page intercepts + per-page hops and height slopes) is calibrated: 2-8% on flow and height data, power 22-59% on entry data. Its p values are in the last column.

Preregistered decision: hue "group-as-entry". Headwear, holds, items, darkness, chroma, size and posture "undecided". No attribute "flow-sequence".

Reading: hops plus height explain 1-19% of the between-pool differences, and the flow model never beats the group model by a clear margin. Pools therefore differ in posture, colour and (exploratory) items and size in ways that are not a gradient along the pipes. The single-flow picture of round 66 does not describe these differences. Out of sample, though, group membership does not beat simple closeness on the page (knn). Headwear, the attribute the project owner's [project hypothesis, see Research Questions in the ledger] reading leans on most, shows no group structure by any test.

## 4. Text next to groups

**Locating the text.** Four fresh agent sessions boxed every paragraph and label on the 19 pages from the corpus-10b lists (`data69/textpos_<page>.json`). They were not shown figures, groups or the hypothesis.

- Check against round-17 line boxes on f79r, f80v and f81r: median paragraph IoU 0.83 over 18 paragraphs (gate 0.5: pass; lowest 0.50, f80v p8).
- 116 of 116 labels were found: 4 high, 107 medium and 5 low confidence. Readers on f77r, f77v, f80r and f82r said that matching individual labels to individual words in a row was partly by position and length.
- Assignment: 83 of 87 paragraphs go to a group (nearest figure box within 0.10) and 84 of 116 labels (nearest figure within 0.06, figure in a group). Most unassigned labels sit by figures in no enclosure (8 of the 10 on f80r).

| test | units | pairs same / different | stat (same - different) | p | Holm | 30-seed z | planted detect | shuffled FP |
|---|---|---|---|---|---|---|---|---|
| T1 paragraphs, word cosine | 83 | 40 / 126 | -0.022 | 0.67 | 1 | -0.5 | **62%** | 6.5% |
| L1 labels, glyph-bigram Dice | 84 | 250 / 249 | -0.011 | 0.24 | 1 | +1.5 | **3.5%** | 4.5% |
| M1 cross-page Mantel (21 groups, 201 pairs), partial on folio distance | | | -0.014 (plain -0.017) | 0.50 | 1 | -0.2 | **0%** | 4.5% |

Secondary results:

- T1 on glyph trigrams: +0.023, p 0.059.
- T1 with pair similarity residualised on paragraph-order distance: -0.027, p 0.89.
- Labels sharing an identical word: 0.6% of same-group pairs vs 0% of different-group pairs.
- Labels sharing a first or last glyph: 57% same-group vs 64% different-group.

All three text tests fail their positive control, so they are uninformative. The planted effects were small: 30% of tokens swapped for a per-group half of the page vocabulary in T1, one random word from a large label pool in L1, and 30 words per attribute cluster in M1. With so few same-group label pairs off f75v, f82r and f84r, a group-specific label vocabulary would have to be strong to show. A check with a strong plant (one shared word per group in 70% of its labels) is detected at p 0.002, so the pipeline works; only the preregistered plant is weak. Scribe could not be partialled out: all 19 pages are Hand 2 in corpus 10b.

**Family (Holm over 20):** C5, C6, C7, C9, G4, G5 and G8 pass. G4, G5 and G8 are miscalibrated on flow data (above). Everything else is above 0.05.

Figure `results69/groups.png`: the 19 pages with figure boxes coloured by group (dotted = in no enclosure), paragraph boxes (dashed) and label boxes (filled) in the colour of the group they are assigned to (grey = unassigned), and a panel of leave-one-out R² per attribute and model.

## 5. What this means for the project owner's reading

- [project hypothesis, see Research Questions in the ledger]: as drawing units, yes. Each pool or vessel holds figures drawn in a similar posture, in water of one colour. The pools differ in ways that hops and page height explain only to 1-19%, so the "everything flows further down" picture of round 66 does not account for the differences between pools. This also matches the independent review of round 66 (#298): with the pool rather than the figure as the unit, round 66's colour trend shrinks from p 0.0001 to p 0.043.
- [project hypothesis, see Research Questions in the ledger] them, i.e. each group a separate entry: not shown. Headwear (crowns, scarves) does not cluster by group. Items and held objects cluster only weakly, or only in the exploratory test. Text beside one group is no more alike than text beside another, and labels inside a group do not share vocabulary. But the text tests could not have detected a modest effect (positive controls 0-62%), so this part is open, not refuted.
- Closeness on the page predicts a figure's posture and colour as well as her pool does. Figures drawn side by side by one painter at one sitting (one brush, one pigment batch, one posture habit) would produce the same coherence, and this test cannot tell that apart from "one entry".

## Limits

- Readers are agent sessions, not experts. Groups rest on round 66's pass-1 pools; the blind group check covers 4 pages (28 figures), 2 of them with only single-figure vessels.
- 49 of 70 groups are single figures in vessels. For the permutation eta² they add no within-group information. For the F test each gets its own intercept, so part of the exploratory group effect is pool vs vessel (size, posture).
- Water colour is measured in windows that overlap the same painted water inside a pool, so colour coherence is partly built in.
- Posture is a box-shape proxy (no posture tag exists); size is box size relative to the page median.
- Text positions are by eye. Label-to-word matching on crowded label rows was partly by order and length. A paragraph's nearest group is often just the pool above or below it, and bath paragraphs run across the page.
- Hops are constant within a group, so flow can only explain between-group differences, and the group model contains every flow model. Only the out-of-sample comparison and the lack-of-fit test separate them.
- All 19 pages are Hand 2: no scribe partial.

## Deviations (2026-11-21)

1. A debugging dry run of `693_tests.py` (reduced permutation and control counts) was made before the final run, so the figure statistics and the text statistics had each been seen once before their final run. No preregistered rule was changed afterwards.
2. Added after the dry run, and labelled exploratory: G with one hops and height slope per page (`G_page_slopes_exploratory`, and its control rates), and the nested-model F test (`695_lackfit_exploratory.py`). Both were added because the preregistered G failed its flow-data negative control.
3. Text controls used 500 null draws per run instead of the preregistered 2,000 (to keep run time; 200 runs each). Figure controls used 2,000.
4. M1 attribute distance is the root mean square over the attributes present in both groups (Euclidean divided by the square root of the count), so groups with a missing attribute stay comparable.
5. Corpus 10b has one paragraph on f84v with no paragraph id (lines 42-51, a short right-margin column). It was kept as its own paragraph, `f84v.unnumbered`.
6. Leave-one-out models and G use pages with at least 3 figures with the attribute present. A label is assigned through its nearest figure among all figures on the page; if that figure is in no enclosure, the label is unassigned.
