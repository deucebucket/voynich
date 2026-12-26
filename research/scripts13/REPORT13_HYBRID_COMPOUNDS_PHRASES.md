> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 13: hybrid vocabulary, code-switching, compounds, repeated phrases

Issues #66, #67, #68. These are the project owner's three questions from `docs/ideas/2026-11-18-hybrid-compounds-phrases.md`, plus his follow-up on code-switching ([project hypothesis, see Research Questions in the ledger]), which is test 1b.

No decipherment claim is made and no meaning is assigned to any string. Every statistic is over glyph strings and word positions.

## Short answers

| Question | Verdict | Key numbers |
|---|---|---|
| #66 Is the vocabulary a hybrid of two or more layers with different letter models? | **Not supported.** The method cannot see a Latin/Italian-sized difference, so only a gross second layer is ruled out. | Voynich excess 0.076 nats/type over a single-model null (z 5.0). Unmixed Caesar has 0.143. |
| #66 1b Does the text switch between two languages in runs? | **No phrase-scale switching found.** The regimes that exist are page-level and follow Currier A/B. | Stickiness 0.284 against 0.244 after a within-page shuffle and 0.265 after a within-line shuffle (z 2.3). A phrase-switched control scores 0.23 against 0.00 to 0.02. |
| #67 Are long words several words written as one? | **No compounding signal beyond the null.** One small side signal goes to #65. | 48.8% of long types split into attested words, but so do 40.7% of made-up word-like strings (ratio 1.20; languages 1.55 to 4.46). |
| #68 Are there repeated phrases? | **Short repeats yes, phrases and formulas no.** Voynich sits below all four language controls at every normalization. | Exact 4-grams: 8 tokens against 1.2 in the shuffle (z 2.4). Latin 561 to 633, Italian 1,217 to 2,025. |

## Method and data

- **Corpora:** `voynich_running`, `latin_bede`, `latin_caesar`, `italian_dante`, `italian_prose` from `data10/`, through `lib10`. The controls carry the Voynich page and line skeleton. `data/caesar.txt` is not used.
- **Adjacency:** no statistic pairs words across a `brk` flag or a page change.
- **Nulls:** 30 seeds each. Word-order nulls go through `lib10.null_dist` (`within_page`, `within_line`, `glyph_within_word`). Model nulls are described per test.
- **Pass marks:** written to `results13/prereg13.json` before the full runs. That file also lists the smoke-test numbers already seen when it was written. The criteria are repeated at the head of each section below.
- **Parallel work:** spacing, scrambling and marker glyphs are issue #65 in `scripts12/`. Nothing here re-segments the text. Two results below are handed to #65.

### Files

| Path | Content |
|---|---|
| `scripts13/hybrid/` | Package: `common`, `markovmix`, `features`, `nullgen`, `hmm`, `controls`, `compounds`, `normalize`, `phrases` |
| `scripts13/run_66_strata.py`, `run_66b_crosstab.py`, `run_66c_control_nulls.py` | #66 strata, cross-tabs, nulls for the controls |
| `scripts13/run_66d_codeswitch.py` | #66 test 1b |
| `scripts13/run_67_compounds.py`, `run_68_phrases.py` | #67, #68 |
| `scripts13/summarize13.py`, `run_all.sh` | Tables and run order |
| `results13/summary13.md` | Every table, including the ones not reproduced here |
| `results13/*.json` | Raw results; `prereg13.json` holds the criteria |

## #66 Hybrid / stratified vocabulary

### What was tested

the project owner's picture is English: a Germanic base plus a Latinate layer, each spelled under its own habits. The test asks whether the Voynich word types fall into two or more groups that each follow their own letter model.

- **Markov mixture (main model):** each stratum is a first-order glyph Markov chain with start and end states. Types are assigned by EM. k = 1..6, 3-fold held-out likelihood over types, and BIC.
- **Feature mixture (second view):** per type, the glyph and bigram profile, first and last units, length, and positional behaviour (line-initial, line-final, paragraph-initial shares, mean line position, log count). 12 principal components, full-covariance Gaussian mixture, k = 1..6.
- **Single-model nulls:** the same number of types, with the same lengths, drawn from one fitted letter model. Order 1 is a calibration check (a mixture should gain nothing). Order 2 is the test null: it asks whether the mixture gain is more than one homogeneous trigram model produces.
- **Statistic:** excess = held-out gain of k=2 over k=1, minus the mean gain of 30 order-2 resamples.

