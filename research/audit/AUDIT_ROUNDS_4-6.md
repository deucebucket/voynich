> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Independent audit of rounds 4-6 (2026-11-18)

Verbatim final report of an independent Fable auditor. The scripts it used are in `audit/audit46/`. Paths it mentions under a session scratchpad were moved into this folder.

---

# Methodology audit: rounds 4, 5, 6

Nothing in the repo was edited. Scratch code is in `<tmp>` (`a4.py`, `b4.py`, `c4.py`, `a5.py`, `a6.py`). Everything below is CONFIRMED by rerun unless marked SUSPECTED.

## Round 4: unreliable (headline and cadence "below null"); one sub-result partly survives

**1. The "zero slot classes" test has no power.**
- `scripts4/30b_filtered.py:60-64` only counts a minimal pair when two whole lines are identical except for one word.
- I reproduced 834,613 pairs and 0 hits for Voynich. Real language fails the same bar.
- Dante's 446 pairs all come from Gutenberg heading lines ("inferno canto i", which appears 7 times). With lines containing "canto" removed, Dante has 0 slot groups in 5,354 verse lines.
- Latin's 17 pairs come from "bede book i/ii/iii", the liber incipits, and papal letter salutations and date formulas.
- So the test detects boilerplate, not grammar. REPORT4.md:147-158 ("exactly what grammar predicts") and :404-407 ("cleanest negative… not built from reusable frames… at any scale") are unsupported.
- No templated positive control was run.

**2. A looser frame test finds signal in Voynich.**
- I counted local frames (A _ B within a line) that repeat.
- Voynich has 2,007, against 1,738 ± 28 for a page shuffle (about +9.6 sd) and 1,877 ± 26 for a within-line shuffle (about +5 sd).
- Real-to-page-shuffle ratios: Voynich 1.15, Dante 1.21, Latin 1.56. My Dante/Latin shuffle blocks were arbitrary (30 lines and 10 sentences), so treat those two ratios as indicative.
- The project owner's swappability idea was swapped for an unpassable version. The answer at local scale is "weak, but not zero".

**3. Cadence "below the null" is a sample-size artifact.**
- `scripts4/32_cross.py:55-63` draws 10,000 null lines per corpus, while the real corpora have 5,368 Voynich and 1,268 Latin lines. A bigger set gives more attestation.
- With matched sizes over 30 seeds, the Latin null is 12.7% ± 3.9% against the real 11.05%. Shared ≥3 signatures: null 0.9 ± 0.8 against real 1.
- So the result is "at chance", not "BELOW" (REPORT4.md:256-259). The published null is one seed; the Dante null has sd of about 0.03-0.04.

**4. The cadence test has no population.**
- Of the 593 Voynich lines "attested" in Latin, 563 are one-word label lines. For lines of ≥3 words, 3 lines overlap (0.07%).
- It compares whole Voynich lines (7 words, glyph counts) with whole Bede sentences (30.6 words, letter counts).
- The project owner's cross-corpus cadence idea was never tested. Verdict 7 should read "untestable as built", not "no shared cadence".

**5. The length rhythm is lag 1 only.**
- A within-line shuffle gives +0.075 / 0.078 / 0.081 at lags 1-3 (sd about 0.005). Real is +0.141 / 0.080 / 0.068.
- Lags 2-3 are just lines differing in mean word length. Only the lag-1 excess (about +0.066) is real.
- "Positively autocorrelated at all three lags… persistent" (REPORT4.md:292-299) overclaims. The published comparison used a single page-shuffle with no variance.

Sections 2, 5 (lenient) and 8 are honestly flagged as artifacts in the report. No arithmetic bugs found; the numbers reproduce.

**Re-tests**
- Local-frame commutation (A _ B, and A B _) with ≥100 within-line and within-page shuffles, on headings-stripped controls, plus a templated positive control.
- Cadence on word-length n-grams (windows of 3-5 words), z-scored lengths, size-matched nulls, multiple seeds.
- Autocorrelation against a within-line shuffle null.

## Round 5: conclusion solid, reasoning partly wrong

