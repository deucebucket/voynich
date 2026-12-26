> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 94: opener slots, opener cycles, paragraph closers, and daiin as a terminator

Preregistered in `scripts94/PREREG94_OPENER_SLOTS_CLOSERS.md` (PR #366) and the addendum `scripts94/PREREG94b_TYPE_LEVEL.md` (PR #367, deviation 1). Both were merged before any round-94 Voynich number was computed. Refs #99 #188. Code is in `scripts94/` and the numbers are in `results94/` (`tables.md`, `verdict.json`, one JSON per corpus, `natural_closers.json`, `exploratory.json`).

No decipherment is claimed and no meanings are assigned. No opener start (`po`, `pch`, `to` and so on) and no closer (`daiin`, `odaiin`, `cheody` and so on) is read as a Latin, Italian or any other word. Every result is a structural regularity measured against controls.

## Verdict

- **Opener slots: OPENER SLOT INVENTORY BEYOND LINE STARTS (A2 counts).** The glyph after the opener's gallows (slot 2) differs from the slot 2 of ordinary line-initial words with the same gallows (A2 z +7.7). This holds within bifolium, so it is not an effect of section, hand or local vocabulary. Most of the opener-versus-mid-line contrast in the brief is a line-start effect: `o` after a gallows is 45% in openers, 41% at ordinary line starts and 21% mid-line. Three differences are specific to openers: `sh` is enriched (15.3% vs 5.6% at line starts), and `a` (7.6% vs 19.2%) and `e` (18.6% vs 26.2%) are depleted. The rest of the opener differs from mid-line words with the same two first glyphs (A3 z +8.0), but not from ordinary line starts (A4 z +2.3, not Holm-significant).
- **What slot 2 follows:** section (B1 z +5.2) and hand (B2 z +7.4) count. The B2 result carries a flag because the Timm generator also fires on it. Paragraph length (B4 z +0.7) and position on the page (B5 z -0.3) show nothing. Currier (B3) and the gallows itself (B6) fail their gates. B3 fires on shuffled Voynich, so Currier dialect shows in any gallows word. B6 fires on plain Latin and Italian, because in any text the second letter depends on the first.
- **Sequence and cycling (the day-cycle idea): NO SEQUENCE OR CYCLE DETECTED.** Consecutive openers on a page do not follow a slot-2 or gallows sequence (C1 z -1.1, C2 z +0.3). There is no periodicity at lags 2 to 12 along the book (C3 z -0.3, C4 z +1.4). The planted page sequence and the planted period-7 cycle were both caught at p 0.0005.
- **Closers: CLOSER CLASS BEYOND LINE END (D1, D2 and D3 count).** The paragraph-final word differs from ordinary line-final words in word type (D1 z +11.7) and in last glyph (D3 z +9.5). It still differs when the comparison is matched on line length (D2 z +6.6), so the short last line does not explain it away. The planted line-end-wide class (PC-LINEEND) was correctly *not* flagged, and none of the negative controls fire. The exploratory check below qualifies what this "class" is: much of it is the absence of the ordinary line-end forms, not a set of special closing words.
- **Opener-closer pairing: NO OPENER-CLOSER PAIRING.** D4 z +1.4 and D5 z -1.5. The planted pairing was caught at z +40 to +48.
- **daiin as a period: NO TERMINATOR SIGNATURE.** The word after a mid-line `daiin` is no more start-like than the word after other common words: rank 61 of 148 word types (E1aT z +0.4), and rank 4 of 17 among other `-iin` words (E1cT). The stretches between `daiin`s are *less* regular than random placement (CV 1.47 vs null 1.25, E2 z +2.5, the opposite of sentence-like). `daiin` is mildly enriched at paragraph end beyond line end (30 vs 20.5 expected, E3b p 0.017), but this is not Holm-significant.
- **odaiin as paragraph end: NOT SHOWN.** 2 of the 58 `odaiin` tokens are paragraph-final, against 0.74 expected (E3 p 0.15). This test has little power: the planted paragraph-end marker was caught, but with about 74 occurrences, not 2.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

The key-to-the-following-text part was already tested in round 91 (no key-like link) and is not retested here.

## Design (short; full detail in the preregs)

- Corpus `voynich_running` 10b: 740 paragraphs (first token `pi`). Every control is laid on the same skeleton (`sim37.lay`), so all corpora share paragraphs, lines, pages, bifolia and strata.
- Positions: OP (paragraph-initial), PF (paragraph-final), LI (line-initial, not OP), LF (line-final, not PF), MID. Gallows units: p t k f, pch tch kch fch, cph cth ckh cfh. 619 of the 740 openers start with a gallows unit.
- Every table test uses a G statistic against its own permutation null (1,999 permutations). The permutations run within bifolium (A, D1-D3), within section x Currier x hand (B4-B6), within page with the page-first paragraph held fixed (C1, C2), within bifolium over paragraph order (C3, C4), or within section x Currier x hand x page-first (D4, D5). Holm is applied over 19 tests (family 1) and over 7 (family 2; F2T after deviation 1).
- A test counts only if it passes three gates: (1) its planted positive controls are detected on both Latin and Italian; (2) no negative control fires; (3) it is Holm-significant on Voynich.

## Controls first

**Positive controls** (planted on laid Latin and laid Italian), with p on each:

| Control | Designated tests | Latin | Italian |
|---|---|---|---|
| PC-SLOT (opener = slot1 + `o` + one of 5 rests) | A1-A4 | 0.0005, 0.0005, 0.0005, 0.0145 | all 0.0005 |
| PC-COV (slot 2 set by section / length / page position / gallows) | B1-B6 | all 0.0005 | all 0.0005 |
| PC-SEQ (page sequence) | C1, C2 | 0.0005, 0.0005 | 0.0005, 0.0005 |
| PC-CYC (period 7 along the book) | C3, C4 | 0.0005, 0.0005 | 0.0005, 0.0005 |
| PC-CLOSE (closer class at paragraph end) | D1-D3 | all 0.0005 | all 0.0005 |
| PC-LINEEND (same class at every line end: must NOT fire) | D1-D3 | p 0.60, 0.81, 0.37 | p 0.36, 0.29, 0.46 |
| PC-PAIR (closer chosen by the opener's first unit) | D4, D5 | 0.0005, 0.0005 | 0.0005, 0.0005 |
| PC-PERIOD (pseudo-word period, paragraph-end token) | E1aT, E1bT | 0.0095, 0.0095 (rank 1) | 0.026, 0.039 |
| | E1dT, E2, E3 | 0.0095, 0.0005, 0.0005 | 0.25, 0.35, 0.0005 |
| PC-PERIOD, ordinary word as target (must not fire) | E1aT, E1bT | `ad`: 0.94, 0.82 | `quale`: 0.33, 0.35 |

E1dT (the `odaiin` role) and E2 (gap regularity) miss on the Italian-prose plant, so those two tests cannot count, whatever Voynich shows. Italian-prose sentences average 50 words and vary widely in length, so their gaps are not regular enough for E2 to detect.

**Natural closer check** (not a gate). Units are wrapped into lines with the Voynich line lengths. Formulaic endings are detected wherever they exist: Forme of Cury (`forth`, `forthe`) D1 z +88.6; three Elizabethan recipe books (`it`, `them`) z +25.8 to +33.6; Bede natural paragraphs (`est`, `sunt`) z +22.4. All have p 0.0005, and D3 gives the same picture.

**Negative controls** (z; `*` marks Holm-significant):

| Corpus | A1 | A2 | A3 | B1 | B2 | B3 | B6 | C1 | C3 | D1 | D2 | D3 | D4 | D5 | E1aT | E2 | E3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Latin | -0.7 | +0.5 | -1.5 | -0.2 | -0.6 | -0.4 | +34.5* | -0.9 | -0.4 | +0.5 | -0.2 | -1.3 | -0.2 | +0.9 | -0.1 | +0.1 | +3.1 |
| Italian | -0.2 | -0.6 | +0.5 | +0.5 | -0.2 | +0.9 | +32.4* | -4.3 | -1.0 | -0.4 | -0.1 | +0.2 | -0.9 | -0.6 | +0.7 | -0.1 | -0.5 |
| subst. Latin | -0.7 | +0.6 | -1.6 | -0.2 | -0.6 | -0.4 | +35.1* | -0.9 | -0.4 | +0.5 | -0.2 | -1.3 | -0.2 | +1.0 | -0.1 | +0.1 | +3.1 |
| Timm | +1.2 | -0.5 | +1.6 | +2.0 | +3.9* | +2.9 | +2.3 | -1.3 | +0.7 | -0.0 | +0.3 | +1.3 | -0.6 | +1.0 | +0.2 | -0.9 | -0.5 |
| shuffled Voynich | +0.1 | -0.9 | -0.7 | +1.6 | +2.3 | +4.8* | +1.9 | -0.4 | -0.3 | +0.9 | +0.1 | -0.8 | -0.0 | -0.3 | +1.1 | +0.7 | -0.6 |
| shuffled closers | +18.6* | +7.9* | +7.9* | +5.1* | +7.2* | +12.1* | +16.2* | -1.1 | -0.4 | +11.7* | +7.1* | +9.4* | -1.7 | -0.4 | +0.5 | +2.4 | +1.3 |
| shuffled openers | +18.3* | +6.3* | +7.2* | +5.3* | +7.2* | +11.6* | +16.0* | -2.0 | -0.4 | +11.9* | +6.5* | +9.5* | +0.5 | +0.1 | +0.4 | +2.5 | +1.5 |

The shuffled-closer and shuffled-opener corpora keep each word's position by construction, so A, B and D1-D3 fire on them as they do on Voynich. These two corpora are the controls for D4/D5 and C1-C4, and those tests stay null on them, as required. The full gate table for every test is in `results94/tables.md`.

## Voynich results

### Part 1a: opener slots (Holm over family 1)

| Test | Comparison | n openers / comparators | z | ratio | p (Holm) | Counts |
|---|---|---|---|---|---|---|
| A1 | slot 2 vs MID, same gallows | 619 / 1,797 | +18.2 | 3.48 | 0.009 | yes |
| A2 | slot 2 vs ordinary line starts, same gallows | 603 / 293 | +7.7 | 2.37 | 0.009 | **yes** |
| A3 | rest vs MID, same gallows + slot 2 | 612 / 1,709 | +8.0 | 1.23 | 0.009 | yes |
| A4 | rest vs ordinary line starts | 550 / 288 | +2.3 | 1.06 | 0.11 | no |

Slot 2 after a gallows (shares; descriptive):

| Slot 2 | Opener (619) | Line start (302) | Mid-line (2,365) |
|---|---|---|---|
| o | 45.2% | 40.7% | 21.3% |
| e | 18.6% | 26.2% | 35.2% |
| sh | 15.3% | 5.6% | 3.9% |
| a | 7.6% | 19.2% | 18.7% |
| d | 5.3% | 3.0% | 2.0% |
| ch | 3.6% | 3.3% | 8.2% |
| y | 3.1% | 0.3% | 8.5% |

The most frequent opener starts are `po` 127, `pche` 65, `to` 45, `tsh` 43, `pcho` 38, `psh` 33, `ko` 27 and `tche` 26.

### Part 1b: what slot 2 follows

| Test | Covariate | z | p (Holm) | Gate | Counts |
|---|---|---|---|---|---|
| B1 | section | +5.2 | 0.009 | pass | yes |
| B2 | hand | +7.4 | 0.009 | pass (Timm also fires) | yes, flagged |
| B3 | Currier | +11.7 | 0.009 | shuffled Voynich fires (z +4.8) | no |
| B4 | paragraph length | +0.7 | 1.0 | pass | no |
| B5 | first paragraph of page vs later | -0.3 | 1.0 | pass | no |
| B6 | gallows letter | +16.7 | 0.009 | Latin/Italian fire (second letter depends on first) | no |

Section and hand matter for slot 2, but the controls show how much of this is ordinary dialect. In shuffled Voynich the "openers" are random gallows words, and they already lean the same way (B1 z +1.6, B2 +2.3, B3 +4.8). The descriptive slot-2 tables for openers and for mid-line gallows words, by section, hand and Currier, are in `results94/voynich.json` (`descriptive.cov_tables_*`).

### Part 1c: sequence and cycling

| Test | What | z | p | Note |
|---|---|---|---|---|
| C1 | slot-2 transitions between consecutive paragraphs on a page | -1.1 | 0.87 | |
| C2 | gallows-letter transitions on a page (first paragraph kept fixed) | +0.3 | 0.37 | |
| C3 | slot-2 periodicity, lags 2-12, book order | -0.3 | 0.61 | best lag 2 |
| C4 | gallows periodicity, lags 2-12 | +1.4 | 0.09 | best lag 9, not Holm |

### Part 2: closers

| Test | What | z | ratio | p (Holm) | Counts |
|---|---|---|---|---|---|
| D1 | word type, PF (740) vs ordinary LF (3,390), within bifolium | +11.7 | 2.19 | 0.009 | yes |
| D2 | the same, matched on line length | +6.6 | 1.53 | 0.009 | yes |
| D3 | last glyph, PF vs LF | +9.5 | 3.16 | 0.009 | yes |
| D4 | opener class x closer class, closers permuted within stratum | +1.4 | 1.12 | 0.71 | no |
| D5 | gallows letter x closer last glyph | -1.5 | | 1.0 | no |

Per-word rates (shares of PF, of ordinary LF and of MID tokens; the PF-vs-LF permutation p is secondary):

| Word | PF | LF | MID | PF vs LF p |
|---|---|---|---|---|
| daiin | 4.05% (30) | 2.89% (98) | 1.97% | 0.013 |
| shedy | 1.49% (11) | 0.29% | 1.48% | 0.0005 |
| chedy | 1.49% (11) | 0.68% | 1.69% | 0.036 |
| chey | 1.22% (9) | 0.27% | 1.17% | 0.0005 |
| qokeey | 0.95% (7) | 0.12% | 0.97% | 0.0015 |
| cheody | 0.95% (7) | 0.15% | 0.26% | 0.0065 |
| olor | 0.68% (5) | 0.03% | 0.07% | 0.001 |
| odaiin | 0.27% (2) | 0.09% | 0.18% | 0.17 |
| dy | 0.95% (7) | 2.36% | 0.58% | 0.99 (depleted) |
| am | 0.54% (4) | 1.56% | 0.06% | 0.998 (depleted) |
| dal / dar | 0.54% each | 1.27% / 1.15% | 0.60% / 0.77% | 0.97 / 0.95 (depleted) |

**Exploratory, not preregistered** (`scripts94/943_exploratory.py`). PF words differ from ordinary mid-line words too (X1 z +11.9). But the ordinary line-end effect is far larger (LF vs MID, X2 z +87.3). In the controls, X1 and X2 stay within about ±2. So the paragraph-final word is an in-between case:
- Many of the words "enriched" at paragraph end occur there at their ordinary mid-line rate: `shedy`, `chey`, `qokeey`, `chedy`, `okaiin`. They are simply rare at ordinary line ends.
- The margin forms of ordinary line ends (`am`, `dy`, `dal`, `dar`) are less common at paragraph end, but still more common there than mid-line.
- A few words are enriched at paragraph end against both line ends and mid-line: `olor` (5 of 27), `cheody` (7 of 82) and, modestly, `daiin`.

So "closer class" here mostly means that the last word of a paragraph is not an ordinary line-end word, plus a few rare words. It does not mean a formulaic closing word like the recipes' `forth` or `it`.

### Part 3: daiin as sentence/clause terminator (family F2T, deviation 1)

| Test | What | Result | p (Holm) | Gate |
|---|---|---|---|---|
| E1aT | line-start-likeness of the word after mid-line `daiin` vs 148 common word types | rank 61/148, z +0.4 | 1.0 | pass |
| E1bT | paragraph-start-likeness, same | rank 60/148, z +0.1 | 1.0 | pass |
| E1cT | line-start-likeness vs 17 `-iin` types | rank 4/17, z +0.7 | 1.0 | no positive control (n/a on the plants) |
| E1dT | the same as E1aT for `odaiin` (47 mid-line) | rank 75/148, z +0.3 | 1.0 | fails (Italian plant missed) |
| E2 | gaps between `daiin`s within a paragraph (427 gaps, mean 12.5) | CV 1.47 vs null 1.25, z +2.5 (more irregular) | 1.0 | fails (Italian plant missed) |
| E3 | `odaiin` at PF beyond LF | 2 vs 0.74 expected | 0.77 | pass |
| E3b | `daiin` at PF beyond LF | 30 vs 20.5 expected, z +2.4, p 0.017 | 0.12 | no positive control (the plant puts `PER` mid-text) |

The preregistered token-level tests point the same way: E1a z +1.7 (p 0.05), E1b z -0.0, E1c z +0.5, E1d z -0.2, none Holm-significant. E1a and E1b also fire on ordinary words in plain Latin and Italian, which is why deviation 1 replaced them. 2.8% of the gaps between `daiin`s are 0, meaning `daiin daiin` occurs directly. The words most often after a mid-line `daiin` start with `d+a` (61), `o+k` (45), `ch+e` (43), `ch+o` (31) and `o+t` (29). Those are ordinary mid-line onsets: `d+a` is also the most common line-start onset, but it makes up 5% of mid-line words.

## Deviations

1. **(PR #367, before any Voynich number)** Smoke runs on controls showed that the token-level after-target test fires on ordinary words in plain Latin and Italian, because every word has its own following-word distribution. Type-level tests (E1aT-E1dT, with the target ranked among all common word types) were added, and family F2T is used for the part-3 labels. The preregistered F2 is reported above.
2. In 942_verdict, B2 and B3 use the PC-COV plant as their positive control. The prereg designated PC-COV for B1 and B4-B6 only. The PC-COV section plant also moves hand and Currier, because both covary with section, and it was detected on both.
3. The exploratory PF/LF/MID comparison (X1-X3) was added after the Voynich numbers. It is labelled exploratory and no label rests on it.

## Limits

- `odaiin` has 58 tokens and 2 paragraph-final ones, so no test can show it marks paragraph ends unless the effect is extreme. The planted marker needed about 74 occurrences.
- E2 and E1dT failed one positive control each, so they cannot count either way. E2's Voynich direction (more irregular than random) is still the opposite of sentences.
- The D2 line-length match uses token counts, not physical ink position. A last line that ends far from the margin may still explain part of D1-D3. The exploratory rates suggest exactly that for the margin forms.
- B1/B2: section and hand effects on slot 2 are real against their nulls. Whether they go beyond the dialect differences that every gallows word shows is answered only descriptively here.
- A structural regularity is not a meaning. Nothing here says what an opener slot, or a closing word, stands for.