### Criteria (stated before the run)

- **Calibration:** order-1 null gain at most 0.01 nats/type, and held-out picks k=1 in at least 80% of seeds.
- **Control recovery:** ARI at least 0.8 at k=2. The smoke test had already shown this is out of reach for Latin plus Italian, so it is reported against a supervised ceiling.
- **Control detection:** a control's excess must beat the largest excess of the four unmixed languages by more than 4 null sd.
- **Voynich supported** only if all three hold: excess z > 4; excess larger than every unmixed language; at least one control family detected.

### Calibration

| Corpus | Order-1 null gain at k=2 | Seeds where held-out picks k=1 |
|---|---|---|
| voynich_running | 0.001 ± 0.008 | 16 of 30 |
| latin_bede | −0.016 ± 0.004 | 30 of 30 |

- **Gain is calibrated:** a single-model vocabulary gains nothing.
- **"k chosen by held-out" is not usable.** It fails the 80% mark on Voynich, and on real data it picks k=6 for every corpus, including the four unmixed languages. The number of strata cannot be read off the chosen k. BIC picks k=1 for Voynich and both Italian texts, and k=2 for both Latin texts.

### Positive controls

| Control | Minority share of types | ARI at k=2 | Supervised ceiling | Excess | Detected |
|---|---|---|---|---|---|
| Latin + Italian words, 50/50 (Bede + Decameron) | 0.34 | 0.22 | 0.53 | 0.100 | no |
| Latin + Italian words, 50/50 (Caesar + Dante) | 0.45 | 0.33 | 0.59 | 0.115 | no |
| Latin + Italian, 70/30 (two pairs) | 0.22, 0.30 | −0.01, −0.06 | 0.49, 0.56 | 0.049, 0.134 | no |
| Latin + Italian, 90/10 (two pairs) | 0.10, 0.13 | 0.00, −0.07 | 0.45, 0.49 | 0.024, 0.167 | no |
| Bede, 10% of types re-spelled by a full alphabet permutation | 0.10 | 0.98 | 0.99 | 0.454 | yes |
| Bede, 30% re-spelled by a full permutation | 0.30 | 0.99 | 0.99 | 0.974 | yes |
| Bede, 10% replaced by strings from an Italian letter model | 0.10 | −0.05 | 0.47 | 0.017 | no |
| Bede, 30% replaced by Italian-model strings | 0.30 | 0.27 | 0.51 | 0.074 | no |
| Bede, 10% re-spelled with 4 common letters rotated | 0.10 | 0.00 | 0.69 | 0.039 | no |
| Bede, 30% re-spelled with 4 letters rotated | 0.30 | 0.72 | 0.74 | 0.327 | yes |

Detection threshold: 0.143 (Caesar) plus 4 sd, about 0.18.

- **What the method can detect:** a layer whose letter model is grossly different (same letters, different phonotactics) at 10% of types, and a 4-letter shift at 30% of types.
- **What it cannot detect:** Latin mixed with Italian at any proportion, and an Italian-like borrowed layer. Even a classifier trained on the true labels only reaches ARI 0.45 to 0.59 from spelling alone, because the two languages share most short spellings.
- **The feature mixture is weaker:** ARI at most 0.19 on the language mixes, and 0.95 only on the 30% permutation control.

### Voynich and the unmixed languages

| Corpus | Types | Gain k=2 | Order-2 null | z | Excess |
|---|---|---|---|---|---|
| voynich_running | 7,018 | 0.281 | 0.205 ± 0.015 | 5.0 | 0.076 |
| voynich, Currier A pages only | 3,215 | 0.272 | 0.181 ± 0.026 | 3.5 | 0.091 |
| voynich, Currier B pages only | 4,785 | 0.252 | 0.184 ± 0.022 | 3.0 | 0.068 |
| latin_bede | 10,627 | 0.216 | 0.174 ± 0.015 | 2.8 | 0.041 |
| latin_caesar | 8,305 | 0.348 | 0.205 ± 0.010 | 13.7 | 0.143 |
| italian_dante | 6,491 | 0.119 | 0.087 ± 0.010 | 3.2 | 0.032 |
| italian_prose | 5,322 | 0.130 | 0.104 ± 0.012 | 2.1 | 0.026 |

