# Round 79: does Voynich match the profile of a romanized isolating (syllable = word) language? (issues #43, #291)

Preregistered in `scripts79/PREREG79_ISOLATING_PROFILE.md` (PR #319, merged before any round-79 number was computed). Scripts `scripts79/790_build.py` to `793_verdict.py`; results `results79/` (`profile.json`, `lines.json`, `verdict.json`, `tables.md`). No decipherment, no meanings. **Profile similarity is not language identification**, and nothing here says what language, if any, the text records.

## Verdict

**Preregistered verdict: inconclusive (instrument).** One of the four instrument checks, NEG1 (word-shuffled Voynich within the own-half threshold T95), failed: D 2.26 against T95 1.85. The check was misspecified rather than the instrument broken. The shuffled sample is the first 11,000 tokens of the running text (contiguous and heavy in Currier A and herbal pages). It was compared with page-mixed random halves, so the check measured *where the sample comes from*, not *whether shuffling changed anything*. The unshuffled sample of the same pages scores the same (D 2.27), and shuffled against unshuffled on the same pages gives D 0.03 (deviation D1). The other checks pass. Substitution-encoded pinyin is identical to its source on all seven measures; pinyin F1 0.957 and SLOT null z +50.7; glyph-shuffled Voynich lands above T95 in 30 of 30 seeds; the Voynich F1 own-shuffle z is +791.

**What the numbers say (secondary, deviation D1, not the preregistered verdict):** the decision rule run with NEG1 replaced by the direct check gives **"the isolating profile is not preferred over other language types"**:
- The single nearest corpus is romanized Vietnamese with tones written as a final letter (`viet_tone`, group ISO), at D 22.8. That is **12.3 x T95** and **2.9 x** the distance between Voynich's own Currier A and Currier B (7.93). No corpus of any type comes near Voynich's own spread.
- The median of the isolating group (47.9) is worse than the median of the tonal, not fully isolating group (Yoruba and Ewe, 36.3). It is better than the agglutinative (70.6), inflected (78.3) and syllabary (157.1) groups. Using each language's best spelling variant only gives ISO 38.6 against TON 33.9, the same order.
- **The measures pull in opposite directions.** On word-internal order the isolating languages are the nearest type: boundary F1 (nearest `viet_tone`), the edge lock-in share (nearest `burmese_rom`) and within-word h2 (nearest `pinyin_bible_marks`, matched). On vocabulary they are the farthest. Voynich's type/token ratio at 11,000 tokens is 0.296, against 0.03 to 0.10 for every romanized isolating text. Its hapax share is 0.205 against 0.002 to 0.031. Voynich's vocabulary size matches Finnish (TTR 0.271, matched) and agglutinative or inflected text, not a syllable inventory. Word length (mean 3.96 units) is close to the isolating texts on the mean (3.7 to 4.1) but no corpus matches the distribution's shape.

Read narrowly: **"one Voynich word = one romanized syllable of an isolating language, written as is" does not fit**, because a syllable inventory gives a vocabulary roughly 3 to 10 times too small. Voynich combines isolating-like word-internal regularity with a vocabulary as rich as agglutinative or inflected text, and none of the 17 corpora has both. The verbose-cipher positive control failed (below), so this round **cannot** exclude an isolating language under a verbose or other length-changing encoding.

## Corpora (11,000 word tokens each, first tokens in text order)

| corpus | group | source | form |
|---|---|---|---|
| pinyin_bible_num / _marks / _plain | ISO | Chinese Union Version, christos-c/bible-corpus `Chinese.xml` (CC0) + Unihan `kMandarin` (first reading) | tone unit T1-T4 / tone-marked vowel / no tone |
| pinyin_classical_num | ISO | UD Classical Chinese Kyoto (round 15 corpus; CC BY-SA 4.0) | tone unit |
| jyutping_bible | ISO | same Bible + Unihan `kCantonese` (Jyutping) | tone unit T1-T6 |
| viet_tone / _marks / _plain | ISO | Vietnamese Bible (christos-c, CC0), from Genesis | tone as final unit / orthography / no diacritics |
| thai_rtgs | ISO | Thai Bible (christos-c, CC0), PyThaiNLP 5 syllables + RTGS romanization | no tones |
| burmese_rom | ISO | Burmese Bible (christos-c, CC0), sylbreak regex + round-79 MLC-like table | tone marks `.` `:` as units |
| yoruba_tone / _plain | TON | Yoruba Bible (Biblica 2017, eBible.org `yor`, CC BY-SA 4.0) | tone as unit H/L after vowel / no tone |
| ewe | TON | Ewe NT (christos-c, CC0) | orthographic words |
| turkish, finnish | AGG | Turkish Bible (round 15), Finnish Bible (christos-c, CC0) | orthographic words |
| latin_bede | INF | Bede, round 44 corpus (data10) | letters |
| japanese_mora | SYL | Japanese Bible (christos-c, CC0), pykakasi kana readings, split by mora, Hepburn | one mora = one word |

Line-broken texts for the cross-break table: Tang poems (chinese-poetry/chinese-poetry `全唐诗` 1000-3999, Unihan pinyin), Truyện Kiều (Nguyễn Du, vi.wikisource), and round 70's Herbarium 1485, Della Pittura and Pliny. Lao is not included (no clean source at hand). Build log and samples: `data79/manifest79.json`.

## Calibration (replaces tau 1.09)

There were 30 random page halves of Voynich (60 half-samples of 11,000 tokens). The per-measure scale s_m is the median own-pair distance: F1 0.0058, LEN JS 0.00062, TTR 0.0077, HAP 0.0061, H2IN 0.024, EDGE 0.033, SLOT 0.021. D is the mean over the seven measures of distance / s_m. **T95 = 1.85** (95th percentile of D over the 30 own pairs). The structured own halves are much farther apart: Currier A vs B D 7.93, first vs second half 6.13. The random page-mixed halves understate Voynich's internal heterogeneity, which is why T_AB is reported as the lenient line. Even against T_AB, the nearest language is 2.9 times too far.

## Raw measures (selection; full table in `results79/tables.md`)

| corpus | group | F1 | mean len | TTR | HAP | H2IN | EDGE | SLOT |
|---|---|---|---|---|---|---|---|---|
| **Voynich** (first 11k) | | **0.860** | **3.96** | **0.296** | **0.205** | **2.405** | **0.37** | **0.830** |
| Voynich Currier A / B | own | 0.856 / 0.866 | 4.00 / 4.26 | 0.296 / 0.234 | 0.207 / 0.162 | 2.36 / 2.05 | 0.42 / 0.27 | 0.824 / 0.847 |
| pinyin_bible_num | ISO | 0.957 | 3.73 | 0.055 | 0.009 | 2.278 | 0.67 | 1.000 |
| pinyin_classical_num | ISO | 0.991 | 3.90 | 0.062 | 0.014 | 2.204 | 0.69 | 0.982 |
| jyutping_bible | ISO | 1.000 | 4.13 | 0.062 | 0.012 | 2.663 | 0.61 | 0.980 |
| viet_tone | ISO | 0.783 | 3.76 | 0.098 | 0.031 | 2.770 | 0.41 | 0.916 |
| viet_marks | ISO | 0.591 | 3.11 | 0.098 | 0.031 | 2.697 | 0.18 | 0.871 |
| thai_rtgs | ISO | 0.428 | 3.36 | 0.060 | 0.017 | 2.020 | 0.52 | 0.956 |
| burmese_rom | ISO | 0.458 | 3.26 | 0.057 | 0.014 | 2.188 | 0.38 | 0.951 |
| yoruba_tone | TON | 0.476 | 4.29 | 0.099 | 0.038 | 2.544 | 0.12 | 0.800 |
| ewe | TON | 0.604 | 3.59 | 0.178 | 0.095 | 2.705 | 0.06 | 0.767 |
| turkish | AGG | 0.000 | 6.11 | 0.362 | 0.233 | 3.208 | 0.07 | 0.413 |
| finnish | AGG | 0.000 | 5.86 | 0.271 | 0.162 | 3.121 | 0.09 | 0.345 |
| latin_bede | INF | 0.243 | 6.19 | 0.448 | 0.323 | 3.215 | 0.00 | 0.312 |
| japanese_mora | SYL | 0.988 | 1.91 | 0.007 | 0.000 | 1.765 | 0.95 | 0.997 |
| Timm fake | ctrl | 0.000 | 6.23 | 0.618 | 0.455 | 3.851 | 0.06 | 0.148 |

The F1 numbers replicate round 74 (Voynich 0.86 against 0.855; classical pinyin 0.99 against 0.984; Bede 0.24 against 0.26).

## Distances to Voynich (D, and per-measure d in own-pair median units; * = within that measure's own 95th percentile)

| corpus | group | D | D / T95 | d F1 | d LEN | d TTR | d HAP | d H2IN | d EDGE | d SLOT |
|---|---|---|---|---|---|---|---|---|---|---|
| viet_tone | ISO | 22.8 | 12.3 | 12.7 | 69 | 24.0 | 27.3 | 19.4 | 3.4 | 4.0 |
| yoruba_tone | TON | 31.5 | 17.0 | 65.7 | 88 | 23.9 | 26.1 | 10.0 | 5.6 | 1.6* |
| pinyin_bible_num | ISO | 32.7 | 17.7 | 17.3 | 131 | 29.7 | 30.9 | 1.2* | 11.1 | 8.0 |
| burmese_rom | ISO | 36.1 | 19.5 | 68.7 | 112 | 29.4 | 30.1 | 4.8 | 2.5 | 5.7 |
| ewe | TON | 36.3 | 19.6 | 43.7 | 153 | 13.6 | 16.7 | 16.7 | 7.2 | 3.1 |
| thai_rtgs | ISO | 41.0 | 22.2 | 74.0 | 130 | 28.9 | 29.5 | 11.8 | 6.8 | 5.9 |
| yoruba_plain | TON | 42.6 | 23.0 | 46.4 | 175 | 25.2 | 26.5 | 16.2 | 5.3 | 4.0 |
| pinyin_classical_num | ISO | 44.2 | 23.9 | 23.2 | 204 | 28.6 | 30.0 | 4.1 | 11.8 | 7.2 |
| viet_marks | ISO | 51.7 | 28.0 | 45.9 | 243 | 24.0 | 27.3 | 16.4 | 3.5 | 1.8* |
| jyutping_bible | ISO | 54.5 | 29.5 | 24.7 | 267 | 28.7 | 30.3 | 14.9 | 9.3 | 7.0 |
| viet_plain | ISO | 56.3 | 30.4 | 73.3 | 243 | 29.6 | 30.5 | 7.8 | 4.7 | 5.0 |
| finnish | AGG | 70.2 | 37.9 | 148 | 273 | 1.5* | 5.7 | 34.0 | 6.3 | 23.3 |
| turkish | AGG | 71.1 | 38.4 | 148 | 269 | 10.4 | 5.9 | 37.6 | 6.9 | 20.1 |
| pinyin_bible_marks | ISO | 71.6 | 38.7 | 25.4 | 402 | 29.7 | 30.9 | 0.7* | 8.8 | 3.6 |
| pinyin_bible_plain | ISO | 77.0 | 41.6 | 26.9 | 402 | 33.1 | 31.9 | 27.4 | 11.9 | 5.9 |
| latin_bede | INF | 78.3 | 42.3 | 106 | 328 | 21.6 | 20.6 | 37.9 | 9.1 | 24.9 |
| japanese_mora | SYL | 157.1 | 84.9 | 22.6 | 959 | 35.8 | 32.3 | 22.4 | 19.7 | 7.9 |
| *Voynich first 11k* | own | 2.27 | 1.23 | 0.7* | 5.1 | 1.7* | 1.4* | 4.2 | 2.1 | 0.6* |
| *word-shuffled Voynich* | ctrl | 2.26 | 1.22 | 0.7* | 5.1 | 1.7* | 1.4* | 4.2 | 2.1 | 0.6* |
| *Timm fake* | ctrl | 114.3 | 61.8 | 148 | 462 | 43.7 | 42.3 | 64.3 | 7.4 | 32.7 |

Group summary: ISO min 22.8 (viet_tone), median 47.9; TON min 31.5 (yoruba_tone), median 36.3; AGG 70.2 / 70.6; INF 78.3; SYL 157.1. The order of the nearest corpora holds when each d is capped at 10 (nearest burmese_rom, D 7.6 against a capped own T95 of 1.85) and without TTR (nearest viet_tone). LEN dominates the uncapped D because Voynich's own word-length distribution is very stable between halves (s_LEN = 0.0006 JS).

Nearest language per measure: F1 viet_tone (d 12.7, not matched); LEN viet_tone (69, no); TTR finnish (1.5, **matched**); HAP finnish (5.7, no); H2IN pinyin_bible_marks (0.7, **matched**); EDGE burmese_rom (2.5, no); SLOT yoruba_tone (1.6, **matched**).

## Controls

| control | rule | result |
|---|---|---|
| PC1 substitution cipher of pinyin_bible_num | all seven measures equal the source (SLOT within 0.02) | **PASS** (all differences 0) |
| PC2 verbose cipher of pinyin_bible_num (1-3 symbols per unit) | nearest corpus in ISO | **FAIL**: nearest latin_bede (D 53.7), then finnish, turkish; D to its own source 171.9. The verbose cipher stretches words to 7.4 units, collapses F1 (0.31) and SLOT (0.16), and leaves only TTR/HAP/H2IN of the source |
| PC3 pinyin F1 >= 0.90; pinyin SLOT null z >= 3 | | **PASS** (0.957; z +50.7) |
| NEG1 word-shuffled Voynich D <= T95 | | **FAIL as specified** (2.26 against 1.85); direct same-page check D 0.03 (D1) |
| NEG2 glyph-shuffled Voynich D > T95 in >= 28/30 seeds | | **PASS** (30/30, median D 34.4) |
| Voynich F1 own-shuffle z >= 3 | | **PASS** (z +791) |
| Timm fake | reported | D 114.3; it reaches neither F1 (0.00) nor the slot fit (0.15) |

Own-shuffle nulls (units permuted inside words, 30 seeds) for every corpus are in `results79/tables.md`. Voynich: F1 0.860 against null 0.000 (z +791); H2IN 2.405 against 3.655 (z -198, ratio 0.66); EDGE 0.37 against 0.00; SLOT 0.830 against 0.418 (z +45, ratio 1.99). For EDGE the null is exactly 0 in every corpus (no type stays position-locked once units are permuted), so z is undefined. For several corpora the F1 null is exactly 0 as well. The ratio and the obs/null pair are the readout there.

## Cross-break / closed lines (round-70 S0 test; not part of D)

| text | breaks | G break z | G within-line z | ratio | W break z / within |
|---|---|---|---|---|---|
| Voynich | 3,283 | +0.04 | +36.3 | 0.00 | -0.0 / +11.6 |
| Tang poems, pinyin | 3,300 | +1.12 | +1.6 | 0.69 | -0.3 / +37.7 |
| Truyện Kiều, viet_tone | 3,172 | +0.97 | +2.2 | 0.45 | +1.7 / +67.3 |
| Kiều, lines permuted in page (negative) | 3,172 | +1.44 | +1.5 | 0.94 | -1.8 / +67.5 |
| Herbarium 1485 (German prose) | 1,615 | +5.36 | +6.4 | 0.84 | +40.8 / +36.2 |
| Della Pittura (Italian prose) | 1,990 | +6.02 | +8.9 | 0.67 | +37.7 / +38.6 |
| Pliny (Latin prose) | 3,300 | +3.91 | +7.3 | 0.54 | +48.3 / +40.9 |

The glyph measure G has almost no power on romanized isolating verse: even inside lines the last unit of one syllable-word (often a tone letter) barely predicts the first unit of the next (within-line z 1.6 to 2.2, against Voynich's 36.3). The permuted-Kiều negative is indistinguishable from the real text, so G cannot say whether these lines are closed. Two descriptive points remain:
- Voynich's glyph coupling between adjacent words *inside* a line (z 36 at n 3,283) is far stronger than in any language text here, prose included (6 to 9).
- At the word-pair level (W), both verse texts look closed (break z about 0 against within-line 38 to 67) and the three prose texts carry over (break about equal to within-line). Closed lines at the word-pair level are therefore what line-bounded verse gives, in isolating languages as elsewhere. This is reported, not tested against a preregistered rule.

## Deviations

- **D1 (NEG1 misspecified).** The shuffled-Voynich check compared a contiguous early-manuscript sample with page-mixed halves. The direct check (shuffled against unshuffled, same pages, D 0.03) and the secondary verdict are reported beside the preregistered "inconclusive (instrument)", which stands as the verdict of record.
- **D2 (792).** `701_edge_stripped.run_corpus` assumes all five stripped ops are run; for S0 only, its module-level `STRIP_OPS` is set to `[]` (the stripped Holm family is not used here). No statistic is changed.
- Per-measure scales: no own-pair median was 0, so no fallback was used.
- `pinyin_bible_num` SLOT is at the ceiling (1.000). The measure is not saturated across corpora (0.15 to 1.00), but it cannot rank corpora above Voynich's 0.83 among themselves.

## Limits

- **Profile similarity is not identification.** A match on these numbers would have been compatible with a romanized isolating language, not evidence of one. The non-match here is narrow: it applies to such a language *written as is*, one syllable per word.
- **Verbose and length-changing encodings are not covered.** PC2 failed: a verbose-encoded pinyin text looks agglutinative or inflected on this profile. An isolating language under a verbose cipher, or under syllables merged into words (compounds or polysyllabic spelling), is not excluded.
- Romanizations are tools, not period spellings: Thai syllabification by a CRF model makes errors (เนรมิต as one syllable), RTGS drops tones, the Burmese table is home-made, and Unihan gives one reading per character (no context-dependent readings). Jyutping is Cantonese reading of a Mandarin-register text.
- Most corpora are modern Bible translations. Genre and register affect TTR and hapax. Voynich's vocabulary richness against the isolating texts (3 to 10 times) is much larger than the spread between Bible and non-Bible texts seen in round 15b, but this round did not measure that spread.
- Units differ: letters for the languages, EVA glyph units (round-44 tokenizer) for Voynich. F1 is rank-coded, but H2IN, EDGE and SLOT depend on the unit carving (round 74 showed C2 holds under other carvings; these measures were not re-run under them).
- The own-half threshold from random page halves is tight (T95 1.85) next to the structured A/B split (7.93). The conclusion does not depend on which is used.

## Files

`scripts79/PREREG79_ISOLATING_PROFILE.md`, `790_build.py` (corpora; needs `var/venv79` with PyThaiNLP 5 and pykakasi 2 for Thai and Japanese), `791_profile.py`, `792_lines.py`, `793_verdict.py`; `data79/manifest79.json`; `results79/profile.json`, `lines.json`, `verdict.json`, `tables.md`. Raw downloads are in `data15/raw/round79/` (not in git). Built corpora are in `data79/corpora/` and `data79/lines/` (not in git; rebuild with 790).
