> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 91: is the paragraph opener a key for the paragraph that follows?

Preregistered: `scripts91/PREREG91_OPENER_KEY.md` (PR #356) and the part-7 addendum with deviation 1 `scripts91/PREREG91b_DOUBLES.md` (PR #357), both merged before any round-91 Voynich number. Refs #99, #74. Code `scripts91/`, numbers `results91/` (`tables.md`, `verdict.json`, one JSON per corpus).

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Verdict

**No key-like link between the opener and its paragraph, by any of the three mechanisms tested (alphabet, null deletion or insertion, reading order), and the opener does not predict which word is doubled.** All positive controls passed and the heading control was classified as heading, so the battery could see each mechanism.

- **Preregistered label: "PER-PARAGRAPH ENCODING, NOT LINKED TO THE OPENER".** This comes from one test, T3b: Voynich paragraphs differ in their glyph distributions more than tokens shuffled within the page (ratio 1.19, z +17.6), beyond plain Latin (1.02) and Italian (1.03). **The label overstates what this shows.** The Timm-style generated text, which has no encoding at all and only copies words locally, gives the same ratio (1.22, z +43.9). So T3b shows paragraph-level glyph drift of the kind that local copying produces. It does not show a per-paragraph alphabet. The vocabulary-isolation test (ISO), which caught the large-key-space cipher at ratio 0.70-0.89, gives Voynich 1.00 (not Holm-significant, and inside the plain-language range).
- **Two opener tests are Holm-significant on Voynich but cannot count.** Both are flagged biased because the Timm generator fires on them too:
  - T1c: opener glyph similarity tracks body glyph similarity, z +3.0.
  - T5a: the opener's glyphs are enriched in its own body, z +7.8, robust within bifolium and within page.

  The keyed controls show what a real null-insertion key looks like: T5a and T5b fire together (z +31 to +49). On Voynich T5b goes the wrong way (z -1.6). Deleting the opener's glyphs does not make a paragraph more like its neighbours. What is left matches openers that share glyphs with nearby words (local copying, or ordinary local vocabulary). It does not match a key that names nulls.
- **Reading order (part 6):** the best per-paragraph order does not depend on the opener (T6 z -1.8). The transposition control was caught at z +108 and +186.
- **Heading test (part 4):** Voynich openers do not echo their own paragraph (T4 z +1.4). Ordinary running words in plain Latin do echo (z +3.8, word burstiness), and so does the title control (z +104). Openers behave like set-apart words: only 39% of opener types occur anywhere in the bodies, against 80-88% for the control texts' openers and 89% for Voynich mid-body words. That matches round 29 and the descriptive count that prompted this round.
- **Doubled words (part 7):** the opener does not predict which word is doubled (T7a z +1.8, p 0.038, not Holm-significant; T7b 2 exact matches, z -0.8). The planted control was caught at z +72 to +120.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

## Design (short; full detail in the preregs)

- 664 analysed paragraphs of `voynich_running` 10b (first token `pi`, at least 21 tokens). The opener is the first token and the body is the rest.
- Every control is laid on the same Voynich skeleton (`sim37.lay`), so all corpora share paragraphs, pages, bifolia, section, hand and Currier labels.
- Openers are permuted among paragraphs within stratum S (section x Currier x hand x page-first paragraph; N1, primary), within bifolium (N2) and within page (N3), with 1999 permutations each. T3b and ISO use a within-page body-token shuffle (1999 seeds, deviation 1).
- Holm over 12 tests. Part 7 is a separate family of 2.

## Controls first

| Control | Designated test(s) | Latin | Italian | Pass |
|---|---|---|---|---|
| K-SUB-S (6 alphabets chosen by the indicator) | T1a, T3a | z +4228, +297 | z +1470, +302 | yes |
| K-SUB-L (alphabet per key word) | T3b, ISO | z +187, -60 | z +106, -56 | yes |
| K-ALB-S (Alberti shift by indicator) | T1a | z +252 | z +191 | yes |
| K-NUL (key lists the nulls) | T5a, T5b | z +42, +49 | z +31, +30 | yes |
| K-TRN-S (order chosen by indicator) | T6 | z +108 | z +186 | yes |
| ECHO (title from own body) | T4 | z +104 | z +105 | yes |
| HEAD (unique name, body untouched) | must look like a heading | no opener test, no range hit, T4 not positive | same | yes |
| K-SUB-S25 (sensitivity, 25% keyed) | (not a gate) | T1a z +114, T3a +78 | T1a +145, T3a +129 | detected |

Negatives:

| Corpus | Holm-significant | Note |
|---|---|---|
| plain Latin | ISO, T4 | ISO z -4.6 (topic), ratio 0.998; T4 = running-word burstiness |
| plain Italian | ISO | ratio 0.999 |
| substitution Latin | ISO, T4 | as plain Latin |
| Timm generator | T1a, T1b, T1c, T2a, T3a, T3b, ISO, T4, T5a | local copying makes opener and body depend on each other |
| shuffled Voynich (within page) | T5a | page-level glyph sharing under N1 |
| shuffled openers | T3b | T3b ignores openers, so this is Voynich's own T3b |

Under the prereg rule, the tests that fire on a negative are biased and cannot support H-key: T1a, T1b, T1c, T2a, T3a, T5a (and T4 as an echo test). The unbiased opener tests are T2b, T5b and T6. T2b turned out uninformative: keys unique per paragraph never share an exact opener, so K-SUB-S cannot test it.

Two cautions found by the controls:

- The ECHO control also fires T1a, T1b and T5a. Any lexical tie between the opener and its body (the opener being a body-like word) triggers these tests. They are not specific to keys.
- In the 25%-keyed Italian control T6 fires (z +4.1). Paragraphs written in an unseen alphabet get flat bigram scores, so they keep the written order. T6 can therefore also respond to a substitution key. It did not fire on Voynich.

## Voynich

| test | obs | N1 mean | N1 sd | z N1 | p N1 | p Holm | p N2 | p N3 | counted |
|---|---|---|---|---|---|---|---|---|---|
| T1a | 1.76 | 1.48 | 0.158 | +1.76 | 0.047 | 0.33 | 0.16 | 0.20 | no |
| T1b | 1.82 | 1.57 | 0.151 | +1.70 | 0.050 | 0.33 | 0.61 | 0.65 | no |
| T1c | 0.0535 | 0.0100 | 0.0144 | +3.01 | 0.0025 | 0.025 | 0.0035 | 0.018 | no (biased: Timm) |
| T2a | 0.0098 | 0.0051 | 0.0027 | +1.77 | 0.042 | 0.33 | 0.097 | 0.063 | no |
| T2b | 0.0016 | 0.0073 | 0.0056 | -1.01 | 0.85 | 1 | 0.69 | 0.77 | no (uninformative) |
| T3a | 0.0030 | 0.0026 | 0.0005 | +0.67 | 0.24 | 0.98 | 0.56 | 0.82 | no |
| T3b (token null) | 0.0339 | 0.0286 | 0.0003 | +17.6 | 0.0005 | 0.006 | | | yes (range rule), but Timm 1.22 |
| ISO (token null) | 0.868 | 0.868 | 0.0001 | -2.82 | 0.006 | 0.054 | | | no |
| T4 | 66 | 58.0 | 5.59 | +1.43 | 0.15 | 0.75 | 0.73 | 1 | no echo |
| T5a | -0.047 | -0.162 | 0.015 | +7.78 | 0.0005 | 0.006 | 0.0005 | 0.003 | no (biased: Timm, shuffled Voynich) |
| T5b | -0.0025 | -0.0024 | 0.0001 | -1.64 | 0.95 | 1 | 0.86 | 0.31 | no |
| T6 | 0.098 | 0.127 | 0.016 | -1.81 | 0.98 | 1 | 0.98 | 0.99 | no |

- **Opener classes:** p 188, pch 118, t 102, k 76, tch 52, qo 21, f 20, o 16, other 71.
- **Best reading orders:** written order 149 (22%), lines reversed 175, right-to-left 49, others 7-45 each.
  - The written order wins less often than in the language texts (58-74%) and more often than in within-page shuffled Voynich (4%) and Timm (10%).
  - "Lines reversed" winning 175 times is not linked to the opener (T6). It is not interpreted here: the bigram model is trained on Voynich itself, and line-edge words have strong positional forms (round 88).

### Part 7: doubled words

| corpus | scored paragraphs | T7a z | T7b (obs, z) | Holm |
|---|---|---|---|---|
| PC-DBL Latin / Italian | 664 | +71.9 / +71.6 | 664, +120 / 664, +114 | both |
| PC-DBL50 Latin / Italian | 664 | +40.4 / +40.2 | 333, +97 / 333, +80 | both |
| Timm | 233 | +5.9 | 16, +13.5 | both (biased) |
| shuffled Voynich / shuffled openers | 150 / 207 | -0.7 / -0.0 | 6, -0.3 / 0, -2.0 | none |
| plain Latin, Italian, substitution Latin | 2, 12, 2 | n/a (too few doubles) | | |
| **Voynich** | 207 | **+1.82 (p 0.038)** | **2, -0.80** | **none** (N3 p 0.29, 0.88) |

Descriptive, for the two related questions in [project hypothesis, see Research Questions in the ledger] (no test):

- **Doubles follow each hand's common words:**
  - Hand 1 (10,583 tokens): 92 doubles, top chol 23, daiin 7, chor 6.
  - Hand 2 (10,846): 97 doubles, top qokedy 12, qokeedy 8, shedy 7.
  - Hand 3 (11,762): 83 doubles, top qokeedy 10, qokeey 10, ar 5.
- **daiin daiin:** 11 in the running text, 7 of them in hand 1, which also holds 489 of the 816 daiin tokens (60%). The doubles follow where daiin is common. Nothing marks them as one scribe's signature.
- **Shared vocabulary:** of the 490 word types with at least 10 tokens, 72% occur in all three large hands (1, 2, 3). The preregistered comparison (hand labels permuted among pages, 30 seeds: mean 0.44) is not usable. Under that permutation the number of hands passing the 1,000-token cut changes, so the null asks a different question. The 72% is a plain count only.

## Deviations

1. (2026-11-21, before any Voynich number; recorded in `PREREG91b_DOUBLES.md`.) Token null raised from 200 to 1999 seeds. With 200, T3b and ISO could not reach the first Holm threshold: K-SUB-L had T3b z +194 and was not significant. All controls were rerun.
2. Applying the "informative" rule: the prereg names a designated positive control for T1a, T3a, T3b, ISO, T4, T5a, T5b and T6 but not for T1b, T1c, T2a and T2b. Those four were counted as informative if K-SUB-S detected them in both languages. T1b, T1c and T2a passed this. T2b did not and is uninformative.
3. Part-7 controls and the main controls ran at the same time (four processes for a few minutes, one over the three-process limit). No effect on results.

## What this does and does not show

- It shows that, in the visible opener's first glyph, glyph content or length, nothing sets the paragraph's alphabet, nulls, reading order or doubled word in a way the matching keyed controls show.
- It does not exclude keys that have no visible trace in the opener (a key held elsewhere, or hashed from the whole word with no small key space). Only T3b and ISO reach those. T3b's positive is matched by the copying generator, and ISO is plain-language-like.
- The tests that do fire on Voynich (T1c, T5a, T3b) also fire on the Timm generator. They describe local glyph and vocabulary sharing between an opener and nearby text. That fits a copying or local-drift process and does not separate it from ordinary local topic.
- **Limits:**
  - One transcription (ZL, corpus 10b).
  - Control paragraphs are cuts of running text.
  - Per-paragraph reading-order scores rest on a bigram model trained on the same corpus.
  - Paragraph-level "language-likeness" after deletion was not scored (stated in the prereg).

## Relation to earlier rounds

- **Round 14 test 5** (`paragraph-initial-key-indicator`): no first-word-to-body link. This round confirms it on corpus 10b with stronger controls and adds deletion/insertion, reading order and doubles.
- **Round 29:** openers are not section markers or titles. This round agrees: no echo, and openers are set apart.
- **#99 (gallows as operator):** the gallows class of the opener does not set the body's glyph profile (T1a z +1.8, T3a +0.7). Whether it acts on nearby words (decay) remains #99's own question.