- **Criterion 1 passes:** z = 5.0.
- **Criterion 2 fails:** unmixed Caesar has almost twice the Voynich excess. A single language can produce this much.
- **Criterion 3 passes** (permutation controls).
- **Feature mixture:** Voynich gains less than its own single-model null (1.957 against 2.603 ± 0.379, z −1.7).
- **Most of the raw gain is not strata.** 0.205 of the 0.281 is reproduced by one trigram model.

**Verdict: more than one stratum is not supported.** The honest reach of that statement is narrow: it rules out a second layer as different as a re-alphabetized vocabulary, and does not rule out two layers as close as Latin and Italian.

### What the k=2 split is, and how it relates to Currier, hands and sections

| Stratum | Types | Tokens | Commonest types |
|---|---|---|---|
| 0 | 5,871 | 31,543 | daiin ol chedy aiin shedy chol or chey ar s qokeedy qokeey |
| 1 | 1,147 | 3,330 | al chckhy dol cthy chcthy shckhy cthol cthey checkhy cthor sal ckhy |

- **The minor group is a glyph family** (words with the bench-gallows `cth`, `ckh`), not a separate vocabulary layer in any demonstrated sense.
- **Currier:** Cramér's V 0.097 against 0.032 ± 0.017 for random partitions of the types (z 3.9, below the mark). Stratum 1 is 14% of tokens on A pages and 8% on B pages.
- **Hands:** V 0.099 (z 3.5). **Sections:** V 0.079 (z 2.0).
- **At k=6** the groups are again glyph families (`qok-`/`ok-` + `-edy`; `y-` initial; `cth`; `ckh`; `daiin/aiin/ar/al`; a large remainder). They relate to Currier (V 0.224, z 8.0), hand (V 0.115, z 7.1) and section (V 0.105, z 8.6). The `qokeedy` family is 88% Currier B. This restates Currier's known A/B spelling contrast (`ledger/claims/currier-languages-hands.md`).

## #66 test 1b: code-switching

### What was tested

Code-switching differs from a mixed vocabulary: the text alternates in runs, and each run follows its own language.

- **Model:** a k-state HMM over word positions. Each state emits a word through its own glyph Markov chain, so unseen words are scored by spelling. Transitions are learned. A chain runs through one page and restarts at a page start and at every `brk`.
- **Comparison model:** the same emissions with no memory (transitions forced to the stationary distribution).
- **Pre-registered statistic:** `d_run(k)` = held-out log-likelihood per token (page folds) of the HMM minus the memoryless model.
- **Second statistic (added after seeing the controls, so post hoc):** stickiness = mean learned self-transition minus the stationary share, and the mean run length of the decoded states.

### Criteria (stated before the run)

- **Positive controls:** `d_run(2)` z > 4 over both shuffles; switch-point F1 at least 0.5 at ±1 word; recovered mean run length within a factor 1.5 of the truth.
- **Negative control** (vocabulary mix, no runs): |z| < 4.
- **Voynich:** regime structure inside pages if z > 4 over the within-page shuffle; inside lines if z > 4 over the within-line shuffle. Code-switching-like only if, in addition, the within-line excess is larger than in unmixed Bede and Decameron and the regimes are not tied to line position.

### Controls

| Text | d_run k=2, z over page / line shuffle | Stickiness, real against page / line shuffle | F1 ±1 word | True mean run | Recovered mean run |
|---|---|---|---|---|---|
| Runs of 2 to 12 words, Bede + Decameron | 6.6 / 5.5 | 0.233 against 0.001 / 0.022 (z 79 / 52) | 0.63 | 6.8 | 3.9 |
| Runs of 2 to 12 words, Caesar + Decameron | 1.8 / 2.3 | 0.214 against 0.001 / 0.030 (z 64 / 51) | 0.60 | 6.7 | 3.6 |
| Sentence-level switching, Bede + Decameron | 816 / 50 | 0.463 against 0.017 / 0.405 (z 129 / 2.7) | 0.82 | 31.5 | 27.9 |
| Vocabulary mix, no runs | −0.4 / −0.2 | −0.008 against 0.002 / −0.001 (z −2.2 / −2.0) | n/a | 2.0 | 1.9 |
| Unmixed Bede | 6.7 / 7.0 | −0.009 (z −2.7 / −2.6) | | | 2.0 |
| Unmixed Decameron | 26.6 / 22.7 | −0.015 (z −4.8 / −2.2) | | | 1.9 |

