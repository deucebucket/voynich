> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 15 (issue #76): worldwide language battery

**Owner's words:** [project hypothesis, see Research Questions in the ledger], and, as a priority note during the run, [project hypothesis, see Research Questions in the ledger]

No decipherment claim is made and no meaning is assigned to anything. A "nearest" language here is a neighbour in a space of twenty statistics. It is not a reading and not a language identification.

## Result in short

1. **The pre-stated positive control failed.** A held-out 10,000-token sample was ranked nearest to its own corpus in 68.3% of cases (criterion 80%) and in the top three in 85.4% (criterion 95%). By the rule stated before the run, **every language ranking below is NOT CERTIFIED.**
2. **Voynich is far from every one of the 41 language corpora, and that part is robust.** Voynich's own held-out half sits at distance 0.46 from its other half. The nearest language sample is at 3.46. No language, in any script tested, comes near.
3. **One metric family broke the pre-stated distance.** Hapax-by-line-position (F8) supplies 89% of the squared distance to the nearest language. It is the same large term for every language, because every language is laid on pseudo-lines and cannot show a line effect. With F8 left out (a leave-one-family-out that was in the code before the run), the picture is readable: nearest plain language is Classical Chinese in pinyin plus tone (D = 1.42); nearest language+transform pairs are Latin with letters sorted inside each word (Bede 0.97, Caesar 1.05) and pinyin Chinese with edge markers (0.99). These three are inside the "same language, different text" threshold (1.09). Nothing untransformed is.
4. **Script choice moves a language further than changing the language does.** Chinese goes from rank 1 of 35 (pinyin) to last (characters). Ge'ez, Sanskrit and Korean fall to the bottom when written with one glyph per syllable. So "nearest language" is to a large degree "nearest writing system".
5. **None of the traveller languages stands out.** Ge'ez and pointed Hebrew are mid-upper (ranks 7 and 8 of 35), Byzantine Greek is rank 2 of 41 at 20,000 tokens, the rest are in the lower half. All are 1.6 to 2.5 away, against 0.39 for Bede to Caesar.

## What was run

| Step | Script | Output |
|---|---|---|
| Download | `scripts15/150_fetch.py` | `data15/raw/<source>/`, `data15/raw/fetch_log.json` |
| Build | `scripts15/151_build.py` | `data15/corpora/*.json`, `data15/manifest15.json` |
| Criteria (before the battery) | `scripts15/152_criteria.py` | `results15/criteria15.json` (written 2026-11-18, not overwritten) |
| Battery, 30 seeds per null | `scripts15/153_battery.py half full mid trans even` | `results15/battery_*.jsonl` |
| Ranking, control, sensitivity | `scripts15/154_rank.py` | `results15/ranking15.json` |
| Bootstrap, 60 replicates | `scripts15/155_bootstrap.py` | `results15/boot_*.jsonl` |
| Tables | `scripts15/156_summarize.py` | `results15/summary15.json`, `results15/tables15.md` |

The package is `scripts15/world/` (paths, sources, fetch, readers, romanize, build, transforms, layout, features, criteria, rank). CPU only, four worker processes, one thread each. 568 battery jobs, each with 30 within-page word shuffles and 30 glyph-within-word shuffles through `lib10.null_dist`. No job failed.

`data15/raw/` and `data15/corpora/` are in `.gitignore`. README, CHANGELOG and the wiki were not touched (outside this task's write scope); they need a row for this round.

## Corpus

51 corpora: 37 downloaded base corpora, the 4 round-10 controls, and 10 alternate-scheme variants. 35 base corpora reach 34,873 tokens (the `voynich_running` count) and are compared at full size. Six do not and are compared only at 20,000 tokens. "T" marks the traveller and foreign-community languages of the priority note. "later" means the text is later than 1450 and stands in for a language that is attested earlier.

| Corpus | T | Tokens | Text | Date of text | Licence |
|---|---|---|---|---|---|
| latin_bede, latin_caesar, italian_dante, italian_prose | | 34,873 each | round-10 controls | period | see REPORT10 |
| old_french | | 40,937 | PROFITEROLE, 9th-13th c. | period | CC BY-NC-SA 3.0 |
| old_english | | 23,673 (20k only) | ISWOC: W. Saxon Gospels, Apollonius, Chronicle, Orosius | period | CC BY-NC-SA 3.0 |
| old_norse | | 55,342 | IcePaHC texts dated 1150-1450 | period | CC BY-SA 4.0 |
| gothic | | 55,336 | Wulfila | period | CC BY-NC-SA 3.0 |
| german_luther | | 80,000+ | German Bible, NT | later | CC0 |
| ocs | | 80,000+ | Codex Marianus and others | period | CC BY-NC-SA 3.0 |
| old_east_slavic | | 55,484 | TOROT chronicles | period | CC BY-NC-SA 3.0 |
| czech_kralice | | 80,000+ | Czech Bible, NT | later | CC0 |
| hungarian_bible | | 80,000+ | Hungarian Bible, NT | later | CC0 |
| basque_1571 | | 79,411 | Leizarraga NT, 1571 | later | CC0 |
| romani_nt | T | 80,000+ | Romani NT, modern | later | CC0 |
| hindi_bible | T | 80,000+ | Hindi NT, modern (Indo-Aryan relative of Romani) | later | CC0 |
| armenian_classical | T | 72,625 | CAVaL, 5th c. | period | CC BY-SA 4.0 |
| greek_nt | T | 80,000+ | Greek NT (PROIEL) | period | CC BY-NC-SA 3.0 |
| greek_byzantine | T | 24,289 (20k only) | Sphrantzes, Chronicle, 15th c. | period | CC BY-NC-SA 3.0 |
| greek_herodotus | | 80,000+ | Herodotus | period | CC BY-NC-SA 3.0 |
| hebrew_biblical | T | 80,000+ | Masoretic Pentateuch (PTNK), pointed | period | CC BY-SA 4.0 |
| arabic_quran | T | 78,248 | Qur'an, vocalized (Tanzil) | period | CC BY 3.0 |
| syriac_peshitta | T | 65,581 | Peshitta NT, unpointed | period | CC0 |
| geez | T | 38,629 | Ge'ez Genesis and Psalms | period | repo Apache-2.0; text from ethiopicbible.com |
| persian_shahnameh | T | 80,000+ | Ferdowsi, c. 1010 (verse) | period | public-domain text; repo has no licence file |
| turkish_bible | T | 67,368 | Turkish Bible, modern | later | CC0 |
| uyghur_ud | T | 32,291 (20k only) | modern Uyghur prose | later | CC BY-SA 4.0 |
| mongolian_wiki | T | 58,548 | 10 modern Mongolian encyclopedia articles | later | CC BY-SA 4.0 |
| coptic_sahidic | T | 24,006 (20k only) | Coptic Scriptorium | period | CC BY 4.0 |
| coptic_bohairic | T | 73,196 | Bohairic NT | period | CC0 |
| old_georgian | T | 27,337 (20k only) | GLC hagiography | period | per UD README |
| chinese_classical | | 58,381 | Kyoto: Analects, Mencius and others | period | CC BY-SA 4.0 |
| sanskrit_vedic | | 43,829 | Vedic treebank | period | CC BY-SA 4.0 |
| tibetan_classical | | 80,000+ | mDzangs blun, 9th c. | period | no licence file; statistics only |
| akkadian | | 20,134 (20k only) | Assyrian royal inscriptions | period | CC BY-SA 4.0 |
| korean_bible, kannada_bible, vietnamese_bible, malay_indonesian, nahuatl_nt, kabyle_nt | | 63,181 to 80,000+ | Bible translations, modern | later | CC0 |

Full table with schemes, type counts and sources: `results15/tables15.md`, section "Corpora". Every Bible-derived corpus is the same passage (New Testament from Matthew 2), so those corpora are parallel in content.

**Not obtained.** Judeo-Italian and Judeo-German (no open corpus found; the `abjad` transform of Italian and German is the stand-in). Old Turkic and Chagatai (the UD Old Turkish treebank is a few hundred tokens; modern Turkish and Uyghur stand in). Middle Mongol (modern Khalkha stands in). Middle High German, Old Czech, Old Hungarian, Occitan, Armeno-Kipchak, Old Irish (two treebanks, a few thousand tokens), Hittite, Old Javanese. Wikipedia rate-limited the Mongolian download after 10 of 30 articles; the 10 give 58,548 tokens and were not retried.

**Cross-check with `docs/history/how-it-circulated.md` section 9.2.** Its ten ranks are all represented except the vernaculars in Hebrew script (rank 1, stand-in only) and Armeno-Kipchak. Its request to run the Hebrew-script group in both a Hebrew-letter and a romanized form is met for Biblical Hebrew (pointed and unpointed). Of its "home" set, Middle High German, Alemannic, Venetian, Lombard and Occitan are missing.

## Romanization

One documented scheme per language, in `scripts15/world/romanize.py`. Lowercase; non-letters dropped; a word with a digit dropped.

- **Alphabets** (Latin-script languages, Greek, Cyrillic, Armenian, Georgian, Coptic, Gothic): one unit per letter. Phonemic diacritics stay part of the letter. Accents, breathings and titla are stripped. This is a 1:1 relabelling of a romanization, so the labels do not matter.
- **Abjads**: Arabic and Hebrew are pointed in the source, so the primary scheme writes short vowels as units; the alternate is the consonant text. Syriac and Persian sources are unpointed and have only the abjad form.
- **Abugidas** (Ge'ez, Hindi, Kannada, Sanskrit in IAST): split into consonant and vowel units. Alternate for Ge'ez and Sanskrit: one unit per written syllable.
- **Korean**: jamo; alternate, syllable blocks. **Vietnamese**: letters plus one tone unit per syllable.
- **Classical Chinese**: Mandarin pinyin letters plus a tone unit, from the Unihan kMandarin reading; alternate, one unit per character. The readings are modern Mandarin, about two thousand years later than the texts. This is the weakest scheme in the set.
- **Tibetan**: orthographic letters, inherent *a* unwritten; words from the treebank. Alternate: every syllable is its own word.
- Words are written words: multiword-token ranges and `SpaceAfter=No` joins are honoured, so clitic chains stay single words. Chinese and Tibetan have no word spaces; the treebank segmentation is used.

## Battery and distance (stated before the run)

Twenty features in nine families, each family weight 1, split evenly inside the family. Distance is the weighted root mean square of differences, each divided by the feature's standard deviation over the untransformed base corpora at the same size.

| Family | Features | Null |
|---|---|---|
| F1 glyph entropy level | H1, H2, H3 (lib10) | none (raw) |
| F2 glyph ordering | H2 and H3 as ratio to the null | glyph-within-word shuffle |
| F3 word length | mean, sd | none |
| F4 positional rigidity, affix concentration | rigidity, top-10 two-unit prefix and suffix share, minus null | glyph-within-word shuffle |
| F5 next-word conditional entropy | ratio to null | within-page shuffle |
| F6 top-50 MI decay | excess at d=1, d=2, mean of d=3..5 | within-page shuffle |
| F7 repeated n-grams | repeated bigram and trigram share minus null | within-page shuffle |
| F8 hapax by line position | hapax rate at line start and line end minus overall, minus null | within-page shuffle |
| F9 vocabulary at equal size | type/token ratio, hapax share | none |

Sizes: 34,873 tokens on the `voynich_running` skeleton; 20,000 for the short corpora; 10,000 for the control. Corpora are only compared at equal size.

Pass/fail rules, from `results15/criteria15.json`:

- **Positive control:** top-1 at least 0.80 and top-3 at least 0.95, and Voynich's held-out half nearest its own other half. Otherwise the rankings are not certified.
- **Match threshold tau:** the largest distance between two texts of one language (Bede/Caesar, Dante/Decameron, Greek NT/Herodotus). Only an item at or under tau is called a statistical neighbour.
- **Rank resolution:** rank 1 in at least 70% of 60 page-block bootstrap replicates.
- **Script-dominated:** the distance between two schemes of one language exceeds the median nearest-neighbour distance between different languages.

## Positive control: FAIL

| Version | Top-1 | Top-3 | Voynich own half: D own / nearest language |
|---|---|---|---|
| **Pre-stated** (first vs last 10,000 tokens, all families) | **0.683** | **0.854** | rank 1; 0.46 / 3.46 |
| Post hoc: F8 left out | 0.878 | 0.927 | rank 1; 0.10 / 1.62 |
| Post hoc: interleaved split, all families | 0.683 | 0.805 | rank 1; 0.43 / 3.40 |
| Post hoc: interleaved split, F8 left out | 1.000 | 1.000 | rank 1; 0.10 / 1.37 |

41 corpora. The post hoc rows were run after the failure was seen. They explain it; they do not rescue it.

Two causes:

1. **F8 is noise for the languages.** On pseudo-lines the hapax-by-line feature of a language is the noise of the layout (sd 0.005), and the distance divides by that sd. It carries one ninth of the weight and no information about the language.
2. **First and last samples are often different texts.** The misses that remain without F8 are Greek NT (nearest: Byzantine Greek), Bohairic Coptic, Old East Slavic (nearest: OCS), Basque, Turkish. With an interleaved split, where both samples cover the same texts, all 41 are identified. So the battery separates *texts in a writing system* well and *languages across texts* less well.

## Voynich against the languages, pre-stated distance

tau = 1.17 (Bede/Caesar 0.77, Dante/Decameron 0.84, Greek NT/Herodotus 1.17). Median nearest-neighbour distance between different languages: 0.64.

| Rank | Language | D | Bootstrap rank, median [5%, 95%] | P(rank 1) |
|---|---|---|---|---|
| 1 | hungarian_bible (later) | 6.15 | 12 [2, 28] | 0.02 |
| 2 | geez (T) | 6.18 | 7 [1, 22] | 0.08 |
| 3 | latin_bede | 6.24 | 10 [1, 30] | 0.07 |
| 4 | italian_dante | 6.32 | 8 [2, 22] | 0.03 |
| 5 | greek_herodotus | 6.33 | 8 [1, 27] | 0.08 |
| 11 | chinese_classical | 6.50 | 2 [1, 5] | 0.38 |
| 35 | old_east_slavic | 7.34 | 33 [28, 35] | 0.00 |

Every language is between 6.15 and 7.34, five to six times tau. No language is a neighbour, and the order is not resolved: the largest P(rank 1) is 0.38. The best pair is `greek_nt+mark_edge` at 5.90; the largest P(rank 1) among pairs is 0.23.

The whole range is produced by F8. Voynich's line-initial and line-final hapax excess is +0.089 and +0.090; the languages sit at 0.000 ± 0.005. That is 17 and 20 standard deviations, and 89% of D² for the nearest language. This restates the round-10 caveat that no control on pseudo-lines reproduces a line effect. It says nothing about which language is closer.

## Secondary reading: F8 left out

This is the pre-coded leave-one-family-out for F8, shown in full. Promoting it to a main table was decided after seeing the result, so treat it as exploratory. tau = 1.09 (Bede/Caesar 0.39, Dante/Decameron 0.39, Greek NT/Herodotus 1.09). Median nearest-neighbour distance between languages: 0.52.

### Languages (35 at full size)

| Rank | Language | D | Bootstrap D [5%, 95%] | Bootstrap rank [5%, 95%] |
|---|---|---|---|---|
| 1 | chinese_classical (pinyin + tone) | 1.42 | 1.10 [1.05, 1.18] | 1 [1, 1] |
| 2 | greek_herodotus | 1.66 | 1.64 [1.61, 1.69] | 2 [2, 3] |
| 3 | latin_caesar | 1.70 | 1.67 [1.63, 1.71] | 4 [3, 6] |
| 4 | italian_prose | 1.73 | 1.67 [1.63, 1.70] | 4 [3, 6] |
| 5 | gothic | 1.74 | 1.69 [1.65, 1.75] | 6 [4, 9] |
| 6 | italian_dante | 1.77 | 1.75 [1.71, 1.79] | 11 [9, 14] |
| 7 | geez (T) | 1.79 | 1.72 [1.68, 1.76] | 9 [6, 11] |
| 8 | hebrew_biblical, pointed (T) | 1.81 | 1.69 [1.66, 1.72] | 6 [3, 8] |
| 9 | old_french | 1.83 | 1.78 [1.72, 1.83] | 14 [11, 17] |
| 10 | latin_bede | 1.83 | 1.81 [1.77, 1.87] | 17 [14, 18] |
| 15 | arabic_quran (T) | 2.02 | 1.77 [1.74, 1.82] | 13 [10, 17] |
| 17 | greek_nt (T) | 2.06 | 1.78 [1.72, 1.83] | 14 [10, 17] |
| 20 | mongolian_wiki (T, later) | 2.10 | 1.99 [1.94, 2.03] | 23 [21, 24] |
| 23 | persian_shahnameh (T) | 2.21 | 2.12 [2.08, 2.18] | 29 [27, 31] |
| 25 | coptic_bohairic (T) | 2.27 | 2.05 [2.00, 2.12] | 25 [24, 29] |
| 29 | armenian_classical (T) | 2.36 | 2.18 [2.14, 2.23] | 32 [31, 33] |
| 30 | romani_nt (T, later) | 2.39 | 1.94 [1.90, 1.99] | 21 [20, 23] |
| 31 | hindi_bible (T, later) | 2.45 | 2.09 [2.01, 2.17] | 26 [24, 31] |
| 32 | syriac_peshitta (T) | 2.46 | 2.22 [2.15, 2.28] | 33 [32, 34] |
| 33 | turkish_bible (T, later) | 2.48 | 2.12 [2.07, 2.16] | 29 [26, 31] |
| 35 | tibetan_classical | 2.96 | 2.64 [2.56, 2.70] | 35 [35, 35] |

No untransformed language is under tau. Classical Chinese in pinyin is first in every replicate, but at 1.42 it is still 3.6 times the Bede-to-Caesar distance. Ranks 2 to 12 span only 1.66 to 1.90.

Why pinyin Chinese is nearest: it has the lowest H2 in the pool (2.67; Voynich 2.59), the strongest glyph-ordering constraint (H2 ratio 0.650; Voynich 0.688), the highest positional rigidity (0.449; Voynich 0.258) and short, uniform words (4.0 ± 1.1 units; Voynich 4.3 ± 1.5). A syllable written as initial, final and tone is a rigid slot structure. It is far on vocabulary: type/token ratio 0.036 against 0.201, and 1,917 word types against 7,019. This is Stolfi's old observation in the ledger, seen again, and it depends entirely on the scheme (see below).

### Language+transform pairs (35 languages x 9 forms)

| Rank | Pair | D | Bootstrap D [5%, 95%] | Bootstrap rank |
|---|---|---|---|---|
| 1 | latin_bede + alpha | **0.97** | 0.93 [0.90, 0.97] | 2 [2, 2] |
| 2 | chinese_classical + mark_edge | **0.99** | 0.78 [0.72, 0.84] | 1 [1, 1] |
| 3 | latin_caesar + alpha | **1.05** | 0.98 [0.96, 1.01] | 3 [3, 3] |
| 4 | chinese_classical + abjad | 1.26 | 1.08 [1.02, 1.15] | 5 [4, 6] |
| 5 | greek_herodotus + alpha | 1.28 | 1.26 [1.22, 1.29] | 8 [8, 10] |
| 6 | hindi_bible + mark_edge (T) | 1.34 | 1.26 [1.23, 1.31] | 9 [8, 10] |
| 7 | old_french + alpha | 1.34 | 1.28 [1.25, 1.32] | 10 [9, 11] |
| 8 | german_luther + mark_edge | 1.37 | 1.33 [1.29, 1.39] | 13 [11, 14] |
| 9 | romani_nt + mark_edge (T) | 1.38 | 1.33 [1.29, 1.37] | 12 [12, 14] |
| 10 | italian_prose + alpha | 1.38 | 1.30 [1.27, 1.33] | 11 [10, 12] |

Bootstrap ranks are among the 69 bootstrapped items (35 languages plus the 34 best pairs).

The three bold pairs are under tau = 1.09. By the stated rule they are statistical neighbours in this secondary distance, at about the distance of the Greek New Testament from Herodotus and 2.5 times the distance of Bede from Caesar. The order of the first two is not resolved: the point estimate puts sorted Latin first, the bootstrap puts marked Chinese first (see the bootstrap caveat).

For `latin_bede+alpha`, 53% of the remaining D² is word length (6.09 against 4.26 units) and 21% is positional structure. Sorting does not shorten Latin words, so the known word-length gap stays open. This confirms the round-12 interim result on a much wider pool: among 315 language-form combinations, sorted Latin is still at the front.

Mean D over the 35 languages, by transform: edge markers per token 1.69, alphagram 1.89, markers per type 1.99, none 2.09, suspension 2.27, Naibbe-style 2.30, abjad 2.34, truncation 2.46, verbose 2.58. Edge markers and sorting move most languages toward Voynich. Both abbreviation forms, vowel dropping and both verbose ciphers move them away on average. The best Naibbe-style pair is at 2.18.

Traveller languages with their best transform: Hindi 1.34 and Romani 1.38 (edge markers), Greek NT 1.45 (edge markers), Persian 1.48 (verbose), Ge'ez 1.65 and Mongolian 1.65 (alphagram), Arabic 1.66 and Hebrew 1.68 (edge markers), Coptic 1.80, Turkish 1.87, Armenian 1.88, Syriac 1.89. None is under tau. The Judeo-vernacular stand-in moves away: Italian prose 1.73 to 2.23 with vowels dropped, German 2.12 to 2.23.

### 20,000 tokens (41 corpora, includes the six short ones)

Voynich is the mean of three random 20,000-token page sets (largest distance between them 0.08). chinese_classical 1.48; **greek_byzantine (T) 1.63**; greek_herodotus 1.73; italian_prose 1.76; latin_caesar 1.77; hebrew_biblical (T) 1.81; **old_georgian (T) 1.82**; geez (T) 1.83. Further down: old_english 1.90, uyghur_ud (T) 2.11, coptic_sahidic (T) 2.15, akkadian 3.76 (last). Bootstrap ranks: Chinese 1 [1, 1], Byzantine Greek 2 [2, 2], Old Georgian 17 [14, 23]. The same-language distance Greek NT to Byzantine Greek is 0.51 at this size, so Byzantine Greek at 1.63 is not a neighbour. No transforms were run at this size.

## Romanization and script sensitivity (F8 left out, full size)

| Language | Primary -> alternate | D between the two schemes | D to Voynich | Rank among 35 |
|---|---|---|---|---|
| Classical Chinese | pinyin + tone -> characters | 4.67 | 1.42 -> 4.88 | 1 -> 35 |
| Sanskrit | phonemes -> aksharas | 3.03 | 1.88 -> 3.93 | 11 -> 35 |
| Korean | jamo -> syllable blocks | 2.53 | 2.06 -> 3.55 | 18 -> 35 |
| Ge'ez | consonant + vowel -> fidel signs | 1.93 | 1.79 -> 2.92 | 7 -> 34 |
| Hebrew | pointed -> consonant text | 1.58 | 1.81 -> 2.43 | 8 -> 30 |
| Arabic | vocalized -> consonant text | 1.44 | 2.02 -> 2.31 | 15 -> 27 |
| Tibetan | treebank words -> syllable words | 0.86 | 2.96 -> 3.61 | 35 -> 35 |
| Czech | diacritics kept -> stripped | 0.46 | 2.32 -> 2.22 | 28 -> about 25 |
| Hungarian | diacritics kept -> stripped | 0.40 | 2.14 -> 2.02 | 22 -> about 15 |
| Greek NT | letters -> th ph ch ps ks as two units | 0.26 | 2.06 -> 1.98 | 17 -> 13 |

Alternate ranks are read off the D values (the alternate replacing its primary in the list of 35). Median nearest-neighbour distance between different languages is 0.52. The first seven pairs exceed it and are script-dominated by the stated rule; the same seven are script-dominated under the pre-stated distance (threshold 0.64). A syllabic or logographic writing of a language is further from its own alphabetic writing than most languages are from each other. Even stripping diacritics moves Hungarian about seven ranks. Every syllabic and consonant-only form is further from Voynich than the phonemic form of the same language.

## How this builds on Lindemann and Bowern

They found Voynich conditional character entropy below all 311 language samples. Here H2 is 2.59 for Voynich; the lowest of 35 alphabetic or phonemic corpora is 2.67 (pinyin Chinese), the median 3.49. The ledger noted two missing pieces. Both are now measured for 35 languages: H2 against the glyph-within-word shuffle (Voynich 0.688; language range 0.650 to 0.941, median 0.855), and the battery above the character level. On the word-order families Voynich lies at or just outside the weak end of the language range: next-word entropy ratio 0.971 (languages 0.742 to 0.987), top-50 MI excess at distance 1 of 0.064 bits (lowest language 0.068), repeated-bigram lift 0.043 (lowest language 0.074). The widest single gap apart from F8 is suffix concentration, 0.644 against a language maximum of 0.504.

## Caveats

- **The positive control failed, so no ranking here is certified.** What survives without it is the size of the gap between Voynich and all languages, which the Voynich half-against-half check supports directly.
- **The secondary reading is post hoc in emphasis.** Its weights were in the code beforehand; choosing to lead with it was not. The second set of bootstrapped pairs (top 20 by the secondary distance) was also added after F8 was seen.
- **The bootstrap is biased.** Resampling pages with replacement duplicates pages, which lowers the type/token ratio and hapax share and shrinks the line-position features. Bootstrap distances are therefore lower than point distances (pre-stated D about 2.9 against 6.2) and favour low-vocabulary corpora such as Chinese. Several bootstrap intervals do not contain the point estimate. Use them for spread, not location. Each replicate also uses one shuffle per null instead of thirty.
- **Many corpora are proxies.** Fifteen of the 37 downloaded base corpora are later texts. Romani, Turkic, Mongolian, Hungarian, Czech and German are represented only by modern or early-modern text. Genre is uneven: scripture, chronicle, verse, encyclopedia.
- **Parallel Bible text inflates repetition** (F7) relative to non-Bible corpora and makes Bible corpora resemble each other.
- **Pseudo-lines.** Languages have no real lines; any line-linked feature is uninformative for them.
- **Pinyin is anachronistic** and is a modern analytic spelling, not a writing system anyone used in 1400.
- **Transforms are single seeded instances.** Marker and Naibbe-style transforms have a random component that was run once.
- **Licences.** Several sources are non-commercial (PROIEL, ISWOC, TOROT, PROFITEROLE). Two repositories carry no licence file (Tibetan corpus, Shahnameh text). Nothing downloaded is committed.
- A unit is whatever the scheme makes it. Digraphs such as Hungarian *sz* or German *sch* are counted as separate letters.

## Verdict against the acceptance list

| Item | Status |
|---|---|
| Positive control: held-out sample nearest its own language | **Run; FAILED** the stated criterion (0.683 / 0.854) |
| At least 30-seed nulls | Done: 30 seeds, two nulls, every job |
| Pass/fail stated before running | Done: `results15/criteria15.json` |
| Report plus results JSON; no decipherment claims; CPU only | Results JSON done; the report file write was refused, so the report is delivered in the final message |
