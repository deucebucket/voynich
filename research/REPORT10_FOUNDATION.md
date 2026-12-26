# Round 10 foundation: corrected corpora, shared library, validation

This round produces no new finding about the manuscript. It rebuilds the control corpora, the metrics and the null machinery that rounds 1 to 9 relied on, after an audit found errors in them. No decipherment claim is made and no meaning is assigned to anything.

Nothing in `data/`, `scripts*/` or `results*/` was modified. Everything here is new: `data10/`, `scripts10/`, `results10/` and this file.

## What was wrong and what was done

| # | Audit finding | Fix |
|---|---|---|
| 1 | `data/caesar.txt` is the McDevitte English translation. It was used as "Latin" training text. `the/and/of/to` make up 18.7% of its 161,696 tokens. | New `latin_caesar` is the Latin *De Bello Gallico* books 1 to 7 from The Latin Library (44,570 tokens). English stopword share is 0. |
| 2 | Dante cleaning deleted `z` and accented vowels (mezzo became "meo", più became "pi") and kept the Gutenberg title lines, 100 canto headings and the trailing character table. 7,679 of 102,556 tokens (7.5%) lost a letter. | `italian_dante` rebuilt: accents folded to base vowels, every letter kept, headings and table removed. 1,520 tokens contain `z`; `mezzo` 53, `piu` 661, `meo` 0, `pi` 0. |
| 3 | Bede contained page heads, navigation, footer and letter formulas. Bede "lines" were sentences of about 30 words against Voynich lines of about 7. Latin had no pages. | `latin_bede` cleaned (list below). Every control now carries its natural segmentation and a pseudo segmentation that copies the Voynich running-text page and line skeleton. |
| 4 | Nulls were single-seed. The headline "median neighbor diversity" sits on its ceiling. | `null_dist` runs 30 seeds per null and reports mean, sd, z and ratio. The headline metric is replaced by next-word conditional entropy in bits. |
| 5 | Voynich "running text" included 3,892 label, circle and radius tokens, and adjacency bridged the 253 dropped tokens. | `voynich_running` is paragraph text only. A `brk` flag marks every gap; no pair metric in `lib10` crosses a `brk` or a page change. |

An Italian prose control was added because Dante is verse: `italian_prose`, Boccaccio's *Decameron* (Proemio and days 1 and 2) from Italian Wikisource.

## Files

| Path | Content |
|---|---|
| `data10/corpora10.json` | Seven corpora in one token format, plus metadata |
| `data10/full_texts10.json` | Full cleaned control texts, natural lines only, for solver training |
| `data10/build_log10.json` | Counts for every cleaning decision |
| `data10/raw/latinlibrary_caesar/` | `gall1..8.shtml` as downloaded (book 8, by Hirtius, is not used) |
| `data10/raw/wikisource_decameron/` | 25 rendered pages as downloaded |
| `scripts10/lib10.py` | Shared library: loaders, tokenizer, metrics, nulls, bootstrap, positive-control helpers |
| `scripts10/fetch_raw10.py` | Downloads the raw files (skips files already present) |
| `scripts10/01_build_corpora10.py` | Builds `data10/*.json` |
| `scripts10/00_validate.py` | Assertions, lift tables, bootstrap CIs, before/after numbers |
| `results10/foundation_validation.json` | All validation output |
| `results10/lift_tables.md` | Lift tables in readable form |
| `results10/run_log.txt` | Log of the final clean-state run |

Run order: `fetch_raw10.py`, `01_build_corpora10.py`, `00_validate.py`. The validation takes about 8 minutes on 16 cores.

## Corpora

| Corpus | Tokens | Types | Lines | Pages | Notes |
|---|---|---|---|---|---|
| `voynich_raw` | 39,018 | | | | every transcription record; 253 are not pure a-z (`ok=False`) |
| `voynich_all` | 38,765 | 8,065 | | 227 | round 1's corpus, token for token; 221 `brk` flags |
| `voynich_running` | 34,873 | 7,019 | 4,129 | 207 | paragraph text only; 243 `brk` flags; 148,658 glyphs |
| `latin_bede` | 34,873 | 10,627 | 4,129 pseudo / 1,202 sentences | 207 pseudo / 76 chapters | full text 73,444 tokens |
| `latin_caesar` | 34,873 | 8,305 | 4,129 pseudo / 1,367 sentences | 207 pseudo / 273 chapters | full text 44,570 tokens |
| `italian_dante` | 34,873 | 6,494 | 4,129 pseudo / 4,820 verses | 207 pseudo / 35 cantos | full text 101,602 tokens |
| `italian_prose` | 34,873 | 5,322 | 4,129 pseudo / 696 sentences | 207 pseudo / 19 novelle | full text 63,506 tokens |