- **Sentence-level switching passes** all three marks.
- **Phrase-level switching passes only in part.** F1 passes (0.60 to 0.63, against 0.43 for memoryless labels). `d_run` fails on the Caesar pair. Run lengths are underestimated by a factor 1.8, which misses the 1.5 mark.
- **The negative control passes:** no run structure is reported where there is none.
- **`d_run` is not specific.** Unmixed languages score z 7 to 27, because ordinary word order also carries spelling information. On its own it cannot separate code-switching from syntax.
- **Stickiness is specific** on these controls: negative for unmixed languages and the vocabulary mix, +50 sd and more for phrase-level switching. It was not the pre-registered statistic.
- **The within-line shuffle hides sentence-level switching** (stickiness z 2.7), because whole lines fall inside one run. Long runs show up against the within-page shuffle only.

### Voynich

| Statistic | Real | Within-page shuffle | z | Within-line shuffle | z |
|---|---|---|---|---|---|
| d_run k=2 | 0.0311 | 0.0179 ± 0.0015 | 8.7 | 0.0220 ± 0.0014 | 6.5 |
| Stickiness | 0.284 | 0.244 ± 0.008 | 4.8 | 0.265 ± 0.008 | 2.3 |
| Mean run (words) | 5.01 | 4.22 ± 0.14 | 5.8 | 4.62 ± 0.17 | 2.3 |

- **By the pre-registered marks,** there is regime structure inside pages (z 8.7) and inside lines (z 6.5), and the within-line excess (0.0091) is larger than in Bede (0.0005) and the Decameron (0.0022).
- **The code-switching reading fails its last clause.** The regimes are tied to line position: Cramér's V with the line-initial flag is 0.104 (z 17.1), with line-final 0.045 (z 6.1), with paragraph-initial 0.048 (z 10.8).
- **Most of the stickiness is page composition.** A full within-page shuffle keeps 0.244 of 0.284. A phrase-switched text loses all of it under the same shuffle (0.23 to 0.00).
- **Word order inside lines adds little:** stickiness z 2.3 over the within-line shuffle.
- **The regimes are Currier A/B.** State 0 holds 10% of A tokens and 64% of B tokens (V 0.511; z 5.0 against circular shifts). By hand: 8% of hand 1, 65% of hand 2, 63% of hand 3. By section: 78% of biological, 63% of stars, 18% of herbal.
- **Run lengths:** median 3 words, mean 5.0, 90th percentile 11, longest 85. These are barely longer than the shuffles give (4.2 and 4.6), so they are not evidence of phrases.
- **Line breaks:** the state switches at 20.8% of line breaks and 18.7% of within-line adjacencies. Regimes do not reset at line ends.
- **Chosen k:** held-out likelihood picks k=4, the largest tried, for every text including the unmixed ones. It does not count regimes.

**Verdict: no code-switching at phrase or sentence scale inside pages.** The two regimes the model finds are the known page-level A/B split, plus the known line-position effects. The remaining within-line signal (`d_run` z 6.5) fits the adjacent-similar-words effect measured in round 10 (one-edit adjacent rate z +10).

**Limit:** the states are letter models. Two "languages" written with the same glyph habits would be invisible to this test.

## #67 Compounds

### What was tested

- **Split test:** a long type splits if it can be cut into 2 or more parts that are each an attested type. Reported for types of at least 6, 7, 8 units and parts of at least 2 or 3 units.
- **Nulls:** (a) `lib10` glyph-within-word shuffle of every token; (b) glyphs shuffled inside the tested types, real dictionary kept; (c) made-up strings of the same lengths from one order-2 letter model, real dictionary kept.
- **Bigram-attested split:** the type is A+B, and "A B" also stands as two adjacent words somewhere. Nulls: within-line and within-page word shuffles.
- **Positive control:** adjacent words merged at 1%, 2%, 5%, 10% in all four languages, and in Voynich itself.

### Criteria (stated before the run)

- **Decisive null:** (c). The two glyph shuffles were declared non-decisive in advance, because every corpus beats them.
- **Control:** split share rises with the merge rate and is detected at 1%; the rate estimate is within a factor 2 for rates of 2% and more.
- **Voynich signal** only if all three hold: z > 4 over null (c) at two settings; real / null ratio larger than in all four languages; bigram-attested share z > 4 over the within-line shuffle.

### Results

Types of at least 6 units, parts of at least 3 units:

