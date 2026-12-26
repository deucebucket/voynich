> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 8: The Combination Grid, and the Transcription Question

Two corrections from the project owner drove this round:

> [project hypothesis, see Research Questions in the ledger]

Round 7 stripped the affixes off and weighed what was left. That answered a
question the project owner had not asked. Part A of this round tests the one he did ask:
the affixes stay on, and we measure how they **combine** with cores. Part B
tests his second point: every number in rounds 1–7 inherits the EVA glyph
carving, a human decision about where one glyph ends and the next begins.
If the carving is wrong, the anomalies might be artifacts of the knife, not
properties of the ink. So we re-carve the text three other ways and re-measure
everything.

Scripts: `scripts8/80_grid.py`, `scripts8/81_segmentation.py`.
Results: `results8/grid.json`, `results8/segmentation.json`.

---

## Part A — The Combination Grid

### Method, stated exactly

Decomposition is round 7's own machinery, nothing new invented:

- Inventory: round 7's lenient23 greedy inventory (affix glyph lengths 2–3,
  the first 40 chosen affixes), recomputed with round 7's code and asserted
  identical to `results7/affixes.json` for all three corpora before any grid
  was built. Voynich gets 9 prefixes and 31 suffixes; Latin 6 and 34;
  Italian 5 and 35.
- Each word is decomposed by round 7's strip rule: longest matching
  inventory prefix, then longest matching inventory suffix on the remainder,
  each strip required to leave at least 1 glyph of core.
- The core × suffix matrix is built over tokens that received a suffix;
  the prefix × core matrix over tokens that received a prefix. Latin (Bede)
  and Dante get the identical construction with their own inventories:
  stem × ending, same machinery, same rules.
- Null: suffix labels permuted across suffix-bearing tokens, preserving
  each token's core and both marginals (core token counts and suffix token
  counts), 100 draws, seed 20261118.

Decomposition reach: Voynich assigns a suffix to 61.7% of its 38,765 tokens
and a prefix to 47.5% (14.9% of tokens get neither and sit out the grid);
Latin a suffix to 67.6%, a prefix to 16.7%; Italian a suffix to 43.5%, a
prefix to 14.8%.

### Pre-registered predictions, scored

