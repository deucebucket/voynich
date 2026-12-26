# Round 79 preregistration: does Voynich match the profile of a romanized isolating (syllable = word) language better than other language types? (issues #43, #291)

Written 2026-11-21 and merged before any round-79 number is computed. Refs #43 ("an isolating language" is listed there as untested) and #291 (review proposal 4, the one-glyph boundary F1). Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. **Profile similarity is not language identification**: a text that matches the profile of romanized Vietnamese on six numbers is not thereby Vietnamese, or any language. Results are numbers against controls.

## Why

Round 74 (`scripts74/REPORT74_BOUNDARY_CORES_CARVING.md`) found that of 124 language corpora only Classical Chinese pinyin (one-glyph boundary F1 0.984) and Vietnamese (0.847) reach Voynich's F1 (0.855); round 15b's nearest pooled corpus was Classical Chinese. Stolfi's "Chinese theory" (`ledger/claims/stolfi-chinese-tonal.md`) argued the same from word lengths, by eye and without controls. F1 is one number. This round asks whether the match holds on several independent measures at once, for several isolating languages in alphabetic form, against agglutinative, inflected, a tonal-but-not-isolating type and a syllabary control.

Known before this file (disclosure): the round-74 F1 numbers (Voynich 0.855, pinyin 0.984, Vietnamese 0.847, Bede 0.26, Dante 0.00, Turkish as in `results74/`), round 70's S0 G numbers (Voynich break z +0.02 vs matched within-line z +36.3), round 15b/15c distances, and the review's verdict that tau 1.09 is invalid as a gate (`review/REVIEW_37_68.md`). No round-79 statistic has been computed. Raw files were downloaded and inspected for format only.

## Corpora (all size-matched to N = 11,000 word tokens)

N = 11,000 so that Voynich's Currier A (11,336 tokens) can serve as one half in the structured own-half split. Each corpus sample is its **first 11,000 word tokens** in text order (Bibles: from the start of the file). Units are the letters of the romanized form (Unicode NFC, lower case); tone written as a separate unit where stated. Sources are cited in the report; raw files live in `data15/raw/round79/` (not in git, backed up with `data15/raw/`).