| Corpus | Long types | Split share | Glyph shuffle, all tokens | Glyph shuffle, long types | Made-up strings (c) | z | Real / (c) |
|---|---|---|---|---|---|---|---|
| voynich_running | 3,279 | 0.488 | 0.130 | 0.021 | 0.407 ± 0.008 | 10.0 | 1.20 |
| latin_bede | 9,284 | 0.037 | 0.011 | 0.001 | 0.009 ± 0.001 | 26.3 | 4.00 |
| latin_caesar | 7,287 | 0.044 | 0.010 | 0.000 | 0.010 ± 0.001 | 36.4 | 4.46 |
| italian_dante | 4,299 | 0.072 | 0.029 | 0.002 | 0.046 ± 0.003 | 9.3 | 1.55 |
| italian_prose | 4,177 | 0.062 | 0.012 | 0.001 | 0.023 ± 0.002 | 21.2 | 2.67 |

- **The raw number is striking and misleading.** Half of long Voynich types split into attested words, against 4 to 7% in the languages. But 41% of made-up Voynich-like strings split too.
- **Why:** the word grammar is so tight that word-like strings are mostly made of word-like pieces. In the smoke test a single trigram model re-created 2,373 real Voynich types out of 7,019 draws (Bede: 187 of 10,627).
- **Criterion 1 passes** (z 10.0 here, 9.3 for types of 7+ units with parts of 2+).
- **Criterion 2 fails:** the ratio is 1.20 (1.14 at the second setting), below every language (1.55 to 4.46). Ordinary Latin and Italian look more "compound" than Voynich on this measure, because of real prefixes and univerbations.
- **Glyph shuffles:** Voynich beats them by 89 and 178 sd, and so does every language (21 to 230 sd). They show that glyph order matters and nothing about compounding.

Bigram-attested splits (6+ units, parts 3+):

| Corpus | Share of long types | Within-line shuffle | z | Within-page shuffle | z |
|---|---|---|---|---|---|
| voynich_running | 0.062 | 0.049 | +5.2 | 0.044 | +9.4 |
| latin_bede | 0.001 | 0.001 | +0.3 | 0.001 | +1.8 |
| latin_caesar | 0.002 | 0.001 | +3.4 | 0.001 | +5.7 |
| italian_dante | 0.001 | 0.002 | −1.1 | 0.002 | −1.0 |
| italian_prose | 0.002 | 0.002 | −0.8 | 0.002 | −0.6 |

- **Criterion 3 passes.** About 200 long Voynich types equal two words that also stand side by side, roughly 40 more than word order alone gives.
- **Examples (strings only):** chodaiin = chod + aiin; cheodaiin = cheo + daiin; solchedy = sol + chedy; dalchedy = dal + chedy; cholkaiin = chol + kaiin.

### Positive control

| Corpus | Split share at merge rate 0 / 1% / 2% / 5% / 10% | Recall of merged tokens | Rate estimate at 0 / 2% / 5% / 10% |
|---|---|---|---|
| latin_bede | 0.037 / 0.049 / 0.064 / 0.103 / 0.140 | 0.63 to 0.68 | 0.036 / 0.047 / 0.066 / 0.091 |
| latin_caesar | 0.044 / 0.063 / 0.077 / 0.129 / 0.185 | 0.72 to 0.78 | 0.035 / 0.046 / 0.067 / 0.097 |
| italian_dante | 0.072 / 0.090 / 0.103 / 0.141 / 0.192 | 0.64 to 0.67 | 0.037 / 0.042 / 0.052 / 0.067 |
| italian_prose | 0.062 / 0.085 / 0.106 / 0.153 / 0.213 | 0.71 | 0.084 / 0.090 / 0.101 / 0.117 |
| voynich_running | 0.488 / 0.504 / 0.528 / 0.545 / 0.590 | 0.86 to 0.90 | 0.126 / 0.136 / 0.091 / 0.116 |

- **Detection passes in the languages.** A 1% merge rate moves the split share by 0.012 to 0.023, which is 5 to 20 null sd, and the share rises steadily.
- **The rate estimate fails.** It starts at 3.5 to 8.4% with no merges at all, because real languages have splittable words. Only increases can be read, with a slope equal to the recall (about 0.6 in Latin, 0.3 in Italian).
- **In Voynich the test has almost no specificity.** It flags 87% of injected merges, but it also flags 69% of all types of 4+ units, and the token-level estimate does not even rise with the merge rate.

