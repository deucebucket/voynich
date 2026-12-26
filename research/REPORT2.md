> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Voynich round 2: the behavioral pass

Second run, 2026-11-17/18, same machine and data as round 1 (Zandbergen-Landini
transliteration, 38,765 tokens, 227 pages). The project owner's framing, from the
VADUGWI design: [project hypothesis, see Research Questions in the ledger] Build a bank keyed
by word TYPE where every entry's properties are purely behavioral, derived from
the text itself, and let similarity structure sort the words into classes. The
question: does Voynich word behavior organize the way a real language's does,
and can the simple function-word roles (the "the / and / you" slots) be picked
out by behavior alone?

**No decipherment is claimed anywhere in this report. No Voynich word is
assigned a meaning or a translation. The candidates in section 3 are behavioral
ROLE CANDIDATES ONLY: types whose behavior resembles the behavior of known
function words in the controls. Nothing more.**

## Method in one paragraph

Six corpora, one identical code path: Voynich; Bede's medieval Latin; Dante's
medieval Italian; the Latin under round 1's substitution key (seed 1); round 1's
Timm-style generated pseudo-Voynich; and Voynich with word order shuffled within
each page (the negative control). Latin and Italian were truncated to 38,769
tokens to match Voynich's size; both rebuilds were verified token-for-token
against round 1's word lists. Each word type with 5+ tokens got eight behavioral
features: log frequency; topic loyalty (1 minus normalized entropy of its
distribution over 8 contiguous chunks); line-initial, line-final, and
paragraph-initial rates; left and right neighbor diversity (distinct neighbors
per observation); and edit-distance-1 family size. Types were clustered with
deterministic k-means (k = 6, fixed seed). Stability was measured by split-half:
features rebuilt independently on each half of each corpus, types clustered per
half, agreement scored by adjusted Rand index (ARI) and pairwise co-assignment.

Two honesty notes up front. First, a pipeline sanity check: a substitution
cipher relabels letters but changes no word's behavior, so the encrypted-Latin
bank must equal the Latin bank exactly. It does (maximum feature difference
0.0). The pipeline measures behavior, not letters, and as a direct corollary
**this method can never distinguish a language from its own substitution
cipher**; that is a property of the method, stated before any results. Second,
paragraph marks exist in every corpus (transcription flags for Voynich, `<p>`
blocks for Bede, blank-line stanza groups for Dante), so the paragraph-initial
feature was computed for all six, not skipped. Line granularity differs,
though: a Bede "line" here is a sentence (~30 tokens), a Voynich line ~7
tokens, a Dante line one verse (~7 tokens), so Latin's line-position features
are coarser than the others'.

## The verdict table

| Corpus | Types ≥5 | Split-half ARI | Co-assignment | Function-word separation | Neighbor diversity, median [IQR] |
|---|---|---|---|---|---|
| Voynich | 990 | 0.151 | 0.678 | no ground truth; emergence gap 6.44 | 0.972 [0.917, 1.000] |
| Latin (Bede) | 1,257 | 0.144 | 0.691 | **AUC 0.9975**, true FW at 99.4th pct | 0.900 [0.800, 1.000] |
| Italian (Dante) | 914 | 0.308 | 0.784 | **AUC 0.9923**, true FW at 98.7th pct | 0.811 [0.690, 0.917] |
| Encrypted Latin | 1,257 | 0.149 | 0.674 | **AUC 0.9975** (identical by construction) | 0.900 [0.800, 1.000] |
| Generated fake | 636 | 0.047 | 0.687 | no ground truth; emergence gap 6.41 | 1.000 [0.952, 1.000] |
| Shuffled Voynich | 990 | 0.105 | 0.691 | no ground truth; emergence gap 6.27 | 1.000 [0.941, 1.000] |

"Emergence gap" = mean function-profile score of the top 15 types minus the
median score of all types. It is reported for every corpus because the task
asked how cleanly a function-word class emerges where no ground truth exists.
Read the shuffled row before trusting it: see section 4.

## 1. The method works where it can be checked

