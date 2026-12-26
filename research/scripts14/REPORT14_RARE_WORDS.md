> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 14: rare words, names, titles and positional uniqueness (issue #69)

The project owner's question (2026-11-18): [project hypothesis, see Research Questions in the ledger], with a follow-up question (test 5): [project hypothesis, see Research Questions in the ledger].

This round is also the ledger's top-priority retest, `ledger/claims/line-position-effects.md`: the positional facts had never been run against own-shuffle nulls with seeds, negative controls on the same line layout, or positive controls.

No meaning is assigned to any word and nothing here is a decipherment claim. A "pass" says only that a position or word class is statistically unlike the rest of the text in the way a matching positive control is.

## Verdict

1. **The paragraph-start effect is real, large and manuscript-wide.** 49.0% of paragraph-first words occur once in the whole text, against 13.7% overall. That is z = +29 against a within-page shuffle, +27 within-paragraph, +17 against other line-first words of the same page and +16 against the other words of its own line. It holds in Currier A and B, in hands 1, 2 and 3, and in every section with at least 30 paragraph starts.
2. **It is not a method artifact and languages show the reverse.** The four language texts laid on the Voynich page and line skeleton show nothing (largest |z| 2.8 over all positions). In their natural paragraphs, first words are the *least* unique position in three of four texts (z = -4.8, -3.3, -9.4; Decameron +0.2).
3. **It behaves like decoration, not like titles, but decoration does not account for all of it.** 70% of paragraph-first words begin with `p`, `pch`, `t` or `tch` (2 to 3% of words elsewhere). Stripping those glyphs removes 50% of the once-only excess (58% on the most generous rule). The pre-registered verdict is **"partly explained"**. The injected-title control is fully separated from the decoration control by the same test. Voynich sits on the decoration side on every qualitative marker (a repeated vocabulary bound to paragraph starts; stripped forms that are common words), but with a residual of 33% once-only that is still z = +17 above the page.
4. **Nothing name-like in the recurrence tests.** Paragraph-first words do not recur in their own paragraph (1.3%, exactly the chance level for such words). Label words do not recur in the text of their page beyond chance (z = +2.2). Rare words cluster on pages much less than rare words in Latin or Italian do.
5. **Labels are a second, independent rare-word population**: 36.4% once-only against 21.4% for a within-page shuffle (z = +13.6).
6. **Test 5: no key-indicator effect.** None of 10 pre-specified statistics links the paragraph-first word to its body (largest z = +1.6 with section, language and hand held fixed). Per-paragraph monoalphabetic and Vigenère keys on Latin and Italian are detected at z = +15 to +48 by the same statistics. Separately, 86.7% of Voynich body tokens are word types that recur in other paragraphs, as in unkeyed language (79 to 91%); per-paragraph keying drops that to 16 to 50%.

## What was run

| Path | Content |
|---|---|
| `scripts14/positional/criteria.py`, `criteria5.py` | Pass/fail criteria, written before the tests they govern |
| `scripts14/positional/` | `common`, `positions`, `features`, `nulls`, `profile`, `echo`, `names`, `labels`, `decoration`, `controls`, `keytest`, `keying`, `runner`, `report` |
| `scripts14/140_criteria.py` to `148_confound_fix.py`, `run_all.sh` | Run scripts |
| `results14/criteria.json`, `criteria5.json` | Criteria as written, with timestamps |
| `results14/profile.json`, `names.json`, `positive_controls.json`, `start_bound.json`, `key_indicator.json` | Raw results |
| `results14/verdicts.json`, `verdicts5.json`, `tables.md`, `tables5.md` | Criteria applied; every table in full |
| `results14/candidates.json` | Word strings behind the lists below |

- **Data.** `lib10` and `data10/` only: `voynich_running` (34,873 tokens, 713 paragraph starts), `voynich_all` for labels, and `latin_bede`, `latin_caesar`, `italian_dante`, `italian_prose` in natural and pseudo segmentation. `data/caesar.txt` is not used.
- **Nulls.** 30 seeds each. `within_line` and `within_page` through `lib10.null_dist`. Added here: `within_paragraph`; `same_line_position` (words permuted among tokens of the same page in the same line-position class: line-first, line-last, interior); `within_section`; `pi_swap_section` (only paragraph-first words move, inside one section). Shuffles move words, never positions, so corpus counts stay fixed.
- **Positions.** Line scale: first, second, middle, penultimate, last, in lines of five or more words; "line-first" excludes paragraph starts. Paragraph scale by word order, and by line order using interior words only. Positions that need an adjacency are skipped across a `brk`; the echo statistic never pairs lines across a `brk` or a page change.
- **Order of work.** `criteria.json` was written first. A smoke test of the code on Voynich followed, then the full runs. `criteria5.json` was written after tests 1 to 4 were known and before any test-5 code ran.

## Criteria (verbatim from `criteria.py`)

- **C1.** "The paragraph-initial once-only excess is SIGNIFICANT if the once-only share of paragraph-first words has z > 4 against within_page AND within_paragraph AND same_line_position. It is SPECIFIC TO THE FIRST WORD (not a property of the whole first line) if z > 4 against within_line as well."
- **C2.** "A line-edge effect (line-first excluding paragraph starts, or line-last) is significant for a statistic if z > 4 against within_line AND within_page."
- **C3.** "A position has its own first-glyph (or last-glyph) distribution if the Jensen-Shannon divergence between the position's distribution and the corpus distribution has z > 4 against within_line and within_page. Single glyphs are reported only at |z| > 4.8 (Bonferroni for about 400 glyph-by-position cells at a two-sided 30-seed z)."
- **C4.** "NEGATIVE CONTROL: the four language texts on the Voynich pseudo skeleton must show |z| < 4 for the once-only share at every position against within_line and within_page. A violation means the method or the skeleton creates the effect. REVERSAL: 'languages show the reverse' holds if, in natural segmentation, at least 3 of 4 controls have a paragraph-first once-only share at or below the within_page null (z <= 0) while Voynich passes C1."
- **C5.** "The paragraph-start effect is MANUSCRIPT-WIDE if C1's within_page z is > 4 in Currier A and in Currier B separately, and > 2 in every hand and every section that has at least 30 paragraph starts. Otherwise it is reported as local to the splits that pass."
- **P1.** "A unique name-like token is put at paragraph starts of Latin and Italian. DETECTED if C1 passes on all four language texts at 100% injection. Sensitivity is the lowest injection rate (50, 25, 10%) at which all four still pass. The decoration test N4 must come out NEGATIVE on this control (titles are not variants of common words)."
- **P2.** "Dante in natural verse lines. DETECTED if (a) the line-last last-glyph divergence has z > 4 against within_line and within_page, and (b) the ending echo (line-final words two lines apart share their last two letters) has z > 4 against same_line_position, which keeps the set of line-final words and destroys only their order. The three prose controls must fail (b)."
- **P3.** "A prefix glyph is attached to the first word of each paragraph. DETECTED if C1 passes, the paragraph-first first-glyph divergence passes C3, and the decoration test N4 comes out POSITIVE, on all four language texts at 100%."
- **N1.** "Rare words are BURSTY if the share of twice-only types whose two tokens share a page has z > 4 against the within_section shuffle (global shuffle for the controls, which have no sections). Reported with the same statistic for the controls in natural pages, as ratio to null, because any topical text passes."
- **N2.** "Paragraph-first words behave like HEADWORDS if the share of them that recur in the body of their own paragraph has z > 4 against same_line_position and within_page, or the share recurring on their own page has z > 4 against the pi_swap_section null (paragraph-first words exchanged among paragraph starts of the same section). Positive control: injected titles that are repeated once in the body with probability 0.5."
- **N3.** "Labels REFER TO THE TEXT if the share of label tokens whose word type occurs in the paragraph text of the same page (and of the same or adjacent pages) has z > 4 against 1000 permutations of the label sets among label-bearing pages of the same section. Positive control: synthetic labels of which a known fraction q is drawn from the page's own rare words; q = 0.3 and 0.1 must be detected and q = 0 must not."
- **N4.** "Paragraph-first once-only words are DECORATED VARIANTS if the share of them that become a common type (count >= 5) when the first glyph is removed or replaced exceeds, with z > 4, the same share for once-only words of the same length drawn from the rest of the text (1000 draws). The excess is EXPLAINED BY DECORATION if, after removing the enriched initial glyphs from paragraph-first words and recounting, the once-only share at paragraph start has lost more than 80% of its excess over the line-first level; PARTLY EXPLAINED between 30% and 80%; NOT EXPLAINED below 30%. Enriched glyphs are chosen by rule: at least 3% of paragraph-first words and at least 5 times their share among all word-initial glyphs."
- **Verdict rule.** "'Title-like' needs C1 (significant and first-word specific) plus N4 not explained. 'Decoration' needs C1 plus N4 explained. 'Name-like (recurring referent)' needs N2 or N3."

## Scorecard

| Criterion | Result | Key numbers |
|---|---|---|
| C1 paragraph start | **pass**, first-word specific | 0.490; z +29.4 page, +27.4 paragraph, +16.9 same position, +16.4 line |
| C2 line-first | **pass** for once-only, rare, length, glyphs | once-only 0.167; z +8.2 line, +5.1 page |
| C2 line-last | **pass** for once-only, rare, glyphs; not for length | once-only 0.227; z +14.9 line, +19.1 page |
| C3 glyph distributions | **pass** at paragraph-first, line-first, line-last | 85 single-glyph cells beyond \|z\| 4.8 |
| C4 negative control | **pass** | largest \|z\| on the pseudo skeleton: 1.9, 2.8, 2.3, 2.7 |
| C4 reversal | **pass** (3 of 4) | natural paragraph-first z: Bede -4.8, Caesar -3.3, Dante -9.4, Decameron +0.2 |
| C5 splits | **pass** | A +11.4, B +22.5; hands 1 to 3 +11.8, +18.7, +16.6; five sections +6.3 to +16.3 |
| P1 titles | **detected**, sensitivity 25% | all four pass at 100, 50 and 25%; N4 negative on all eight title texts |
| P2 rhyme | **detected** | Dante lag-2 echo 0.679, z +222; prose controls +1.4 to +1.9 |
| P3 decoration | **detected** at 100% | N4 positive on all eight (z +13 to +60); 97 to 110% of the excess removed on the pseudo skeleton |
| N1 burstiness | **fail** | same-page share 2.3% against 1.4% within section, z +2.6 |
| N2 headword echo | **fail** | 1.3% recur in own paragraph; z -0.1 against the fair null |
| N3 labels refer to text | **fail** | same page 10.8% against 8.5%, z +2.2; same or adjacent z +1.7 |
| N4 decorated variants | **fail by the letter** (z +3.6); deletion alone z +4.9 | excess removed 50% strict, 58% generous: **partly explained** |
| Verdict rule | neither "title-like" nor "decoration" nor "name-like" is met | see "Reading" |

## Test 1: the positional profile

### Voynich, once-only share and word length

Cells are the null mean with z in brackets. Full table with rare share, affixes and divergences: `results14/tables.md`.

| Position | n | Once-only | within-line | within-page | same position | Mean length | z page |
|---|---|---|---|---|---|---|---|
| **Paragraph: first word** | 712 | **0.490** | 0.248 (+16.4) | 0.146 (+29.4) | 0.245 (+16.9) | 5.36 | +18.3 |
| rest of the first line | 5,898 | 0.204 | 0.233 (-16.4) | 0.141 (+13.4) | 0.128 (+22.3) | 4.45 | +13.8 |
| second word | 707 | 0.201 | 0.248 (-3.7) | 0.146 (+4.8) | 0.115 (+7.5) | 4.54 | +6.1 |
| middle | 30,540 | 0.125 | 0.131 (-12.6) | 0.136 (-16.6) | 0.133 (-11.2) | 4.22 | -15.6 |
| penultimate | 710 | 0.120 | 0.145 (-2.1) | 0.146 (-2.0) | 0.123 (-0.3) | 4.24 | -1.0 |
| last word | 712 | 0.239 | 0.156 (+7.0) | 0.147 (+7.5) | 0.240 (-0.1) | 4.80 | +9.4 |
| **Line: first** (not paragraph-first) | 2,907 | 0.167 | 0.113 (+8.2) | 0.136 (+5.1) | 0.224 (-14.6) | 4.47 | +8.4 |
| second | 3,550 | 0.106 | 0.138 (-6.4) | 0.136 (-5.4) | 0.107 (-0.2) | 4.14 | -4.5 |
| middle | 18,234 | 0.104 | 0.129 (-13.8) | 0.134 (-21.1) | 0.108 (-2.9) | 4.22 | -11.0 |
| penultimate | 3,550 | 0.120 | 0.138 (-3.1) | 0.137 (-2.8) | 0.109 (+2.4) | 4.24 | -0.3 |
| last | 3,550 | 0.227 | 0.138 (+14.9) | 0.137 (+19.1) | 0.230 (-1.1) | 4.20 | -1.7 |
| **Paragraph lines, interior words:** first line | 2,192 | 0.204 | 0.251 (-11.1) | 0.134 (+9.8) | 0.106 (+13.8) | 4.37 | +5.1 |
| second line | 2,439 | 0.083 | 0.102 (-8.7) | 0.137 (-9.2) | 0.108 (-4.3) | 4.08 | -4.8 |
| middle lines | 8,967 | 0.086 | 0.105 (-11.2) | 0.127 (-15.3) | 0.101 (-8.7) | 4.12 | -5.0 |
| last line | 1,114 | 0.090 | 0.126 (-6.0) | 0.132 (-4.9) | 0.100 (-1.3) | 4.01 | -5.3 |

- **Three separate effects, all significant.** (a) The first word of a paragraph. (b) The whole first line of a paragraph: its interior words are once-only 20.4% of the time against 8 to 9% in every later line (Feaster's "downward" effect, now with a null: z +13.8 against words in the same line position). (c) Both line edges: 16.7% at line-first and 22.7% at line-last against 10.4% mid-line.
- **The paragraph's last word is not special beyond being a line-last word** (z -0.1 against the same-position null).
- **Word length does not explain it.** After subtracting the once-only share expected from each word's length, the paragraph-first excess is +0.232 (z +23.9 page) and the line-last excess is +0.088 (z +17.6). Line-last words are *not* longer (z -1.7), yet are twice as often once-only. Line-first words are longer and their excess mostly goes with length (adjusted z +2.1 page).
- **The rare share (count of 3 or fewer) tracks the once-only share everywhere**: 66.3% at paragraph-first, 31.9% at line-last, 17.0% mid-line.

### Glyphs and affixes

Share at the position against the within-page null. All 85 cells: `tables.md`.

| Position | Edge | Glyph | Share | Page null | z page | z line | z same position |
|---|---|---|---|---|---|---|---|
| Paragraph-first | first | `p` | 0.292 | 0.008 | +89.6 | +41.7 | +27.9 |
| Paragraph-first | first | `pch` | 0.173 | 0.006 | +68.2 | +23.3 | +26.3 |
| Paragraph-first | first | `t` | 0.160 | 0.020 | +22.9 | +22.9 | +11.4 |
| Paragraph-first | first | `tch` | 0.077 | 0.008 | +21.4 | +14.4 | +7.8 |
| Paragraph-first | first | `k` | 0.108 | 0.036 | +10.2 | +9.2 | +13.6 |
| Paragraph-first | first | `f` | 0.027 | 0.001 | +23.5 | +10.1 | +8.8 |
| Paragraph-first | first | `o` | 0.042 | 0.215 | -13.1 | -12.0 | -9.8 |
| Paragraph-first | first | `ch` | 0.003 | 0.160 | -13.7 | -9.6 | -5.2 |
| Line-last | last | `m` | 0.164 | 0.026 | +43.7 | +56.9 | +2.6 |
| Line-last | last | `g` | 0.022 | 0.003 | +26.5 | +21.3 | +1.2 |
| Line-first | first | `y` | 0.172 | 0.050 | +29.5 | +27.3 | +8.4 |
| Line-first | first | `s` | 0.114 | 0.035 | +19.3 | +22.5 | +5.3 |
| Line-first | first | `dch` | 0.038 | 0.008 | +19.2 | +14.8 | +2.6 |
| Line-first | first | `ch` | 0.039 | 0.162 | -16.4 | -20.0 | +3.4 |
| Line-second | first | `sh` | 0.177 | 0.089 | +21.8 | +19.6 | +16.4 |
| Line-last | first | `d` | 0.160 | 0.088 | +14.1 | +20.6 | +1.6 |
| Line-last | first | `qo` | 0.086 | 0.149 | -10.0 | -13.0 | +0.5 |

- **About 84% of paragraphs begin with a gallows glyph** (`p`, `pch`, `t`, `tch`, `k`, `f`, summing the rows above).
- **Affixes.** The ten commonest two-glyph word beginnings (`qok`, `che`, `she`, `cho`, `ok`, `ot`, `ol`, `da`, `qot`, `ai`) open 54% of mid-line words, 33% of line-first words and **5% of paragraph-first words** (z -23 page). The ten commonest endings are unchanged at paragraph-first (78% against 72%, z +3.4) and drop at line-last (60.5% against 71.5%, z -16.4). So paragraph starts differ at the front of the word and line ends at the back.
- **Line-initial glyphs alternate.** Consecutive line-first words share their first glyph 6.1% of the time against 11.9% when the line-first words of a page are reordered (z -14.1). This was not a pre-registered statistic; it came out of the rhyme detector. Line-final endings show no echo at any lag (z -0.1 to +2.2), so nothing like rhyme.

### Splits (criterion C5)

Once-only share of paragraph-first words; z against each null.

| Split | Paragraph starts | Share | z line | z page | z paragraph | z same position |
|---|---|---|---|---|---|---|
| Currier A | 217 | 0.479 | +8.3 | +11.4 | +15.1 | +9.5 |
| Currier B | 469 | 0.497 | +14.7 | +22.5 | +23.3 | +13.9 |
| Hand 1 | 210 | 0.486 | +8.7 | +11.8 | +14.7 | +9.0 |
| Hand 2 | 155 | 0.471 | +8.3 | +18.7 | +16.8 | +8.7 |
| Hand 3 | 291 | 0.502 | +10.0 | +16.6 | +18.7 | +10.8 |
| Hand 4 | 28 | 0.429 | +1.3 | +2.7 | +2.4 | +1.3 |
| Hand 5 | 16 | too few | | | | |
| Herbal | 233 | 0.459 | +6.0 | +12.5 | +14.5 | +8.8 |
| Stars | 289 | 0.519 | +11.1 | +16.3 | +19.6 | +11.2 |
| Biological | 83 | 0.470 | +7.2 | +13.5 | +13.1 | +7.6 |
| Pharmaceutical | 39 | 0.513 | +3.2 | +6.3 | +7.2 | +6.5 |
| Text only | 30 | 0.567 | +4.0 | +8.9 | +7.4 | +3.8 |
| Cosmological | 22 | 0.318 | +0.9 | +2.0 | +1.8 | +1.3 |

- The share is 46 to 57% in every split large enough to judge. Hands 4 and 5 and the cosmological section have fewer than 30 paragraph starts and are not judged.
- The line-last effect is equally general (14.0 to 30.4% in every split with more than 200 line-last words; z +5.9 to +18.5 against the page).
- **Hand adds nothing visible beyond Currier language here**: hand 1 is Currier A, and hands 2 and 3 (both B) differ in baseline rarity (hand 2 has fewer rare words everywhere) but not in the paragraph-start share.

### Controls

Once-only share, with z against the within-page null.

| Corpus | Segmentation | Paragraph-first | z | Line-first | z | Line-last | z |
|---|---|---|---|---|---|---|---|
| Voynich | physical | **0.490** | +29.4 | 0.167 | +5.1 | 0.227 | +19.1 |
| Bede | natural (sentences) | 0.091 | -4.8 | 0.097 | -6.7 | 0.425 | +16.1 |
| Caesar | natural | 0.066 | -3.3 | 0.041 | -9.7 | 0.309 | +16.1 |
| Dante | natural (verses, terzine) | 0.053 | -9.4 | 0.077 | -5.7 | 0.336 | +40.2 |
| Decameron | natural | 0.083 | +0.2 | 0.024 | -6.0 | 0.239 | +15.1 |
| Bede | pseudo (Voynich skeleton) | 0.191 | +0.1 | 0.194 | -1.0 | 0.206 | +0.7 |
| Caesar | pseudo | 0.103 | -2.7 | 0.140 | +0.2 | 0.139 | -0.1 |
| Dante | pseudo | 0.115 | +0.0 | 0.111 | -1.0 | 0.111 | -0.9 |
| Decameron | pseudo | 0.083 | -0.3 | 0.075 | -1.9 | 0.087 | +0.4 |

- **Languages start sentences and paragraphs with their commonest words and end them with their rarest.** Voynich lines are rare at *both* ends and Voynich paragraphs are rarest at the *start*. A Latin sentence end (42% once-only in Bede) is comparable in size to a Voynich paragraph start.
- On the pseudo skeleton nothing reaches |z| = 3 at any position in any language, so the Voynich layout by itself creates none of this.

### Other populations

| Population | n | Once-only | Within-page null | z |
|---|---|---|---|---|
| Labels | 1,180 | 0.364 | 0.214 | +13.6 |
| Circle text | 2,360 | 0.205 | 0.225 | -5.1 |
| Radius text | 352 | 0.253 | 0.229 | +1.3 |
| Centred lines (locus `Pc`) | 60 | 0.367 | 0.151 | +5.6 |
| Right-justified lines (`Pr`) | 54 | 0.148 | 0.179 | -0.7 |
| Lines the transcription codes as titles (`Pt`) | 22 | 0.273 | 0.176 | +1.3 |

- Labels are longer (4.91 against 4.55 units, z +7.0) and rarer than the text of their own page.
- **The transcription's own "title" lines are not detectably rarer** (22 tokens; no power to say more). Centred lines are, at 60 tokens.

### Uncertain spaces (cross-check for #65, `scripts12/`)

With the transcription's uncertain spaces joined, every share rises (overall 17.6%) and the pattern is unchanged: paragraph-first 55.1% (z +31.1 page, +15.2 same position), line-last 30.1% (z +19.6). The effect does not come from ambiguous word breaks.

## Test 3: positive controls (what the methods can see)

| Control | Built how | Result |
|---|---|---|
| **P1 titles** | Unique name-shaped token (letter-trigram model of the text's rare words) at paragraph starts; inserted in natural paragraphs, substituted on the Voynich skeleton | C1 passes on all four languages at 100%, 50% and 25%. At 10% it fails in natural paragraphs and passes on 3 of 4 on the skeleton. |
| **P2 rhyme** | Dante in verse lines | Line-final words two lines apart share their last two letters 67.9% of the time (z +222); four lines apart 35.3% (z +133); one or three lines apart *below* chance (z -5.8, -7.4): the terza rima scheme is recovered. Prose controls +1.4 to +1.9. |
| **P3 decoration** | Letter `g` prefixed to the first word of each paragraph | C1 and the first-glyph divergence pass on all four at 100%. On the skeleton they pass down to 25%; in natural paragraphs (60 to 274 of them, 1,630 short terzine for Dante) only at 100%. |
| **Titles against decoration** | Decoration test N4 run on both | Titles: no systematic enriched glyph, front-edit z -0.3 to +1.2, excess removed 0%. Decoration: `g` found by rule, front-edit z +13 to +60, excess removed 97 to 110% on the skeleton (71 to 214% in the small natural sets). Unmodified text: z -2.0 to +2.7. |
| **Echoed titles** | Title repeated once in the body with probability 0.5 | Detected on 3 of 4 (z +8 to +57 against page and position nulls). Missed on the Decameron, which has 60 long paragraphs where any word recurs by chance (z +2.5, -0.4). |
| **Planted labels** | Five labels per page, fraction q drawn from the page's own rare words | q = 0.1: z +34 to +39. q = 0.3: z +97 to +106. q = 0: z -0.7 to -2.4. |

- **Sensitivity for the paragraph-start test at Voynich's size (713 starts): one start in four carrying a unique title is enough; one in ten is borderline.**
- The label test would have seen one label in ten taken from the page's own rare words.

## Test 2: name-likeness

### Dispersion of rare words (N1: fail)

| Statistic | Voynich | Global null (z) | Within-section null (z) |
|---|---|---|---|
| Twice-only types with both tokens on one page | 2.27% | 0.87% (+4.8) | 1.36% (+2.6) |
| ... on the same or neighbouring pages | 6.43% | 2.36% (+8.7) | 3.66% (+5.1) |
| ... in the same paragraph | 0.76% | 0.25% (+3.6) | 0.44% (+1.2) |
| Pages per token, types with 3 to 5 tokens | 0.966 | 0.989 (-9.7) | 0.983 (-7.8) |

Ratio of the same-page share to its global null, all texts on the same skeleton: **Voynich 2.6; Bede 12.0; Caesar 6.5; Dante 5.4; Decameron 7.7.**

- Rare Voynich words cluster on pages, but two to five times more weakly than rare words in running Latin or Italian, and most of the clustering is at section level.
- A name or technical term in a language text typically comes back within the page. A twice-only Voynich word does so 2.3% of the time (Bede 9.8%, Caesar 5.5% on the same skeleton).

### Do paragraph-first words come back? (N2: fail)

| Statistic | Voynich | Within-page (z) | Same position (z) | Swap among paragraph starts (z) |
|---|---|---|---|---|
| Recurs in own paragraph | 1.3% | 18.4% (-10.8) | 10.8% (-11.1) | 1.3% (-0.1) |
| Recurs on own page | 8.3% | 42.7% (-18.9) | 28.6% (-12.6) | 5.4% (+3.5) |
| Recurs on own or neighbouring page | 13.0% | 55.7% (-21.1) | 39.2% (-16.5) | 11.2% (+2.4) |

- Against ordinary words the paragraph-first word is far *less* likely to recur nearby, which only restates that it is rare. Against the fair null (other paragraph-first words of the section) it recurs in its paragraph exactly at chance and on its page slightly above chance (z +3.5, below threshold).
- Nine paragraph-first words recur in their own paragraph. Six of the nine are very common words (`daiin`, `dain` twice, `qokeedy` twice, `shey`); the others are `tchor`, `pchedy`, `tol`.

### Labels against text (N3: fail)

| Text compared | Label tokens | Same page | Null | z | Same or adjacent | z |
|---|---|---|---|---|---|---|
| Paragraph text, within section | 889 | 10.8% | 8.5% | +2.2 | 19.2% | +1.7 |
| Paragraph, circle and radius text | 1,180 | 14.3% | 11.3% | +2.6 | 23.7% | +2.2 |
| Rare label types only (count of 3 or fewer) | 426 | 0.70% | 0.20% | +2.4 | 0.70% | +0.4 |

- **Three rare label words recur in the paragraph text of their own page**: `olkol` (f82v), `opcheor` (f89r2), `doldam` (f99v). Under the permutation null one would expect about one. This is the nearest thing to a label-text reference in the data and it is not significant (p = 0.044 before any correction).
- Coverage is thin: 40 of 57 label pages have paragraph text at all.

### Decoration (N4: partly explained)

| | Voynich | Spaces merged | Currier A | Currier B |
|---|---|---|---|---|
| Paragraph-first once-only words | 349 | 392 | 123 | 252 |
| Share that become a common word with the first glyph removed | 28.1% | 26.5% | 19.5% | 28.6% |
| Same, matched once-only words elsewhere | 18.1% | 15.9% | 12.9% | 17.4% |
| z, removal only | +4.9 | +5.9 | +2.3 | +5.0 |
| z, removal or replacement (the pre-registered statistic) | +3.6 | +4.5 | +1.0 | +3.8 |
| z, one edit anywhere from a frequent word | -4.0 | -3.8 | -1.5 | -3.6 |
| Enriched glyphs by rule | `p pch t tch` | same | plus `f fch` | `p pch t tch` |
| Once-only share: raw | 48.9% | 55.0% | 56.7% | 53.7% |
| after stripping (strict) | 33.1% | 38.6% | 39.6% | 33.5% |
| after stripping (generous) | 30.6% | 35.2% | 35.5% | 30.5% |
| line-first level | 17.4% | 21.5% | 24.0% | 18.4% |
| Excess removed, strict / generous | 50% / 58% | 49% / 59% | 52% / 65% | 57% / 66% |

The Currier A and B columns count word frequency inside that subset only, so their shares are higher than in the splits table above.

- **By the letter of N4 the "decorated variants" test fails on the main corpus** (z +3.6 for removal-or-replacement; threshold 4). Removal alone is at +4.9, and replacement shows nothing (+0.6): where there is a relation to a common word, the gallows is *added*, not swapped for another glyph.
- **Stripping removes half the excess.** After it, paragraph-first words are still once-only 33.1% of the time: z +16.8 against the page, +8.9 against other line-first words, +7.5 against their own line.
- Paragraph-first once-only words are *less* often one edit from a frequent word than other once-only words (26% against 36%, z -4.0). They are not near-copies of common words in general.
- Words beginning with the same four glyphs away from paragraph starts (985 tokens) are once-only 21.5% of the time.

### Post hoc: a vocabulary bound to paragraph starts

Added after the first results; no pre-registered criterion. Statistic: number of word types found only as paragraph-first words, two or more times; null is `same_line_position`.

| Text | Types | Null mean | z |
|---|---|---|---|
| Voynich | 28 | 2.9 | +15.6 |
| Voynich, enriched glyphs stripped | 6 | 2.1 | +3.2 |
| Bede / Caesar / Dante / Decameron, unmodified (natural paragraphs) | 0 / 0 / 3 / 0 | 0.4 / 0.0 / 2.3 / 0.0 | -0.7 / -0.2 / +0.4 / none |
| Same four, decoration control | 44 / 38 / 129 / 7 | 1.3 / 0.8 / 8.2 / 0.1 | +38 / +41 / +43 / +23 |
| Same four, title control | 0 / 0 / 0 / 0 | 0 to 2.1 | none |

- 80 word types start two or more paragraphs. `pol` starts 10 (18 tokens in all), `tchedy` 10 (of 34), `tol` 8 (of 43), `pchedar` 7 (of 10), `polaiin` 7 (of 8), `pcheol` 6 (of 11), `pchor` 6 (of 12), `pcheor` 5 (of 5), `pchedaiin` 4 (of 4).
- Unique titles cannot produce this; a decorating glyph on ordinary words does. After stripping the four glyphs the bound vocabulary is gone (z +3.2).

## Reading of tests 1 to 4

- **Against the title reading (one unique name per entry):** the repeated start-bound vocabulary; the fact that 84% of the "titles" would begin with one of six glyphs that are rare elsewhere; no recurrence in the body; the transcription's own title-coded lines not being rarer.
- **Against pure decoration:** half the excess survives stripping, at z +17.
- **A post hoc arithmetic note, not a test.** The residual may need no extra cause. Interior words are once-only 10.4% of the time; line-first words 16.7% (1.6 times); interior words of a paragraph's first line 20.4% (2.0 times). A word that is both would be at 10.4% x 1.6 x 2.0 = 32.8% if the two effects multiply. The stripped paragraph-first share is 33.1%. No shuffle can test this, because the words that are both line-first and first-line are exactly the paragraph-first words.
- **What can be said:** the paragraph-first position has (a) an added gallows on most words, (b) the first-line rarity that the whole first line has, (c) the line-first rarity that every line start has. Together these reproduce the 49%. No statistic here requires a fourth ingredient such as a name or title, and none excludes one in a minority of paragraphs: the title control shows the method needs about one paragraph in four to carry a unique title before it can separate that from this background.

## Test 5: is the paragraph-first word a key for its paragraph? (new issue, key-indicator hypothesis)

### Criteria (verbatim from `criteria5.py`, written before any test-5 code ran)

- **Statistics.** "Paragraphs are grouped by a feature of their first word: first glyph, length bin (<=3, 4, 5, 6, 7, >=8 units), last glyph (classes with fewer than 5 paragraphs are pooled). Group statistic: plug-in mutual information between group and symbol over body tokens, for body glyphs and for body words (100 commonest types plus OTHER). Pair statistics: mean cosine similarity of body count vectors over paragraph pairs whose first words are identical (same_word) or one edit apart (one_edit). 5 features x 2 body codings = 10 pre-specified statistics."
- **Nulls.** "The first words are permuted among paragraphs (a) inside strata of section x Currier language x hand (stratified), (b) inside one page (same_page; paragraphs on pages with a single paragraph stay fixed), (c) freely (unstratified, reported only to show the size of the confound)."
- **K1 (5a).** "The paragraph-first word PREDICTS THE BODY if at least one of the 10 statistics has z > 4 under BOTH the stratified and the same_page null. With 10 statistics z > 4 is conservative. A statistic that passes only the unstratified null is a section/language/hand confound, not a key effect."
- **K2 (5b).** "The dependence is AUTOKEY-LIKE (decaying) if, for a statistic that passes K1 or passes in the first window, the stratified z is > 4 in body words 1 to 5 and below 2 in every window beyond word 20. The same statistics are also computed on the rest of the first line against all later lines."
- **K3.** "Under any letter-level cipher re-keyed per paragraph, word types cannot be shared between paragraphs with different keys beyond chance. Statistic: share of body tokens whose word type also occurs in the body of another paragraph. Voynich is INCONSISTENT with per-paragraph re-keying of a letter-level cipher if its share is within 0.10 of the unkeyed language controls' range or above it, while every keyed positive control falls at least 0.30 below its own plaintext."
- **PK.** "Each language control on the Voynich skeleton (713 paragraphs) gets a key word as first word of every paragraph; the key words repeat with the same multiplicities as the Voynich paragraph-first words. (i) MONO: body enciphered with the keyword-mixed alphabet of its key word. (ii) VIGENERE: body enciphered with its key word. Both must pass K1 on all four languages. (iii) DECAY: Vigenere with the paragraph key on the first 10 body words and one fixed key after that must pass K2. (iv) TITLES, NO KEY: the same key words (and, separately, unique name-like titles) with the body left in plaintext must NOT pass K1 (all 10 statistics |z| < 4 under both nulls). (v) CONFOUND: a text made of Bede paragraphs and Caesar paragraphs whose first words come from two different pools (a-l for Bede, m-z for Caesar), no keying: the unstratified null must show z > 4 on at least one statistic and the stratified null (stratum = source text) must show |z| < 4 on all."
- **Limits stated in advance.** "Feature groupings can only see a key scheme in which similar indicator words give similar keys. The same_word statistic sees any deterministic scheme, but only through the paragraphs whose first word repeats. A scheme in which the key is unrelated to the visible first word is outside test 5a and is addressed only by K3."

### Positive and negative controls

z as stratified / same-page. 694 paragraphs with at least 10 body words in every text.

| Text | First glyph, body glyphs | Last glyph, body glyphs | Same first word, body glyphs | First glyph, body words | Reuse share (K3) |
|---|---|---|---|---|---|
| Bede, plain | +0.4 / +0.4 | +0.6 / +0.2 | -0.8 / -0.4 | +0.4 / +0.8 | 0.791 |
| Bede, key words, no key | -0.2 / -0.3 | +0.9 / +0.8 | -0.5 / -0.6 | +0.6 / +0.6 | 0.791 |
| Bede, unique titles, no key | +0.2 / +0.5 | +1.7 / +2.6 | no pairs | -0.2 / -0.1 | 0.791 |
| **Bede, monoalphabetic** | +23.1 / +18.4 | +8.4 / +7.8 | +43.1 / +32.0 | +20.6 / +16.6 | 0.236 |
| **Bede, Vigenère** | +32.6 / +24.0 | +36.7 / +21.2 | +15.2 / +16.2 | +9.4 / +9.2 | 0.156 |
| **Caesar, monoalphabetic** | +22.7 / +18.5 | +11.5 / +9.7 | +47.8 / +30.7 | +19.0 / +17.4 | 0.248 |
| **Caesar, Vigenère** | +41.8 / +29.5 | +36.5 / +21.0 | +18.8 / +19.6 | +5.6 / +6.1 | 0.165 |
| **Dante, monoalphabetic** | +38.1 / +26.4 | +8.6 / +7.8 | +44.1 / +30.5 | +27.9 / +21.0 | 0.496 |
| **Dante, Vigenère** | +32.5 / +20.0 | +25.3 / +21.4 | +14.9 / +14.7 | +13.0 / +11.7 | 0.413 |
| **Decameron, monoalphabetic** | +38.1 / +28.6 | +5.4 / +4.4 | +47.5 / +29.1 | +21.4 / +19.8 | 0.443 |
| **Decameron, Vigenère** | +31.4 / +23.3 | +36.6 / +20.0 | +14.7 / +15.3 | +11.2 / +10.4 | 0.342 |
| Bede, Vigenère on first 10 words only | +5.9 / +6.0 | +5.9 / +5.7 | +0.4 / +0.8 | -0.9 / -0.5 | 0.461 |

Plain-text reuse shares: Bede 0.791, Caesar 0.854, Dante 0.881, Decameron 0.909.

- **(i), (ii) Both ciphers are detected on all four languages**, each by four or more of the ten statistics under both nulls.
- **(iii) Decay is detected on all four.** With the key on the first 10 body words only: body words 1 to 5 z +10 to +17, words 6 to 10 z +9 to +15, words 11 and later -1.6 to +1.1; rest of the first line +13 to +23, later lines -0.9 to +0.8. Over the whole body the same text is only at +3.6 to +7.6, so the windows are what find a short-range key.
- **(iv) No key, not detected: 11 of 12 texts clean.** One false positive: Caesar with repeated key words and no cipher reaches z +4.5 / +4.7 on one statistic (last glyph against body words). That is one cell in 240. The criterion as written fails for that text; it shows that a single statistic at z between 4 and 5 should not be read as a key effect.
- **(v) The confound control works.** Bede with Caesar: unstratified z +43.5, stratified +0.3, same-page +0.3 on the same statistic. Bede with Decameron: +76.5, +2.2, +1.9. Stratifying removes the false signal entirely.
- **A bug found and fixed in (v).** The first run mixed two texts whose pseudo skeletons have different page orders, so page ids were inconsistent and the same-page null wrongly showed z +15. `keying.confound_mix` now lays the second text on the first one's layout (`148_confound_fix.py`). The stratified result, which is what the criterion uses, was the same in both runs. The first run is kept in `key_indicator.json` under `confound_first_run`.

### Voynich

z as stratified / same-page / unstratified. 694 paragraphs, 364 same-first-word pairs.

| Statistic | Body glyphs | Body words |
|---|---|---|
| First glyph of the first word | +1.6 / +1.1 / **+4.7** | +1.4 / +1.5 / **+5.1** |
| Length bin | -0.2 / -0.3 / +0.4 | +0.7 / +0.6 / +1.3 |
| Last glyph | +1.4 / +0.5 / +4.0 | +1.1 / +0.9 / +4.0 |
| Same first word (pairs) | +0.2 / -0.5 / +2.4 | -0.4 / +0.5 / -0.7 |
| First words one edit apart (pairs) | -0.1 / -0.2 / +0.9 | -0.6 / +0.7 / -0.4 |

- **K1 fails: the first word does not predict the body.** Largest z is +1.6 stratified and +1.5 same-page.
- **Without stratification three statistics would have "passed"** (+4.0 to +5.1). This is the confound the brief warned about: sections, Currier languages and hands differ both in how paragraphs start and in what the body contains. Inside one Currier language even the unstratified signal is small (A: -0.8; B: +4.0, stratified +3.5, same-page +2.0).
- **Paragraphs that start with the same word are no more alike than chance** (+0.2 on glyphs, -0.4 on words). This is the one statistic that would see *any* deterministic key scheme, and the keyed controls reach +15 to +48 on it with the same number of repeated first words.
- **K2 fails: nothing decays because nothing is there.**

| Window | Paragraphs | Largest stratified z (statistic) | Same-page z for it |
|---|---|---|---|
| Body words 1 to 5 | 694 | +3.4 (first glyph, body words) | +1.5 |
| Words 6 to 10 | 694 | +2.0 (one edit apart, body glyphs) | +1.6 |
| Words 11 to 20 | 684 | +2.1 (first glyph, body glyphs) | +1.5 |
| Words 21 to 40 | 609 | +0.8 (same first word, body glyphs) | -0.2 |
| Words 41 on | 294 | +1.5 (length bin, body words) | +1.7 |
| Rest of first line | 686 | +2.7 (last glyph, body glyphs) | +1.2 |
| Later lines | 694 | +1.2 (first glyph, body glyphs) | +1.1 |

- The first window has the largest values of the table (+3.4, +2.8, +2.2 on three statistics) and the later windows do not, which is the direction a short-range dependence would take. None reaches 4, and under the same-page null none exceeds +1.7 in the first window. The short-key control at this text size gives +10 to +17 in the same window. Any such effect in Voynich is at most a third of the weakest control value there.
- **K3: Voynich is inconsistent with per-paragraph re-keying of a letter-level cipher.** 86.7% of body tokens are word types that also occur in other paragraphs (82.8% with spaces merged; A 80.3%, B 86.5%). Unkeyed language: 79.1 to 90.9%. Keyed controls: 15.6 to 49.6%, a drop of 0.39 to 0.69 from their own plaintext.

### Reading of test 5

- The specific idea, that the unusual first word tells the reader how the rest of the paragraph is enciphered, makes two predictions and both fail: paragraphs with similar or identical first words are not more alike, and the paragraphs share one vocabulary as an unkeyed text does.
- What is left open is stated in the limits: a key that changes with something other than the visible first word, a key that changes by page or section (not tested here; sections do differ, which is the ledger's Currier and Montemurro-Zanette material), or a system above the letter level in which re-keying would not change word forms.

## Caveats

- **One transliteration** (ZL, as in `data10/`). Paragraph boundaries and line-first and line-last readings are transcriber decisions. The uncertain-space variant was run; v101 and Takahashi were not, because the copies on disk have no paragraph marks.
- **z from 30 seeds** has a noisy denominator. The threshold of 4 allows for that; values between 4 and 6 should be read as "probably", values above 10 as settled. Test 5 uses 1,000 permutations.
- **Counts are type-identity counts.** "Once-only" depends on the glyph tokenization and on spacing. A word the scribe varied slightly counts as new. That is exactly what the decoration test probes, and it probes only the first glyph.
- **The stripping rule is mechanical.** It removes `p`, `pch`, `t`, `tch` (chosen by rule) and not `k` (10.8% of paragraph starts, 3 times its base rate, below the rule's factor of 5) or `f` (2.7%, below the 3% floor). It does not handle a gallows inserted after the first glyph (forms such as `opcheaiin`, `ypcheedy`, `qopchol` occur at or near paragraph starts). So 50 to 58% is a lower bound on what decoration could explain.
- **N4 failed its own threshold** on the main corpus (z +3.6) and passed with spaces merged (+4.5). It is reported as failed.
- **The multiplicative account of the residual is post hoc arithmetic.**
- **Natural-segmentation controls are small** (60 Decameron paragraphs, 273 and 274 Latin). Decoration at 50% and 25% and echoed titles were missed there for that reason; the same controls on the Voynich skeleton were found.
- **The injected titles are letter-trigram strings**, name-shaped only. Real headwords in a real herbal might share morphology with the text and be harder to see; that would lower sensitivity below the "one paragraph in four" figure.
- **No fifteenth-century herbal with real headwords was used as a control.** The ledger notes that the Gaskell-Bowern bundle in `ledger/sources/` has candidates. That is the obvious next positive control and it would replace the synthetic titles.
- **Label test coverage** is 889 label tokens on 47 pages.
- **Test 5 feature groupings** see only schemes where similar indicators give similar keys; the same-word statistic rests on 364 pairs.
- **Multiple comparisons.** Tests 1 to 4 report 14 criteria and the glyph table is Bonferroni-thresholded. The line-initial alternation and the start-bound vocabulary were not pre-registered.
- **Report file.** The harness refused the write of `scripts14/REPORT14_RARE_WORDS.md`; this text was returned in the agent's final message instead.

## Cross-references

- **#65 spacing and markers (`scripts12/`).** Not duplicated. Relevant here: the positional effects survive merging uncertain spaces; paragraph-initial gallows behave statistically like a position marker (rule-selected, removable, leaving common words in 28% of cases); `m` and `g` are line-end bound (16.4% and 2.2% of line-last endings against 2.6% and 0.3%).
- **#66 to #68 hybrid vocabulary, compounds, phrases (`scripts13/`, not present when this round ran).** Not duplicated. Relevant here: the 28 start-bound types and the stripped forms are candidate "prefix plus word" compounds. Any compound or affix analysis should exclude or separately treat paragraph-first, line-first and line-last tokens, because the commonest prefixes fall from 54% to 5% at paragraph starts and the commonest suffixes from 72% to 60% at line ends.
- **Ledger.** `line-position-effects.md` can move from "not yet done" to retested: holes 1 (positive control), 2 (own-shuffle baseline), 3 (variance) and 10 (multiple comparisons) are addressed for word rarity, length and edge glyphs; hole 8 (one transliteration) remains. `davis-five-scribes.md`: on these statistics hand is not a third variable beyond Currier language. The ledger files were not edited.

## Reproduce

    sh scripts14/run_all.sh                 # 140 criteria, 142 profile, 143 names, 141 positive controls, 145 start-bound
    python3 scripts14/144_summarize.py
    python3 scripts14/146_key_indicator.py  # test 5, single process, about 35 minutes
    python3 scripts14/148_confound_fix.py   # only for results produced before the layout fix
    python3 scripts14/147_summarize_key.py

Pools are capped at 4 workers (`positional/common.py`). Total run time on the shared machine was about 95 minutes.