**Isolating, romanized, one syllable = one written word (group ISO):**
- `pinyin_bible_num` / `pinyin_bible_marks` / `pinyin_bible_plain`: Chinese Union Version Bible (christos-c/bible-corpus `Chinese.xml`, CC0), each Han character converted to its Unihan `kMandarin` reading (first listed; Unicode Unihan database, Unicode licence). `num` = toneless letters + a final tone unit `T1`..`T4` (neutral tone: no unit); `marks` = the tone-marked vowel as one precomposed letter (ā á ǎ à); `plain` = no tone. ü kept as one letter.
- `pinyin_classical_num`: Classical Chinese, UD Kyoto (round 15 corpus `chinese_classical`, already pinyin + tone unit), the corpus behind round 74's 0.984.
- `jyutping_bible`: the same Chinese Bible, each character's Unihan `kCantonese` reading (Jyutping, first listed), tone digit as a final unit `T1`..`T6`.
- `viet_tone` / `viet_marks` / `viet_plain`: Vietnamese Bible (round 15 raw `bible_vietnamese/Vietnamese.xml`, CC0). `tone` = vowel-quality letters kept (â ê ô ơ ư ă đ), the tone diacritic removed from the vowel and written as a final unit (`T'` acute, `` T` `` grave, `T?` hook, `T~` tilde, `T.` dot below; level tone no unit); `marks` = ordinary orthography, each precomposed letter one unit; `plain` = every diacritic removed, đ -> d.
- `thai_rtgs`: Thai Bible (`Thai.xml`, CC0), split at spaces, syllable-segmented with PyThaiNLP `syllable_tokenize` and romanized with PyThaiNLP `romanize(engine="royin")` (RTGS, no tones). One syllable = one word. Lao is not attempted (no clean source at hand).
- `burmese_rom`: Burmese Bible (`Burmese.xml`, CC0), syllable-segmented with the standard sylbreak regular expression (Ye Kyaw Thu), each syllable transliterated with a fixed character table written for this round (MLC-like; tone marks `.` and `:` kept as units; inherent vowel written `a`). Not a standard romanization; deterministic.

**Tonal, not fully isolating (group TON):** `yoruba_tone` / `yoruba_plain` (Yoruba Bible, Biblica 2017, eBible.org `yor`, CC BY-SA 4.0; orthographic words; `tone` = underdot letters kept, acute/grave written as a unit `H`/`L` after the vowel; `plain` = tone marks removed), `ewe` (Ewe NT, christos-c `Ewe-NT.xml`, CC0, orthographic words, NFC letters).

**Agglutinative (group AGG):** `turkish` (round 15 corpus `turkish_bible`), `finnish` (christos-c `Finnish.xml`).

**Inflected (group INF):** `latin_bede` (round 44 corpus, Bede).

**Syllabary control (group SYL):** `japanese_mora`: Japanese Bible (christos-c `Japanese.xml`), kana readings from pykakasi, split into morae (small ya/yu/yo joined to the preceding kana; small tsu = mora `q`; n = mora `n`; long-vowel mark repeats the vowel), each mora romanized (Hepburn table) and written as one word.

If a corpus cannot be built (tool failure, too small), it is dropped and listed as a deviation.

**Voynich:** `lm44.voynich_tokens()` (corpus 10b, round-44 tokenizer, 35,070 tokens), sample = first 11,000 tokens.

## Measures (all on an 11,000-token sample)

1. **F1**: one-glyph boundary F1, exactly round 74's definition (`common74.f1_summary`: rank map, 10 folds, KN order 2, threshold 0.5), mean over 10 folds.
2. **LEN**: word-length distribution in units, bins 1..12 and 13+. Distance between two samples = Jensen-Shannon divergence (log2). Mean length reported.
3. **TTR**: types / 11,000.
4. **HAP**: hapax types / 11,000.
5. **H2IN**: H(X2 | X1) over adjacent unit pairs inside words only (plug-in, bits), round 74's `h2_in`.
6. **EDGE**: positional lock-in. Over words of >= 2 units, for each unit type with n >= 50 occurrences in such words: initial share and final share. EDGE = share of these types with initial share >= 0.70 or final share >= 0.70 (round 74's rule, threshold n lowered from 100 to 50 for the smaller sample). Token-weighted share reported, not used in D.
7. **SLOT**: syllable-template (slot grammar) fit, cf. Stolfi's layered word grammar. Units are rank-mapped (40 most frequent keep identity, the rest one class). A template has K = 8 ordered slots; each unit type is assigned a set of 1 or 2 slots. A word fits if its units can be placed in strictly increasing slots (greedy: smallest allowed slot above the previous one). Learning on the first 5,500 tokens (word types weighted by token count): initial slot = round(7 x mean relative position i/(n-1) over words of >= 2 units); then up to 3 coordinate-ascent sweeps over unit types in frequency order, each trying all 8 single slots and all 28 slot pairs and keeping the best fit-half coverage (ties keep the current). SLOT = token-weighted share of the last 5,500 tokens that fit (held-out). Fit-half coverage reported.

**Cross-break / closed lines (CL)**, separate table, not in D (most corpora have no real lines): round 70's S0 G test (`scripts70/701_edge_stripped.run_corpus(..., ops=["S0"])`: MI(last unit of a line's last word, first unit of the next line's first word), within-page permutation null, matched within-line reference of 10 draws). Statistic: break z, matched within-line z, ratio = break z / within-line z. Texts with real line breaks: Voynich; Tang poems in pinyin (`num` form, chinese-poetry/chinese-poetry `全唐诗` JSON files 1000-3999, first 3,300 eligible breaks; each poem a paragraph); Truyện Kiều (Nguyễn Du, vi.wikisource, `viet_tone` form, each couplet line a line, 40 lines a page, no paragraphs); round 70's real-line prose (`herbarium_de`, `pittura_it`, `pliny_la`). Negative control: Kiều with line order permuted within each page (seed 7950). Permutations N = 500 (break) and 300 (reference), seeds as round 70.

## Own-shuffle nulls (every measure, every corpus)

Units permuted inside each word (word lengths and unit inventory kept), seeds 7901-7930 (30 seeds); F1, H2IN, EDGE and SLOT recomputed (LEN, TTR, HAP are unchanged by construction and not nulled). Reported: obs, null mean, sd, z, ratio.

## Calibration: Voynich's own-half spread (replaces tau 1.09)

- **Random page halves**: 30 splits (seeds 7931-7960), pages assigned to halves at random (equal page counts); each half's tokens in corpus order, truncated to 11,000. This gives 30 pairs (60 half-samples).
- **Structured halves** (reported): Currier A vs Currier B (first 11,000 B tokens); first vs second half of the running text.
- **Per-measure scale** s_m = median over the 30 random pairs of the raw distance (|difference| for scalars; JS for LEN).
- **Distance** between two samples: d_m = raw_m / s_m; **D = mean of d_m over the 7 measures** (F1, LEN, TTR, HAP, H2IN, EDGE, SLOT).
- **Threshold** T95 = 95th percentile (numpy linear) of D over the 30 random own pairs. T_AB = D(Currier A, Currier B) reported as a lenient line.
- **Corpus distance to Voynich**: D(c, V) = mean of D(c, h) over the 60 Voynich half-samples. Per measure, a corpus is **matched** on m if mean d_m(c, h) <= the 95th percentile of d_m over the own pairs.
- Robustness (reported, not the verdict): D with each d_m capped at 10; D without TTR (TTR and HAP are correlated).

## Controls

- **Positive control 1 (instrument, identity under encoding):** `pinyin_bible_num` under a letter substitution (key seed 7970): F1, LEN, TTR, HAP, H2IN and EDGE must equal the source to 1e-9; SLOT within 0.02. Must pass.
- **Positive control 2 (an encoded isolating text keeps its profile):** `pinyin_bible_num` under a verbose cipher (seed 7971: each unit replaced by a fixed string of 1-3 new symbols, lengths drawn uniformly, codes distinct): its nearest corpus (by D, over the language pool, excluding its own source) and its source must be in group ISO. Reported either way; if it fails, a non-isolating verdict cannot exclude a verbose-encoded isolating language and the report says so.
- **Positive control 3:** `pinyin_bible_num` F1 >= 0.90 (round 74 replication); `pinyin_bible_num` SLOT null z >= 3.
- **Negative 1: shuffled Voynich** (words shuffled within page, `lib10.shuffle_tokens(..., "within_page", 7972)`, first 11,000 tokens): the seven measures are word-internal, so D must be <= T95 (pipeline check). Must pass.
- **Negative 2: glyph-shuffled Voynich** (the own-shuffle null above, 30 seeds): D(null, V) must exceed T95 in >= 28 of 30 seeds (the profile sees word-internal order). Must pass.
- **Timm fake** (round 44 Timm-style generator, `sf23.nulls.timm_tokens(vt, 8)`, first 11,000 tokens): reported with its D; no pass rule (it is built to mimic Voynich words).
- **Voynich own-shuffle**: F1 null z >= 3 (round 74 replication).

If positive control 1 or 3, or negative 1 or 2, fails, the verdict is "inconclusive (instrument)".

## Decision rule

Group of a corpus as above. For each group: min D and median D over its corpora.
- **ISO preferred** if the corpus with the smallest D is in ISO and ISO's median D is below the median D of every other group.
- **Within spread** if that nearest corpus has D <= T95.
- Verdict wording:
  - ISO preferred and within spread: "Voynich's word-internal profile is within its own-half spread of a romanized isolating language (nearest: X). Profile-compatible; not identification."
  - ISO preferred, not within spread: "Of the language types tried, romanized isolating languages are nearest, but none is within Voynich's own-half spread (nearest X, D = k x T95)."
  - ISO not preferred: "The isolating profile is not preferred over other language types on the combined measures (nearest: X in group G)."
- Per-measure: for each measure, the group of the nearest corpus and whether it is matched, so a match driven by one or two measures is visible.
- Cross-break table: whether the line-broken isolating texts show carry-over (ratio) like prose or closure like Voynich; reported, not part of the verdict.

## Outputs

`scripts79/790_build.py` (corpora -> `data79/corpora/*.json`, not in git, plus `data79/manifest79.json`), `scripts79/791_profile.py` (measures, nulls, calibration -> `results79/profile.json`), `scripts79/792_lines.py` (cross-break -> `results79/lines.json`), `scripts79/793_verdict.py` (-> `results79/verdict.json`, `results79/tables.md`). CPU only, at most 2 processes, `nice -n 10`. The build script uses a local venv for PyThaiNLP and pykakasi (`var/venv79`, not in git); measures need only numpy. No network calls in measurement scripts.