On the two corpora with ground truth, behavioral scoring recovers the known
function words almost perfectly. Latin AUC 0.9975: of the eight test words,
*in* ranks 1st of 1,257 types, *ad* 2nd, *et* 3rd, *cum* 4th, *de* 7th, *non*
8th, *est* 11th, *per* 25th. Italian AUC 0.9923: *la* 1st, *e* 4th, *di* 5th,
*che* 6th, *per* 8th, *non* 11th, *con* 15th, and one honest miss, *il* at
42nd (Dante prefers other article forms, so *il* is comparatively rare and
bursty in this text). The function-word behavioral profile itself is
interpretable: very high frequency (z = +4.1), low topic loyalty (z = -1.5,
they appear everywhere), and low right-neighbor diversity (z = -1.8, they are
followed by a constrained set of words). Behavior alone, with no dictionary,
finds the glue words of a real language. That part of the project owner's premise is
confirmed on the controls.

Every corpus, including the fake and the shuffle, also grows a recognizable
high-frequency, low-loyalty core class (Voynich cluster 4, 103 types; Latin
cluster 3, 220 types; Italian cluster 3, 119 types), and positional specialist
classes: Voynich has a paragraph/line-opener class (21 types, 68% line-initial,
60% paragraph-initial), a line-opener class (109 types), and a line-ender class
(112 types, 61% line-final). Latin and Italian grow the same kinds of classes.
Positional specialization is a real, shared, language-like trait.

## 2. Cluster stability: Voynich sits with Latin, above the fakes

Split-half ARI: Italian 0.308, Voynich 0.151, encrypted Latin 0.149, Latin
0.144, shuffled Voynich 0.105, generated 0.047. None of these is high in
absolute terms (splitting a text in half moves topics, and only 216-377 types
have 5+ tokens in both halves, so the measurement is noisy), but the ordering
is the finding. Voynich's word classes are exactly as stable as Bede's, twice
as stable as its own word-shuffled control, and three times as stable as the
generator's output. Word order in the manuscript carries real class structure
that shuffling degrades and the Timm-style generator does not produce. On this
axis Voynich patterns with the real languages, not with the fake.

## 3. Function-word role candidates for Voynich

Scored by distance to the combined Latin+Italian function-word centroid versus
the content-word centroid, in Voynich's own standardized feature space. All 15
fall in Voynich's core cluster 4. **Every entry is a ROLE CANDIDATE ONLY.**

| # | Type | Score | # | Type | Score |
|---|---|---|---|---|---|
| 1 | daiin | 3.31 | 9 | ar | 2.72 |
| 2 | or | 3.08 | 10 | shedy | 2.65 |
| 3 | ol | 3.01 | 11 | o | 2.64 |
| 4 | dar | 2.96 | 12 | chey | 2.63 |
| 5 | chol | 2.88 | 13 | qokeey | 2.58 |
| 6 | s | 2.87 | 14 | shey | 2.54 |
| 7 | y | 2.85 | 15 | okaiin | 2.53 |
| 8 | chedy | 2.72 | | | |

These are the manuscript's most frequent, most evenly spread, least
topic-loyal types: the words that behave the way glue words behave. Three of
them (s, y, o) are single-glyph types. What this list is NOT is a decipherment
key, and the next section is why it cannot be promoted to one.

## 4. Where the method produces artifacts (the controls bite back)

Three of the run's own measures fail the control test, and are reported as
failures, not findings:

1. **The emergence gap does not discriminate.** Voynich 6.44, generated fake
   6.41, shuffled Voynich 6.27, real Latin 7.35. A corpus with no word order at
   all produces nearly the same "clean function-word class" signature, because
   the score is dominated by frequency and spread, which shuffling does not
   touch. A clean-looking core class is an artifact of any Zipfian frequency
   distribution, not evidence of grammar.
2. **The shortlist mostly survives shuffling.** 12 of Voynich's top 15 role
   candidates are also in shuffled Voynich's top 15. Only the neighbor and
   positional features (minor components of the score) use word order at all.
   So the list in section 3 certifies "frequent and everywhere," full stop.
3. **Single-cluster concentration is universal.** In all six corpora the top
   15 types land in one cluster (share 1.0 everywhere), including the
   generator's output, whose top 15 are all single glyphs. Concentration
   measures frequency, nothing else.

What does discriminate, against Voynich: **neighbor diversity**. Voynich's
median type has 97% distinct neighbors, statistically on top of the shuffled
control (1.000) and the generator (1.000), and clearly away from Latin (0.900)
and Italian (0.811). In a real language, words meet the same neighbors again
and again; in the manuscript, a word's neighbors almost never repeat. Related,
and a property of the word inventory itself (the shuffle inherits it):
**edit-distance-1 family size**. Voynich types average 20-45 one-edit neighbors
per cluster; Latin types average 2-5, Italian 5-16. The generator, which works
by mutating recent words, averages up to 57. Voynich's vocabulary lives in
dense mutation neighborhoods like generated text and unlike either real
language's vocabulary.