**Verdict: no compounding signal beyond the null.** The method can detect a 1% merge rate in Latin or Italian. It cannot give a merge rate for Voynich, because Voynich words split whether or not they were merged.

**Handed to #65:** the bigram-attested excess is a real, small, Voynich-only effect. It is what variable spacing would produce, and it agrees with Stolfi's list of 716 tokens that "look like two words joined" (`ledger/claims/stolfi-word-grammar.md`) and with the 2,446 uncertain spaces in the transcription. It is a spacing question, not evidence of compounding as word formation.

## #68 Repeated phrases

### What was tested

- **Windows:** n consecutive words on one page with no `brk` inside, n = 2..6.
- **Main number:** tokens that lie inside at least one repeated window.
- **Normalizations:** exact; first 2, 3, 4 units; top-5 two-unit endings stripped; top-10 endings stripped; endings and first unit stripped; a Latin stemmer (Schinke-style) and a light Italian stemmer for the controls. Affix lists are data-driven per corpus (Voynich endings: dy, in, ey, ol, ar, or, al, ky, am, ir).
- **One-edit-tolerant:** two windows match if they are identical except at one position, where the words are one glyph edit apart.
- **Line-aligned:** line-internal n-grams that recur on a different page at the same distance from the line start or end, and line pairs on different pages sharing 3 or more same-word-same-position matches.
- **Formulas:** distinct n-grams occurring 4 or more times, and the largest count.

### Criteria (stated before the run)

- **Scramble control:** exact 3-gram coverage falls below 10% of the original; the stemmer brings back at least 50% of the stem-level coverage; one non-oracle normalization has z > 4.
- **Formula control** (3 formulas of 4 words, 5 copies each): exact z > 4; inflected copies are missed by exact and caught by a normalization; aligned copies caught by the aligned statistic.
- **Voynich:** "repeats beyond own shuffle" needs z > 4 against both shuffles. "Language-like" needs the lift ratio to lie inside the range of the four languages.

### Positive controls

Endings scrambled (3-gram coverage, scrambled against original):

| Corpus | Exact | Stemmer | First 3 units | z of first 3 units |
|---|---|---|---|---|
| latin_bede | 6 of 2,100 | 2,129 of 2,822 (75%) | 1,264 of 3,877 | +38 |
| latin_caesar | 12 of 3,215 | 3,234 of 4,251 (76%) | 2,594 of 6,537 | +55 |
| italian_dante | 790 of 6,426 (12%) | 2,937 of 6,982 (42%) | 3,994 of 8,778 | +45 |
| italian_prose | 358 of 7,567 (5%) | 4,152 of 8,569 (48%) | 5,637 of 10,945 | +72 |

- **Latin passes** all three marks. Lemma-level repeats survive root normalization.
- **Italian misses two marks narrowly** (12% against 10%; 42% and 48% against 50%). The light Italian stemmer leaves many words untouched. Detection still holds at z +45 and more.
- **Stripping only the top-5 endings is too timid** for Latin (42 of 2,167). Truncation and the stemmer do the work.

Formulas injected into a page-shuffled text (4-gram coverage against the within-page null):

| Base, variant | Exact | Top-5 endings stripped | Top-10 endings stripped | First 3 units |
|---|---|---|---|---|
| Voynich, exact, 2 copies | 32 / 1.6 (z +9.3) | z +2.9 | z +2.3 | z −0.4 |
| Voynich, exact, 5 copies | 68 / 1.6 (z +20.4) | z +6.4 | z +3.2 | z +0.4 |
| Voynich, inflected, 5 copies | 8 / 1.6 (z +2.0) | 76 / 11.0 (z +6.0) | z +3.3 | z −1.2 |
| Voynich, inflected, 10 copies | z +2.0 | z +12.4 | z +4.9 | z +0.1 |
| Bede, exact, 5 copies | 60 / 0.0 | 60 / 0.0 | z +16.9 | z +8.5 |
| Bede, inflected, 5 copies | 0 / 0.0 | 60 / 0.0 | z +16.9 | z +4.7 |

