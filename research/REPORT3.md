> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Voynich Round 3 — The Transposed Reading-Order Test

**Question (the project owner's hypothesis):** [project hypothesis, see Research Questions in the ledger]

The assumed reading order (left-to-right along each line, line by line) may be
wrong. The true order may be column-wise: the first word of every line on a page,
top to bottom, then the second word of every line, and so on. This was worth
testing because round 2 found Voynich words almost never repeat a neighbor
(median neighbor diversity 0.972, at the shuffled ceiling) — exactly the symptom
expected if every adjacency statistic so far was computed in the wrong order.

**Hard rules, same as rounds 1–2:** controls first, identical code path for every
corpus, any metric that behaves the same on the negative controls is flagged as
an artifact, no decipherment claims, no meanings, no translations.

## The decision rule, registered before the numbers

For each corpus, compare the column stream (COL-DOWN) against its own row
stream (ROW). The decisive metrics are the ones that were anomalous in round 2:

- **Neighbor diversity** (median over word types with ≥5 tokens; round 2
  definition). Real languages in ROW order: Dante 0.81, Bede Latin 0.90.
  Voynich in ROW order: 0.972.
- **Repeated-bigram rate** (fraction of adjacent word pairs whose bigram type
  occurs more than once). Higher = more habitual word partnerships.
- **Adjacent one-edit rate** (% of adjacent word pairs differing by one glyph
  edit). Voynich ROW: ~4.5%; Latin ROW: ~0.2%.

Verdict logic:

1. **If the project owner is right about Voynich:** Voynich COL-DOWN moves *toward* the real
   languages' ROW values — diversity falls from 0.972 toward 0.81–0.90,
   repeated-bigram rate rises, one-edit adjacency falls — **while Dante
   COL-DOWN moves *away* from Dante ROW** (the same transform must damage a
   text that really is read in rows).
2. **If the transform damages Voynich the same way it damages Dante,** the
   hypothesis fails.
3. **If it "improves" both,** the improvement is an artifact of the transform
   itself, not evidence.

No directional prediction is registered for glyph H2: round 1 found Voynich H2
(2.62) already *below* Latin (3.48), so H2 cannot arbitrate direction the same
way. It is reported for completeness.

## Method

Streams built per corpus from the round-2 corpora (`data/corpora2.json`), line
structure preserved from the ZL transliteration:

- **ROW** — reading order as published.
- **COL-DOWN** — per block: word 1 of every line top-to-bottom, then word 2 of
  every line, skipping lines too short for that column.
- **COL-UP** — same, lines taken bottom-to-top.
- **ROW-REV** — lines in reverse order within each block, words within a line
  unchanged (cheap permutation control).
- **LINE-SHUFFLE** — lines shuffled within each block, fixed seed (weak
  negative control: it preserves within-line pairs).
- **COL-PARA** (Voynich + generated only) — COL-DOWN with the block = ZL
  paragraph instead of the page.
- **REV-WORD** — each line's word order reversed (the line read right-to-left),
  lines kept top-to-bottom. The testable form of "the page looks backwards."
- **REV-ALL** — the entire token stream reversed end to end.
- **GLYPH-REV** — glyph order reversed inside each word; word and line order
  unchanged. The letter-level form of reading mirrored writing.
- **MIRROR-FULL** — the stream read off a physically mirrored page read
  normally: within each block, lines bottom-to-top, within each line words
  right-to-left, within each word glyphs reversed.

Two of these carry theorems, registered here before their numbers. REV-ALL
reverses every adjacent pair, which swaps each word's left/right neighbor
roles and bijects bigram types, so its word-level metrics *must* equal ROW
exactly; only glyph H2 (which is direction-sensitive) can move. GLYPH-REV is
a bijective relabeling of word types that preserves one-edit distance, so its
word-level metrics must also equal ROW exactly (round 2's substitution cipher
proved the same invariance); again only H2 can testify. The registered test
for both is therefore H2: if Voynich's glyph order ran backwards relative to
its true reading, reversing it would *lower* its H2 toward predictability,
while the same operation *raises* H2 in Dante and Bede, whose direction is
known. MIRROR-FULL composes REV-ALL's permutation with GLYPH-REV's
relabeling, so its word metrics are likewise expected at ROW up to
line-junction pairs; its testimony is also H2 plus any residual.

Blocks: Voynich/generated = page (227); Dante = stanza group (1,855 — the
stanza is Dante's block, so Dante COL-DOWN is inherently the paragraph-scale
variant); Bede = artificial runs of 10 sentences (127), because Bede has no
pages in the data. The round-1 generated fake Voynich *did* have its line
structure saved (Voynich's page/line/paragraph skeleton, copied token-by-token
in round 2), so it is included as a full control.

Adjacency metrics (diversity, bigrams, one-edit) count pairs within blocks
only — the same convention round 2 used for pages. H1/H2 use round 1's method
on the full emitted glyph stream, so ROW reproduces round 1 exactly.

**Sanity gates, all passed:** every stream of a corpus contains an identical
token multiset (asserted in code); H1 is a pure multiset statistic and is
identical across all streams of each corpus, as it must be; within-block pair
counts are identical across streams sharing a block segmentation. ROW values
reproduce rounds 1–2: Voynich diversity 0.972, H2 2.622, one-edit 4.57%;
Latin diversity 0.900, H2 3.485, one-edit 0.20%. (Dante ROW diversity reads
0.807 here vs round 2's 0.811 because round 3 excludes cross-stanza pairs,
which round 2's break-free Italian adjacency included. Immaterial.)

## Results

| Corpus | Stream | H1 | H2 | Neighbor div | Rep-bigram | One-edit % |
|---|---|---|---|---|---|---|
| **Voynich** | ROW | 3.975 | 2.622 | **0.972** | **0.223** | **4.57** |
| | COL-DOWN | 3.975 | 2.688 | 1.000 | 0.193 | 4.29 |
| | COL-UP | 3.975 | 2.686 | 1.000 | 0.192 | 4.35 |
| | COL-PARA | 3.975 | 2.686 | 1.000 | 0.195 | 4.29 |
| | ROW-REV | 3.975 | 2.623 | 0.974 | 0.223 | 4.47 |
| | LINE-SHUFFLE | 3.975 | 2.622 | 0.976 | 0.222 | 4.44 |
| | REV-WORD | 3.975 | 2.685 | 0.974 | 0.223 | 4.47 |
| | REV-ALL | 3.975 | 2.684 | 0.972 | 0.223 | 4.57 |
| | GLYPH-REV | 3.975 | 2.684 | 0.972 | 0.223 | 4.57 |
| | MIRROR-FULL | 3.975 | 2.623 | 0.972 | 0.223 | 4.57 |
| **Dante (Italian)** | ROW | 3.944 | 3.392 | **0.807** | **0.405** | **2.41** |
| | COL-DOWN | 3.944 | 3.426 | 0.964 | 0.292 | 4.35 |
| | COL-UP | 3.944 | 3.427 | 0.980 | 0.288 | 4.33 |
| | ROW-REV | 3.944 | 3.393 | 0.826 | 0.401 | 2.42 |
| | LINE-SHUFFLE | 3.944 | 3.392 | 0.820 | 0.402 | 2.41 |
| | REV-WORD | 3.944 | 3.423 | 0.826 | 0.401 | 2.42 |
| | REV-ALL | 3.944 | 3.425 | 0.807 | 0.405 | 2.41 |
| | GLYPH-REV | 3.944 | 3.425 | 0.807 | 0.405 | 2.41 |
| | MIRROR-FULL | 3.944 | 3.392 | 0.807 | 0.405 | 2.41 |
| **Bede (Latin)** | ROW | 3.948 | 3.485 | **0.900** | **0.202** | **0.20** |
| | COL-DOWN | 3.948 | 3.498 | 1.000 | 0.090 | 0.36 |
| | COL-UP | 3.948 | 3.498 | 1.000 | 0.089 | 0.35 |
| | ROW-REV | 3.948 | 3.485 | 0.900 | 0.201 | 0.19 |
| | LINE-SHUFFLE | 3.948 | 3.485 | 0.900 | 0.201 | 0.19 |
| | REV-WORD | 3.948 | 3.503 | 0.900 | 0.201 | 0.19 |
| | REV-ALL | 3.948 | 3.503 | 0.900 | 0.202 | 0.20 |
| | GLYPH-REV | 3.948 | 3.503 | 0.900 | 0.202 | 0.20 |
| | MIRROR-FULL | 3.948 | 3.485 | 0.900 | 0.202 | 0.20 |
| **Generated fake** | ROW | 3.908 | 3.890 | 1.000 | 0.055 | 6.61 |
| | COL-DOWN | 3.908 | 3.890 | 1.000 | 0.056 | 6.38 |
| | COL-UP | 3.908 | 3.890 | 1.000 | 0.056 | 6.40 |
| | COL-PARA | 3.908 | 3.890 | 1.000 | 0.055 | 6.50 |
| | ROW-REV | 3.908 | 3.890 | 1.000 | 0.056 | 6.61 |
| | LINE-SHUFFLE | 3.908 | 3.890 | 1.000 | 0.055 | 6.44 |
| | REV-WORD | 3.908 | 3.890 | 1.000 | 0.056 | 6.61 |
| | REV-ALL | 3.908 | 3.890 | 1.000 | 0.055 | 6.61 |
| | GLYPH-REV | 3.908 | 3.890 | 1.000 | 0.055 | 6.61 |
| | MIRROR-FULL | 3.908 | 3.890 | 1.000 | 0.055 | 6.61 |
| **Shuffled Voynich (ref)** | ROW | 3.975 | 2.687 | 1.000 | 0.180 | 3.36 |

COL-PARA is scored against its own ROW baseline (paragraph-block adjacency):
Voynich ROW 0.972 / 0.226 / 4.61%, fake ROW 1.000 / 0.055 / 6.61%. Deltas below
use each variant's own baseline.

**Deltas, COL-DOWN minus ROW** (diversity ↓ and one-edit ↓ and rep-bigram ↑
would support the hypothesis):

| Corpus | Δ diversity | Δ rep-bigram | Δ one-edit | Δ H2 |
|---|---|---|---|---|
| Voynich | **+0.028** (to ceiling) | **−0.030** | −0.28 pp | +0.066 |
| Dante | +0.157 | −0.113 | +1.94 pp | +0.034 |
| Bede | +0.100 | −0.112 | +0.16 pp | +0.013 |
| Fake | 0.000 | +0.001 | −0.23 pp | 0.000 |

**Deltas, reversal/mirror streams minus ROW.** Word-metric deltas are 0.000
for REV-ALL, GLYPH-REV, and MIRROR-FULL in every corpus — by theorem (see
Method), and the scripts assert the GLYPH-REV equalities rather than assume
them. The only live column is ΔH2:

| Corpus | REV-WORD Δdiv / Δrep / ΔH2 | REV-ALL ΔH2 | GLYPH-REV ΔH2 | MIRROR-FULL ΔH2 |
|---|---|---|---|---|
| Voynich | +0.002 / 0.000 / +0.063 | +0.062 | +0.062 | +0.001 |
| Dante | +0.019 / −0.004 / +0.031 | +0.033 | +0.033 | 0.000 |
| Bede | 0.000 / −0.001 / +0.018 | +0.018 | +0.018 | 0.000 |
| Fake | 0.000 / +0.001 / 0.000 | 0.000 | 0.000 | 0.000 |

## Verdicts

**Page columns (COL-DOWN): hypothesis fails.** The transform damages Voynich
in exactly the direction it damages both real languages, on both decisive
metrics. Neighbor diversity rises to the 1.000 ceiling (predicted: fall toward
0.81–0.90); repeated-bigram rate falls (predicted: rise). After column reading,
Voynich's word statistics are indistinguishable from its own word-shuffled
control (diversity 1.000 vs 1.000, H2 2.688 vs 2.687, rep-bigram 0.193 vs
0.180). Column order doesn't reveal hidden structure in Voynich; it destroys
the structure row order has, the same thing it does to Dante and Bede.

**Paragraph columns (COL-PARA): hypothesis fails.** Same pattern at the
smaller block scale: diversity 0.972 → 1.000, rep-bigram 0.226 → 0.195. Block
size is not the issue.

**Bottom-up columns (COL-UP): hypothesis fails.** Diversity 1.000, rep-bigram
0.192 — statistically the same damage as COL-DOWN. The direction of vertical
travel makes no difference; both directions wreck the horizontal partnerships
and build nothing in their place.

**The one metric that moved the project owner's way does not count as evidence.** Voynich
one-edit adjacency falls slightly under column reading (4.57% → 4.29%), while
Dante's *rises* (2.41% → 4.35%). But the fall is an order of magnitude too
small (the hypothesis needs it to collapse toward language-like values), and
the permutation controls eat most of it: merely reversing or shuffling line
order — which changes few adjacencies — already drops it to 4.47% / 4.44%, and
the generated fake, whose true order is rows by construction, drops by nearly
the same amount under COL-DOWN (−0.23 pp). Flagged as a generic permutation
effect, not a reading-order signal.

**Reversed lines (REV-WORD): fails, and is a weak test by construction.**
Nothing moves toward language values for Voynich: diversity +0.002,
rep-bigram 0.000, one-edit −0.10 pp (the same trivial shift the fake shows).
But the honest limitation is that REV-WORD barely damages the controls
either (Dante diversity +0.019, Bede 0.000), because reversing a line
preserves its unordered adjacent pairs and these metrics are nearly
direction-blind at the word level. So REV-WORD establishes one thing only:
reading the lines right-to-left does not *help* Voynich. Line direction is
not where the anomaly lives, and no word-level statistic of this kind could
see it if it were.

**Whole-stream reversal (REV-ALL): word metrics identical to ROW in all four
corpora, to every printed digit — the registered theorem, confirmed
numerically, functioning as a pipeline check.** The consequence cuts both
ways and is worth stating plainly: if the entire manuscript had been written
backwards end-to-end, every word statistic from rounds 1–2 would look exactly
as it does. Global reversal can therefore neither explain the neighbor
anomaly nor be excluded by word statistics. The one direction-sensitive
metric, glyph H2, *rises* under reversal for Voynich (+0.062), Dante
(+0.033), and Bede (+0.018) alike: glyph sequences in all three are slightly
more predictable read forward than backward. At the glyph level, Voynich
runs the same direction as the real languages.

**Mirrored letters (GLYPH-REV): fails on the one metric that can testify.**
Word metrics equal ROW exactly in every corpus (asserted in code, not
assumed). Glyph H2 rises under letter reversal for Voynich (+0.062), Dante
(+0.033), and Bede (+0.018). If Voynich words were written with their letters
mirrored, un-mirroring them would have *lowered* H2 toward the text's true
predictability; instead it damages Voynich's word-internal order by the
largest margin of the three real texts. Voynich's letters sit in forward
order inside their words, same as Latin's and Dante's. (The fake's H2 is flat
under GLYPH-REV: its within-word glyph order carries no directional structure
to damage. Voynich's does — a small point in Voynich's favor as genuinely
structured text.)

**Full mirror (MIRROR-FULL): identical to ROW at reported precision in every
corpus, every metric** (Voynich H2 +0.001, everything else 0.000). This is
the composition of REV-ALL's permutation with GLYPH-REV's relabeling, and it
lands exactly where the theorems say it must. The consequence is stronger
than a simple failure: the complete physical mirror reading produces *the
same numbers* as the page as published, so mirroring cannot explain any
statistic measured in rounds 1–3 — the anomaly is invariant under mirroring.
A mirrored manuscript is not ruled out as a physical possibility; it is
ruled out as an *explanation*, because it changes nothing these statistics
measure, and the one directional signal in the battery (glyph H2) points
forward.

**Side finding, worth more than the headline:** one-edit closeness in Voynich
is a property of the *vocabulary*, not of the reading order. Vertical neighbors
on a page are nearly as likely to be one-edit relatives as horizontal ones
(4.29% vs 4.57%), and the fake shows the same flatness (6.38% vs 6.61%). This
cuts against the specific Timm mechanism in which the scribe copies and mutates
the *previous word on the line* — if that were the engine, one-edit pairs would
live on horizontal adjacencies and die under transposition. They don't. The
mutation families round 2 found are everywhere on the page at once, in every
direction — consistent with a scribe (or generator) drawing from a stock of
similar word-forms, not with a left-to-right copying chain.

**What the controls establish about the test itself:** ROW-REV and
LINE-SHUFFLE barely move any metric in any corpus, because most adjacent pairs
are within-line and those permutations preserve them — they are weak controls,
as expected. The strong floor is the word-shuffled reference, and column-read
Voynich lands on it. The generated fake is insensitive to *every* permutation
(its ROW adjacency was already at ceiling), which is itself a signature: a
text with no real adjacency structure has no reading order to find. Voynich in
ROW order is measurably *above* that floor (0.972 vs 1.000, rep-bigram 0.223
vs 0.180) — its horizontal order carries real, if weak, structure. That
structure is what rounds 1–2 measured. It lives in the rows.

## Caveats

1. Bede's "lines" are sentences (~30 tokens) and its blocks are artificial
   10-sentence runs, so Bede's column damage is the expected shredding of long
   lines and carries less weight than Dante's. Dante — verse lines, stanza
   blocks — is the structural control that matters, and it is unambiguous.
2. Dante's one-edit rates are inflated in all streams (ROW 2.41% vs Latin
   0.20%) because round 1's cleaning reduced Dante's alphabet to a letter
   subset, making chance one-edit collisions far more likely. Cross-corpus
   one-edit *levels* are therefore not comparable; only within-corpus deltas
   are used above.
3. H2 is computed on the full emitted glyph stream (round 1 method), so a
   handful of cross-block glyph pairs are included in every stream alike.
4. The transpositions and reversals tested are: page columns down, paragraph
   columns down, page columns up, line reversal in row order (ROW-REV),
   within-line word reversal (REV-WORD), whole-stream reversal (REV-ALL),
   within-word glyph reversal (GLYPH-REV), and the full mirror composition
   (MIRROR-FULL). Not run: boustrophedon rows and right-to-left column
   sweeps. A right-to-left column sweep would face the same problem COL-UP
   did: every vertical variant tested destroyed the same horizontal
   partnerships and replaced them with shuffle-level statistics.
5. **Mirror caveat:** true glyph mirroring flips glyph *shapes*, and flipped
   shapes mostly have no EVA equivalent — there is no transliteration symbol
   for a backwards `ch`. GLYPH-REV and MIRROR-FULL therefore test
   letter-*order* reversal, the only part of mirroring a transliteration can
   express. A scribe who physically mirrored every glyph shape while keeping
   letter order and reading direction conventional would be invisible to
   this entire battery, and to any statistic computed from a transliteration.
6. REV-WORD and the word-level halves of REV-ALL / GLYPH-REV / MIRROR-FULL
   are weak or theorem-bound tests, as registered in Method: word-level
   adjacency statistics are nearly or exactly invariant under direction
   reversal. Their evidentiary weight rests on glyph H2, the one
   direction-sensitive metric in the battery, and on the failure of every
   reversal to move any Voynich word metric toward language values.

## Bottom line

The manuscript does not read top-down, and it does not read backwards.
Read in columns — by page, by paragraph, downward or upward — Voynich
degrades into its own shuffle, in the same direction and by the same
mechanism as two real languages read the wrong way. Read backwards or
mirrored — lines reversed, stream reversed, letters reversed, full physical
mirror — nothing moves toward language values, most of it provably *cannot*
move, and the one direction-sensitive metric (glyph H2) says Voynich's
glyphs run forward, in their words and across them, exactly as Latin's and
Dante's do. Whatever order the text was written in, the horizontal line,
read as published, is where its word structure lives. Round 2's anomaly
(words that almost never repeat a neighbor) is therefore not an artifact of
reading direction or mirroring: it survives every permutation this battery
can apply, and it remains a property of the text itself.

*Artifacts: `scripts3/20_streams.py` + `results3/streams.json` (ROW, COL-DOWN,
COL-UP, COL-PARA, ROW-REV, LINE-SHUFFLE), `scripts3/21_rev_streams.py` +
`results3/rev_streams.json` (REV-WORD, REV-ALL), `scripts3/22_mirror_streams.py`
+ `results3/mirror_streams.json` (GLYPH-REV, MIRROR-FULL). Corpora:
`data/corpora2.json` (rounds 1–2). No decipherment is claimed anywhere in this
report; no word is assigned a meaning.*
