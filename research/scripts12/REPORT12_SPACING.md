> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 12: are the words formatted right? (issue #65)

Tests of the project owner's three hypotheses about the Voynich word carving. No decipherment claim is made and no meaning is assigned to anything. Every number is a statistic against controls.

## The project owner's words

> [project hypothesis, see Research Questions in the ledger]

- **(A) Respacing:** the written spaces are not the plaintext's word boundaries.
- **(B) Within-unit scrambling:** letters are rearranged inside or across units.
- **(C) Marker glyphs:** some glyphs are split markers or nulls, not letters (`qo`, `n`, `y`, gallows, line-initial glyphs).

## Verdicts

| | Verdict | Key numbers |
|---|---|---|
| **A, strong form** (spaces unrelated to the units of the glyph stream) | **Fails** | Blind segmenter finds the written spaces: boundary F1 0.67 to 0.69, against 0.59 to 0.69 on Latin and Italian and a chance band of 0.26. Across/within MI ratio 0.137, against 0.98 to 1.01 for 30 random respacings of Voynich itself. |
| **A, local form** (some spaces are wrong) | **Supported for the uncertain spaces** | Uncertain spaces carry MI 0.63 bits, between certain spaces (0.23) and word-interior pairs (1.57). The joined form is a written word type for 42.8% of uncertain spaces, 5.9% of certain ones (shuffle null 8.1%, z +74). |
| **A, unit form** (the units are consistent syllables or word groups, not words) | **Untested by the segmenter** | Syllable-split Latin and Italian score the same F1 (0.54 to 0.69) as real words. The segmenter finds consistent units; it cannot say what kind. |
| **B, random scrambling** (per token, per type, across words) | **Fails** | Scrambling raises H2 to 3.8 to 3.9 and drops within-word MI to 0.05 to 0.20. Voynich has H2 2.59 and within-word MI 1.49, and sits 621 null sd above its own glyph shuffle. |
| **B, strict sorting / alphagram** (any key) | **Fails as stated, and is the nearest miss** | Sorted text has order consistency 1.000 and anagram share 0.000. Voynich has 0.869 and 0.313. Languages have 0.63 to 0.66 and 0.05 to 0.14. |
| **B, reversal** | **Not rejectable** | Visible only through direction-dependent statistics. Without knowing the language's direction there is nothing to compare to. |
| **C, strip test** | **Fails for every class and combination** | Best subset (`qo`+`n`+`y`) moves the distance to language from 6.44 to 4.89. Deleting the same number of glyphs at random gets to 3.29 to 3.36. Languages are at 0.98 or less. |
| **C, markers as split points** | **Fails** | Splitting at `qo`, `n` or `y` instead of at the spaces gives distance 7.9 to 15.9 (written spaces: 6.44). |
| **C, line-initial glyphs** | **Partial signal, criterion not met** | Deleting the first glyph of line-initial words raises their known-type share from 0.702 to 0.810. The same deletion lowers it for second words (0.874 to 0.733) and destroys it in language (0.79 to 0.07). The stripped share does not reach the 0.874 baseline. |

**Joint fit.** Voynich is consistent with none of the 90 transforms and combinations. The nearest is alphabetically sorted Latin (Bede) at 2.60 spreads on the core set, with 0 of 9 statistics inside the 95% band. Untransformed languages are 5.66 to 6.50 away, and the four languages are 0.79 to 2.12 from each other.

## Method

### Data and controls
- `voynich_running` from `data10/` (34,873 tokens, 148,658 glyphs, round 1 glyph tokenizer) and the four language texts through `lib10`.
- **Language samples.** Each seed takes the full cleaned text rotated to a seeded random start, applies the transform, and lays the first 34,873 written units on the Voynich page and line skeleton (pages in seeded order). Every control therefore has the Voynich token count, which matters for TTR and next-word entropy.
- **Nulls.** Every Voynich number has own-shuffle nulls from `lib10.null_dist` with 30 seeds (`within_page`, `within_line`, `glyph_within_word`).

### Statistics
| Name | Definition |
|---|---|
| `mi_ratio`, `mi_within` | MI between adjacent glyphs inside words, and between the last glyph of a word and the first of the next on the same line. Miller-Madow corrected. Ratio is across / within. |
| `rigidity` | Round 7 positional boundness: occurrence-weighted mean of each glyph's largest initial/medial/final share, glyphs with 50 or more occurrences. |
| `h2` | `lib10.H2`. |
| `wl_mean`, `wl_sd` | Word length in glyphs. |
| `nwce_ratio` | `lib10.next_word_cond_entropy` divided by its within-page shuffle mean. |
| `ttr`, `hapax` | `lib10.type_token_ratio`, `lib10.hapax_share`. |
| `h_first`, `h_last` | Entropy of the word-initial and word-final glyph. Extended set. |
| `order_consistency` | Share of ordered glyph pairs inside words that agree with the best single glyph order found. Sorted text scores 1. Extended set. |
| `anagram_share` | Share of word types with an anagram among the types. Extended set. |
| `doubled_rate` | Share of within-word adjacent pairs with equal glyphs. Extended set. |

The first nine are the **core set** (the statistics the brief asked for). The last five are extra detectors added for B.

### Transforms (positive controls)
- **A, 13:** random spaces; all spaces shifted by +1, -1, +2; fixed chunks of 4; chunks with Voynich word lengths; 10% and 30% of spaces deleted; 30% of words cut in two; deterministic syllable split; short words attached to the next word; 20% and 50% of spaces off by one.
- **B, 14:** random order per token (100% and 30%); fixed random order per word type; alphabetical sort; sort by a random glyph key; reverse; rotate by one; fixed permutation per length; vowels first; consonants first; one adjacent swap; letters shuffled across word pairs and across 8-word runs with lengths kept; edge letters swapped across spaces.
- **C, 9:** prefix marker; suffix marker; both; Voynich-like incidence (prefix on 15% of words, two suffix markers on 40% and 16%), random per token and fixed per type; a null after every 3rd glyph; random nulls at 10%; a marker that replaces every space, with the written spaces then placed by Voynich-length chunks or at random.
- **Combinations, 54:** every pair and triple over A {syllable, merge short, Voynich chunks} x B {alpha, key sort, vowels first} x C {both, edge classes random, edge classes by type}. Order: scramble inside true words, then add markers at true word edges, then move the spaces.

## Pass/fail criteria (written before the tests were run)

Quoted from `scripts12/spacing/criteria.py`.

- **Detection.** "A statistic k detects transform T on language L if the 95% band (2.5 to 97.5 percentile over 30 seeded text windows) of T-applied L does not overlap the band of untransformed L, and the two means differ by more than 3 pooled standard deviations. T is VISIBLE if at least one statistic detects it on all four language corpora, PARTLY VISIBLE if on one to three, and BLIND otherwise. A blind transform cannot be rejected or supported for Voynich by this battery and is reported as untested."
- **Consistency.** "Voynich is consistent with transform T (or combination) if, for at least one language L, every statistic of the set falls inside the 95% band of T-applied L over 30 seeds. Reported for the core set (9 statistics) and the extended set (14). Anything else is a fail; the number of statistics inside the band and the joint distance are reported so the size of the miss is visible."
- **A1, random respacing.** "Voynich's written spaces are distinguishable from random placement if its across/within MI ratio lies below the minimum of 30 seeded random respacings of Voynich itself (same number of words per line). Positive control: the same must hold for each language, and respaced language must sit near ratio 1."
- **A2, segmentation.** "The segmenter is VALID if its boundary F1 on de-spaced Latin and Italian is at least 0.50 and exceeds the 97.5th percentile of its agreement with randomly respaced boundaries (30 seeds) on every language corpus. Given a valid segmenter: hypothesis A in its strong form (written spaces unrelated to the structural units of the glyph stream) FAILS if Voynich's boundary F1 against its written spaces is at or above the lowest language F1; it is SUPPORTED if Voynich's F1 is inside the random-respacing band; in between is reported as partial. The shift profile (F1 against written spaces moved by -2..+2 glyphs) must peak at 0 for unshifted text and at k for the shift-k control. Uncertain spaces: reported as segmenter recall on uncertain versus certain spaces; a recall gap larger than the spread over the sampler seeds counts as a difference."
- **B1, sorting.** "Sorted text has order consistency 1 by construction (every word is in canonical order under one glyph order) and no two word types that are anagrams of each other. Voynich is consistent with strict sorting only if its order consistency is inside the band of sorted Latin/Italian (expected >= 0.999) AND its anagram share is inside that band (expected 0)."
- **B2, other scrambles.** "The CONSISTENCY criterion above, per transform. Transforms that the DETECTION step finds blind are listed as untested."
- **C1, strip test.** "A candidate class M is SUPPORTED as markers if stripping M moves the Voynich stream toward the language values on the light set (H2, word length mean and sd, edge rigidity, MI ratio, within MI): the joint distance to the language reference must fall by more than the 97.5th percentile of 30 random removals of the same number of glyphs. M EXPLAINS the anomaly only if the stripped stream's distance falls inside the range of the four untransformed languages. Positive control: planted-marker Latin/Italian must return to its original values exactly when the planted markers are stripped, and a blind greedy search (strip the glyph that most reduces distance, repeat) must select exactly the planted markers; the rate at which it does is the test's power, and the rate at which it strips a glyph from unmarked language is its false-positive rate."
- **C2, line-initial.** "Statistic: share of line-initial word tokens whose type also occurs away from line start, before and after removing the first glyph. Line-initial markers are SUPPORTED if stripping raises that share by more than the same strip applied to second-position words raises theirs, and the stripped share reaches the second-position baseline. Positive control: a random letter planted before each line's first word in Latin/Italian."
- **Joint fit.** "Distance D(T, L) = sqrt(mean_k z_k^2), z_k = (Voynich_k - mean of T-applied L over 30 seeds) / s_k, where s_k is the standard deviation of statistic k over all 120 untransformed language samples (4 languages x 30 seeds). The unit is therefore 'spreads between ordinary languages'. For reference the distance of each untransformed language to the other three is reported. The nearest (T, L) is the nearest miss."

One wording change was made after the criteria were written: "spread over 5 sampler seeds" became "spread over the sampler seeds" when the run was cut to 3 sampler seeds (see Deviations).

## Baseline values

| Statistic | Voynich | Bede | Caesar | Dante | Decameron | Spread s_k |
|---|---|---|---|---|---|---|
| `mi_ratio` | 0.137 | 0.048 | 0.048 | 0.172 | 0.117 | 0.053 |
| `mi_within` (bits) | 1.490 | 0.634 | 0.738 | 0.823 | 0.871 | 0.091 |
| `rigidity` | 0.797 | 0.687 | 0.689 | 0.565 | 0.616 | 0.052 |
| `h2` (bits) | 2.590 | 3.478 | 3.446 | 3.380 | 3.334 | 0.057 |
| `wl_mean` | 4.263 | 6.037 | 6.156 | 3.957 | 4.562 | 0.949 |
| `wl_sd` | 1.546 | 2.880 | 2.914 | 2.251 | 2.659 | 0.266 |
| `nwce_ratio` | 0.971 | 0.933 | 0.920 | 0.914 | 0.890 | 0.016 |
| `ttr` | 0.201 | 0.290 | 0.243 | 0.186 | 0.148 | 0.055 |
| `hapax` | 0.680 | 0.642 | 0.588 | 0.620 | 0.556 | 0.034 |
| `h_first` (bits) | 3.556 | 3.999 | 4.067 | 4.027 | 4.019 | 0.026 |
| `h_last` (bits) | 2.501 | 3.303 | 3.271 | 2.926 | 2.693 | 0.254 |
| `order_consistency` | 0.869 | 0.628 | 0.649 | 0.663 | 0.660 | 0.014 |
| `anagram_share` | 0.313 | 0.070 | 0.048 | 0.142 | 0.067 | 0.036 |
| `doubled_rate` | 0.081 | 0.020 | 0.023 | 0.041 | 0.047 | 0.012 |

Language columns are means over 30 seeded samples.

### Voynich against its own shuffles (30 seeds each)

| Statistic | Real | Within-page word shuffle | z | Glyph shuffle inside words | z |
|---|---|---|---|---|---|
| `mi_across` (bits) | 0.204 | 0.008 ± 0.0008 | +234 | 0.029 ± 0.0016 | +107 |
| `mi_within` (bits) | 1.490 | unchanged | | 0.356 ± 0.0018 | +621 |
| `mi_ratio` | 0.137 | 0.005 ± 0.0006 | +234 | 0.082 ± 0.0045 | +12 |
| `h2` | 2.590 | 2.659 ± 0.0006 | -115 | 3.767 ± 0.0015 | -797 |
| `rigidity` | 0.797 | unchanged | | 0.539 | +10,360 |
| `nwce` (bits) | 4.424 | 4.556 ± 0.0035 | -37 | 2.136 ± 0.0026 | +882 |
| `ttr` | 0.201 | unchanged | | 0.508 ± 0.0009 | -340 |
| `order_consistency` | 0.869 | unchanged | | 0.507 ± 0.0008 | +452 |
| `anagram_share` | 0.313 | unchanged | | 0.798 ± 0.0005 | -1,010 |
| `h_first` / `h_last` | 3.556 / 2.501 | unchanged | | 4.005 / 4.004 | -79 / -298 |

- Word length and its sd are unchanged by all three shuffles.
- The across-space MI of 0.204 bits is 234 sd above the word shuffle: the last glyph of a word predicts the first glyph of the next word far more than word frequencies alone would give.

## Positive controls: what the battery can see

- **All 90 transforms and combinations are visible** under the detection criterion, on the core set alone. The only blind entry is the untransformed text.
- **This is partly an artefact of tight bands.** The 30 seeds are rotations of one text, so band widths are small and tiny shifts count as detected. Read "visible" as "moves a statistic reproducibly", not "easy to see".
- **Reversal is the weak case.** It is detected only by `h_first`, `h_last` and `mi_ratio` (and `h2` on 3 of 4 languages by a hair). All of those just swap roles between the two word edges. Without a known language there is no reference direction, so reversal cannot be rejected for Voynich.
- **Lossless per-word permutations** (reverse, rotate, key permutation, vowel split, per-type scramble) leave word length, TTR, hapax and next-word entropy exactly unchanged, as they must.

| Transform on Bede | `mi_ratio` | `mi_within` | `h2` | `rigidity` | `ttr` | `order_consistency` | `anagram_share` |
|---|---|---|---|---|---|---|---|
| none | 0.048 | 0.634 | 3.478 | 0.687 | 0.290 | 0.628 | 0.070 |
| A random spaces | 1.001 | 0.466 | 3.478 | 0.696 | 0.597 | 0.514 | 0.233 |
| A Voynich-length chunks | 1.003 | 0.467 | 3.477 | 0.539 | 0.587 | 0.528 | 0.561 |
| A syllable split | 0.441 | 0.709 | 3.474 | 0.594 | 0.042 | 0.724 | 0.405 |
| A short words attached | 0.039 | 0.597 | 3.479 | 0.721 | 0.379 | 0.615 | 0.074 |
| B random per token | 0.054 | 0.054 | 3.907 | 0.670 | 0.700 | 0.505 | 0.748 |
| B fixed scramble per type | 0.109 | 0.077 | 3.890 | 0.670 | 0.290 | 0.517 | 0.068 |
| B across 8-word runs | 2.956 | 0.001 | 3.943 | 0.670 | 0.835 | 0.505 | 0.253 |
| B alphabetical sort | 0.010 | 1.422 | 2.818 | 0.790 | 0.280 | 1.000 | 0.000 |
| B key sort | 0.007 | 1.419 | 2.846 | 0.782 | 0.280 | 1.000 | 0.000 |
| B reverse | 0.028 | 0.634 | 3.497 | 0.687 | 0.290 | 0.628 | 0.070 |
| C prefix and suffix marker | 0.000 | 0.621 | 2.935 | 1.000 | 0.290 | 0.783 | 0.070 |
| C Voynich-like edge classes | 0.019 | 0.634 | 3.605 | 0.810 | 0.454 | 0.700 | 0.041 |
| **Voynich** | 0.137 | 1.490 | 2.590 | 0.797 | 0.201 | 0.869 | 0.313 |

## Hypothesis A: respacing

### A1. Random and shifted spaces (criterion A1: Voynich's spaces are not random)

| Corpus | Real `mi_ratio` | Random respacing, 30 seeds | All spaces +1 | All spaces -1 | 20% off by one |
|---|---|---|---|---|---|
| Voynich | 0.137 | 0.981 to 1.005 | 0.905 | 1.048 | 0.458 to 0.471 |
| Bede | 0.038 | 0.962 to 1.020 | 2.786 | 1.776 | 0.248 to 0.273 |
| Caesar | 0.049 | 0.956 to 1.013 | 2.635 | 1.656 | 0.258 to 0.281 |
| Dante | 0.183 | 0.978 to 1.017 | 2.048 | 0.985 | 0.443 to 0.461 |
| Decameron | 0.114 | 0.971 to 1.011 | 2.354 | 0.842 | 0.353 to 0.375 |

(This table uses the `lib10` matched corpora, so the language values differ slightly from the 30-sample means above.)

- The control behaves as required: respaced language sits at ratio 1.
- Voynich's written spaces are where glyph dependence breaks, and moving them by one glyph in either direction destroys that.
- A 20% rate of off-by-one spaces would already triple Voynich's ratio. A large rate of misplaced spaces is out.

### A2. Unsupervised segmentation of de-spaced text

Two segmenters, both blind to the spaces. Line ends and `brk` gaps are given as utterance ends; only interior boundaries are scored.
- **DP:** Dirichlet-process unigram model (Goldwater, Griffiths & Johnson 2009), Gibbs sampling with annealing, 300 sweeps, in Rust (`scripts12/segment_rs`).
- **Branching:** branching entropy, a boundary at each local maximum of forward plus backward successor entropy.

| Corpus | DP F1 (3 sampler seeds) | DP precision / recall | DP exact-word F1 | Branching F1 | Chance F1, 97.5th pct (DP / branching) |
|---|---|---|---|---|---|
| Bede | 0.587, 0.590, 0.590 | 0.43 / 0.93 | 0.23 | 0.510 | 0.206 / 0.208 |
| Caesar | 0.632, 0.629, 0.625 | 0.48 / 0.94 | 0.27 | 0.531 | 0.200 / 0.209 |
| Dante | 0.672, 0.673, 0.670 | 0.55 / 0.87 | 0.36 | 0.497 | 0.289 / 0.277 |
| Decameron | 0.685, 0.677, 0.676 | 0.55 / 0.90 | 0.38 | 0.530 | 0.249 / 0.247 |
| **Voynich** | **0.688, 0.670, 0.671** | **0.57 / 0.88** | **0.35** | **0.630** | 0.263 / 0.265 |

- **Validity.** DP passes (F1 0.59 to 0.69, far above chance). Branching entropy is marginal: Dante is 0.497, a hair under the 0.50 bar. It is reported as support only.
- **The segmenter over-cuts.** It finds 87 to 94% of true spaces but also cuts inside words (predicted units average 2.6 to 3.3 letters). It is a detector of where boundaries are, not a word recogniser.
- **Result.** Voynich F1 is at or above every language. By criterion A2 the strong form of A fails.

**Shift profile (DP F1 against the spaces moved by k glyphs).**

| Corpus | k=-2 | k=-1 | k=0 | k=+1 | k=+2 |
|---|---|---|---|---|---|
| Bede | 0.198 | 0.100 | 0.587 | 0.061 | 0.146 |
| Decameron | 0.203 | 0.158 | 0.685 | 0.091 | 0.189 |
| Voynich | 0.193 | 0.094 | 0.688 | 0.142 | 0.203 |
| Bede with spaces shifted +1 | 0.10 | 0.59 | 0.06 | 0.15 | 0.19 |
| Voynich with spaces shifted +1 | 0.09 | 0.69 | 0.14 | 0.20 | 0.22 |

The peak is at 0 for every real text and moves to the planted offset in the shift controls.

**Respaced controls (DP F1 against the respaced spaces, same glyph stream).**

| Respacing | Bede | Caesar | Dante | Decameron | Voynich |
|---|---|---|---|---|---|
| real spaces | 0.587 | 0.632 | 0.672 | 0.685 | 0.688 |
| random | 0.202 | 0.198 | 0.287 | 0.247 | 0.260 |
| 50% off by one | 0.335 | 0.353 | 0.399 | 0.393 | 0.402 |
| 30% deleted | 0.455 | 0.492 | 0.533 | 0.542 | 0.545 |
| 30% of words cut | 0.565 | 0.598 | 0.637 | 0.641 | 0.648 |
| short words attached | 0.538 | 0.578 | 0.547 | 0.586 | 0.650 |
| syllable split | 0.546 | 0.544 | 0.691 | 0.636 | not applicable |

- **Blind spot.** Syllable-split language scores as well as real words, and attaching short words costs only 0.05 to 0.13. The segmenter cannot tell words from consistent sub-word units or from words with clitics attached.
- So the result is: the written spaces mark real units of the glyph stream. Whether those units are words, syllables or groups is not decided here.

**Voynich nulls for the segmenter (`lib10.null_dist`, 30 seeds).**

| Null | DP F1 real | Null mean ± sd | z | Branching F1 real | Null | z |
|---|---|---|---|---|---|---|
| glyph shuffle inside words | 0.688 | 0.434 ± 0.001 | +259 | 0.630 | 0.354 ± 0.003 | +83 |
| within-line word shuffle | 0.688 | 0.744 ± 0.003 | -19 | 0.630 | 0.682 ± 0.002 | -34 |

- The spaces are found through glyph order inside words, not just glyph content.
- Shuffling word order makes the spaces **easier** to find (recall 0.877 real, 0.967 shuffled). In the real text some neighbouring words stick together. That matches the across-space MI excess and the uncertain-space result below. The same null was not run on the languages, so its size has no language reference.

### A3. Uncertain spaces

`voynich_running` has 2,446 uncertain spaces (2,433 usable pairs after the adjacency rule). `voynich_all` has 2,728. The brief's figure of 2,748 does not match either `lib10` view; it may count the raw transcription records.

**Do uncertain spaces behave like word-interior transitions?** Partly.

| Measure | Word-interior pairs | Uncertain spaces | Certain spaces |
|---|---|---|---|
| Glyph MI, equal sample of 2,433 pairs (bits) | 1.572 ± 0.025 (30 subsamples) | 0.626 | 0.233 ± 0.016 (30 subsamples) |
| Glyph MI, bias-corrected, full sample | 1.490 | 0.585 | 0.170 |
| Share classified word-interior (held-out bigram classifier) | 92.9% | 26.3% | 3.6% |
| Mean classifier score (bits, positive = interior-like) | +6.54 | -1.72 | -5.90 |
| Joined form is a written word type | | 42.8% | 5.9% |
| Same, within-line shuffle null (30 seeds) | | 8.1% ± 0.5% (z +74) | 4.8% ± 0.1% (z +11) |
| Mean count of the joined form | | 15.5 (null 1.3) | 0.88 (null 0.55) |
| Segmenter recall (DP, 3 seeds) | | 66.8%, 68.8%, 67.8% | 89.5%, 87.7%, 87.7% |
| Segmenter recall (branching) | | 66.4% | 83.2% |

- Uncertain spaces sit **between** the two classes on every measure. About a quarter look like word-interior transitions; most still look like spaces.
- The recall gap (about 20 points) is ten times the spread over sampler seeds, so by the criterion it is a difference.
- On `voynich_all` (2,713 usable uncertain pairs) the numbers are the same: MI 0.605 against 0.234 and 1.532; 25.2% interior-like against 4.0%; joined form attested 42.7% against 6.3%.
- A mixture reading fits: a share of the uncertain spaces are not boundaries. With an interior rate of 92.9% and a space rate of 3.6%, 26.3% corresponds to roughly a quarter of them, about 600 of 2,446. That is an estimate from one classifier, not a count.

**Collocations, split and joined** (pairs with 8 or more occurrences, lift over 30 within-line shuffles).

| | As written | Uncertain spaces joined |
|---|---|---|
| Pairs with count 8 or more | 117 | 67 |
| Share of top-25 pair occurrences on uncertain spaces | 38.0% | 0 |

Top pairs as written:

| Pair | Count | On uncertain spaces | Lift | Joined form count |
|---|---|---|---|---|
| `r aiin` | 22 | 10 | 7.2 | 63 |
| `l keedy` | 8 | 6 | 6.9 | 37 |
| `o l` | 21 | 16 | 6.6 | 531 |
| `or aiiin` | 9 | 3 | 6.4 | 1 |
| `s aiin` | 58 | 28 | 6.4 | 122 |
| `or aiin` | 54 | 26 | 6.3 | 31 |
| `r ain` | 13 | 6 | 5.4 | 22 |
| `shey qokey` | 8 | 0 | 5.3 | 0 |
| `or ain` | 12 | 8 | 5.2 | 15 |
| `qokain chckhy` | 10 | 0 | 5.1 | 0 |

Top pairs with uncertain spaces joined:

| Pair | Count | Lift | Joined form count |
|---|---|---|---|
| `r aiin` | 9 | 8.2 | 61 |
| `or aiin` | 26 | 6.6 | 57 |
| `s aiin` | 25 | 6.4 | 143 |
| `qokain chckhy` | 9 | 4.8 | 0 |
| `sheedy qokeedy` | 8 | 4.5 | 0 |
| `dain chey` | 8 | 3.8 | 1 |
| `qol chedy` | 14 | 3.7 | 12 |
| `s or` | 9 | 3.6 | 45 |
| `ar aiin` | 12 | 3.6 | 17 |
| `ol cheey` | 9 | 3.5 | 13 |

- The controller's probe is confirmed with nulls: joining uncertain spaces removes 50 of 117 frequent pairs, and `o l`, `l keedy`, `r ain`, `or ain` leave the list.
- **`s aiin`, `or aiin` and `r aiin` stay on top even on certain spaces only**, with the same lift (6.4 to 8.2), and their joined forms are common (`saiin` 143, `oraiin` 57, `raiin` 61 after joining). The split-word pattern is not confined to spaces the transcriber flagged.
- Pairs with no joined form (`shey qokey`, `qokain chckhy`, `sheedy qokeedy`) survive. Those are word pairs, at lifts of 4 to 5.
- Joining the uncertain spaces does not move the corpus toward language: core distance to the nearest language is 5.77 joined, 5.66 as written. Next-word entropy of the joined text is 4.069 against a within-page shuffle of 4.159 ± 0.005 (z -19.7, ratio 0.978).

## Hypothesis B: scrambling

### B1. Sorting / alphagram (Hauer & Kondrak's assumption, `ledger/claims/hauer-kondrak-hebrew-anagram.md`)

| | `order_consistency` | `anagram_share` | `doubled_rate` | `h_first` |
|---|---|---|---|---|
| Sorted Latin or Italian (alphabetical or any key), band over 30 seeds | 1.000 to 1.000 | 0.000 to 0.000 | 0.18 | 2.5 to 3.1 |
| Untransformed languages | 0.628 to 0.663 | 0.048 to 0.142 | 0.020 to 0.047 | 4.00 to 4.07 |
| Voynich | 0.869 | 0.313 | 0.081 | 3.556 |
| Voynich, glyphs shuffled inside words (30 seeds) | 0.507 | 0.798 | 0.048 | 4.005 |

- **Strict sorting fails by criterion B1.** 31.3% of Voynich word types have an anagram partner among the types; a sorted text has none. 13.1% of ordered glyph pairs violate the best single glyph order; a sorted text has none.
- **It is still the nearest transform.** Voynich's order consistency is 15 to 17 language spreads above every language and 452 null sd above its own glyph shuffle. Voynich words are far more position-ordered than language and far less than sorted text.
- Sorting also predicts too many doubled glyphs (0.18 against 0.081) and a much lower first-glyph entropy.
- For the ledger: Hauer & Kondrak's free-anagram decoding is invariant to within-word order, so it never used this information. The within-word order they discarded is the strongest structure in the text (z +621 on within-word MI).

### B2. Other scrambles (criterion: consistency bands)

No scramble passes. Nearest language and miss, core set:

| Transform | Nearest language | Core distance | In band (of 9) | Why it misses |
|---|---|---|---|---|
| alphabetical sort | Bede | 2.60 | 0 | `wl_sd`, `h2` 2.82 against 2.59 |
| key sort | Bede | 2.69 | 1 | same |
| reverse | Decameron | 5.75 | 0 | no change from plain language |
| rotate by one | Italian | 7.03 | 0 | `h2` rises |
| consonants first / vowels first | Italian | 7.07 / 7.14 | 0 | `h2`, `mi_within` |
| 30% of tokens scrambled | Italian | 7.45 | 0 | `h2` rises, types multiply |
| one adjacent swap per word | Italian | 8.10 | 1 | same |
| fixed permutation per length | Italian | 9.00 | 1 | `mi_within` falls |
| fixed scramble per type | Italian | 9.15 | 1 | `mi_within` 0.08 to 0.20 |
| random per token | Italian | 9.75 | 0 | `h2` 3.9, `mi_within` 0.05 to 0.13 |
| across word pairs | Italian | 10.61 | 0 | within-word structure gone |
| across 8-word runs | Italian | 12.30 | 0 | `mi_within` 0.001 |
| edge letters swapped across spaces | Caesar | 8.05 | 0 | `mi_ratio` rises |

- Every scramble except sorting moves language **away** from Voynich: scrambling adds disorder inside words, and Voynich has more within-word order than language, not less.
- Moving letters across word boundaries is the worst fit of all: it erases within-word dependence, which is Voynich's strongest feature.

## Hypothesis C: marker glyphs

### C1. Positive controls

Reference: the light set (`h2`, `wl_mean`, `wl_sd`, `rigidity`, `mi_ratio`, `mi_within`), distance to the nearest language. For controls the text's own language is excluded from the reference, so an unmarked language starts at 0.53 (Latin) or 0.98 (Italian).

| Planted markers | Exact recovery when stripped | Distance before / after planting (Bede) | Blind search finds all planted (of 20) | Blind search returns exactly the planted set (of 20) |
|---|---|---|---|---|
| prefix on every word | yes | 0.53 / 1.73 | 20 | 10 |
| suffix on every word | yes | 0.53 / 1.67 | 20 | 10 |
| both | yes | 0.53 / 4.54 | 20 | 10 |
| null after every 3rd glyph | yes | 0.53 / 2.17 | 20 | 10 |
| random nulls, 10% | yes | 0.53 / 2.28 | 10 | 10 |
| Voynich-like edge classes, random | yes | 0.53 / 1.60 | 5 | 5 |
| Voynich-like edge classes, by type | yes | 0.53 / 1.53 | 5 | 5 |
| marker replaces spaces, Voynich-length chunks | yes (split at marker) | 0.53 / 6.64 | 20 (split search) | 20 |
| marker replaces spaces, random spaces | yes (split at marker) | 0.53 / 9.25 | 20 (split search) | 20 |
| no markers (false positives) | | | strips a real letter in 10 of 20 | |

Five seeds per language for the blind search.

- **Stripping the right glyphs restores the original exactly** in every case. The strip test itself is sound when the candidates are named in advance, which is how the project owner posed it.
- **The blind search is weak.** It always finds markers that sit on every word. It finds Voynich-like partial markers only in Bede (5 of 20). It strips `u` from every Caesar sample and `t` or `c` from every Decameron sample whether or not markers were planted.
- **Why partial markers are hard:** at Voynich-like incidence they move language by only 0.03 to 1.1 distance units. That is also the point: markers at the rate of `qo`, `n` and `y` cannot turn a language into something 6.4 units away.
- **A marker that replaces spaces is found 40 of 40 times** by the split search and recovery brings the distance back to 0.6 to 1.2.

### C2. Voynich strip test (criterion C1)

Written Voynich is at distance 6.44. All 31 subsets of the five classes were run, plus an extended gallows class (`t k p f cth ckh`, and `tch pch fch` reduced to `ch`).

| Stripped | Glyphs removed | Distance | Random removal of the same size, 95% band (30 seeds) | `h2` | `wl_mean` | `rigidity` | `mi_ratio` | `h2` of glyph-shuffle null |
|---|---|---|---|---|---|---|---|---|
| nothing | 0 | 6.44 | | 2.590 | 4.26 | 0.797 | 0.137 | 3.77 |
| `qo` | 5,219 | 6.26 | 5.64 to 5.68 | 2.595 | 4.12 | 0.756 | 0.127 | 3.68 |
| `n` | 5,813 | 5.61 | 5.56 to 5.60 | 2.685 | 4.10 | 0.750 | 0.147 | 3.72 |
| `y` | 16,082 | 5.91 | 4.33 to 4.38 | 2.664 | 3.83 | 0.734 | 0.139 | 3.71 |
| gallows `t k p f` | 14,455 | 6.14 | 4.50 to 4.56 | 2.581 | 3.85 | 0.783 | 0.135 | 3.54 |
| line-initial glyph | 4,129 | 6.54 | 5.79 to 5.82 | 2.573 | 4.16 | 0.792 | 0.137 | 3.73 |
| `qo`+`n` | 11,032 | 5.43 | 4.89 to 4.94 | 2.693 | 3.95 | 0.706 | 0.138 | 3.63 |
| `n`+`y` | 21,895 | 5.03 | 3.74 to 3.81 | 2.773 | 3.66 | 0.679 | 0.150 | 3.66 |
| `qo`+`n`+`y` (best) | 27,114 | 4.89 | 3.29 to 3.36 | 2.778 | 3.52 | 0.641 | 0.139 | 3.57 |
| `n`+`y`+gallows | 36,350 | 4.89 | 2.67 to 2.72 | 2.749 | 3.26 | 0.657 | 0.157 | 3.41 |
| all five | 43,939 | 5.43 | 2.23 to 2.29 | 2.663 | 3.07 | 0.613 | 0.108 | 3.27 |
| extended gallows | 16,198 | 6.79 | 4.31 to 4.37 | 2.474 | 3.80 | 0.775 | 0.129 | 3.41 |

- **No class and no combination is supported.** In every one of the 33 runs, stripping the candidates moves the stream toward language **less** than deleting the same number of glyphs at random. `n` alone is the closest call (5.61 against 5.56 to 5.60) and still misses.
- **None explains the anomaly.** The best stripped stream is at 4.89. Languages are at 0.98 or less.
- **H2 barely moves.** The best case reaches 2.78 bits against 3.33 to 3.48 for language. Stripping gallows lowers it.
- **The candidates are not special among glyphs.** Stripping single glyphs, ranked by distance: `a` 4.74, `i` 5.56, `n` 5.61, `o` 5.74, `k` 5.83, `y` 5.91, `r` 5.96, ..., `qo` 6.26 (12th of 20). A blind greedy search strips `a`, `i`, `y`, `e` and reaches 2.67, still outside the language range, by removing a third of the text.
- Each stripped stream keeps its distance from its own glyph shuffle (`h2` 2.5 to 2.8 against 3.1 to 3.7), so the leftover is still highly ordered.

### C3. Markers as the real split points

De-space each line, then cut at every occurrence of a glyph.

| Reading | Distance | `wl_mean` |
|---|---|---|
| written spaces | 6.44 | 4.26 |
| cut at `y`, `y` dropped (best of all glyphs) | 7.86 | 7.49 |
| cut at `y`, `y` kept | 8.37 to 8.41 | 7.6 to 8.0 |
| cut at `n` | 15.45 to 15.77 | |
| cut at `qo` | 15.86 to 15.96 | |

- No glyph does better as a separator than the written spaces. In the control the planted separator wins 40 of 40 times and brings the distance to 0.6 to 1.2.
- `qo` is word-initial 99.4% of the time and `n` word-final 98.8%: they sit **beside** the spaces, they do not replace them. That is the pattern of the "prefix/suffix on some words" control, and stripping in that control restores language. In Voynich it does not.

### C4. Line-initial glyphs (criterion C2)

Share of words (2 glyphs or longer) whose type also occurs at another line position.

| Corpus | First word of line, as written | First word, first glyph removed | Second word, as written | Second word, first glyph removed |
|---|---|---|---|---|
| Bede | 0.791 | 0.070 | 0.786 | 0.072 |
| Decameron | 0.905 | 0.264 | 0.893 | 0.261 |
| Dante | 0.862 | 0.342 | 0.870 | 0.345 |
| Bede, random letter planted at line start (30 seeds) | 0.012 | 0.793 | 0.772 | 0.091 |
| Decameron, planted (30 seeds) | 0.041 | 0.914 | 0.885 | 0.395 |
| **Voynich** | **0.702** | **0.810** | 0.874 | 0.733 |
| Voynich, within-line shuffle null (30 seeds) | 0.839 ± 0.006 | 0.797 ± 0.011 | 0.840 ± 0.005 | 0.796 ± 0.010 |

- The control works: a planted glyph collapses the share and stripping restores it.
- **Voynich is in between.** Line-initial words are less often known types than any other position (0.702 against a shuffle null of 0.839, z -24), and deleting their first glyph makes them **more** word-like. Nothing like that happens in unplanted language.
- The first clause of the criterion is met (+0.108 for first words, -0.141 for second words). The second is not (0.810 does not reach 0.874). Verdict by the stated rule: not supported, partial signal.
- **Caveat.** Voynich words are so combinatorial that deleting the first glyph of an ordinary word leaves a valid word 73% of the time. The test has far less contrast on Voynich than on language (7 to 35%).
- A reading that fits the numbers: a minority of lines start with an extra glyph. This is the same phenomenon as the paragraph-initial gallows noted in `docs/ideas/2026-11-18-rare-words-names-titles.md`. It is local to line starts and does nothing for the global statistics (stripping it moves the distance from 6.44 to 6.54).

## Joint fit

### Core set (9 statistics)

| Rank | Transform | Language | Distance | In band | Largest miss | Seeds |
|---|---|---|---|---|---|---|
| 1 | B alphabetical sort | Bede | 2.60 | 0 of 9 | `wl_sd` | 30 |
| 2 | B sort + A short words attached | Bede | 2.67 | 1 | `wl_sd` | 30 |
| 3 | B key sort | Bede | 2.69 | 1 | `wl_sd` | 30 |
| 4 | B sort + A short words attached | Caesar | 2.70 | 0 | `h2` | 30 |
| 5 | B sort + C edge classes by type + A short words attached | Bede | 2.73 | 1 | `wl_sd` | 30 |
| 6 | B key sort + A short words attached | Caesar | 2.76 | 1 | `h2` | 30 |
| 7 | B sort + C edge classes by type | Bede | 2.76 | 1 | `wl_sd` | 30 |
| 8 | B key sort + A short words attached | Bede | 2.76 | 2 | `h2` | 30 |
| | untransformed | Decameron / Dante / Caesar / Bede | 5.66 / 5.69 / 6.26 / 6.50 | 0 | `h2` | 30 |
| | language to language | | 0.79 to 2.12 | | | |

**Nearest miss in detail (sorted Bede), z in language spreads:**

| Statistic | Voynich | Sorted Bede | z |
|---|---|---|---|
| `wl_sd` | 1.546 | 2.880 | -5.0 |
| `h2` | 2.590 | 2.818 | -4.0 |
| `mi_ratio` | 0.137 | 0.010 | +2.4 |
| `nwce_ratio` | 0.971 | 0.934 | +2.2 |
| `wl_mean` | 4.263 | 6.037 | -1.9 |
| `hapax` | 0.680 | 0.629 | +1.5 |
| `ttr` | 0.201 | 0.280 | -1.4 |
| `mi_within` | 1.490 | 1.422 | +0.8 |
| `rigidity` | 0.797 | 0.790 | +0.1 |

- Sorting reproduces two of Voynich's oddities almost exactly: within-word MI (1.42 against 1.49) and edge rigidity (0.790 against 0.797). It closes about 70% of the H2 gap to Latin (3.48 to 2.82 against 2.59).
- It does not reproduce Voynich's narrow word-length spread, its residual across-space dependence, or its weak word order.
- On the extended set it fails outright: `order_consistency` -9.5, `anagram_share` +8.6, `doubled_rate` -9.2, `h_first` +39.6.

### Extended set (14 statistics)

- Nearest: key sort + edge classes + short words attached, on Dante, distance 4.58 with 1 of 14 in band. This is from the 10-seed screen and was not rerun at 30 seeds.
- Best with 30 seeds: key sort + edge classes by type + short words attached on Bede, 7.64.
- Untransformed languages: 7.94 to 8.81.
- The extended distance is dominated by `h_first`, whose spread between languages is tiny (0.026 bits). Treat the extended ranking as weaker than the core one.

**Reading.** Combining the project owner's three ideas gets closer than any one alone only on the extended set, and not close. The feature that survives is B in a weak form: Voynich words follow a glyph order far more strictly than language words do, without being sorted.

## What the tests can and cannot see

| Can see | Cannot see |
|---|---|
| Random, shifted, jittered and re-chunked spaces | Whether the written units are words, syllables or clitic groups (segmenter scores them alike) |
| Deleted and inserted spaces at 10% or more | A small rate of wrong spaces, apart from the flagged uncertain ones |
| Every random scramble, inside or across words | Reversal, or any direction relabelling |
| Sorting under any key (exactly, through order consistency and anagram share) | A partial or rule-governed ordering that is not a full sort; no control was built for it |
| Markers on every word; nulls; markers that replace spaces | Blindly, markers on a minority of words (5 of 20). Named candidates are still testable by stripping |
| A glyph planted at line starts | The share of lines affected in Voynich, because first-glyph deletion often leaves a valid word anyway |

## Deviations and limits

- **Seeds are not independent texts.** The 30 seeds are rotations of one text per language, and Caesar has only 44,570 tokens, so its windows overlap heavily. Bands are narrow. That makes "detected" easy and "consistent" strict. With four texts, the between-language spread (the distance unit) rests on four points.
- **Combination grid screened at 10 seeds.** A 4-process cap on a shared machine forced a smaller grid (54 combinations, not the 143 first planned) at 10 seeds. The five nearest were rerun at 30 seeds and stayed behind plain alphabetical sorting. The other 49 have 10 seeds.
- **Segmenter.** 300 sweeps and 3 sampler seeds, cut from 500 and 5 for the same reason. Only the unigram model was built; a bigram model would over-cut less. Precision is low (0.43 to 0.57) on every corpus.
- **Uncertain-joined segmentation not scored.** `lib10.merge_uncertain_spaces` re-tokenizes joined words, which changes the glyph stream, so the comparison was skipped. Recall by certainty is reported instead.
- **Blind marker search:** 5 seeds per language, not 30.
- **Language reference for C** is the nearest of four language means. Stripping letters can move a text toward another language by accident; the 10 of 20 false positives measure that.
- **Only Latin and Italian.** A language with strict phonotactics or an abjad could sit elsewhere on order consistency and H2. "Nearest miss" means nearest among these controls.
- **One transcription, one glyph tokenizer.** Order consistency and rigidity depend on the EVA carving (`qo`, `ch`, `sh` and the bench gallows as single units).
- `results12/voynich.json` was computed before the process cap, with 16 workers. Its numbers do not depend on the worker count.

## Files

| Path | Content |
|---|---|
| `scripts12/spacing/criteria.py` | Pass/fail criteria, written first |
| `scripts12/spacing/transforms.py` | A, B and C transforms and combinations |
| `scripts12/spacing/tokens_ops.py` | Respacing and stripping on Voynich tokens |
| `scripts12/spacing/stats.py` | Statistic suite |
| `scripts12/spacing/uncertain.py` | Uncertain-space analysis |
| `scripts12/spacing/segmenter.py`, `scripts12/segment_rs/` | Branching-entropy segmenter; Rust DP unigram segmenter |
| `scripts12/spacing/fit.py` | Bands, detection, joint distance |
| `scripts12/120_grid.py` | Positive-control grid (`singles`, `combos`, `top`) |
| `scripts12/121_voynich.py` | Voynich suite, nulls, own respacing, uncertain spaces |
| `scripts12/122_segmentation.py` | Segmentation tests |
| `scripts12/123_markers.py` | Marker tests |
| `scripts12/124_fit.py` | Detection table and joint fit |
| `scripts12/run_all.sh` | Run order |
| `results12/grid_singles.json`, `grid_combos.json`, `grid_top.json` | Grid values per seed |
| `results12/voynich.json`, `segmentation.json`, `markers.json`, `fit.json` | Results |

Build the segmenter with `cargo build --release` in `scripts12/segment_rs` before running `122_segmentation.py`. `scripts12/segment_rs/target/` is ignored by a local `.gitignore`.
