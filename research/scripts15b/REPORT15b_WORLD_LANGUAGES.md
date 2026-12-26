# Round 15b (issue #76): pre-registered rerun

No decipherment claim and no meaning assigned. "Nearest" means a neighbour in a space of eight feature families.

## Pre-registration (`results15b/criteria.json`, written before any 10b Voynich number)
- **Features:** F1-F7 and F9, equal family weights of 1/8. F8 gets weight 0.
- **Corpus:** `lib10.load_corpus('voynich_running', version='10b')`, 35,070 tokens. I kept the matched size of 34,873 by truncating to the first 34,873 tokens in manuscript order. The four round-10 controls are exactly 34,873 tokens and would drop out of the full-size pool at 35,070. Every language is laid on the skeleton of the truncated 10b text.
- **Control split:** language corpora use 20 blocks of 1,000 consecutive words, block i starting at word i·floor(N/20); even blocks are A, odd blocks are B. Voynich uses the same 20 blocks snapped to page boundaries (whole pages until a block holds at least 1,000 tokens), each half cut to 10,000 tokens.
- **Bars, tau, rank rule:** top-1 ≥ 0.90, top-3 ≥ 0.97 and Voynich nearest its own half. The tau definition and the 70% rank-1 rule are as in round 15.
- **Bootstrap:** 60 replicates, each keeping a random 80% of the pages with no page twice.
- **Compute:** 30-seed nulls (within-page word shuffle and glyph-within-word shuffle), CPU only, 4 workers. All 465 battery jobs ran with none failed, plus 115 bootstrap jobs.

## Voynich against the 35 full-size languages
tau = 1.090 (Bede/Caesar 0.389, Dante/Decameron 0.387, Greek NT/Herodotus 1.090). The median nearest-neighbour distance between different languages is 0.516.

| Rank | Language | D | D/tau | Bootstrap rank [5%, 95%] | P(rank 1) |
|---|---|---|---|---|---|
| 1 | Classical Chinese (pinyin + tone) | 1.44 | 1.32 | 1 [1, 1] | 1.00 |
| 2 | Herodotus | 1.64 | 1.50 | 2 [2, 2] | 0 |
| 3 | Caesar | 1.68 | 1.54 | 3 [3, 3] | 0 |
| 4 | Boccaccio (italian_prose) | 1.71 | 1.57 | 4 [4, 4] | 0 |
| 5 | Gothic | 1.73 | 1.59 | 5 [5, 5] | 0 |
| 6 | Dante | 1.75 | 1.61 | 6 [5, 6] | 0 |
| 7 | Ge'ez (T) | 1.78 | 1.63 | 7 [7, 8] | 0 |
| 8 | Pointed Hebrew (T) | 1.79 | 1.65 | 8 [6, 9] | 0 |
| 9 | Bede | 1.81 | 1.66 | 10 [9, 10] | 0 |
| 15 | Arabic, Qur'an (T) | 2.02 | 1.85 | 16 [14, 17] | 0 |
| 16 | Greek NT (T) | 2.04 | 1.88 | 17 [15, 18] | 0 |
| 18 | Nahuatl NT (modern) | 2.05 | 1.88 | 18 [15, 19] | 0 |
| 20 | Mongolian (T) | 2.08 | 1.91 | 20 [19, 22] | 0 |
| 23 | Persian Shahnameh (T) | 2.19 | 2.01 | 24 [23, 25] | 0 |
| 26 | Bohairic Coptic (T) | 2.26 | 2.07 | 25 [24, 27] | 0 |
| 29 | Classical Armenian (T) | 2.35 | 2.15 | 29 [29, 30] | 0 |
| 30 | Romani (T) | 2.39 | 2.19 | 30 [28, 31] | 0 |
| 31 | Syriac (T) | 2.43 | 2.23 | 32 [31, 33] | 0 |
| 32 | Hindi (T) | 2.46 | 2.25 | 33 [31, 33] | 0 |
| 33 | Turkish (T) | 2.47 | 2.26 | 31 [30, 33] | 0 |
| 35 | Classical Tibetan | 2.96 | 2.72 | 35 [35, 35] | 0 |

