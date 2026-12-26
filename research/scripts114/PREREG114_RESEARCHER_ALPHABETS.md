> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 114 preregistration: researcher alphabets as fonts, and challenging the theories

the project owner (verbatim): [project hypothesis, see Research Questions in the ledger].

Context: Glen Claston's v101 transliteration writes several different codes where EVA writes `sh`, so different researchers carve the same ink into different glyph inventories.

Written 2026-11-22 and merged before any Part 2 test is run, any alignment table is computed and any font is built. Deviations go in a dated "Deviations" section of the report, never silently. No decipherment claim of our own and no meaning is assigned to any word. Other people's readings are shown as **their proposals**, cited, with a verbatim quote of the key mapping where the source gives one. CPU only, at most 2 worker processes, `nice -n 10`. No GPU. Analysis scripts make no network calls.

**Known before this file (disclosure).** The author has read: the ledger claim files (`ledger/claims/*.md`, `ledger/INDEX.md`); Bax 2014 Appendix 1 (`ledger/sources/bax_2014/paper.txt`, the sign-sound tables); Hauer & Kondrak 2016 section 5 (`ledger/sources/hauer_kondrak_2016/paper.txt`: their alphagram order and the deciphered first line); voynich.nu's transliteration page (`ledger/sources/voynich_nu_transliterations/index.html`, Table 1 of the Bennett / FSG / Currier alphabets); the headers and first page of the ZL3b, RF1b, IT2a, CD2a, FG2a, GC2a files; the v101 keyboard table image `v101a.jpg`; `results95/font_v3/README.md`; `results95/font_v3/hand_test.json` (round 95's glyph-shape hand classifier, **its numbers are already known**: 2 of 19 glyph types with z > 3; it is re-scored here, not run blind); round 74's summary line (C1 and C2 hold in five transliterations, h2 2.33-2.91); the Currier x hand x section page crosstab of corpus 10b (hand 1 writes only A; hand 3 writes 2 A pages and 28 B pages; hands 2, 4, 5 write B or unassigned). Cheshire 2019's sign table could not be read: the publisher returned HTTP 403 and the 2018 preprint gives the alphabet only as an image (not bypassed, not transcribed by eye for testing).