Each control is cut to the first 34,873 tokens, the `voynich_running` count. The pseudo segmentation lays those tokens on the `voynich_running` skeleton with its 207 pages in a seeded random order (seeds 10101 to 10104). Words per line, tokens per page and the token count are therefore identical to the Voynich running text. The natural segmentation is kept in the `npg/nln/nli/nlf/npi` fields and is selected with `load_corpus(name, seg="natural")`.

Token format: `w, u, pg, ln, li, lf, pi, brk, cu, hd, se`, plus `sa, lt, loc, par, ok` for Voynich and the natural-segmentation fields for the controls. The `lib10.py` module docstring is the reference.

### Cleaning decisions

- **Latin, both texts, same code.** Tags, section numbers and digits removed. Ligatures expanded (æ to ae), accents folded. Roman numerals removed (430 in Bede, 169 in Caesar). Praenomen and date abbreviations removed in Caesar (67 and 4). Lines are sentences, pages are numbered chapters.
- **Latin orthography is not merged.** The Bede edition writes `u` for both u and v; the Caesar edition distinguishes them (v is 1.1% of Caesar's letters). The old pipeline applied j→i and v→u silently. Now the corpora keep their source letters, and `lib10.fold_latin_uv` (or `load_corpus(..., latin_fold=True)`) applies the merge explicitly. **Any train-on-one, test-on-the-other work must fold both.**
- **Bede.** Dropped: 5 page heads, 5 navigation blocks, footers, 5 verse blocks marked as poetry, 23 short verse paragraphs (the Wilfrid epitaph and similar), 9 papal salutations, 8 valedictions, 6 dating clauses, 2 "Exemplar epistulae" headings, 2 short address lines, 15 speaker labels ("Interrogatio Augustini", "Respondit Gregorius"), and book V chapter 24 (the annal list and Bede's list of his own works, 92 paragraphs).
- **Dante.** Lines are verses, pages are cantos, paragraphs are terzine. Elided forms are split at the apostrophe, as in round 1, so `l`, `ch`, `d`, `s` appear as tokens. This lowers the mean word length.
- **Decameron.** Page numbers, titles, novella rubrics, the songs that close each day, and notes are dropped. Same folding as Dante.

## Library (`scripts10/lib10.py`)

- **Loaders and tokenizer.** `load_corpus`, `load_full_text`, `load_meta`, `tokenize` (the round 1 greedy match), `fold_latin_uv`, `merge_uncertain_spaces`.
- **Metrics.** `H1`, `H2`, `H3` over units (round 1 definitions; equal to `scripts/vstats.py` to 2e-14), `word_length_distribution`, `mean_word_length`, `type_token_ratio`, `hapax_share`, `one_edit_adjacent_rate`, `repeated_bigram_share`, `word_mi` and `word_mi_profile` for distances 1 to 20, `next_word_cond_entropy`, and `legacy_neighbor_diversity_median` (kept only to reproduce old numbers). `metric_suite` returns all scalars at once.
- **Nulls.** `null_dist(stat_fn, corpus, kind, n_seeds)` for `within_line`, `within_page`, `global` word shuffles and `glyph_within_word`. Returns real, null mean, sd, z, ratio and diff. `mi_excess_profile` gives the shuffle-corrected MI curve by distance. `page_block_bootstrap_ci` resamples whole pages.
- **Positive-control helpers.** `substitution_encrypt`, `interleave` (alternating, running, keyed, random), `boustrophedon`, `ludling` with `pig_latin_units` and `reverse_units` as examples, `skeleton_of`, `apply_skeleton`.

### The replacement for neighbor diversity

The old number was the median, over word types with count ≥ 5, of distinct neighbors divided by neighbor observations. Its ceiling is 1.0 and the data sit on it:

| Corpus | Legacy value | Within-page shuffle, 30 seeds |
|---|---|---|
| voynich_running | 0.970 | 1.000 (sd 0) |
| voynich_running, uncertain spaces joined | 1.000 | 1.000 |
| latin_bede | 0.917 | 1.000 (sd 0) |
| latin_caesar | 0.900 | 1.000 (sd 0) |
| italian_dante | 0.817 | 0.968 |
| italian_prose | 0.786 | 0.965 |

The replacement is the plug-in conditional entropy of the next word given the current word, in bits, over all usable adjacent pairs. It has no ceiling the data can reach (the bound is the word entropy, about 10 bits; text sits at 3 to 5), it uses every pair, and it moves continuously when words are joined. The plug-in value is biased by sample size, so it is read as a lift over the corpus's own shuffle, on corpora of equal token count. Analytic bias corrections are not used because most contexts have one to three observations.

For word MI the suite reports two versions: full vocabulary (`mi_dXX`, dominated by sparse-sample bias) and top-50 word classes plus OTHER (`mi50_dXX`, bias about 0.06 bits). Use `mi50` with a shuffle null for decay fits.

## Validation

72 of 74 checks pass. The two that do not are the literal rule "no control token contains `canto`", which cannot hold: `canto` and `cantor` are words of Dante's poem (39 tokens) and Bede has `cantores` once. What is asserted instead, and passes, is that no canto heading line survives in any control.

Checks that pass:

- English stopword share is 0.000% in both Latin corpora, matched and full.
- No token in any control contains gutenberg, ebook, project, license, copyright, wikisource, library, transcriber, http or www. All control tokens are lowercase a-z.
- Dante has `z` tokens and folded vowels; its first line is "nel mezzo del cammin di nostra vita".
- `voynich_all` has 38,765 tokens and 166,388 glyphs, identical word for word and glyph for glyph to round 1's `data/corpus.json`. H1, H2, H3 are 3.975, 2.622, 2.420, the round 1 values.
- `brk` flags match an independent recomputation from `voynich_raw`, and `pair_mask` never bridges a `brk` or a page change.
- Every control has the same token count, words-per-line multiset and tokens-per-page multiset as `voynich_running`.
- Each shuffle preserves exactly the word bag it should and no more. Substitution leaves every metric unchanged. Boustrophedon is its own inverse. All four interleave modes preserve both source streams in order.
- **Calibration:** a corpus that is itself a shuffle falls inside its own null (|z| < 4 on seven metrics, for Voynich and Caesar, within-page and within-line).
- **Sensitivity:** all four language controls are far below their shuffle null on next-word conditional entropy (z from −57 to −119).

### Lift over own shuffle, within-page null, 30 seeds

Value is real / null mean ± sd, then z. Full tables for all four nulls and all 49 metrics are in `results10/lift_tables.md`.

| Metric | voynich_running | latin_bede | latin_caesar | italian_dante | italian_prose |
|---|---|---|---|---|---|
| H2 (bits/unit) | 2.590 / 2.659 ± 0.001, z −115 | 3.475 / 3.488, z −15 | 3.444 / 3.451, z −6 | 3.383 / 3.434, z −45 | 3.334 / 3.348, z −14 |
| Next-word cond. entropy (bits) | 4.424 / 4.556 ± 0.004, z −37 | 3.332 / 3.551, z −71 | 3.638 / 3.962, z −107 | 4.347 / 4.788, z −76 | 4.421 / 4.939, z −92 |
| ratio of the above | 0.971 | 0.938 | 0.918 | 0.908 | 0.895 |
| Repeated bigram share | 0.228 / 0.186, z +23 | 0.184 / 0.080, z +69 | 0.241 / 0.096, z +121 | 0.382 / 0.266, z +66 | 0.423 / 0.263, z +74 |
| One-edit adjacent rate | 0.0435 / 0.0342, z +10 | 0.0020 / 0.0044, z −7 | 0.0021 / 0.0041, z −6 | 0.0200 / 0.0354, z −21 | 0.0091 / 0.0202, z −16 |
| MI top-50, d=1 (bits) | 0.136 / 0.071, z +56 | 0.119 / 0.048, z +51 | 0.134 / 0.051, z +92 | 0.358 / 0.056, z +244 | 0.335 / 0.056, z +246 |
| MI top-50, d=2 | 0.081 / 0.072, z +6 | 0.066 / 0.049, z +14 | 0.071 / 0.051, z +23 | 0.101 / 0.056, z +30 | 0.101 / 0.057, z +42 |
| MI top-50, d=5 | z +2.0 | z +2.4 | z +3.9 | z +2.1 | z +1.9 |
| MI top-50, d=20 | z +2.8 | z +1.3 | z +1.8 | z +0.7 | z −0.7 |

Against the **global** shuffle, Voynich keeps a top-50 MI excess of about 0.016 bits out to d=20 (z about +10), where the four language controls are at z between −0.6 and +2.5. Against the within-page shuffle that excess is gone by d=5. So it is page-level vocabulary clustering, not word order. A proximity-decay model must be tested against the within-page or within-line null, not the global one.

Page-block bootstrap intervals (200 draws) are in the results file. For plug-in conditional entropy, MI and type/token ratio the bootstrap is shifted by resampling with replacement, so use its sd as a spread and `null_dist` for testing.

## Before and after

"Quoted" is what the README or reports state. "Old, recomputed" is the same number recomputed with `lib10` on the old `data/corpora2.json`. "Clean" is the new corpus.

| Number | Quoted | Old, recomputed | Clean |
|---|---|---|---|
| Latin H2 (bits/letter) | 3.48 | 3.485 (38,769 tokens) | Bede 3.475; Caesar 3.444 (3.428 with u/v folded) |
| Latin mean word length | 6.13 | 6.07 | Bede 6.09; Caesar 6.10 |
| Voynich H2 | 2.62 | 2.622 | all 2.622; running text 2.590 |
| Voynich mean word length | 4.29 | 4.29 | all 4.29; running text 4.26 |
| Italian H2 | (not in README) | 3.392 | Dante 3.383; prose 3.334 |
| Italian mean word length | (not in README) | 3.86 | Dante 3.92; prose 4.59 |
| Neighbor diversity, Voynich | 0.972 | 0.972 | all 0.974; running 0.970; **shuffle null 1.000** |
| Neighbor diversity, Latin | 0.900 | 0.900 | Bede 0.917; Caesar 0.900; **shuffle null 1.000** |
| Neighbor diversity, Italian | 0.811 | 0.811 | Dante 0.817; prose 0.786; shuffle null 0.97 |
| Next-word cond. entropy, ratio to within-page shuffle | none | none | Voynich 0.971; Latin 0.938 and 0.918; Italian 0.908 and 0.895 |

## What the shifts threaten

**Not threatened by the corpus errors.** The glyph-entropy gap (2.62 against about 3.45) and the word-length gap (4.29 against about 6.1 for Latin) are the same on clean corpora, on two independent Latin texts, and the shuffle nulls are tight. Italian prose words average 4.59 units, closer to Voynich's 4.26 than Dante's 3.92 or Latin's 6.1, so "word length alone" is an argument against Latin specifically, not against the controls as a group.

**Threatened, and needing a rerun on this foundation:**

1. **Round 1 solver results.** The "Latin" quadgram model was trained on `caesar_words.json` (161,696 tokens of English) plus Bede (about 76,000 tokens of Latin), so about two thirds of its training text was English. The 24/24 key recovery, the held-out scores (−1.77 to −2.07 for real Latin, −3.24 for Voynich) and every "cipher of Latin rejected" line that rests on that model have to be recomputed with a Latin model. The Italian fit (−3.20) used a 19-letter Dante with `z` deleted and 7.5% of tokens damaged.
2. **Round 2's reading of neighbor behavior.** "Voynich patterns with its own shuffle on neighbor behavior (0.972 vs Latin 0.900)" does not hold as stated. The shuffle scores 1.000 for Latin as well, so the metric cannot place anything relative to its null. On the replacement metric the Voynich running text is 37 null standard deviations away from its within-page shuffle. Its lift (2.9% below the shuffle) is smaller than the Latin texts' (6 to 8%) and the Italian texts' (9 to 10%). The direction of the old statement survives; "patterns with its own shuffle" does not.
3. **Round 6's general kill.** "Every per-word transform leaves neighbor diversity at its plaintext baseline, so 0.972 is unreachable" was argued on the saturated metric. The invariance itself is real (a bijective per-word transform cannot change any word-order statistic), but the comparison has to be restated as lift ratios with seeds, and the conclusion rechecked.
4. **Round 8's "neighbor diversity is provably carving-invariant at 0.9722".** It is invariant to re-carving glyphs inside words. It is not invariant to the word carving: joining the 2,446 uncertain spaces in running text moves it to 1.000. On the replacement metric the joined text still sits 20 sd from its shuffle (ratio 0.978).
5. **Every line-level comparison against Bede** (line-position features in round 2, reading-order tests in round 3, frames and cadence in round 4, boustrophedon in round 5). Bede lines were sentences of about 30 words and Latin had one page. These need the pseudo-line corpora.
6. **Every single-seed null** in rounds 2 to 9. The machinery now gives sd and z; conclusions phrased as "at the level of the shuffle" need the z.
7. **Voynich numbers that mixed labels into running text.** The shift is small for H2 (2.622 to 2.590) but any adjacency statistic from rounds 2 to 9 included 3,892 non-paragraph tokens and bridged 253 dropped tokens.

## Approximations and limits

- Project Gutenberg's Decameron #3726 turned out to be Rigg's English translation and was discarded. The prose control comes from Italian Wikisource (Massera edition, 1927), which modernizes spelling and accents.
- Book V chapter 24 of Bede and all embedded verse were removed as list or verse material. This is a judgment call; the counts are in the build log.
- Latin sentence splitting is by `.!?` followed by a space. A few abbreviations not in the removal list will split a sentence early.
- Roman numerals are removed only when written in capitals. A few ordinal forms survive in Bede (`xlmae`, `lmae`, about 5 tokens).
- OCR errors in the Latin Library Bede (for example "pracsul") are left as they are.
- The pseudo-lines give the controls Voynich's line lengths but not line-aware composition: a real scribe may choose words by line position, and no control reproduces that.
- The controls are cut to the first 34,873 tokens, so `italian_dante` is Inferno only and `italian_prose` ends inside day 2.
