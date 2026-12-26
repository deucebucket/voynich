# Round 71 preregistration: does the zodiac text step where the drawing convention steps? (issues #295, #109, #293)

Written and merged before any text statistic of the 12 zodiac panels is computed. No meaning is assigned to any word, label, glyph or figure. "Step" below means only that a text measure differs between the panels before and after a cut by more than the stated nulls allow.

## Question and source

Review proposal 8 (issue #295, `review/REVIEW_37_68.md` section 5, idea 2), verbatim:

> "Does the text step where the zodiac drawing convention steps? Prediction: under a production-phase reading (new sitting, new exemplar) ring-text and label statistics (o-initial rate, label length, `ot`/`ok` opener share, K39 near-copy rate) change between Taurus and Gemini together with tubs and clothing; under a content/seasonal reading the drawing changes and the text does not."

Round 64 (`scripts64/REPORT64_ZODIAC_FIGURES.md`) found the drawing step: tubs Pisces 97%, Aries 100%, Taurus 63%, then 0-3% from Gemini to Sagittarius; nudes rise over the same order. The review notes it is confounded with quire and painter (#293 asks for bifolium-block nulls in place of page-exchangeable ones).

Disclosure: before writing this the author had seen the round-64 per-panel figure counts (tubs per panel 28/29, 15/15, 15/15, 15/15, 4/15, then 0, 0, 0, 1, 0, 0, 0; nudes 21, 9, 0, 4, 14, 25, 28, 25, 26, 30, 30, 30), the round-43 ring-opener numbers (zodiac rings open `ot`/`ok` 27 of 36), and the per-panel word counts below. No text measure has been computed per panel for this round. The per-panel tub counts show that at panel level the drawing step is split over two cuts (light Taurus f71v is 100% tub, dark Taurus f72r1 is 27%), so a second drawing cut is named below in advance.

## Material

- **Corpus 10b** (`data10/corpora10b.json`, view `voynich_all`, `scripts10/lib10.py`, units by `L.tokenize(w, "10b")`), the 12 zodiac panels.
- **Two text streams per panel.**
  - *Labels*: tokens with `lt == "label"` (ZL loci `&Lz` and `@Lz`, the star labels). 350 words: f70v2 35, f70v1 25, f71r 17, f71v 22, f72r1 23, f72r2 31, f72r3 41, f72v3 34, f72v2 31, f72v1 30, f73r 30, f73v 31.
  - *Rings*: tokens with `lt == "circle"` (ZL `@Cc`, the ring texts). 964 words: 96, 61, 73, 78, 82, 82, 123, 84, 77, 74, 66, 68 in the same order.
- **Panel order** (book order = sign order, round 64): 1 f70v2 Pisces, 2 f70v1 dark Aries, 3 f71r light Aries, 4 f71v light Taurus, 5 f72r1 dark Taurus, 6 f72r2 Gemini, 7 f72r3 Cancer, 8 f72v3 Leo, 9 f72v2 Virgo, 10 f72v1 Libra, 11 f73r Scorpio, 12 f73v Sagittarius.
- **Cuts.** Cut k (k = 1..11) splits panels 1..k from k+1..12.
  - **Primary drawing cut: k = 5** (Taurus | Gemini, f72r1 | f72r2, inside the f72r foldout side), as in the review.
  - **Secondary drawing cut: k = 4** (light Taurus | dark Taurus, f71v | f72r1), where the panel-level tub share falls 100% -> 27%.
- **Scribe and physical structure, from the ZL headers** (`data/eva_words.jsonl`): hand is `4` on all 12 panels and Currier language is unassigned on all 12, so neither can vary with any cut; this is reported, not tested. Quire (ZL): J = f70v (panels 1-2), K = f71-f72 (panels 3-10), L = f73 (panels 11-12). Leaf sides: f70v {1,2}, f71r {3}, f71v {4}, f72r {5,6,7}, f72v {8,9,10}, f73r {11}, f73v {12}.
  - Physical cuts: quire boundaries k = 2 and k = 10; leaf-side boundaries k = 2, 3, 4, 7, 10, 11. Cut 5 (the primary drawing cut) is inside a leaf side; cut 4 is a leaf boundary (f71 | f72).

## Measures (per panel, per stream)

Words are 10b `w`; units are 10b `u`.

| id | measure | type |
|---|---|---|
| M1 | o-initial share: first unit is `o` | rate |
| M2 | `ot`/`ok` share: word string starts with `ot` or `ok` (round 43) | rate |
| M3 | -y share: word ends in `y` | rate |
| M4 | -dy share: word ends in `dy` | rate |
| M5 | mean word length in units | scalar |
| M6 | glyph profile: unit unigram + bigram counts (with a word-boundary symbol) | distribution |
| M7 | word-type distribution: word counts | distribution |
| M8 | word-type set (presence) | set |
| M9 | ring opener (rings only, round 43): first word of each ring line with at least 5 words starts `ot`/`ok` | rate over rings |

That is 8 measures x 2 streams + M9 = **17 tests per family**. K39 near-copy rate is not included (it needs page-level K39 machinery; limit).

**Distance between panels.** Rates and scalars: absolute difference of the panel values (each panel counts once, not weighted by words). M6 and M7: Jensen-Shannon distance (square root of the base-2 JS divergence) of the panels' count distributions. M8: Jaccard distance of the type sets.

**Change statistic at a cut.** For a split of the 12 panels into a left set A and right set B: the PERMANOVA pseudo-F on the 12 x 12 distance matrix, F = (SS_T - SS_W) / (SS_W / 10), SS_T = sum over pairs d^2 / 12, SS_W = sum over within-A pairs d^2 / |A| + within-B d^2 / |B|. For a scalar this is the ordinary two-group ANOVA F on panel values.

## Tests

- **T1 rank.** Rank of F at cut 5 among the 11 cuts (and of cut 4). Descriptive: p_rank = (number of cuts with F >= F_5) / 11.
- **T2 panel-exchangeable null (fixed cut 5, primary).** F of the observed left set {panels 1-5} against all C(12,5) = 792 left sets of 5 panels (exact). One-sided upper p. The same for cut 4 (C(12,4) = 495), secondary.
- **T3 leaf-side block null (fixed cut, #293).** The 7 leaf sides are permuted as whole blocks, keeping their internal order (7! = 5,040 orderings, exact); the left set is the first 5 (cut 4: first 4) panels of each ordering. One-sided upper p. The smallest attainable p is about 36/5,040 = 0.007, so T3 cannot pass a 17-test Holm and is used as a gate at 0.05 (below). A quire-block null (3 blocks, 6 orderings) cannot reach p < 0.17 and is not run.
- **T4 scan (any step, anywhere).** S = max over the 11 cuts of F. Null: 10,000 random panel orders (seed 71), the same maximum. One-sided upper p, and the argmax cut. Also reported: F at the physical cuts.
- **Secondary, sign level.** Panels pooled into the 10 signs (Aries, Taurus two panels each); cut after Taurus (3 | 7 signs) against all C(10,3) = 120 left sets (exact). No Holm.
- **Drawing reference.** Tub and nude shares per panel (round 64 `results64/figures.json`) through the same T1-T4. This shows where the drawing step falls under this machinery (cut 4 or 5).
- **Own-shuffle null.** Words shuffled across panels within each stream, 200 seeds (seed 7100+): F at cut 5, mean, sd, z, ratio, and the false-positive rates of T2 and T4.

## Decision rules (fixed now)

Holm at 0.05 over the 17 T2 tests (family A) and separately over the 17 T4 tests (family B).

- **Text steps with the drawing (cut 5).** At least one measure passes T2 Holm, passes T3 at p < 0.05, and cut 5 ranks first or second of 11 (T1). The same rules at cut 4 give "text steps with the drawing at light | dark Taurus" (secondary, reported, not the headline).
- **Text steps, but somewhere else.** A measure passes T4 Holm and its argmax is not 4 or 5. If the argmax is a physical cut (2, 3, 7, 10, 11) this is reported as alignment with leaf side or quire.
- **No step detected.** No measure passes family A or B. This is called informative for a measure only if the positive control (below) locates its planted shift in at least 80% of replicates; otherwise the measure is "uninformative".
- A measure that passes T2 but fails T3 is reported as "panel-level step not robust to the leaf-side block null".

## Controls

All controls run the same code on the real panel structure (12 panels, the real per-panel word counts and ring line lengths).

- **Positive A (issue #295): planted o-initial shift.** A cut k is drawn at random from 1..11 (200 replicates per stream, seed 71000+). In panels right of k each word whose first unit is not `o` is turned into an o-initial word (unit `o` prefixed) with probability 0.15 / (1 - panel rate), raising each right panel's o-initial share by 0.15 in expectation. Reported: share of replicates where T4 p < 0.05 and the argmax equals k ("located"), per stream, for M1 (and what the other measures do). Also 200 replicates planted at k = 5: share passing T2 at the Holm level 0.05/17 and T3 at 0.05. Requirement for M1 to be informative: located >= 80% (scan) and T2 detection at k = 5 >= 80%.
- **Positive B: planted vocabulary shift.** Same design; in panels right of k a fraction r = 0.15 and r = 0.30 of the words is replaced by words drawn at random from non-zodiac Voynich text of the same kind (labels: `lt == "label"` outside the 12 panels; rings: `lt == "circle"` outside the 12 panels). Located rate and k = 5 detection for every measure. The 80% bar at r = 0.30 decides whether a null for M2-M9 is informative.
- **Positive C: two texts spliced.** Latin Bede words fill panels 1-5 and Italian Dante panels 6-12 (word counts as real, consecutive text); and Bede | Caesar (same language). T2 must pass at cut 5 and T4 must locate cut 5 for M5-M8 on Bede | Dante.
- **Negative 1: shuffled panel order.** The real panels in a random order (200 replicates): false-positive rate of T2 (cut 5) and T4 at p < 0.05; must be at most 0.08.
- **Negative 2: words shuffled across panels** (the own-shuffle above, 200 seeds): false-positive rates at p < 0.05 at most 0.08.
- **Language controls (ground rules).** Bede's Latin, Dante's Italian, substitution-encrypted Bede (`L.substitution_encrypt`, seed 1), a Timm-style generated text (`scripts23/sf23/nulls.timm_tokens`, seed 71) and token-shuffled Voynich (negative 2), each dealt as consecutive text into the panel skeleton (same word counts and ring line lengths). Reported: T2 and T4 p per measure. A single continuous text may drift; how often these give p < 0.05 at cut 5 is the drift baseline against which a Voynich pass is read.

## Outputs

`scripts71/lib71.py` (streams, measures, statistics), `710_tests.py` (T1-T4, sign level, drawing reference), `711_controls.py` (positive A-C, negatives, language controls), `712_fig.py` (`results71/step.png`: per-panel values of the main measures and F by cut, with the drawing cut and physical cuts marked). Numbers in `results71/tests.json`, `results71/controls.json`. Report `scripts71/REPORT71_ZODIAC_STEP.md`, verdict first. CPU only, at most 2 threads.

## Limits stated in advance

- Only 12 panels; T2 has 792 distinct left sets (smallest p 0.0013), T3 5,040 orderings with many repeats (smallest p about 0.007), the sign-level test 120 (0.008).
- Hand and Currier language do not vary over the panels, so "aligns with hand" cannot be tested; only leaf side and quire can.
- Label word counts per panel are small (17-41), so label measures are noisy; the positive controls state what size of shift is visible.
- Book order, sign order, gathering order and painter are confounded; a step at a cut cannot be assigned to one of them.
- Panel values are unweighted; a panel with few words has the same weight as one with many.
