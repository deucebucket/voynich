> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 52: are some glyphs or short words punctuation or tone-tag marks?

Preregistration: `scripts52/PREREG52_PUNCTUATION.md` (PR #242), amendment A1 (PR #243, specificity rule) and amendment A2 (PR #244, fix to the S2 estimator). All three were merged before the gate run. Refs #81, #161. Code: `scripts52/common52.py`, `521_controls.py` (positive controls and gate), `522_score.py` (Voynich and negatives; it refuses to run while the gate is failed). Outputs: `results52/pc_runs.jsonl` (180 control runs, every item with S1-S4, rank, relocation-null z and Holm p), `results52/pc_gate.json`, `results52/run_log.txt`.

## Verdict

**The positive control failed, so no Voynich number was computed.** The preregistered rule requires all four gate conditions to pass. Two of the four passed (Bede standalone, Dante attached) and two failed:

- **Dante standalone:** sensitivity 0.77, below the required 0.90. Specificity also failed: the real words `e` and `che` were in the top 3 in 30 of 30 seeds.
- **Bede attached:** sensitivity 1.00, but specificity failed at the boundary. The real letter `t` was in the top 3 in 27 of 30 seeds (0.90; the rule requires < 0.90).

By the round-25 rule carried into this prereg, the round reports only the failed control. **No Voynich item is reported as punctuation-like, and none is ruled out.** The Timm fake, the shuffled Voynich and the depunctuated controls were not scored either.

The control runs show what the four signatures can and cannot do in known languages:

1. **The method finds sentence-final periods, not punctuation in general.** The period ranked first or second in almost every condition. Comma, semicolon and colon mostly ranked in the middle of the real letters and words. The one exception is Dante attached, where the comma ranked first.
2. **Real letters and words look punctuation-like too.** These are sentence-edge words (Bede `cum`, Dante `che` and `e`, psalms `in`) and some word-final letters (Bede `t`, psalms `a` and `l`). The certification rule (top 3 plus at least two Holm-significant relocation signatures) certified real items 171 times across the 180 runs. So it is not specific, even before a Voynich text.

## The project owner's words (verbatim, from #81)

> [project hypothesis, see Research Questions in the ledger]

## What was run

- **Lesson taken from round 25:** no language pool. All four signatures come from the text alone.
- **Items:** two families, each ranked separately. The word family is every word type with at least 100 tokens. The glyph family is every unit with at least 100 occurrences.
- **Signatures:**
  - **S1 boundary:** log2 enrichment at line-end and paragraph-end junctions.
  - **S2 interruption:** permutation-corrected word-pair MI (bits) across the item's junctions, compared with ordinary adjacent pairs. Per A2: 20 types plus OTHER, scored as a difference.
  - **S3 restoration:** for the glyph family, how many stripped carrier words are attested types (absorption) above a same-position deletion baseline. For the word family, the fraction of line-level word-structure differences removed when the item is deleted (word length, length distribution, type/token, within-line repeats, h2).
  - **S4 rhythm:** 1 − CV(gaps) / sqrt(1 − p).
- **Combined score:** the mean rank percentile of the four signatures.
- **Positive controls:** Bede and Dante (the gate) and Clementine psalms (supplementary), rebuilt from the raw downloads with `. , ; : ? !` kept. 30 page-block bootstrap seeds, each 35,070 words, wrapped to the Voynich line widths. Two encodings:
  - **standalone:** each mark is its own one-unit token;
  - **attached:** each mark is a pseudo-letter at the end of the previous word.
- **Relocation null:** 30 seeds, with the item's junctions redrawn at random within each page. Holm over items × {S1, S2, S4}.
- **Compute:** CPU only, 4 workers, 180 runs, about 63 minutes.

## Positive control (the gate)

| Condition | Gate | Sensitivity (best mark in top 3) | k_P | Worst real item, share of seeds in top k_P | Pass |
|---|---|---|---|---|---|
| Bede standalone | yes | 0.93 | 3 | `cum` 0.77 | **pass** |
| Bede attached | yes | 1.00 | 3 | `t` 0.90 | **fail** (specificity) |
| Dante standalone | yes | 0.77 | 3 | `e` 1.00 | **fail** (both) |
| Dante attached | yes | 1.00 | 3 | `t` 0.20 | **pass** |
| Psalms standalone | supplementary | 0.90 | 3 | `in` 1.00 | fail (specificity) |
| Psalms attached | supplementary | 1.00 | 3 | `a` 0.93 | fail (specificity) |

k_P is the median number of marks with at least 100 occurrences, capped at 3 (A1). Each condition had 4 to 5 such marks.

### Rank of each mark (median over 30 seeds) and certification count

| Condition | `.` | `,` | `;` | `:` | `?` | `!` |
|---|---|---|---|---|---|---|
| Bede standalone (32 items) | 2 (28 cert.) | 16 | 19 | 25 | - | - |
| Bede attached (25) | 1 (30) | 9 | 17.5 | 13 | - | - |
| Dante standalone (44) | 3.5 (15) | 4.5 (7) | 6 | 14 | 30 | 35 |
| Dante attached (25) | 2 (30) | 1 (30) | 3 (13) | 11.5 | 14 | 15 |
| Psalms standalone (49) | 3 (27) | 37 | 27 | 25 | 39.5 | - |
| Psalms attached (27) | 1 (30) | 14 | 15 | 16 | 22 | - |

### Recovery by single signature (best mark in the top 3 by that signature alone)

| Condition | S1 | S2 | S3 | S4 |
|---|---|---|---|---|
| Bede standalone | 1.00 | 0.90 | 0.00 | 1.00 |
| Bede attached | 1.00 | 0.00 | 1.00 | 1.00 |
| Dante standalone | 1.00 | 1.00 | 0.00 | 1.00 |
| Dante attached | 1.00 | 0.00 | 1.00 | 1.00 |
| Psalms standalone | 1.00 | 1.00 | 0.00 | 1.00 |
| Psalms attached | 1.00 | 0.00 | 1.00 | 1.00 |

Median signature values of the period:

| Condition | S1 | S2 | S3 | S4 |
|---|---|---|---|---|
| Bede standalone | 3.28 | 0.124 | −0.70 | 0.38 |
| Dante standalone | 3.65 | 0.097 | −0.56 | 0.46 |
| Bede attached | 3.03 | −0.008 | 0.17 | 0.40 |

The comma has negative S1 in Bede (−2.24 standalone, −2.50 attached): it avoids paragraph ends.

Patterns in these tables:
- **S1 and S4 recover the period everywhere.** They work through paragraph ends and the regular length of sentences.
- **S2 works only for standalone marks.** With attached marks, the carrier word keeps its dependence on the next word.
- **S3 works only for attached marks.** Stripping the mark gives back an attested word. For standalone marks, the line-restoration statistic does not separate punctuation from words.

So no single signature carries the recovery in both encodings. The combined score is pulled by whichever signature is uninformative for the encoding at hand.

### Real items that compete with the marks

Items most often in the top 3, out of 30 seeds:

| Condition | Items (seeds in top 3) |
|---|---|
| Bede standalone | `cum` 23, `in` 16, `ad` 5 |
| Bede attached | `t` 27, `r` 20, `s` 9 |
| Dante standalone | `e` 30, `che` 30 |
| Dante attached | `t` 6, `n` 5 |
| Psalms standalone | `in` 30, `cum` 10, `sicut` 9 |
| Psalms attached | `a` 28, `l` 25 |

Real items that met the certification rule:

| Condition | Items (runs certified) |
|---|---|
| Bede attached | `t` 27, `r` 20, `s` 9, `u` 1 |
| Dante standalone | `che` 9, `e` 4 |
| Dante attached | `t` 6, `n` 5 |
| Psalms standalone | `in` 30 |
| Psalms attached | `a` 28, `l` 25, `i` 6, `m` 1 |

These are clause-edge words and inflectional endings (Latin verb -t, -nt). They share the boundary and rhythm behaviour of the period. That is the sentence-boundary limit stated in the prereg, and it turns out larger than the depunctuated controls were meant to measure.

## Not run after the gate

The Voynich ranking, the named items (standalone s, y, r, l, o; daiin; G-final), the Timm fake, the within-page shuffled Voynich, and Bede and Dante without punctuation. `522_score.py` is committed and stops on `gate_pass = false`.

## Candidates

None reported, none ruled out.

## Limits

- The gate shows that these four signatures find the **sentence-final period** of two languages. They do not find punctuation in general, and they also pick up words and endings that sit at sentence edges. On a Voynich run, a top-ranked glyph would therefore not separate "a period-like mark" from "a word that tends to end clauses". Round 47's line-final m/g class is exactly such a case.
- Controls were laid out on Voynich line widths, so their S1 rests on paragraph ends only. Voynich has real line ends (round 47), which would inflate S1 for reasons unrelated to punctuation.
- The psalm punctuation is from the 1592 edition. No scribal punctus / virgula transcription was available.
- A private tag system that does not mark clause boundaries (the project owner's /s idea) is not what these signatures look for. A failed gate says nothing about it either way.

## Lesson for a rerun

- **Signature by encoding:** a mark that is its own token must be judged by S2 (interruption). A mark joined to a word must be judged by S3 (absorption). Both are judged by S1 and S4. A rerun should score each encoding with its own informative signatures instead of averaging all four.
- **Specificity needs a positive contrast:** the punctuation-like behaviour of sentence-edge words has to be modelled. One option is to compare each item with the sentence-edge words of the same text. Another is to require the item to be absorbed (S3) and interrupting (S2) at once.
- **Both changes must be preregistered** and tested on fresh control seeds before any Voynich run.

## Deviations (2026-11-21)

1. **A1 (before any measurement):** the specificity rule now counts the top k_P slots, in the family where the marks are ranked.
2. **A2 (before the gate run, after a disclosed debugging run on Bede seed 0):** the S2 estimator was changed to a 21-class vocabulary and a difference in bits. The 101-class plug-in MI was dominated by bias.
3. **S3 for the glyph family:** the A_0 baseline samples at most 20 random tokens per carrier type, weighted back to the type's count. This is for compute and is not in the prereg wording.
4. **Bede paragraph text:** rebuilt with the round-10 `latin_plain` cleaning and verse-run removal. The round-10 formula-sentence drops (salutations, dating clauses) were not applied to the punctuated text.
5. **Certification Holm family in the controls:** Holm was run per run over all items × {S1, S2, S4}, as preregistered for Voynich. The prereg mentioned computing nulls only for top-3 and punctuation items; nulls were in fact computed for every item.