- **Nearest language:** Chinese is resolved at rank 1 (P = 1.00 against the 0.70 rule), but it is nearest and not near: no untransformed language is at or under tau. Nothing outside the top group stands out, and no traveller language does either.
- **Why Chinese is nearest:** 49% of its squared distance is F9 (type/token ratio 0.036 against 0.206, hapax share 0.286 against 0.687). It is close on H2, H2 ratio and word length.
- **Leave-one-family-out:** Chinese stays first when any single family is removed.

## Language+transform pairs
All 35 languages crossed with 9 transforms. Three pairs are at or under tau, as in round 15.

| Rank | Pair | D | D/tau | Bootstrap rank [5%, 95%] | P(rank 1) |
|---|---|---|---|---|---|
| 1 | Bede + alphagram | 0.96 | 0.88 | 1 [1, 1] | 0.95 |
| 2 | Chinese + edge markers | 1.02 | 0.93 | 2 [1, 2] | 0.05 |
| 3 | Caesar + alphagram | 1.05 | 0.96 | 3 [3, 3] | 0.00 |
| 4 | Chinese + abjad | 1.26 | 1.16 | 5 [5, 9] | 0 |
| 5 | Herodotus + alphagram | 1.27 | 1.16 | 4 [4, 4] | 0 |
| 6 | Old French + alphagram | 1.33 | 1.22 | 6 [5, 7] | 0 |
| 7 | Hindi + edge markers (T) | 1.33 | 1.22 | 6 [5, 7] | 0 |
| 9 | Romani + edge markers (T) | 1.37 | 1.25 | 9 [8, 11] | 0 |

- **Best transform per traveller language:** none of them reaches tau. Hindi 1.33 and Romani 1.37 (edge markers), Greek NT 1.43 (edge markers), Persian 1.49 (verbose cipher), Arabic 1.64, Hebrew 1.66, Ge'ez 1.64 and Mongolian 1.64 (alphagram), Coptic 1.77, Armenian 1.85, Turkish 1.85, Syriac 1.86.
- **Mean D by transform over the 35 languages:** edge markers 1.67, alphagram 1.88, none 2.07, Naibbe-style 2.30, verbose 2.58. Edge markers and sorting help; the abbreviation forms, vowel dropping and the verbose cipher hurt on average.
- **Sorted Bede:** 54% of its remaining squared distance is word length (6.1 against 4.3 units).

## Romanization sensitivity
Seven of the ten alternate schemes are script-dominated (scheme-to-scheme distance above the 0.516 median).

| Language | Scheme change | D between schemes | D to Voynich | Rank of 35 |
|---|---|---|---|---|
| Chinese | pinyin -> characters | 4.67 | 1.44 -> 4.87 | 1 -> 35 |
| Sanskrit | phonemes -> aksharas | 3.03 | 1.86 -> 3.90 | 11 -> 35 |
| Korean | jamo -> syllable blocks | 2.53 | 2.04 -> 3.53 | 17 -> 35 |
| Ge'ez | consonant + vowel -> fidel signs | 1.93 | 1.78 -> 2.90 | 7 -> 34 |
| Hebrew | pointed -> unpointed | 1.58 | 1.79 -> 2.41 | 8 -> 30 |
| Arabic | vocalized -> consonant text | 1.44 | 2.02 -> 2.29 | 15 -> 27 |
| Tibetan | treebank words -> syllable words | 0.86 | 2.96 -> 3.61 | 35 -> 35 |
| Czech | diacritics stripped | 0.46 | 2.31 -> 2.21 | 28 -> 24 |
| Hungarian | diacritics stripped | 0.40 | 2.13 -> 2.01 | 22 -> 15 |
| Greek NT | digraph units | 0.26 | 2.04 -> 1.97 | 16 -> 14 |

The last three are not script-dominated. Every syllabic or consonant-only form is further from Voynich than the phonemic form of the same language.