- **P1** (fill below null in all corpora, so fill alone won't discriminate):
  **CONFIRMED.**
- **P2** (Latin will show above-null paradigm clustering; Voynich will not):
  **FAILED.** Latin does not cluster above its null under this instrument
  (see A4). The prediction was wrong about the control, not just the target.
- **P3** (Latin stems will hold paradigm-sized ending sets, median ~4–8;
  Voynich cores fewer, ~2–3): **FAILED, direction reversed.** Voynich cores
  hold the *widest* ending sets of the three (see A3), with a granularity
  caveat stated there.
- **P4** (Voynich per-core evenness lower than Latin's): **PARTIAL.**
  Direction as predicted (0.724 vs 0.788 median) but a small effect, and
  Voynich's per-core suffix *entropy* is the highest of the three because
  its cores spread across so many endings.

### A1. The grid

| corpus | tokens in grid | cores | suffixes | cells | attested pairs | fill | null fill (mean, 95% band) | obs/null |
|---|---|---|---|---|---|---|---|---|
| Voynich | 23,916 | 3,010 | 31 | 93,310 | 5,446 | **5.84%** | 8.04% [7.98, 8.10] | 0.73 |
| Latin | 26,217 | 7,347 | 34 | 249,798 | 9,545 | **3.82%** | 7.36% [7.32, 7.38] | 0.52 |
| Italian | 16,848 | 3,215 | 35 | 112,525 | 4,920 | **4.37%** | 9.21% [9.16, 9.25] | 0.47 |

In all three corpora the observed fill sits far below the permutation null
(p = 0.0 in 100 draws for every corpus and every statistic in this section):
free recombination with the same marginals predicts combinations the text
does not use. The project owner's shuffled endings are real, but they are not shuffled
freely — roughly a quarter of the combinations chance predicts are missing
from Voynich, about half from Latin and Italian.

### A2. How many endings does one core take?

Cores with ≥ 10 suffix-bearing tokens (Voynich 250 such cores, Latin 426,
Italian 297):

| corpus | distinct suffixes per core: median | mean | max | null median | suffix entropy (bits, median) | evenness (median) |
|---|---|---|---|---|---|---|
| Voynich | **6.5** | 7.17 | 28 of 31 | 10.92 | 1.95 | 0.724 |
| Latin | **2** | 2.90 | 14 of 34 | 12.0 | 0.96 | 0.788 |
| Italian | **3** | 4.03 | 18 of 35 | 14.0 | 1.20 | 0.757 |

Every corpus is far below its own null: which ending a core takes is
strongly dependent on the core, everywhere. But the *shape* of the
dependence differs. Latin's frequent stems mostly hold one or two endings
(215 of 426 hold ≤ 2). Voynich's frequent cores mostly hold six or more
(149 of 250 hold ≥ 6; 48 hold more than 10). Italian sits between.

### A3. The exhibit the project owner asked for: the che- frame and the grid rows

the project owner's named forms, checked against the text: **chedy** is attested (506
tokens), **chey** (352), **cheey** (183), **cheaiin** (4, rare). **chein**
is not attested at all — no word in the book begins chein-; the nearest
attested relatives are chedaiin (39) and cheaiin (4). The frame itself is
exactly as he pictured it. The top remainders after che- in the text:
dy (506), y (352), ey (183), ol (171), or (93), ody (91), o (78), ky (67),
edy (59), ar (51), ckhy (48), s (42), daiin (39), es (37), os (37), dar (34),
al (30), cthy (30), dal (26), eky (24) — one frame, twenty endings among its
twenty commonest words alone.

How the machinery parses the family: chedy = che + core *dy* (no suffix;
the remainder is too short to strip further), cheody = che + *o* + dy,
cheedy = che + *e* + dy, chedaiin = che + *dai* + in. The full grid rows
for the cores that appear behind che- words, and for the commonest cores
overall (suffix sets counted over the whole book):

- core **e** — 1,984 tokens, **24** suffixes: dy 703, ey 660, ol 173, or 75, os 54, eo 50, es 49, ky 43, ed 30, al 28, ar 27, …
- core **ch** — 853 tokens, **28** suffixes: dy 235, ckhy 141, ar 92, ey 86, cthy 82, al 54, or 30, ol 30, …
- core **ee** — 761 tokens, **23** suffixes: dy 531, ey 68, ol 37, or 25, …
- core **o** — 488 tokens, **23** suffixes: dy 240, tchy 46, ckhy 25, ry 23, ly 22, ky 21, ar 20, …
- core **d** — 364 tokens, **19** suffixes: ol 117, or 75, ar 64, al 48, am 15, …
- core **s** — 282 tokens, **13** suffixes: ar 85, ol 67, or 51, al 49, am 13, …
- core **i** — 951 tokens, **8** suffixes, but nearly locked: in 912, ir 28, the rest ≤ 3.
- core **a** — 762 tokens, **11** suffixes: in 533, ly 94, ir 68, ry 46, …
- core **dai** — 111 tokens, **2** suffixes: in 110, ir 1. Effectively a fixed pair.

So the grid has both textures at once: wide roamers (e, ch, ee, o take
twenty-plus endings) and near-locked cores (dai takes -in 110 times out of
111; i takes -in 96% of the time). The endings are a shared stock — dy, ey,
ol, or, in recur across unrelated cores — drawn on with strong per-core
preferences.

### A4. Paradigm clustering: the test that failed its own control

Mean pairwise Jaccard similarity of suffix sets between frequent cores,
conditioned on pairs sharing at least one suffix (the declension signature:
stems that share one ending should share their other endings too):

| corpus | observed | null mean | obs/null |
|---|---|---|---|
| Voynich | 0.289 | 0.406 | 0.71 |
| Latin | 0.306 | 0.315 | 0.97 |
| Italian | 0.229 | 0.318 | 0.72 |

No corpus sits above its null. Latin, where paradigms certainly exist,
lands at 0.97× its null — the instrument cannot see them. Reason, stated
plainly: the permutation null does not preserve per-core set sizes, so null
cores accumulate fat suffix sets (median 11–14 endings) whose overlap is
mechanically large; the statistic mostly re-measures set size. P2 is
therefore recorded as a failed prediction and an underpowered test, not as
evidence against paradigms in Voynich. What survives the confound: Latin's
ending sets overlap about as much as its size-inflated null expects,
Voynich's and Italian's notably less (0.71×, 0.72×). A set-size-preserving
null is the follow-up that could settle the clustering question; it was
not run here.

### A5. Prefixes are the loose side

Prefix × core fill: Voynich 18.7% (9 prefixes × 927 cores, 1,557 attested
pairs), Latin 17.3%, Italian 22.1% — three to five times the suffix-side
fill in every corpus. Beginnings combine broadly everywhere; endings are
where selectivity lives, in all three texts.

### Part A verdicts

1. **The project owner's combination picture is descriptively right.** Frames take
   stacks of endings; endings recur across frames; the parts genuinely
   recombine. chedy / chey / cheey / cheol / cheor is the book's normal
   behavior, not an exception.
2. **The recombination is broad but not free.** Voynich fills 5.84% of its
   core × suffix grid against 8.04% for chance with identical marginals
   (p = 0.0). About a quarter of the predicted combinations never occur.
3. **It is not shaped like Latin inflection.** Under identical machinery,
   Latin stems hold small ending sets (median 2) and Voynich cores hold
   wide ones (median 6.5, max 28 of 31). Caveat that must ride with this:
   Voynich words are shorter, so its stripped cores are shorter and each
   core is a wider bucket than a Latin stem; some of the gap is bucket
   size, not behavior. Even granting that, no Voynich core owns a small
   fixed paradigm of the Latin kind — the pattern is a shared ending stock
   with per-core preferences, running from near-locked (dai→in) to
   wide-open (e, ch).
4. **Paradigm clustering is undecided, not denied.** The test failed on
   its Latin control and is confounded by set size; it convicts nobody.

---

## Part B — Transcription Robustness

### The carving rules, stated exactly

All carvings operate on the raw EVA letter strings. Tokenizer: greedy
longest match, left to right; at each position try the longest unit first
(4, then 3, then 2 letters); anything unmatched is a single-letter glyph.
Word boundaries and token order are never touched — only the carving
*inside* words changes.

- **S0** — the rounds 1–7 carving (the corpora2 glyph lists). Baseline.
  Note what S0 already does: it merges ch, sh, qo and the bench forms
  ckh / cth / tch / pch / fch / dch / sch as single glyphs, but it *splits*
  cph (211 string occurrences) and cfh (73) into single letters — the words
  cphar, cfhaiin, cphoy and their kin are carved c-p-h, c-f-h in every
  round so far.
- **S1** — units {ch, sh, ckh, cph, cth, cfh}. Everything else is single
  letters. Relative to S0 this merges cph/cfh but *splits* qo (5,291
  occurrences) into q+o and splits tch/dch/sch/pch/fch into letter + ch.
  S1 is not a coarsening of S0; it is a different alphabet.
- **S2** — S1 plus {iin, aiin} as single glyphs.
- **S3** — S2 plus {qo, eey} as single glyphs.

Metrics are recomputed with round 7's code paths (glyph H1/H2 from
`scripts/vstats.py`; suffix coverage and positional boundness from
round 7's sections 1 and 4; one-edit adjacency and neighbor diversity as
in round 7's strip script, page breaks respected for diversity).

### Pre-registered predictions, scored

- **P5** (H2 stays far below Latin's 3.485 under every carving):
  **CONFIRMED** — range 2.537 to 2.837.
- **P6** (length-2 suffix coverage falls mechanically under S2/S3, but
  ending concentration survives in combined form): **CONFIRMED.**
- **P7** (boundness ≥ 0.75 under all carvings): **CONFIRMED** — S3 clears
  the bar narrowly at 0.7511.
- **P8** (one-edit adjacency ≥ 5× Latin's ~0.2% under all carvings):
  **CONFIRMED** — 4.33% to 4.83%, i.e. 22–24× Latin. Against Italian's
  2.32% it is roughly 2×.
- **P9** (neighbor diversity exactly invariant): **CONFIRMED EXACTLY** —
  0.9722 in all four carvings, as it mathematically must be (see B3).

### Results

S0 first: it reproduces rounds 1 and 7 exactly on all six target numbers
(H1 3.975, H2 2.622, diversity 0.9722, one-edit 4.54%, length-2 suffix
top-5 coverage 61.41%, boundness 0.7883). The baseline below is the same
instrument that produced every earlier round.

| carving | glyph tokens | glyph inventory | mean word len (glyphs) | H1 | H2 | suffix top-5, L1 | suffix top-5, L2 | suffix top-5, L3 | boundness | one-edit % | neighbor diversity |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S0 (EVA, rounds 1–7) | 166,388 | 35 | 4.292 | 3.975 | 2.622 | 90.24% | 61.41% | 38.87% | 0.7883 | 4.54 | 0.9722 |
| S1 (benches merged, qo split) | 173,458 | 31 | 4.475 | 3.878 | 2.537 | 90.24% | 61.71% | 38.59% | 0.7819 | 4.33 | 0.9722 |
| S2 (+ iin, aiin units) | 160,911 | 33 | 4.151 | 3.891 | 2.707 | 85.61% | 52.35% | 30.39% | 0.7650 | 4.78 | 0.9722 |
| S3 (+ qo, eey units) | 151,744 | 35 | 3.914 | 4.014 | 2.837 | 80.90% | 46.81% | 27.55% | 0.7511 | 4.83 | 0.9722 |

Control anchors under the S0 carving (rounds 1 and 7): Latin H2 3.485,
boundness 0.690, suffix top-5 L1 70.88% / L2 30.91%, one-edit ~0.20%.
Italian boundness 0.557, suffix top-5 L2 17.84%, one-edit 2.32%.

Reading the table:

- **Entropy.** H2 moves within 2.54–2.84 across four genuinely different
  alphabets. The gap to Latin (3.485) is 0.65–0.95 bits in every carving —
  several times larger than the carving-to-carving movement. Merging the
  benches (S1) *lowers* H2 slightly; absorbing iin/aiin/eey into units
  (S2/S3) raises it slightly, because frequent multi-letter chunks become
  single rarer symbols. Neither direction rescues the text.
- **Ending concentration.** As predicted, the length-2 number falls as
  endings get absorbed into units (61.41% → 46.81%): under S2 the suffix
  -in largely disappears into the aiin/iin glyphs, and the mass shows up
  at length 1 instead (top-5 = aiin-inclusive 85.61%). The concentration
  itself does not move: at S3, the most aggressive carving, the top five
  1-glyph endings still cover 80.90% of words (Latin: 70.88%) and the top
  five 2-glyph endings 46.81% (Latin: 30.91%, Italian: 17.84%).
- **Boundness.** 0.788 → 0.751 across carvings, against Latin 0.690 and
  Italian 0.557. The extreme glyphs are extreme in every carving: qo is
  99.4% word-initial in S0 and, as an explicit unit in S3, still 99.4%
  word-initial; y is 86.1% word-final in S0, 84.6% in S3.
- **One-edit adjacency.** 4.33–4.83% in all carvings. Neighboring words
  differing by one glyph-edit stay roughly twenty-two times commoner than
  in Latin no matter how the glyphs are cut.
- **Neighbor diversity.** Identical to four decimal places in all four
  carvings — see B3.

### Part B verdicts

1. **No headline anomaly melts.** Under every proposed re-carving tested,
   Voynich keeps its low conditional entropy, its position-bound glyphs,
   its concentrated endings, and its one-edit neighborhood structure. The
   carvings move the numbers by tenths; the anomalies are gaps of a bit,
   of twenty-fold, of tens of percentage points.
2. **The anomalies live in the ink, not in EVA's knife** — for every
   carving tested. S1 deserves emphasis: it is not a friendlier version
   of S0 but a different alphabet that splits the commonest unit in the
   book (qo) and the whole tch/pch family while merging the benches S0
   split. The anomalies survive being cut *against* the grain as well as
   along it.
3. **One anomaly cannot, even in principle, be a glyph-carving artifact.**
   Neighbor diversity depends only on which word tokens sit next to which
   — word identity and order — and re-carving inside words changes
   neither (every unit sequence still concatenates to the same raw word,
   so word identity is preserved exactly). Its 0.9722 is identical in all
   four carvings by mathematical necessity, verified numerically. If that
   anomaly has a transcription explanation at all, it would have to live
   in the *word* carving — where the transcriber chose to put the spaces —
   which this round did not test and no round has.
4. **Honest limits.** A segmentation nobody has proposed yet is untested
   by definition; this round covers the benches, the iin/aiin complexes,
   qo, and eey — the units the literature and the data actually suggest.
   And glyph carving is only one of the transcription's two human choices:
   the word division itself (ZL's spaces) is the other, and it remains an
   open degree of freedom for every word-level statistic in rounds 1–8.

---

## Round 8 bottom line

the project owner's two corrections both landed, and both changed the picture in his
favor before the numbers pushed back:

- The affixes do shuffle. The combination grid is real, wide, and visible
  in his own example family (chedy 506, chey 352, cheey 183, cheaiin 4;
  chein alone is unattested). But the shuffling is not free recombination
  (fill 5.84% vs 8.04% chance, p = 0.0), and it is not Latin-style
  inflection either (cores hold median 6.5 endings, not a paradigm's 2).
  It is a shared stock of beginnings and endings, drawn on with strong
  per-core preferences that run from near-locked pairs (dai + in, 110 of
  111) to cores that take nearly every ending there is. That is a word-
  building system with habits, not a declension table and not a dice roll.
- And the transcription had to be right first — so we re-carved it three
  other ways, including one that cuts against the standard carving. Every
  anomaly from rounds 1–7 survived every carving, and one of them
  (neighbor diversity) provably cannot be a carving artifact at all. What
  remains unexplained lives in the ink and, possibly, in the spaces
  between the words — the one transcription choice still untested.

No meanings are claimed anywhere in this round. The grid describes how
word parts combine; the carving tests describe what the statistics do not
depend on. Neither says what any word says.