Data: corpus 10b (`L.load_corpus("voynich_running", version="10b")`) for every Voynich statistic; the language controls from `data10/` (Bede's Latin, Caesar, Dante, Italian prose) plus the standard controls (`lib10.substitution_encrypt`, the shuffles); the Timm & Schinner generator text and the Naibbe ciphertext through `ledger/retests/common/retest_common.py`. The transliteration files are those in `ledger/sources/voynich_nu_transliterations/` (ZL3b-n, RF1b-e, IT2a-n added 2026-11-22, CD2a-n, FG2a-n, GC2a-n). Round 112's hygiene table does not exist yet (only its prereg); if it appears before Part 2 runs it is **not** used (fixed data).

## Part 1: researcher alphabets as fonts

### 1a. Inventories (documentation, no pass/fail)

For each alphabet: who, when, source file, the glyph inventory, and how it carves the ink (which strokes are one glyph), cited to the source file and literature.

| id | alphabet | text source | inventory source |
|---|---|---|---|
| `eva` | EVA (Landini-Zandbergen), as written in ZL3b | ZL3b-n.txt | voynich.nu Table 3, Extended EVA |
| `takahashi` | Takahashi's EVA transliteration (IT, 1999 copy in the Landini-Stolfi interlinear) | IT2a-n.txt | voynich.nu "Takeshi Takahashi" |
| `rf1b` | Zandbergen's reference transliteration RF1b (extended EVA) | RF1b-e.txt | file header |
| `currier` | Currier / D'Imperio (1976) | CD2a-n.txt | voynich.nu Table 1, Currier column |
| `fsg` | Friedman's First Study Group (1940s; Reeds 1995) | FG2a-n.txt | voynich.nu Table 1, FSG column |
| `bennett` | Bennett (1976) | none on disk: ZL3b converted by Table 1's Bennett column, labelled as such | voynich.nu Table 1, Bennett column |
| `v101` | Glen Claston's Voynich 101 | GC2a-n.txt | v101a.jpg / v101b.jpg, voynich.nu Tables 6-7 |
| `stolfi` | Stolfi's word-grammar elements (an analysis inventory, not a transliteration) | ZL3b carved into his elements | `ledger/sources/stolfi_pages/word-grammar.html` |

### 1b. Empirical correspondence (how each alphabet carves the same ink)

Lines present in ZL3b and in the other file at the same locus with the same number of words (both split at `.` and `,`) are aligned word by word. Inside a word pair, a monotone segmental alignment (each code of the other alphabet emits 0-4 EVA letters), fitted by EM (10 iterations, starting uniform over lengths 1-3) and decoded by Viterbi, gives a table: code -> EVA string counts, and EVA unit -> codes. Reported: alignment coverage (words aligned / words in both), and the splits and merges, at minimum:
- the codes each alphabet writes where EVA writes `sh`, `ch`, the benched gallows, and each i-run (`in`, `iin`, `iiin`, `ir`, `iir`, `ar`, `al`);
- codes that one alphabet distinguishes and EVA does not (e.g. v101's several `sh` codes), with counts;
- for Currier and FSG, agreement of the Table 1 rule conversion of ZL with their own file (letter accuracy on aligned words), as a check that the inventory reading is right.

A code with fewer than 5 aligned occurrences is listed but not interpreted.

### 1c. Fonts

One font per alphabet, built **only from our font v3 traced outlines** (`results95/font_v3/`, Beinecke images; OFL), never from anyone's font outlines. Each code of the alphabet is mapped (cmap) to a composite of our glyphs for its EVA equivalent (the Table 1 definition where one exists, else the modal EVA string from 1b). Where an alphabet distinguishes forms that our inventory does not (e.g. v101's `sh` codes), the composite carries a small drawn index mark (1-5 dots under the glyph), described in the font's name table as a distinction mark, not a traced shape. Fonts go to `results114/fonts/`. The workshop gets one text layer per alphabet per page (that alphabet's own file text at that locus; Bennett: the converted ZL text) and one font variant per alphabet (`alpha_<id>`), selectable as an **Alphabet** in the text-view picker, separate from the scribe fonts, with a short card ("what this researcher thought", carving notes, citations).

## Part 2: challenging the theories

Every test below: a positive control (data built to have the property) and a negative control (data built not to have it) are run first; if the positive control fails, the test is **blind** and nothing is said about Voynich. Nulls are at least 30 seeds (mean, sd, z, ratio). Fixed seeds: 114000 + seed index. Pass/fail is fixed here.

### Widely accepted beliefs

**B1. Currier's two languages A/B (does it survive a per-scribe split?).** Pages of corpus 10b running text with at least 60 tokens. Features: relative frequencies of the 200 commonest word types (primary) and of the 200 commonest glyph bigrams inside words (secondary). Classifier: nearest centroid, cosine.
- B1a, cross-scribe transfer: train A (hand 1) vs B (hand 2) pages; classify B pages of hands 3 and 5 and the 2 A pages of hand 3. Statistic: share of hand-3/5 B pages classified B. Null: the A/B labels permuted among the training pages (50 seeds; transfer share recomputed). **Pass** (A/B is more than hand 1 vs hand 2): transfer share >= 0.80 and z >= 3 against the null.
- B1b, within-section: the same within herbal pages only (A: hand 1 herbal; B: hands 2, 3, 5 herbal), leave-one-page-out balanced accuracy, null = labels permuted (50 seeds). Pass: z >= 3.
- B1c, A/B vs scribe: within B, hand 2 vs hand 3 vs hand 5, leave-one-page-out balanced accuracy vs permuted labels (50 seeds). Reported with B1b so that the size of the A/B split can be compared with the size of a within-B scribe split (descriptive).
- Positive control: train Bede vs Dante pages (pseudo pages of the Voynich skeleton), classify Caesar and Italian-prose pages; expected transfer >= 0.9. Negative control: Bede pages with random labels, classify Caesar; expected about 0.5 and |z| < 2.