- **Exact formulas pass.** Three 4-word formulas repeated only twice each are already visible in Voynich text (z +9.3).
- **Inflected formulas pass,** with a caveat: the inflection used the same top-5 endings that the winning normalization strips, so that normalization had the answer.
- **Truncation is blind to formulas in Voynich.** Its null is high and noisy (about 125 ± 30 tokens), because so many Voynich words share their first 3 units. Ten copies of three formulas give only z +2.5.
- **Aligned formulas pass** against the within-line null (Voynich base z +6.0, Bede base z +9.7). Deviation: the criterion named the rotate-lines null, which was run on the five corpora only.

### Voynich against its shuffles and against the languages

Lift = real / within-page shuffle mean. The within-line lift is in brackets.

| Normalization, n | Voynich real / null (z) | Voynich lift | Lift range of the four languages |
|---|---|---|---|
| exact, 2 | 12,396 / 10,416 (z +20.9) | 1.19 (1.14) | 1.4 to 2.4 |
| exact, 3 | 988 / 250 (z +19.7) | 3.9 (2.8) | 5.1 to 47 |
| exact, 4 | 8 / 1.2 (z +2.4) | 6.5 (2.2) | 75 to 1,187 |
| exact, 5 and 6 | 0 / 0 | | 119 to 562 tokens at n=5, null 0 |
| one-edit, 3 | 5,938 / 3,240 (z +22.3) | 1.8 (1.5) | 1.7 to 11.8 |
| one-edit, 4 | 281 / 50.6 (z +10.1) | 5.6 (3.8) | 7.5 to 601 |
| first 3 units, 3 | 5,823 / 3,520 (z +21.8) | 1.7 (1.4) | 4.0 to 7.1 |
| first 3 units, 4 | 431 / 109 (z +11.3) | 3.9 (2.0) | 43 to 140 |
| first 3 units, 5 | 45 / 3.0 (z +7.0; within-line z +3.3) | 15 | 957 and up |
| first 4 units, 4 | 52 / 6.6 (z +5.7; within-line z +3.1) | 7.9 (3.7) | 65 to 940 |
| top-5 endings stripped, 4 | 32 / 10.7 (z +2.3) | 3.0 (1.8) | 47 to 1,224 |
| top-10 endings stripped, 4 | 252 / 109 (z +4.5; within-line z +2.5) | 2.3 (1.5) | 5.3 to 874 |
| endings and first unit stripped, 4 | 651 / 272 (z +7.0; within-line z +5.0) | 2.4 (1.7) | 5.2 to 874 |

- **Pairs and triples repeat more than chance** at every normalization but one (z +5 to +22 against both shuffles). The exception is pairs truncated to 2 units, which is saturated: 33,055 of 34,873 tokens are covered in the real text and in the shuffle alike. The lift is small: 1.0 to 1.2 for pairs, 1.2 to 3.9 for triples.
- **Exact phrases of 4 or more words do not exist.** One 4-gram occurs twice (`ol shedy qokedy qokeedy`); nothing of 5 or 6 words repeats. The shuffle gives the same.
- **Root-normalized and one-edit 4-grams are above the shuffle** (first 3 units z +11.3 / +6.0; one-edit z +10.1 / +8.2). The lift is 2 to 6, where the languages have 8 to 600.
- **Voynich is below the language range in every cell for n = 2 to 4 but one.** The exception is one-edit triples against the page shuffle (1.8, inside 1.7 to 11.8). No normalization moves it toward the languages.
- **What the root-level repeats are:** runs of near-identical words, not phrases. The most repeated truncated 4-grams are `qoke qoke qoke ched` (4), `ol shed qoke qoke` (4), `qoke qoke qoke qoke` (3). The languages' top 4-grams are formulas: `anno ab incarnatione domini` (11), `per la qual cosa` (19), `ed elli a me` (24).
- **Formula candidates:** exact triples occurring 4+ times: Voynich 6 (shuffle 0.3), languages 28 to 137. The most frequent exact triple occurs 5 times (`ol s aiin`, `ol shedy qokedy`); the shuffle gives 3.0. Exact 4-grams occurring 4+ times: Voynich 0, languages 1 to 19.
- **Agreement with the preliminary probe:** the probe's lifts (3.9 at n=3, about 4 at n=4 truncated) are reproduced. The probe counted windows where this round counts tokens, so its raw numbers are smaller.

### Line-aligned repeats

Against the rotate-lines null, which keeps most within-line adjacency and destroys distance from the line edges:

| Statistic | Voynich real / null (z) | Voynich lift | Language lifts |
|---|---|---|---|
| Aligned pairs, from line start | 4,485 / 3,313 (z +18.7) | 1.35 | 1.12 to 1.26 |
| Aligned pairs, from line end | 4,238 / 3,285 (z +10.6) | 1.29 | 1.13 to 1.21 |
| Aligned triples, from line start | 118 / 72.9 (z +2.2) | 1.6 | 1.5 to 2.0 |
| Aligned triples, from line end | 141 / 68.2 (z +4.1) | 2.1 | 1.4 to 1.6 |
| Line templates, exact | 108 / 64.4 (z +6.0) | 1.7 | 1.4 to 1.7 |
| Line templates, first 3 units | 1,907 / 1,113 (z +19.4) | 1.7 | 1.15 to 1.31 |
| Aligned pairs, first 3 units, from line start | 13,165 / 11,106 (z +22.0) | 1.19 | 1.07 to 1.09 |

- **Pairs are position-bound in Voynich more than in the controls** (lift 1.35 against at most 1.26; root-level templates 1.7 against at most 1.31).
- **The controls are not zero** although their lines are artificial. Rotation itself breaks one adjacency per line, so part of every lift is an artefact of the null. Only the difference between Voynich and the controls can be read.
- **Reading:** this is the known line-position effect (`ledger/claims/line-position-effects.md`): certain word shapes prefer the line start and end, so short sequences recur at the same position. Aligned exact triples are few (118 and 141 tokens) and no line-length formula recurs.

**Verdict:** Voynich repeats word pairs and triples above its own shuffles, and repeats loose "same-root" runs of up to 4 or 5 words. It has no repeated phrases or formulas of the kind all four language controls have, at any normalization. The controls show that exact formulas repeated twice, and ending-varied formulas repeated five times, would have been found.

## Caveats

- **#66 cannot see close languages.** The strata test fails its own Latin/Italian control. A null result here is weak evidence against a hybrid of two similar-looking layers.
- **Stratum membership is by spelling only.** A hybrid whose layers share one orthography would be invisible to the strata test and to the code-switching test alike.
- **Held-out k is uninformative** in both mixture models and in the HMM: it picks the largest k tried for every corpus.
- **The code-switching statistic that works was chosen after seeing the controls.** The pre-registered one (`d_run`) is not specific. The Voynich conclusion does not depend on which is used: both show a small within-line excess, and stickiness shows it is mostly page composition.
- **Circular-shift nulls for the regime cross-tabs are conservative** for page-level variables, since a shift keeps long blocks together. Read the V values, not the z.
- **#67 gives no merge rate for Voynich.** The estimator is biased in the languages and non-monotone in Voynich.
- **Everything rests on one transliteration and its spaces** (ledger hole 8). The compound and phrase tests in particular change if #65 finds the word boundaries are wrong.
- **The made-up-string null is fitted on the same types it is compared with** (ledger hole 5 in mild form). It is used only as a baseline, never as a model of the text.
- **Controls are still the wrong shelf** (ledger shared hole 6): Bede, Caesar, Dante and Boccaccio, not a herbal or recipe book. A recipe collection would probably have more formulas than these, which would widen the #68 contrast. That is not tested.
- **Third box not run:** the Timm & Schinner generator text and the Naibbe ciphertext in `ledger/sources/` were not run through these tests. The #68 picture (loose near-repeats, no phrases) is what self-citation predicts, and that comparison should be made directly.
- **Many cells, no correction** in the #68 table (about 45 normalization-by-n cells per null). The verdict rests on the pattern across all of them, not on any one.

## Deviations from the brief and from the pre-registration

- **3-fold held-out, not 5,** and one EM restart for null fits, because the machine was shared and the run was capped at 4 workers.
- **Order-1 null on two corpora only** (Voynich, Bede). It is a calibration check.
- **Control nulls for #66 use k = 1, 2 only** (`run_66c`).
- **`latin_fold=True` touches Voynich:** `lib10.load_corpus` applies the v→u fold to the Voynich view too, despite its docstring. One token (`vor`) is affected in the #66 runs, giving 7,018 types instead of 7,019.
- **First #67 and #68 launches crashed** (Python 3.14 starts workers by forkserver, so module globals were missing). Both were rerun with a fork pool; no partial output was used.
- **Rotate-lines null not run on the aligned formula control;** the within-line null is reported instead.
- **Italian scramble control misses two marks** as noted; reported as a partial fail.
- **This report was not written by the agent:** the harness refused the file write, so the text was returned in the final message for the controller to save.