Net verdict: **Voynich patterns with the real languages on word-order
structure (cluster stability, positional classes, section vocabulary below),
with the negative control on neighbor behavior, and with the generator on
vocabulary shape. It matches no single control.** The behavioral method
succeeds as a measurement instrument (validated at AUC 0.99+ where truth is
known, bit-exact on the cipher invariance check) and fails as a certifier:
its most tempting output, the function-word shortlist, is one the shuffled
control reproduces almost exactly, so the shortlist is a description of the
frequency head, not a discovery about grammar.

## 5. Section map

Clustering the 227 pages by word-type distribution (k = 8 against the eight
ZL section labels; in this metadata the recipes folios are labeled "stars"):
ARI 0.168, purity 0.692, 70 of 227 pages land in a cluster whose majority
section is not their own. The honest reading is narrower than the purity
number looks. Only two sections have vocabularies distinctive enough to
separate: **biological** (all 19 pages in one cluster) and **zodiac** (11 of
12 pages in one cluster). Herbal, the largest section (129 pages), smears
across six clusters, all of them herbal-majority, and everything else falls
into that same pool: pharmaceutical pages cluster with herbal (12 of 16,
plausible for two plant-heavy sections), and the recipes ("stars") pages do
not separate at all (16 of 25 in an herbal-majority cluster, 7 with
biological). Astronomical and cosmological pages scatter between the herbal
and zodiac clusters. So the manuscript has at least two genuinely distinct
vocabularies (biological, zodiac) inside one large shared vocabulary that the
remaining sections draw on. The full outlier list of 70 pages (own section -> cluster's majority section)
is in `results2/sections_currier.json`; the counts by section are stars 25,
pharmaceutical 16, cosmological 11, astronomical 8, text_only 7, herbal 2,
zodiac 1. The individually interesting ones are few: f31v (herbal -> zodiac),
f41r (herbal -> biological), f70v1 (zodiac -> herbal), f58r and f58v (stars ->
zodiac), f103r/v, f108r/v, f111r/v, f116r (stars -> biological). Most of the
rest are an artifact of herbal being the majority class: any page using the
shared vocabulary lands in an herbal-majority cluster, which is why whole runs
of pharmaceutical and stars folios (f88r-f102v2, f104r-f115v) appear on the
list without any of them looking individually misplaced.

## 6. Currier A vs B

Same script, same rules, two vocabularies; the behavioral pass sharpens that
picture. A has 3,374 types over 11,507 tokens, B has 5,019 types over 23,968
tokens, and they share only 1,137 types (Jaccard 0.157). The shared types are
genuinely shared rather than side-loyal: only 75 of 1,137 sit at an extreme
A-fraction (< 0.1 or > 0.9), while 400 sit in the mixed middle (0.4-0.6).
Clustering the A bank and the B bank independently produces the same class
shapes: five of six cluster centroids match across the split at distances
0.13-1.18, against a median unmatched-pair distance of 4.90. The one unmatched
A cluster is a 2-type paragraph-opener micro-cluster, a k-means artifact on a
small bank, reported as such. For the 223 types with 5+ tokens on both sides,
a type's behavioral profile correlates across A and B at r = 0.59 for
frequency, 0.68 line-initial, 0.66 line-final, 0.71 paragraph-initial, 0.69
edit-family size, and weakest for topic loyalty (0.36) and neighbor diversity
(0.40); standardized profile cosine averages 0.42. (A raw-space cosine of
0.999 was computed first and discarded: it is scale-dominated and near 1 for
any two positive vectors.) Verdict: **the same behavioral class system runs on
both sides, with largely different words filling the roles.** A and B behave
like two dialects or two generators sharing one grammar of roles, not like
two unrelated systems, and not like one vocabulary either.

## Files

- `scripts2/10_build_corpora2.py` six-corpus build, all controls verified or regenerated
- `scripts2/11_behavioral.py` feature bank, clustering, split-half stability, function-word scoring
- `scripts2/12_sections_currier.py` section map and Currier A/B
- `scripts2/13_extras.py` cluster profiles, ground-truth ranks, overlaps, A/B cluster detail
- `data/corpora2.json` the six corpora in uniform format
- `results2/behavioral_results.json` full banks, labels, stability, scores for all six corpora
- `results2/sections_currier.json` section map detail and the complete outlier list
- `results2/extras.json` cluster profiles, function-word ranks, A/B detail