**1. H2 cannot tell forward from backward.**
- Whole-stream reversal gives 2.6225 against ROW 2.6224, and the same holds for all five corpora.
- So the FULL delta measures mixing of two directions, not "un-flipping forward text".
- FULL-A and FULL-B are necessarily equal. The report presents them as two tests (REPORT5.md, verdict 2).
- "Glyphs run forward" is unsupported. "All lines run the same direction" is supported.

**2. The positive control passes, though the script never ran one.**
- I boustrophedon-encoded each corpus and un-flipped it: H2 drops by 0.538 (Voynich), 0.189 (Dante), 0.146 (Bede). The test would have seen real boustrophedon.
- The result also survives phase misalignment, which matters because 148 of 227 pages have more than one paragraph and there are 947 label lines. A randomly phased encoding gives a delta of about 0 under FULL-A/B, not +0.538.

**3. The scope is narrower than stated.**
- Voynich's +0.538 equals its shuffle's +0.547, so the signal is entirely word-internal glyph order.
- This rules out glyph-reversed alternate lines. Word-order-only boustrophedon (the WORD streams) rests on a weak test: diversity saturates at the 1.000 ceiling.

**Re-test:** per-line direction classifier. Train a glyph-bigram model on odd lines, score even lines forward against reversed, and report the fraction preferring forward against a shuffle.

## Round 6: specific kills solid, "family verdict" false

**1. The general claim is wrong.**
- "Unreachable by ANY per-word mangling" (REPORT6.md, "The family verdict" and Scope) holds only for deterministic, injective, boundary-preserving transforms.
- One-to-many: a free-variation suffix from 3 options takes Latin from 0.900 to 1.000 and Italian from 0.807 to 0.918. With 2 options Latin reaches 0.957; with 3 options at 50% it reaches 0.964. That brackets Voynich's 0.972.
- Boundary-altering: splitting words gives 0.50-0.67; respacing every 4 letters gives Latin 0.918 and Italian 1.000.
- Many-to-one: truncating to 3 letters gives Latin 0.849.
- The four tested transforms are all near-bijective, so their flat diversity is a tautology, not evidence.

**2. A factual error.**
- "No corpus… has produced 0.972 except Voynich and its own shuffle": Voynich's shuffle gives 1.000. Stanza-shuffled Dante gives 0.968 ± 0.004.

**3. The metric saturates.**
- The median over types with count ≥5 hits the 1.000 ceiling for the Voynich and Latin shuffles. So 0.972 means "slightly below random", and has little resolution.

**4. The length and ending kills are valid only under narrow assumptions.**
- They assume a literal two-letter "ay", a one-letter-to-one-glyph cipher, and Latin or Italian plaintext.
- "Any plaintext comes out 2 longer" ignores one-glyph suffixes, conditional suffixes and verbose or abbreviating ciphers.
- A single-glyph suffix variant would land near Voynich's 40% y-final share and was not tested (SUSPECTED relevance).

**5. Wording and controls.**
- "Yes, we are sure" overclaims.
- No positive control exists: the round is a profile mismatch against two plaintexts, not a detector.

**Re-test:** build a ludling grid (one-glyph or conditional suffix, 2-3 free variants, syllable infix, word-splitting, other plaintexts) and try to fit length, final-glyph share, H2 and diversity jointly. Report the nearest miss.

## Beyond these rounds

- **Neighbor diversity** (round 2, reused in 3, 5, 6, 8) is a ceiling-saturated median with no per-corpus shuffle baseline. Every "0.972 vs 0.900" argument should be restated as a gap to each corpus's own shuffle, with variance.
- **Round 3 / README "glyphs run forward"** rests on the same direction-symmetric H2. Round 3 itself notes MIRROR-FULL equals ROW.
- **Controls contain Gutenberg boilerplate.** English headings and tables of contents are in the Dante and Bede corpora (`scripts2/10_build_corpora2.py`). This contaminates any repetition statistic.
- **Bede "lines" are 30-word sentences** against 7-word Voynich lines, which confounds every line-level comparison.
- **Nearly every null is a single seed.**
