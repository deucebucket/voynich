> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 69 preregistration: bath figures as separate groups, not stages of a flow (issues #125, #36, #173)

Written and merged before any group-level statistic is computed, before any text block or label is located on a bath page, and before the blind group reader runs. No meaning is assigned to any figure, group, pool, item, colour, label or word. "Holds" means only that a number differs from the stated nulls and passes the stated controls.

Disclosure: the author has read round 66 (`scripts66/REPORT66_BATH_FLOW.md`, its per-figure table `results66/figures.json` and its test results), so the per-figure attributes and their pooled flow/height trends are known. Only the number of figures per pool/vessel per page has been counted for this round (to check that groups exist); no attribute has been tabulated by group, and no text position on the bath pages has been looked at.

## Owner's words (verbatim)

the project owner: [project hypothesis, see Research Questions in the ledger]

(Round 66 quoted, issue #125) the project owner: [project hypothesis, see Research Questions in the ledger]

Round 66 treated each bath page as one connected flow system (direction partly by gravity, 47% of edges), so "downstream" was partly page height. The alternative tested here (the project owner's): each pool, tub or cluster is a separate GROUP of women, a separate entry the writer describes, not a stage of a flow.

## Material

- Figures: `results66/figures.json` (232 figures on f75r-f84v, boxes, body centres, round-66 pass-1 node, hops, height, water hue/darkness/chroma, blind tile tags for headwear, held and worn items). Networks `data66/network_<page>.json`; blind networks `data66/network_blind_<page>.json`.
- Objects `data56/objects/index.json` (bath section) and round-67 blind tags `data67/tags_pass1.txt` + `data67/tile_key.json` (pelvis visible, breasts drawn), secondary attributes only.
- Text: corpus 10b (`data10/corpora10b.json`, `voynich_all`, `scripts10/lib10.py`), its paragraph ids (`par`), line ids (`ln`) and label loci (`lt == "label"`). All 19 pages are Hand 2 in corpus 10b, so a partial on scribe is impossible; the partial is on page identity and folio distance instead.
- Text positions: round-17/22 line boxes (`results22/work/voynich_manifest.json` mapped with `tools/workshop_sync/boxes.py`) exist for only 3 bath pages (f79r, f80v, f81r). Every paragraph and label on the 19 pages is therefore located by eye (section 3), and the three boxed pages are used to check the by-eye boxes.
- Images: `library/manuscripts/voynich/source/*-<page>.jpg`, gridded views `var/round66/grid/` (round 66). Coordinates normalised to the full image.

## 1. Groups (rule fixed now)

**Rule.** A group is the set of figures whose round-66 pass-1 `node` is the same `pool` or `vessel` (figures sharing one pool, tub or vessel). Figures whose node is `none` or an `outlet` (17 figures, not inside any enclosure) are not in any group and are left out of every group test. A vessel holding one figure is a group of size 1. A page enters a between-group test only if it has at least 2 groups and at least 3 grouped figures with the attribute present. No group is split or merged by hand.

**Blind second reader (20%).** A fresh agent session, not shown the networks, the hypothesis or any attribute, gets 4 pages drawn with seed 6901 from the pages with at least 2 groups. Each page is shown with the pass-1 figure boxes drawn and numbered (nothing else marked). Instruction: "put the numbered figures into groups: figures that share one pool, tub, vessel, basin or other drawn enclosure form one group; a figure in no enclosure is its own group marked `out`". Agreement on the figures that pass 1 puts in a group: adjusted Rand index (ARI) per page and figure-weighted mean ARI. **If the mean ARI is below 0.6, the group definition is called unreliable and no group result is claimed**, whatever its p. Also reported (no gate): the groups implied by round 66's blind networks on its 4 blind pages (each pass-1 figure put in the pass-2 pool/vessel containing her body centre), ARI.

## 2. Within-group coherence (tests C)

**Attributes (per figure).** A1 headwear present (crown, scarf or cap vs none; `unclear` missing). A2 headwear type (none / crown / scarf / cap, categorical). A3 holds anything (held list non-empty; `unclear` missing). A4 items count (round 66 `items`). A5 water hue, A6 water darkness, A7 water chroma (round 66; missing below 150 water pixels). A8 figure size = sqrt(box area) divided by the page median of that. A9 posture proxy = log(box height / box width) (no posture tag exists; tall boxes are upright figures, wide boxes reclining or bending ones).

Colour (A5-A7) is measured in windows around each figure that overlap the same painted water when figures share a pool, so colour coherence within a pool is expected from the measurement and the painting alone. It is reported, but the verdict on the project owner's model rests on the drawn attributes A1-A4, A8, A9.

**Statistic.** Pooled within-page eta squared: sum over entering pages of the between-group sum of squares divided by the sum over the same pages of the total (within-page) sum of squares, computed on the figures with the attribute present. For A2 the sums of squares are summed over the four one-hot columns. **Null:** group labels permuted among the grouped figures of each page (group sizes fixed), 10,000 draws, seed 6904; one-sided upper p. Also reported: per-page eta squared, ICC(1), and the 30-seed own-shuffle summary (mean, sd, z, ratio).

**Secondary (not in the family).** Coherence beyond spatial closeness: on figure pairs within a page, partial Spearman between attribute distance |a_i - a_j| and "same group" (0/1) given the distance between body centres, same permutation null. data56 headwear link (`d56_headwear`) and data67 pelvis-visible / breasts-drawn as extra attributes. Per-group attribute tables.

## 3. Text next to groups (tests T, L, M)

**Locating text (by eye).** Fresh agent sessions (not told the hypothesis, not shown groups or attributes) receive for each page the list of its paragraphs (paragraph id, number of lines, first and last words of each line) and its label loci (line id, locus code, words) from corpus 10b, and the gridded views. They write `data69/textpos_<page>.json`: one or more boxes per paragraph (a paragraph that wraps around a drawing gets one box per piece, each with its line range) and one box per label (or `found: false`). They do not see figure boxes or networks. **Check:** on f79r, f80v and f81r, each by-eye paragraph box (union of its pieces) is compared with the union of the round-17 line boxes of the same lines: IoU. **If the median IoU is below 0.5, text positions are called unreliable and T, L and M are not claimed.** Labels marked not found are dropped and counted.

**Assignment ("next to a group").** Distance from a text box to a group = the smallest gap between the text box and any of the group's figure boxes (0 if they overlap). A paragraph is next to its nearest group if that gap is at most 0.10 (normalised units), else unassigned. A label is next to the group of its nearest figure box if that gap is at most 0.06, else unassigned. Ties go to the group whose figure-box centre is closest to the text box centre.

**T1, paragraphs.** Pairs of assigned paragraphs on the same page; similarity = cosine of word-type count vectors (corpus 10b words). Statistic = mean similarity of same-group pairs minus mean similarity of different-group pairs, pooled over pairs from pages that have both kinds (predicted negative if groups carry different text: different-group pairs less similar). Equivalently: is text next to different groups more distinct than random block pairs of the same page. Null: paragraph-to-group labels permuted among the assigned paragraphs of each page, 10,000, seed 6905; one-sided (same > different). Secondary: glyph-trigram cosine; the same with each pair similarity first residualised on |paragraph order difference| within page (writing order).

**L1, labels.** Pairs of assigned labels on the same page; similarity = Dice coefficient of glyph bigrams (lib10 `tokenize` units with word-boundary marks). Statistic = mean same-group minus mean different-group similarity; null: label-to-group labels permuted within page, 10,000, seed 6906; one-sided (same > different). Secondary: share of same-group vs different-group pairs with an identical word, and with a shared first or last glyph unit.

**M1, cross-page Mantel.** Groups with at least 2 figures and at least 10 assigned word tokens (labels plus paragraphs). Attribute profile = group means of A1, A3, A4, A8, A9, each z-scored over all grouped figures; attribute distance = Euclidean over the attributes present in both groups. Text profile = relative frequencies of glyph trigrams (boundary-marked) in the group's text; text distance = 1 - cosine. Pairs of groups on different pages only. Statistic = partial Spearman between attribute distance and text distance given |folio index difference| (position in the 19-page sequence). Null: text profiles permuted among groups (all Hand 2, so no stratum), 10,000, seed 6907; one-sided positive. Secondary: colour attributes added; plain Spearman.

## 4. Group-as-entry vs flow-sequence (tests G and model comparison)

Hops are a property of the pool, so every figure of a group has the same hops: a group-intercept model contains any flow model as a special case. The comparison is therefore (a) out of sample and (b) on what is left after flow and height.

**Models** (all with page intercepts; figures in groups with hops, height and the attribute present; attributes A1, A3-A9):
M_page (page mean); M_height (+ linear height); M_flow (+ linear hops); M_flowheight (+ hops + height); M_group (group intercepts); M_knn (mean of the 3 nearest other figures on the page by body centre, any group).
**Metric:** leave-one-figure-out R² within page: 1 - sum (y - yhat_LOO)² / sum (y - page mean of the others)². Group LOO prediction = mean of the other members of her group (a figure alone in her group gets the page mean of the others); linear models are refit without the figure (slopes pooled over pages, page intercepts). Page-bootstrap (2,000 resamples of pages, seed 6908) 95% intervals for R²(group) - R²(flowheight), R²(group) - R²(height), R²(group) - R²(knn).
**G1-G8 (group beyond flow and height), A1, A3-A9.** Residualise the attribute on page intercepts + hops + height (OLS); statistic = pooled within-page eta squared of the residuals by group. Null (Freedman-Lane): residuals permuted among the grouped figures of each page and added back to the fit, refit, recompute; 10,000, seed 6909; one-sided upper.
Also reported: the share of the in-sample between-group (within-page) variance captured by hops + height (R² of the flowheight fit divided by the group-model R²).

**Decision per attribute:** "group-as-entry" if C passes Holm, G passes Holm and the bootstrap interval of R²(group) - R²(flowheight) lies above 0; "flow-sequence" if R²(flowheight) - R²(group) has its interval above 0 and G does not pass; otherwise "undecided". The overall verdict counts the drawn attributes (A1, A3, A4, A8, A9) in each class.

## 5. Family and multiplicity

C1-C9, G1-G8, T1, L1, M1 = 20 tests, Holm at 0.05. A test whose positive control (section 6) detects below 80% is reported as uninformative, not as a negative; a test whose negative control exceeds 10% is reported as miscalibrated.

## 6. Controls

Natural-text controls (Bede, Dante, encrypted Latin, Timm, shuffled Voynich) do not apply to drawing measures and to a page-internal text comparison; the own-shuffle nulls are the within-page permutations, with 30-seed summaries for every family statistic.

- **Positive, coherence (simulated groups with distinct attribute sets).** On the real pages and real groups, attributes are replaced by simulated ones: continuous y = 0.6 u_g + 0.8 e (u_g one draw per group, e per figure, standard normal; within-page ICC about 0.36); binary = y above the quantile giving the observed rate; A2 = each group's category probabilities drawn from Dirichlet(1,1,1,1) and mixed half and half with the page's observed category shares. Missingness pattern kept. 200 runs, 2,000 null draws each: detection at p < 0.05 in at least 80% of runs, per attribute.
- **Negative, coherence (shuffled membership).** Real attributes; group labels randomly reassigned within page (sizes fixed) and used as the "observed" groups. 200 runs, 2,000 draws: false positives at most 10%.
- **Model discrimination.** (a) Entry data: simulated as in the coherence control, independent of hops and height: G detection at least 80% and R²(group) > R²(flowheight) in at least 80% of runs. (b) Flow data: y = 0.6 z + 0.8 e, z = hops standardised within page, no other group effect: G false positives at most 10% and R²(flowheight) >= R²(group) in at least 80% of runs. (c) Height data (z = height): G false positives at most 10%. 200 runs each, 2,000 draws.
- **Positive, text (simulated distinct adjacent vocabulary).** On the real assigned paragraphs, each page's word types are split at random among its groups; in each paragraph every token is replaced with probability 0.3 by a token drawn from its group's share. Labels: each assigned label is replaced with probability 0.5 by a word drawn from its group's share of all bath label words (split at random among the page's groups). M1: groups are clustered into 3 clusters by k-means on their attribute profiles; each cluster gets its own random 30 words from the bath vocabulary, and 30% of each group's tokens are replaced by words from its cluster's list. 200 runs, 2,000 draws each: detection at least 80%.
- **Negative, text.** Paragraph and label assignments shuffled within page (and text profiles shuffled among groups for M1) as the "observed": false positives at most 10%.

## 7. Outputs

Scripts `scripts69/690_group_sheets.py` (blind group overlays, text lists for the readers), `691_groups.py` (groups, blind agreement), `692_textpos.py` (validate text boxes, round-17 check, assignment), `693_tests.py` (C, G, model comparison, T, L, M, controls), `694_figure.py` (`results69/groups.png`), shared `lib69.py`. Data `data69/` (reader briefs, `groups_blind_<page>.json`, `textpos_<page>.json`). Results `results69/` (`groups.json`, `agreement.json`, `textpos_check.json`, `assign.json`, `tests.json`, `models.json`, `controls.json`). Report `scripts69/REPORT69_BATH_GROUPS.md`, verdict first, the project owner's words verbatim, controls, tables, limits, no meanings.

## Limits stated in advance

- Readers are agent sessions, not experts. Groups rest on round 66's pass-1 pools; the blind check covers 4 pages.
- Figures sharing a pool were drawn side by side, probably at one sitting, by one painter; coherence within groups can come from that alone (drawing habit, brush, pigment batch) and cannot by itself show that a group is a separate entry. The spatial-closeness partial and the kNN model only partly separate "same group" from "drawn next to each other".
- Many groups are single figures in vessels; big pools hold up to 19 figures. Two pages (f78v, f81v) have one group and enter no between-group test.
- Hops are constant within a group, so flow can only explain between-group differences; height can also explain within-group differences.
- Text positions are by eye; a paragraph's nearest group is often only the group under or beside it on the page, and bath paragraphs run across the page. Labels are short (often one word), so label similarity rests on a few glyphs.
- Only Hand 2 writes these pages (corpus 10b), so scribe cannot be partialled out; folio distance stands in.
- Items are a few strokes per figure; headwear kappa in round 66 was only moderate (0.56); hands were not visible on 60 figures.