**B2. Five scribes (Fagin Davis 2020): do the boundaries match ink measures?** Re-scoring of round 95's held-out glyph-shape classifier (`results95/font_v3/hand_test.json`; result known, see disclosure). Pass if at least 2 glyph types beat their 30-seed label-permuted null at Bonferroni alpha 0.05 over the scored glyph types (z >= 2.9 for 19 types) **and** the planted-shear control median >= 0.8 and the same-hand split median <= 0.6. "Full" support needs mean balanced accuracy over glyphs above the null mean by >= 0.10 as well; else "partial". Plus the text side from B1c.

**B3. EVA's carving (glyph = unit).** The same statistics in every alphabet's own carving of the paragraph text (ZL letters; corpus-10b glyphs; Currier; FSG; v101; Takahashi; RF1b; Stolfi elements): h2 (`lib10` conditional glyph entropy within words), mean units per word, unit inventory size, and the Hauer-Kondrak alphagram ratio (B3/H below). Positive control: Bede re-carved into strokes (m -> `iii`, n -> `ii`, u -> `ii`, w -> `iiii`; minims, as a scribe writes them) and merged into ligature units (`qu`, `us`, `um`, `er` as single units); the carving must move h2 by >= 0.15 bits (the method sees carving). Negative control: Bede under a one-to-one relabelling (h2 unchanged to 0.001). Reported: the range over the Voynich carvings and whether the K29/C5 statement "h2 about 2.6 at about 4.1 units per word, well below Latin and Italian" keeps its direction in every carving (Voynich h2 below Bede's h2 in the same-style carving). **Pass** (finding robust to carving): Voynich h2 below the lowest language control in every carving.

**B4. Word spaces are real.** (a) Transcriber agreement: on lines where ZL3b, IT2a and RF1b have the same letter string after removing separators, the share of ZL's `.` boundaries also present in the other file (and of `,` boundaries), vs a null in which ZL's spaces are moved to random positions inside the same line (same count, 50 seeds). Pass: agreement z >= 10 for `.` in both pairs. Positive control: the same agreement statistic on Bede with a 2% boundary corruption as the "second transcriber" (expected >= 0.95); negative control: random respacing of Bede (expected at null). (b) Existing evidence cited, not rerun: round 74 (C2 boundary F1 0.853-0.864 in five transliterations), round 81 (spaces in the ink, AUC 0.981 on anchored junctions).

**B5. The sections.** Page -> section (herbal, pharmaceutical, biological, stars, cosmological/astronomical) by nearest centroid on word-type frequencies, leave-one-page-out balanced accuracy, within Currier A only and within Currier B only (pages with >= 60 tokens; sections with >= 5 pages in that language), null = section labels permuted within the language (50 seeds). Pass: z >= 3 within B (A has herbal vs pharmaceutical only; reported). Positive control: Bede vs Caesar vs Dante pseudo-pages labelled by text, expected >= 0.9. Negative control: Bede pages labelled by the Voynich section of the skeleton page they occupy, expected about chance.

**B6. Radiocarbon 1404-1438.** Material evidence on the vellum only; no text statistic tests it. Card: "untestable statistically", with the four measurements as cited in the ledger.

### Published readings and claims (shown as their proposals)

**H1. Bax 2014 (partial sound values).** Verbatim mapping: Appendix 1, Figures 36-37 (EVA k /k/, y /n/, d /t/ or /d/ or /θ/ or /ð/, r /r/, m /r/ final, n /r/, sh /kʰ/ or /x/ or /tʃ/, s /s/, o /a/, a /ə/ or /u/ or /wa/, in /ir/, iin /ur/, e /o/, ee long /o/). Tests:
- H1a coverage: share of running-text tokens (and of types) whose every glyph is in Bax's 14-sign set; and the share of Bax's proposed name words among all tokens.
- H1b page specificity (cherry-picking): for each of his name words that is attested in ZL (e.g. `kydainy` f2r, `koaiin` f3v, `oror` f16r, `doary` f68r), the number of other pages where the same word occurs, and the share of its occurrences on the page he reads it on. A name reading predicts concentration on its page; reported per word against the same statistic for all page-first words of herbal pages (the class he drew from).
- H1c chance rate: target consonant skeletons from his named readings (k-n-t-r centaurea, k-r kaur, r-r arar, t-r-n taurn, k-t-n kotton, k-s-r kesar, k-r-n-d-r coriander); score = number of targets that occur as the consonant skeleton (vowel signs o a e ee in iin dropped, m n r collapsed to r) of the first word of any herbal page under the mapping. Bax's mapping vs 1,000 random mappings that reassign his consonant values among the same signs and among the other glyphs of the same frequency band. Pass for "the mapping finds the names beyond chance": Bax score above the 95th percentile of the random mappings. Positive control: a planted run where 7 herbal first words are replaced by the targets encoded under a random mapping (that mapping must score 7 and rank in the top 1%). Negative control: page-first words shuffled across pages (score unchanged; the test is about the words, not pages).
- Bax's language claim (Near Eastern / Caucasian, unspecified) is **untestable** here: no target language corpus.

**H2. Cheshire 2019 (proto-Romance).** Sign table not readable (see disclosure). The specific mapping is **not tested**. The class (a fixed one-to-one sign-to-letter mapping into a Romance language) is bounded by K23 (round 1 and round 10 substitution tests); cited, not rerun. Card quotes his claim from the published abstract/secondary source and the preprint's example readings as his proposal.

**H3. Hauer & Kondrak 2016 (Hebrew, anagrammed).** Verbatim: their alphagram order for the Currier-alphabet VMS, "4BZOVPEFSXQYWC28ARUTIJ3*GHK69MDLN5", with average alphagram distance 0.996, and "the ratio of the expected distance to the minimum distance is below 2 for any of the five languages, but above 4 for the VMS". Tests:
- H3a replication: our greedy minimum alphagram distance (their algorithm: initial order of first occurrence; move each letter to its best position; stop after 10 non-improving passes; 30 random restarts instead of 100) on 10,000-token samples excluding one-unit words, 30 sample seeds, for Voynich in the Currier alphabet (CD2a file), and the ratio expected / minimum (expected = random within-word order). Replicates if ratio > 4.
- H3b controls: Bede and Dante (expected ratio < 2, negative); Bede with every word sorted (alphagram, positive: ratio >= 20 or minimum <= 0.05); Voynich with glyphs shuffled inside each word (ratio about 1, negative).
- H3c challenge: the same ratio for non-anagram generators (Timm & Schinner self-citation text, the Naibbe ciphertext) and for Voynich under the other carvings (B3). If a generator that never anagrams has ratio > 4, a low alphagram distance does not imply anagramming: **the inference fails**. If Voynich's ratio falls below 4 in another carving, the measurement is carving-dependent.
- Their Hebrew identification (380-language UDHR method) and the Hebrew reading of the first line are **untestable** here (no comparable corpus); their deciphered first line is quoted as their output, with their own note that a native speaker found it "not quite a coherent sentence".

**H4. Rugg 2004 (table and grille), H5. Timm & Schinner 2020 (self-citation), H6. Montemurro & Zanette 2013 (keyword structure), H7. Gibbs 2017 (abbreviated Latin), H8. Naibbe (Greshko 2025), H9. Reddy & Knight 2011 (abjad), H10. Stolfi (word grammar; Chinese-like), H11. Friedman (synthetic language).** Already tested in earlier rounds; the card cites the registry and the rounds (no rerun), except that H5 and H8 enter H3c, and the B3 table gives every claim's carving dependence. Status words are taken from the registry gate statuses as they stand on origin/main at the time of writing the report.

### Scorecard

Per theory: passes / fails / blind / untestable, the numbers, controls, and the narrowest wording. "Passes" means the stated prediction held against its null; it never means the theory is true. Every theory gets a registry entry (new file or an appended round-114 line in an existing one) with its gate status.

## Outputs

`scripts114/` (scripts, report `REPORT114_RESEARCHER_ALPHABETS.md`), `results114/` (alphabets.json, alignment tables, fonts, test results). Kept small (disk at 92%): no copies of the transliteration files, fonts only as TTF + WOFF2.