## 20,000-token tier
Three Voynich page sets, largest distance between them 0.076. Nearest items: Chinese 1.50, Byzantine Greek (T) 1.61, Herodotus 1.71. Byzantine Greek is about 3 times its own same-language distance of 0.51, so it is not a neighbour. No bootstrap was run in this tier.

## Colonial Mesoamerican corpora (issue #110)
- **Kaqchikel (Annals of the Cakchiquels):** 14,683 words, built by `scripts15b/151b_build_kaqchikel.py` into `results15b/corpora/`. It is too short for the full or 20,000 tier and for a two-halves control, so it ran only in a 10,000-token tier (first 10,000 words), as exploratory.
- **Kaqchikel result:** rank 24 of 42 in both directions at D 2.01 and 2.00. Tau for that tier is 0.59 and 0.50 (3.4 to 4.0 tau). Bootstrap rank 26 [22, 29], P(rank 1) 0. Voynich's own other half sits at 0.12.
- **Nican Mopohua:** about 3,300 words, too short, not run. Modern Nahuatl stays in the pool at rank 18.
- **Licence:** the repository is MIT; the Gaskell and Bowern data file has no separate licence note. Nothing was added to `data15/`.

## What changed versus round 15

| Item | Round 15 | Round 15b |
|---|---|---|
| Features | 9 families | F8 dropped |
| Control split | first vs last 10,000 tokens | interleaved blocks |
| Control result | FAIL, 0.683 / 0.854 | PASS, 1.000 / 1.000 |
| Bars | 0.80 / 0.95 | 0.90 / 0.97 |
| Voynich corpus | round-10 text | 10b text, truncated to 34,873 |
| Bootstrap | pages with replacement | 80% without replacement |
| Rankings | NOT CERTIFIED | certified |

- **Bootstrap bias fixed:** the bootstrap distance for Chinese now matches the point estimate (1.45 against 1.44). Round 15 had 1.10 against 1.42.
- **Distances barely moved:** every language is within 0.03 of round 15's F8-off post hoc reading, with the same tau of 1.09. The 10b fix changes nothing material.
- **Pairs:** the three pairs under tau are the same. Round 15 had Bede+alpha 0.97, Chinese+edge 0.99 and Caesar+alpha 1.05; now 0.96, 1.02 and 1.05.

## Caveats
- **Bootstrap spread is too narrow.** Subsampling 80% of pages without replacement gives roughly half the true spread, so P(rank 1) values of 1.00 and 0.95 are optimistic. Chinese leads the next language by 0.20, which is robust. Bede+alpha leads Chinese+edge by only 0.06, which is not resolved once the spread is doubled.
- **Control scope:** it shows the battery identifies a text within the 41-corpus pool. It does not show a true neighbour could be found if it were absent from the pool.
- **Truncation:** the dropped 197 tokens are the manuscript tail. I did not test whether 35,070 changes anything.
- **F8 dropped:** the comparison is blind by design to Voynich's line-position hapax excess (+0.093 at line start and end).
- **Other caveats from round 15 still apply:** pinyin is anachronistic, many corpora are later-text proxies, Bible-derived corpora share repetition features, transforms are single seeded instances, and the Judeo-vernacular, Armeno-Kipchak and similar corpora are still not obtained.

## Files
- **Scripts (`scripts15b/`):** `150b_criteria.py`, `151b_build_kaqchikel.py`, `152b_battery.py`, `153b_rank.py`, `154b_bootstrap.py`, `155b_summarize.py`, and `w15b.py`, which imports `scripts15/world` and patches only the Voynich corpus, the split, F8 and the output directory.
- **Results (`results15b/`):** `criteria.json`, `battery_{even,full,mid,kaq,trans}.jsonl`, `ranking.json`, `boot_{full,tier10k}.jsonl`, `boot_jobs.json`, `summary.json`, `tables.md` (the full 35-row tables), and `corpora/`.
- **Not touched:** README, CHANGELOG and the wiki still need a row for this round.
