> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 114: researcher alphabets as fonts, and challenging the theories

the project owner (verbatim): [project hypothesis, see Research Questions in the ledger].

Preregistered in `scripts114/PREREG114_RESEARCHER_ALPHABETS.md` (PR #458, merged before any test, alignment or font build). No decipherment claim of our own, no meaning assigned to any word. Other people's readings are shown as **their proposals**, cited. CPU only, 2 workers, `nice -n 10`.

Scripts: `lib114.py` (files, Table 1, EM aligner), `1141_alphabets.py` (alignment census), `1142_fonts.py` (fonts + page layers), `1143_specimen.py`, `1144_challenges.py` (Part 2), `1145_cards.py` (picker cards), `1146_registry.py` (registry). Results: `results114/`.

## Summary scorecard

| Theory | Kind | Verdict | Key numbers |
|---|---|---|---|
| Currier A/B are two populations | accepted | **passes** (B1b); B1a **inconclusive (instrument)** | A vs B within herbal: balanced acc 1.00, z 8.3 (words), z 5.9 (glyph bigrams). Trained on hand 1 vs hand 2, hands 3 and 5 B pages called B 0.97 / 1.00; preregistered z >= 3 not reachable with this null (positive control z 1.0) |
| A/B survives a per-scribe split | accepted | **untestable as posed** | A is hand 1 only (102 pages) plus 2 hand-3 pages; those 2 are called B on words, 1 A / 1 B on bigrams |
| Five scribes (Fagin Davis 2020) | accepted | **partial** | Ink: 2 of 19 glyph types beat the null at Bonferroni z >= 2.79 (p 3.46, sh 3.18); mean acc 0.49 vs null 0.43 (margin 0.06 < 0.10). Text: hands 2/3/5 within B 0.68 (z 5.1); within herbal B 0.56 (z 3.2) |
| EVA carving: findings do not depend on it | accepted | **fails** as preregistered (fragile); direction holds like-for-like | Voynich h2 2.33-2.91 over nine carvings; Bede written in minims 2.66 beats v101 2.91, Stolfi 2.73, Currier 2.660 |
| Word spaces are real | accepted | **passes** | ZL vs Takahashi: 0.996 of dot spaces shared (null 0.18, z 338); uncertain commas 0.65; RF1b 1.000 (not independent) |
| The sections carry different text | accepted | **passes** | Within B: 0.95 (z 8.9); within A: 0.88 (z 4.8); exploratory within hand 2: 1.00 (z 3.8) |
| Radiocarbon 1404-1438 | accepted | **untestable** (material) | four vellum samples 489-550 BP (ledger) |
| Bax 2014, partial sound values | published | preregistered test **passes but circular**; held-out (exploratory) **not beyond chance** | 6 of 8 targets on his own words (random mean 1.90, p95 4); on other pages 3 vs random mean 1.73, 25% of random mappings as good; 30% of tokens readable with his signs |
| Cheshire 2019, proto-Romance | published | **not tested** (table not readable) | class bounded by K23 |
| Hauer & Kondrak 2016, Hebrew anagrams | published | ratio > 4 **not replicated**; inference **fails** (secondary reading) | Voynich 3.38 +- 0.03 in their alphabet (3.38-3.81 over six carvings); Timm & Schinner generator 3.24, Naibbe 3.73 (no anagramming); Bede 1.35, Dante 1.49 |
| Rugg 2004, Timm & Schinner 2020, Montemurro & Zanette 2013, Gibbs 2017, Naibbe 2025, Reddy & Knight 2011, Stolfi, Friedman | published | cited from earlier rounds (no rerun) | see "Cited cards" |

"Passes" means the stated prediction held against its null; it never means the theory is true.

## Part 1: the alphabets

### How each researcher carves the same ink

Every transliteration file was aligned to ZL3b word by word (same locus, same word count) and each code was mapped to the EVA letters it covers by an EM-fitted monotone alignment (`results114/alphabets.json`, `align_*.json`). Coverage: Currier 10,213 aligned word tokens (Currier covers about half the lines), FSG 19,324, v101 21,426, Takahashi 25,652, RF1b 26,237.

Check of the inventory reading: converting ZL by voynich.nu's Table 1 reproduces Currier's own file at 4.1% code errors (90.0% of aligned words identical) and FSG's at 6.9% (84.3%); the remainder is transcriber disagreement.

| Alphabet | Unit inventory (paragraph text) | Where it splits or merges against EVA |
|---|---|---|
| EVA, ZL3b | 95 (letters + @ codes) | strokes: ch = c+h, i-runs written out, benched gallows three letters |
| Takahashi, IT | 21 | same EVA letters; 97.1% of aligned codes identical to ZL |
| RF1b | 65 | extended EVA: keeps rare codes where ZL normalises (@152 for d 1,798 times, @221 for o 505, @222 for y 265) |
| Currier, CD | 35 | merges i-runs with their final: N = in (446), M = iin (1,075), 3 = iiin, T = ir, U = iir, G = il, H = iil, K = im, L = iim; benches S = ch (3,058), Z = sh (1,360); benched gallows Q X W Y; e-runs not merged |
| FSG, FG | 23 | ch = T, sh = S; benched gallows split into gallows + pedestal Z (cth = HZ); in/iin merged as N/M but not consistently (EVA in written M 629 times, N 263) |
| Bennett (ZL by Table 1) | 19 | the bench is two strokes (ch = CT, sh = ET); the bench's left stroke and EVA e share one letter C; in = N, iin = M |
| v101, GC | 158 | finest shape split: **EVA sh is written with 7 codes** used 20+ times (2 1,839; 3 301; 5 206; % 70; + 65; ! 35; # 20); d with 8 / 7 / 6 / & (5,791 / 1,465 / 57 / 14); y with 9 / ( ; p with g / j; f with f / u / w; r with y / x / Y / b; s with s / t / $ / T; ee one code C (1,371), eee one code d (133); in = n, iin = m, iiin = M, ir = z, iir = Z, ii = I |
| Stolfi elements (our reading) | 114 | benches, benched gallows, e-runs and i-runs with their final as one element each (our approximation of his grammar's units, not his file) |

So the project owner's example holds and is larger than five: v101 has seven frequent codes where EVA writes sh, and splits d, y, p, f, r and s as well; Currier and FSG go the other way, merging i-strokes into single signs; Bennett splits the bench into strokes.

### Fonts

`results114/fonts/VoynichWorkshopAlphabet-<id>.ttf` / `.woff2` for eva, takahashi, rf1b, stolfi, currier, fsg, bennett, v101. Built only from our font v3 traced outlines (`results95/font_v3`, Beinecke MS 408 images, OFL 1.1); no outline from any researcher's font. Each code of an alphabet is a composite of our glyphs for its EVA equivalent (Table 1 where it defines one, else the modal EVA string of the alignment if it holds at least 50% of at least 5 uses). Drawn marks, not traced shapes: a thin **bar** under a code that covers several of our glyphs (Currier 12 codes, FSG 2, Bennett 3, v101 16) and **dots** under a code that the alphabet distinguishes from a more frequent code with the same EVA reading (v101: 27 codes). Three rare v101 codes stay boxes. `results114/fonts/fontmap.json` lists every code, its EVA equivalent, source and marks. Specimen: `results114/specimen.png` (f1r.1-2, f2r.1 in all eight).

The workshop gets one text layer per alphabet per page (`alpha_<id>`, that alphabet's own file text at each locus; Bennett: ZL converted; Stolfi: ZL carved, elements separated by a dot) and the matching font variant, chosen in a new **Alphabet** picker separate from the scribe fonts, with the card in `results114/alphabet_cards.json` ("what this researcher thought", carving, citations).

## Part 2: challenges

Controls first; every null is at least 30 seeds (50 for the permutation tests, 1,000 for H1).

### B1. Currier A/B across scribes

Pages of corpus-10b running text with >= 60 tokens (187). Nearest centroid on the 200 commonest word types (primary) and glyph bigrams (secondary).

- Controls: Bede vs Dante pages transfer to Caesar (as Latin) and Italian prose (as Italian) at 1.00 (both feature sets); random labels on Bede transfer at the null (z 1.69 words, 0.35 bigrams). Pass.
- B1a transfer (train hand 1 A vs hand 2 B, classify the B pages of hands 3 and 5): 0.971 (words; hand 3 1.00, hand 5 0.86), 1.000 (bigrams). z 1.23 / 1.36 against permuted training labels. **Preregistered verdict: fail on z, but the instrument cannot pass**: the permutation null is bimodal (sd 0.37), and the positive control, with a real language split, also reaches only z 1.0. Read as **inconclusive (instrument)**; the transfer share itself is as high as the positive control's.
- B1b within herbal (A 85 pages, B 32): 1.00 balanced accuracy, z 8.3 (words), 5.9 (bigrams). **Pass.**
- Hand 3's two A pages (f58r, f58v, stars section) are called B on words; on bigrams one A, one B.
- **Per-scribe split, honestly:** A is written by hand 1 only (plus those two pages), so the data cannot say whether A/B is a language difference or "hand 1 versus everyone else". What it does say: B is one population across scribes 2, 3 and 5 (a direction learned on hand 2 finds hands 3 and 5 at 97-100%).

### B2. Five scribes vs ink

Round 95's held-out glyph-shape classifier (`results95/font_v3/hand_test.json`, re-scored; its numbers were known before the prereg). Controls pass (planted shear median 0.93; same-hand split 0.48). 2 of 19 glyph types beat the label-permuted null at the preregistered Bonferroni level (p z 3.46, sh z 3.18; the rule's z is 2.79 for 19 types); cth 2.75, r 2.53, ckh 2.50 fall just short. Mean balanced accuracy 0.49 vs null 0.43 (chance 0.32), margin 0.06 < 0.10. **Partial.** Text side (B1c): hands 2, 3, 5 within Currier B 0.68 (chance 0.33, z 5.1; bigrams 0.74, z 5.1), within herbal B 0.56 (z 3.2; bigrams 0.71, z 3.0; 20 / 6 / 6 pages). The ink supports differences in a few glyph shapes; most glyphs do not separate the hands; the count of five is not tested.

### B3. EVA's carving

h2 (lib10, round-1 definition) in each alphabet's own carving of the paragraph text:

| Carving | h2 | units / word | inventory |
|---|---|---|---|
| EVA letters (ZL3b file / corpus 10b) | 2.33 / 2.33 | 4.99 | 95 |
| Takahashi | 2.33 | 5.07 | 21 |
| RF1b | 2.42 | 5.07 | 65 |
| FSG | 2.59 | 4.29 | 23 |
| corpus-10b glyphs (lib10) | 2.61 | 4.25 | 107 |
| Currier | 2.66 | 4.11 | 35 |
| Stolfi elements (our reading) | 2.73 | 4.02 | 114 |
| v101 | 2.91 | 3.87 | 158 |
| Bede letters / minims / ligature units / relabelled | 3.47 / 2.66 / 3.65 / 3.47 | 6.09 / 7.64 / 5.69 | |
| Dante, Caesar, Italian prose (letters) | 3.38, 3.44, 3.33 | | |

Controls pass (minims move Bede's h2 by 0.82 bits; relabelling changes nothing). **Preregistered verdict: fail** (Voynich h2 below the lowest language control in every carving): Bede written in minims, the way a scribe writes m, n and u, reaches 2.66, which v101 (2.91), Stolfi's elements (2.73) and Currier (2.660) do not beat. Like-for-like the direction holds: EVA strokes 2.33 against Latin in strokes 2.66, merged alphabets 2.59-2.91 against Latin letters 3.47. The size of the h2 gap is a property of the carving; quote h2 with its carving.

### B4. Word spaces

On lines whose letters are identical in two files: Takahashi has a break at 99.6% of ZL's 16,002 dot spaces (null with ZL's spaces moved at random in the line 0.18, z 338) and at 65% of ZL's 1,399 uncertain commas (z 57). RF1b vs ZL: 100% and 56% (RF1b is Zandbergen's own file, not independent). Controls: Bede with 2% boundary noise 0.98 (z 431); random respacing at the null (z 1.7). **Pass.** With rounds 74 (boundary F1 0.853-0.864 in five transliterations) and 81 (spaces are in the ink, AUC 0.981) this is the best-supported accepted belief; it says the gaps are on the page, not what a space means.

### B5. Sections

Controls: Bede / Caesar / Dante pages 0.93 (z 10.3); Bede pages labelled by their skeleton page's Voynich section at the null (z 0.15). Voynich within Currier B (herbal 32, biological 19, stars 23): 0.95, z 8.9; within A (herbal 85, pharmaceutical 16): 0.88, z 4.8. **Pass.** Within B, section and scribe are partly confounded (stars are hand 3, biological hand 2); exploratory, not preregistered: within hand 2 alone, herbal vs biological 1.00 (z 3.8).

### B6. Radiocarbon

Material evidence on the vellum (four samples, 489 ± 38 to 550 ± 35 BP, consistent with one age; `ledger/claims/radiocarbon-dating.md`). **Untestable** with text statistics; it dates the vellum, not the writing.

### H1. Bax 2014 (his proposal)

Verbatim mapping (Appendix 1, Figures 36-37): EVA k "/k/", y "/n/", d "/t/ or /d/ or /θ/ or /ð/", r "/r/ or /r/ plus vowel", m "/r/ in sense-final or isolate position", n "/r/ or /r/ plus vowel", sh "/kʰ/ or /x/ or / tʃ/", s "/s/"; o "/a/", a "/ə/ or /u/ or /wa/", in "/ir/", iin "/ur/", e "/o/", ee "Long version of /o/". His readings, in ZL: `kydainy` f2r (KNT/ə/IRN, Centaurea), `koaiin` f3v (KA/ə/UR, hellebore), `kooiin` + `shor` f29v (KA/ə/UR CHAR, Nigella), `keedey` f31r (KOOTON, cotton), `ksor` f27r (KSAR, 'kesar'), `poror` f15v / `orom` f16r (arar, juniper), `doaro` f68r3 (Taurus; ZL reads the last sign o where he reads N), `shaiin` f2r (CH/ə/UR, Chiron).

- H1a coverage: 30% of running-text tokens (15% of types) are fully readable with his 14 signs; his name words are 0.33% of tokens.
- H1b specificity: most of his words are hapaxes on his page (like 63% of herbal first words generally), but `shaiin` (Chiron) is on 18 pages and `shor` (CHAR) on 67; a name reading predicts concentration on its page.
- H1c chance rate (preregistered): with his values, 6 of 8 target consonant skeletons occur among the first three words of herbal pages (+ the f68r3 label); 1,000 random reassignments of his values give mean 1.90, p95 4, none >= 6. Positive control (planted mapping) 7 vs p99 4; negative control (pages shuffled) unchanged. **Preregistered verdict: passes.** But this is circular: his values were derived from these same words, so his mapping finds his names on his pages by construction.
- H1d (exploratory, added after H1c; see Deviations): with his pages removed, his values find 3 targets (kooiin on f2v, roaiin, shaiin, sheaiin, shor), random mean 1.73, and 25% of random mappings do as well. **Not beyond chance on words he did not fit.**
- His language claim (Near Eastern / Caucasian) is untestable here.

### H2. Cheshire 2019 (his proposal)

Quoted as reported: the manuscript is written in a "calligraphic proto-Romance" language (Wikipedia's summary of the 2019 paper, *Romance Studies* 37(1), doi:10.1080/02639904.2019.1599566). Example from his 2018 preprint (lingbuzz/003808): "o'masa (a table)". His sign table could not be read: the publisher returned HTTP 403 and the preprint gives the alphabet as an image; neither was bypassed. **Not tested.** The class (one fixed sign-to-letter mapping into Latin or Italian) is already not supported (K23).

### H3. Hauer & Kondrak 2016 (their proposal)

Verbatim: on the Currier-alphabet VMS their search "yields the order 4BZOVPEFSXQYWC28ARUTIJ3*GHK69MDLN5, which corresponds to the average alphagram distance of 0.996", and "the ratio of the expected distance to the minimum distance is below 2 for any of the five languages, but above 4 for the VMS". Their deciphered first line (VAS92 9FAE AR APAM ZOE ZOR9 QOR92 9 FOR ZOE89) was, in their words, "not quite a coherent sentence" for a native speaker; after corrections Google Translate gave "She made recommendations to the priest, man of the house and me and people."

30 samples of 10,000 tokens (one-unit words excluded), greedy order search with restarts:

| Text | ratio expected / minimum | minimum per word |
|---|---|---|
| Voynich, Currier alphabet (their alphabet) | 3.38 ± 0.03 | 1.086 |
| Voynich, FSG / v101 / EVA letters / Stolfi / 10b glyphs | 3.55 / 3.61 / 3.44 / 3.42 / 3.81 | 1.10 / 0.94 / 1.66 / 1.05 / 1.05 |
| Timm & Schinner generator (no anagramming) | 3.24 | 1.09 |
| Naibbe ciphertext (no anagramming) | 3.73 | 1.16 |
| Bede, Dante (negative) | 1.35, 1.49 | 6.90, 2.98 |
| Bede alphagrammed (positive) | infinite | 0.00 |
| Voynich glyphs shuffled in each word (negative) | 1.03 | 3.58 |

Our best Currier order (`04VBZSQWOPFXYC28AGHIEL7UR39DKT6NMJ5`) is close to theirs. Controls pass. **Ratio > 4 not replicated** (3.38; our minimum 1.086 sits just above our own lower bound 1.005; their 0.996 came from a different file). Preregistered H3c's literal condition (a generator above 4) is not met because Voynich itself is below 4; **secondary reading:** two generators that never anagram land in Voynich's range (3.24, 3.73) and far from the languages, so rigid within-word order is not evidence of anagramming, and the measure does not separate an anagrammed language from a slot generator. Their Hebrew identification and reading are untestable here.

### Cited cards (no rerun in this round)

| Claim | Status (registry / ledger) | Where |
|---|---|---|
| Rugg 2004, table and grille | best surviving family in review 2; fails h2 (3.0-3.1 vs 2.6) and the twin asymmetry; no faithful reimplementation | `rugg-table-grille`, rounds 37, 47, 53, 54, 74, 80, 82 |
| Timm & Schinner 2020, self-citation | partial: near-copy clustering yes; length dependence, decay shape, section information no; H3 adds ratio 3.24 | `timm-schinner-generator` |
| Montemurro & Zanette 2013, keywords | measurement supported, inference refuted (a meaningless generator passes) | `page-level-vocabulary-clustering`, `ledger/retests/keyword-section-information` |
| Gibbs 2017, abbreviated Latin | not testable as published; class fails C1, C2, C4, C5, C7 | `gibbs-2017-abbreviated-latin`, `latin-scribal-abbreviation` |
| Naibbe (Greshko 2025) | existence proof for word shape and entropy; not the sequence structure; H3 ratio 3.73 | `verbose-cipher-naibbe` |
| Reddy & Knight 2011, abjad | measurements supported; abjad untested | `reddy-knight-2011-abjad` |
| Stolfi, word grammar / Chinese-like | ordering constraint supported; one-syllable-per-word isolating language does not fit (round 79) | `stolfi-word-grammar`, `isolating-syllabic-language` |
| Friedman, synthetic language | untestable as stated | `friedman-synthetic-language` |

## Registry

New entries: `currier-two-languages-ab` (G4 consistent, G5 partial), `five-scribes-fagin-davis` (G4 partial), `eva-carving-glyph-units` (G4 consistent, G5 fragile), `word-spaces-real` (G4 consistent), `sections-text-distinct` (G4 consistent), `radiocarbon-vellum-1404-1438` (untestable), `bax-2014-partial-sound-values` (G4 partial), `cheshire-2019-proto-romance` (untested), `hauer-kondrak-2016-hebrew-anagram` (G3 not-separable), `gibbs-2017-abbreviated-latin`, `friedman-synthetic-language`, `reddy-knight-2011-abjad`, `stolfi-word-grammar`. Round-114 sentences appended to `timm-schinner-generator`, `verbose-cipher-naibbe`, `scramble-sorted-alphagram`, `carving-transcription-robustness`. Scoreboard regenerated (129 contenders).

## Deviations

1. **H1d added after H1c was seen** (exploratory): H1c as preregistered scores Bax's mapping on the words it was fitted to, so its pass is circular; H1d removes his pages. Labelled exploratory everywhere.
2. **B1a read as inconclusive (instrument)** rather than fail: the permutation null for a transfer share is bimodal and caps z near 1, shown by the positive control (z 1.0). The preregistered numbers are reported unchanged.
3. **B5 exploratory within-hand-2 split** added after the preregistered B5 (to separate section from scribe). Not part of the verdict.
4. **B2 Bonferroni level** is z 2.79 for 19 types (the prereg's "2.9" was a rounded figure); both give the same two glyphs.
5. **Takahashi**: `IT2a-n.txt` downloaded from voynich.nu on 2026-11-22 and archived in `ledger/sources/voynich_nu_transliterations/` (not in git, like the other files).

## Limits

- The alignment uses only lines with the same word count in both files (about 55-75% of shared lines); unusual codes are under-sampled.
- Fonts show each code as our glyphs for its EVA reading; where an alphabet distinguishes shapes our inventory lacks, the difference is a drawn mark (dots), not the researcher's shape.
- Bennett's layer is ZL converted by Table 1, not his transcription; Stolfi's is our approximation of his elements.
- Page classifiers use word frequencies, which also carry topic; "separates" never means "is a language" or "is a scribe".
- B2 re-scores a round-95 result known before the prereg.

## Licences and sources

Transliteration files from voynich.nu (René Zandbergen's site; transliterations by Zandbergen-Landini, Takahashi, Currier/D'Imperio, FSG via Reeds, Claston), archived in `ledger/sources/` for analysis only, not redistributed. Timm & Schinner generator output: MIT licence. Fonts: SIL Open Font License 1.1, outlines from the Beinecke Library's open-access images of MS 408 (credit: Beinecke Rare Book & Manuscript Library, Yale University, MS 408). Bax 2014 PDF archived in the ledger (copyright the author; quoted for review). Cheshire preprint read for one quote and deleted (no licence stated).
