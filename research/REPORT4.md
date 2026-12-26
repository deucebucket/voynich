> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Voynich Round 4: The Frame-and-Swap Test

the project owner's idea: [project hypothesis, see Research Questions in the ledger] That is the linguist's commutation test:
find units with the same numeric shape, line them up, and see which words
can occupy the same slot. Words that swap into the same slot of the same
frame form a class, the closest thing to parts of speech you can get
without meanings. Sections 7 and 8 add the project owner's two follow-ups: lining
Voynich shapes up against Latin shapes directly ("cadence math and all"),
and a VADUGWI-style state pass over the frames.

**Units.** The manuscript has no sentences: no punctuation, no sentence
boundaries. The primary unit here is the LINE (the transcription line as
drawn); the secondary unit is the PARAGRAPH. "Sentence" below always means
line unless stated. Corpora, all from `data/corpora2.json` on the round 2/3
code paths: Voynich (5,368 lines, 38,765 tokens), Dante (5,404 verse lines),
Bede Latin (1,268 sentences, averaging 30.6 words against Voynich's 7.2),
the round-1 generated fake (Voynich's skeleton, Timm-style words), and
token-shuffled Voynich as the negative control. Word length = unit count:
EVA glyphs for the Voynich family, letters for Latin/Italian, per rounds
1-3.

**Predictions stated before the numbers.** (i) Real text rarely repeats an
exact shape; a formulaic or generated text will have fat signature
families. (ii) Grammar-like slot classes are small, stable across frames,
and aligned with round 2's behavioral clusters; a generator's stock makes
huge, mushy, frame-dependent classes with no behavioral alignment. (iii) In
the swap test, synthetic lines built by swapping class members into real
frames should be statistically indistinguishable from real lines if the
frame+slot model captures the text; real grammar should resist naive
swapping more than a template system. (iv) Cross-corpus shape overlap will
be mostly chance (word lengths are small numbers), so only excess over a
sampled null counts. Every pattern that appears equally in the shuffled
control, or is an artifact of family size or frequency alone, is flagged as
artifact, not evidence. No meanings are claimed anywhere in this report;
slot classes are structural roles only.

---

## 1. Signatures and families

A unit's signature is (word count, word-length sequence). Raw line results:

| corpus | lines | signatures | families >=3 | % lines in families >=3 |
|---|---|---|---|---|
| Voynich | 5,368 | 4,153 | 57 | 22.2% |
| Dante | 5,404 | — | 5 | 0.6% |
| Latin | 1,268 | — | 2 | 0.5% |
| generated | 5,368 | — | 52 | 20.8% |
| shuffled | 5,368 | — | 54 | 21.8% |

The Voynich headline number is an artifact of layout. Its four largest
families are one-word shapes: (1 word, length 6) with 236 members, (1, [5])
with 235, (1, [4]) with 141, (1, [7]) with 115. The manuscript carries 947
one-word lines, mostly illustration labels. The shuffled control, which
keeps the skeleton, shows the same fat families (21.8%), and the fake
inherits them too (20.8%). Restricting to lines of >=3 words, the
sentence-like subset:

| corpus | lines >=3 | signatures | families >=3 | % in families >=3 | largest family |
|---|---|---|---|---|---|
| Voynich | 4,214 | 4,088 | 22 | 1.9% | 6 |
| Dante | 5,399 | 5,353 | 4 | 0.6% | 11 |
| Latin | 1,254 | 1,247 | 1 | 0.2% | 3 |
| generated | 4,214 | 4,172 | 3 | 0.2% | 4 |
| shuffled | 4,214 | 4,098 | 16 | 1.3% | 7 |

At sentence scale, Voynich's shape repetition (22 families, 1.9% of lines)
is the same order as its own shuffle's (16 families, 1.3%): shape collisions
at the rate chance produces them (section 7b confirms this against a
sampled null). Paragraphs are starker: all 713 Voynich paragraphs have
unique signatures, zero families >=3. Latin paragraphs likewise (321
paragraphs, 318 signatures, 0 families). Dante paragraphs show 5 families,
driven by canto-heading material (see section 3).

**Verdict 1:** Voynich does not lean on repeated shapes at sentence scale
beyond what chance and its label lines produce. The "fat families"
prediction fails once the label artifact is removed.

## 2. Position profiles inside families

For families >=3, is a position constant (same word in every member) or
variable, and if variable, how many distinct words appear (normalized by
family size)?

| corpus | % positions constant (all lines) | % constant (lines >=3) | distinct per variable position, normalized (>=3) |
|---|---|---|---|
| Voynich | 0.0% | 0.0% | 0.974 |
| Dante | 78.6% | 75.0% | 0.253 |
| Latin | 87.5% | 100% (one family) | — |
| generated | 0.0% | 0.0% | 1.000 |
| shuffled | 0.8% | 1.9% | 0.966 |

Where a Voynich shape repeats, NO position is ever fixed, and variable
positions carry a different word in nearly every member (0.974 of maximum).
Its families are shape coincidences, not formulas: same numbers, unrelated
words. On this measure Voynich sits exactly with the generated fake (0.0%
constant, 1.000 normalized distinctness) and its own shuffle (0.966), and
nowhere near Dante or Latin. One honest caveat: Dante's and Latin's
constancy is itself mostly furniture, canto headings and repeated
formulas, not verse grammar (section 3 shows their classes). The contrast
that survives the caveat: real texts' repeated shapes are repeated
*because the same words recur in them*; Voynich's recur by number alone.

**Verdict 2:** Voynich signature families are numeric coincidences, not
frames with fixed and free slots.

## 3. Minimal pairs and slot classes

A minimal pair is two units identical except at exactly one position.
Words that have occupied the same slot in an otherwise identical frame are
linked; classes are the connected components (union-find).

**Raw pass, and why it is flagged.** Counting over all lines gives
Voynich 447,532 minimal pairs and one giant class of 769 words. The
shuffled control gives 447,131 pairs and a giant class of 682. A one-word
line has an empty frame, so all 947 label lines "match" each other and
union-find chains their words into a single meaningless class. Any method
that produces the same structure on shuffled text is measuring the
artifact, not the text. The raw Voynich classes, for the record: the
769-word artifact class (members include `ain`, `ar`, `chedy`, `shedy`,
ordinary frequent words, sample in `results4/frames.json`), a 15-word
class (`al`, `am`, `ary`, `chy`, `dy`, `lol`, `sar`, ...; from two-word
lines), a 3-word class (`chepy`, `chkaiin`, `cthey`), and pairs such as
(`daiiin`, `shedy`). None of these survives the context filter below.

**Strict pass (lines >=3 words, at least two fixed frame words).**
Independently verified by brute force over all 834,613 same-length line
pairs:

| corpus | minimal pairs (lines >=3) | minimal pairs (lines >=4) | slot classes | vocab coverage |
|---|---|---|---|---|
| Voynich | **0** | 0 | **0** | 0% |
| generated | **0** | 0 | **0** | 0% |
| shuffled | 2 | 0 | 2 (pairs) | 0.05% |
| Dante | 446 | 0 | 2 | 0.14% |
| Latin | 17 | 12 | 7 | 0.15% |

Voynich has no minimal pairs at all. Not few: zero, in 834,613 chances,
while its own word-shuffle manages 2 by luck. There are no frames, so
there are no slots, so there are no slot classes to report. The brief
asked for the largest Voynich slot classes with their members; the honest
answer is that the class list is empty, and the only classes any looser
method manufactures are the label artifacts above.

What the real texts produce is small and exactly what grammar predicts.
Dante's 446 pairs all come from canto-heading lines (`Inferno canto ___`),
giving two classes: the roman numerals {i, ii, iii, iu, u, ui, uii, uiii}
(the letter filter mangles iv/v) and {inferno, purgatorio}. Latin's 7
classes (lines >=3): {i, ii, iii}, {primus, secundus, tertius},
{augustino, etherio, uergilio}, {dilectissime, reuerentissime}, {fili,
frater}, and two numeral pairs. Numbers, ordinals, proper names, terms of
address: the closed, swappable categories of a real language, swapping in
formulaic frames. Even so, coverage is a tenth of a percent of vocabulary.
Exact-frame commutation is nearly empty everywhere; the difference is
that Latin and Dante's emptiness still contains a few grammatically
sensible classes, and Voynich's contains nothing.

**Verdict 3:** At sentence scale, Voynich has no commutation structure:
no frames, no slots, no classes. This is stronger than "mushy classes."
The generator's stock does not show up as classes either; the fake also
scores zero, because a copy-and-mutate generator never repeats a whole
frame exactly.

## 4. Consistency checks

(a) **Same pair, multiple frames.** Voynich strict: vacuous (no pairs).
Raw (artifact) pass: 272,038 word pairs, only 12 swap in more than one
frame, max 2 frames, chaining noise. Dante: 11 of 29 pairs recur, up to 5
frames for {inferno, purgatorio}, the numerals recurring across canto
headings, genuinely consistent but furniture. Latin strict: 13 word
pairs, none in more than one frame.

(b) **Class stability across signatures.** Voynich strict: no word sits
in a class under two different signatures; the test is empty. Dante: 4
words (the numerals), mean cross-signature class Jaccard 0.833 against a
random-pairing null of 0.35. The same little class everywhere it appears.

(c) **Slot classes vs round 2 behavioral clusters.** Voynich strict:
empty. Raw artifact classes: within-class word pairs share a round 2
behavioral cluster 21.32% of the time against a size-matched shuffled
null of 21.58% (sd 0.24%), i.e. the artifact classes have NO behavioral
coherence beyond chance, as expected for classes built by an artifact.
Dante strict: 45.5% vs null 27.8% (sd 5.0%), above null but on 22 pairs
of numerals. Latin strict: 50% vs 30.4% on 4 pairs, noise.

**Verdict 4:** Every consistency test is either empty for Voynich or, in
its artifact form, indistinguishable from chance. The controls' classes,
where they exist, are small, stable, and behaviorally coherent.

## 5. The swap test

**Strict form: cannot run on Voynich, and that is the result.** The test
generates synthetic lines by swapping slot-class members into real
frames. Voynich has zero slot classes at sentence scale (section 3), so
there is nothing to swap with. The frame+slot model does not capture
Voynich's structure loosely; it finds no purchase at all. The same holds
for the generated fake. Dante and Latin can barely run it either: 1.15%
and 0.5% of tokens are swappable, all in headings and formulas.

**Lenient form (artifact classes from all lines, flagged).** Swapping
every class-covered token for a random other class member, skeleton
unchanged:

| corpus | tokens swapped | delta H2 | delta one-edit % | delta neighbor diversity |
|---|---|---|---|---|
| Voynich | 33.5% | +0.218 | -2.68 | +0.028 |
| shuffled | 52.3% | +0.243 | -2.64 | 0.000 |
| generated | 20.8% | -0.004 | -4.12 | 0.000 |
| Dante | 1.15% | +0.007 | -0.15 | +0.007 |
| Latin | 0.5% | +0.000 | 0.00 | 0.000 |

Read carefully. Voynich's real word choices do carry line-local
structure: random replacement from even these mushy classes raises H2 by
0.22 and cuts one-edit adjacency by 2.7 points. But the shuffled control
degrades by the same amounts (+0.24, -2.64), so the lenient test does
NOT separate Voynich from its own shuffle; the degradation is what
replacing frequent words with other frequent words does to any stream
with Voynich's glyph statistics. The fake is the only corpus whose H2
does not move (-0.004), though its one-edit rate collapses (-4.12)
because its classes are edit families. Per the controls discipline, the
lenient swap is recorded as artifact-dominated and is not evidence either
way. The swap test's verdict rests on the strict gate.

**Verdict 5:** Strict swap test: Voynich FAILS by absence; there are no
slots to swap. Real grammar "resists" swapping in these corpora mostly
because real frames almost never repeat exactly either; where they do
(headings, formulas), their slots are the closed classes of section 3.

## 6. Summary table

| corpus | families >=3 (lines >=3) | % positions constant | minimal pairs (lines >=3) | slot classes | swap test |
|---|---|---|---|---|---|
| Voynich | 22 | 0.0% | 0 | 0 | strict: no slots; lenient deltas = shuffle's |
| Dante | 4 | 75.0% | 446 (headings) | 2 (numerals, cantica names) | 1.15% swappable, deltas ~0 |
| Latin | 1 | 100% | 17 | 7 (numerals, ordinals, names, address) | 0.5% swappable, deltas ~0 |
| generated | 3 | 0.0% | 0 | 0 | strict: no slots; lenient H2 flat |
| shuffled | 16 | 1.9% | 2 | 2 pairs | lenient deltas = Voynich's |

## 7. Cross-corpus cadence (the project owner: [project hypothesis, see Research Questions in the ledger])

Identical shape does not imply identical content, or even identical
counting units: Voynich lengths are EVA glyph counts, Latin's are
letters. This section compares cadence and slot behavior only.

**7a. Signature overlap.** Fraction of Voynich lines whose exact
signature is attested in the other corpus: Latin 11.05%, Dante 2.31%,
generated 22.65%. Shared signatures with >=3 members on both sides:
Voynich-Latin exactly **1**, Voynich-Dante **0**, Voynich-generated 25.

**7b. Null model (mandatory).** 10,000 synthetic lines per corpus, word
counts and word lengths sampled from each corpus's own marginals (seed
20261120). Null overlap: Latin 17.98%, Dante 11.91%, generated 22.2%.
Null shared signatures >=3 both sides: Latin 9, Dante 0, generated 37.
**Real overlap is at or BELOW chance on every pairing.** Voynich lines
attest in Latin LESS often than random lines built from the two
marginals do (11.05% vs 17.98%), and the single real shared >=3 signature
stands against 9 in the null. There is no excess of shared cadence to
explain. The generated corpus's 22.65% attestation matches its null
(22.2%) and reflects the shared skeleton, not shared shapes.

**7c. Shape popularity.** Over the 10 signatures attested in both
Voynich and Latin, the Spearman correlation of signature frequency is
0.10; over the 4 shared with Dante, -0.26. Both are noise at these
counts. Voynich does not lean on the cadences Latin leans on; the shared
shapes are rare in both.

**7d. Aligned position profiles.** The test needs signatures with >=3
members in both Voynich and Latin. Exactly one qualifies: the two-word
shape (2, [4, 5]). Its profile correlation is 0.0 computed on two
positions, which carries no weight, and no mismatched-shape null pairing
exists (no other Latin signature of word count 2 has >=3 members). The
aligned-profile test has no population to test. That emptiness is itself
the finding, consistent with 7a/7b: there is no shared frame population
between Voynich and Latin at any scale.

**7e. Cadence rhythm.** Word-length autocorrelation within lines:

| corpus | lag 1 | lag 2 | lag 3 |
|---|---|---|---|
| Voynich | +0.141 | +0.080 | +0.069 |
| Latin | +0.019 | -0.008 | -0.014 |
| Dante | -0.137 | -0.009 | +0.001 |
| generated | +0.460 | +0.464 | +0.462 |
| shuffled | +0.044 | +0.051 | +0.034 |

Length-transition distributions (total variation distance): Voynich-
Latin 0.546, Voynich-Dante 0.440, Voynich-generated 0.490, Latin-Dante
0.507, Voynich-shuffled 0.044 (same multiset and skeleton, expected).
Voynich's rhythm fingerprint is as far from Latin's as Latin's is from
Dante's. The one real signal in this section: Voynich word lengths are
positively autocorrelated at all three lags, long words follow long,
short follow short, in a way Latin does not do at all and Dante does in
reverse at lag 1 (verse alternation, -0.137). The fake exaggerates the
same tendency (0.46 flat) because it copies recent words. Voynich's
0.14/0.08/0.07 sits between its shuffle (0.04) and the fake (0.46):
a real, mild, persistent length rhythm that neither control reproduces
at the same strength.

**Verdict 7:** No shared cadence population exists between Voynich and
Latin beyond chance; if anything, real overlap runs below the null.
Voynich's length rhythm is its own: mildly self-similar across a line,
unlike Latin's independence and Dante's alternation, and much weaker
than the fake's copy-driven rhythm.

## 8. VADUGWI state pass

**Labeling honesty (required).** What follows uses 7 behavioral
dimensions in VADUGWI's style, NOT the project owner's original VADUGWI bank or its weights;
that bank is keyed to a different domain (word affect) and porting its
literal weights onto manuscript frames would be fabrication. The claim
tested is narrower: whether VADUGWI's machinery, a unit resolving to a
state through context-modified weights, deterministic equations, no
generation, separates Voynich from the fake and aligns or misaligns it
with Latin when applied to frames.

**Method.** Every position in every line of >=3 words gets a 7-vector:
(1) log frequency of the word, (2) slot freedom (distinct words at this
position in the line's signature family, normalized), (3) left binding
P(word | left neighbor), (4) right binding P(word | right neighbor),
(5) family pull (edit-distance-1 family size), (6) positional loyalty
(share of the word's occurrences at this line position), (7) topic
loyalty (round 2 definition). Standardized per corpus. Deterministic
relaxation then pulls each position toward its line neighbors, weights
from the binding components (exp of the mean of adjacent z-scored
bindings, clipped), until mean change < 1e-4 or 50 passes. The resolved
trajectory is summarized per line: mean state norm, per-dimension
variance, total path length, end-to-start displacement, contraction
(resolved/initial path length).

**Results.** Median path statistics:

| corpus | mean state norm | path length | end-start disp. | contraction |
|---|---|---|---|---|
| Voynich | 0.957 | 0.211 | 0.209 | 0.0096 |
| Latin | 0.646 | 2.155 | 1.185 | 0.0241 |
| Dante | 0.784 | 0.094 | 0.094 | 0.0049 |
| generated | 1.195 | 0.169 | 0.166 | 0.0078 |
| shuffled | 0.930 | 0.189 | 0.186 | 0.0086 |

(a) **Region.** Distances between corpus median trajectories
(IQR-standardized): Voynich's nearest neighbor is its own shuffle
(0.108), then the fake (0.361), then Dante (0.534), with Latin far away
(9.97). (b) **Shared signatures.** Empty by construction: the only
Voynich-Latin shared signature (section 7d) is a two-word shape, below
the pass's three-word minimum and too short to carry a trajectory. No
aligned-trajectory population exists. (c) **Split-half stability.**
Distance between Voynich's own halves is 0.920, LARGER than its distance
to the shuffled control (0.108). The check fails as designed: the
summary statistics are not stable across the manuscript's halves at
this granularity.

**Artifacts, flagged.** The relaxation over-contracts: median
contraction is 0.005-0.024 in every corpus, i.e. diffusion nearly
collapses every trajectory toward its mean, so resolved paths mostly
encode the mean state and line length. Latin's large distance is
substantially a line-length confound: Bede's 30-word sentences cannot
diffuse to consensus in 50 passes, while every short-lined corpus
collapses alike. Dante sitting near Voynich (0.534) under this machinery
shows the "region" is mostly geometry, not grammar.

**Verdict 8:** The state pass adds no separation beyond sections 1-7.
Its one consistent reading, Voynich resolving nearest its own shuffle
and the fake, with Latin distant, repeats what rounds 1-3 established
more cleanly, and its stability check fails. Reported plainly: as
implemented, the interaction-and-resolution machinery does not buy new
evidence about Voynich. A version that might (per-position trajectories
compared without collapse-prone diffusion, line length controlled) is
future work, not a result.

---

## Plain verdicts

1. **Are the classes small and consistent like grammar, or huge and
   mushy like a generator's stock?** Neither, and that is the round's
   headline. At sentence scale Voynich has NO slot classes at all: zero
   minimal pairs in 834,613 same-length line pairs, independently
   brute-force verified, while Latin and Dante produce exactly the
   small closed classes grammar predicts (numerals, ordinals, names,
   terms of address) and even Voynich's own shuffle produces 2 pairs by
   chance. The huge mushy classes exist only in the unfiltered pass,
   where the shuffled control manufactures them too: artifact, flagged,
   not evidence.
2. **Does the swap test pass or fail?** It fails at the gate. There are
   no slots to swap into, so no frame+slot model of Voynich exists to
   test. The lenient artifact version degrades Voynich exactly as much
   as it degrades its shuffle, and separates nothing.
3. **Shapes repeat by number, never by word.** Voynich's repeated
   signatures have zero constant positions and near-maximal variability
   (0.974), matching the fake and the shuffle, not the real texts.
4. **Cross-corpus, there is no shared cadence.** Voynich-Latin shape
   overlap runs BELOW the sampled null; the single shared >=3 signature
   is a two-word shape; no aligned frame population exists. Voynich's
   one distinctive rhythm, mild positive word-length autocorrelation
   (+0.14/+0.08/+0.07), is its own, sitting between its shuffle and the
   fake's exaggerated copy rhythm.
5. **The VADUGWI state pass adds nothing this round.** Its machinery,
   honestly adapted, collapses trajectories in a line-length-dominated
   way, fails its own split-half stability check, and only re-derives
   the known ordering (Voynich nearest its shuffle) with weaker tools.

Net: the project owner's commutation test was the right instrument, and it returns
the cleanest negative of the four rounds. Whatever Voynich's lines are,
they are not built from reusable frames with swappable slots at any
scale the test can reach, and their shapes do not line up with Latin's
beyond chance. The structure rounds 1-3 kept finding (edit-distance
families everywhere, mild length rhythm, neighbor statistics at the
shuffle ceiling) lives below the frame level, in the word stock itself,
not in sentence frames.

## Files

- Scripts: `scripts4/common4.py`, `scripts4/30_frames.py` (raw pass),
  `scripts4/30b_filtered.py` (context-filtered pass), `scripts4/31_swap.py`,
  `scripts4/32_cross.py`, `scripts4/33_vadugwi.py`
- Results: `results4/frames.json`, `results4/frames_filtered.json`,
  `results4/slot_classes.json`, `results4/slot_classes_len3.json`,
  `results4/swap.json`, `results4/cross.json`, `results4/vadugwi.json`
