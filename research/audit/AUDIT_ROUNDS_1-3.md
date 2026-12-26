> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Independent audit of rounds 1-3 (2026-11-18)

Verbatim final report of an independent Fable auditor. The scripts it used are in `audit/audit13/`. Paths it mentions under a session scratchpad were moved into this folder.

---

**Audit of rounds 1–3.** The main conclusions mostly survive my re-tests, but several of the reported numbers that carry them are invalid. Nothing in the repo was modified; scratch code and outputs are in `<tmp>`.

## Round 1: unreliable as evidence; conclusion survives a clean re-test, but only narrowly scoped

**CONFIRMED**
1. **The "Latin" model is about 61% English.** `data/caesar.txt` is the McDevitte English translation (header says "Language: English"; `the/and/of` are 15% of tokens). `scripts/03b_solver.py:41` trains on Caesar (734,585 letters) plus Bede (459,627).
2. **The control and both references are in-sample.**
   - The control ciphertext is Bede (`03b_solver.py:107-118`), which is in the training set.
   - "Real Latin −1.766" is English Caesar scored on itself (`:175`); −2.07 is Bede scored on itself.
   - With a Caesar-only model, the same solver recovers 0–2 of 24 key letters on Bede across 8 seeds and scores −3.21, the same as Voynich's −3.23 to −3.25.
   - So the "24/24, the test works" control passed because the model had memorised the plaintext.
3. **A clean re-test still rejects Latin and Italian.** I trained on text disjoint from the control and reran:

   | Model | Unseen real text | Key recovery | Voynich | Glyph-shuffled Voynich |
   |---|---|---|---|---|
   | Bede only | −2.03 | 21/23 | −3.15 | −3.19 |
   | Dante only | −2.06 | 19/19 | −3.08 to −3.22 | −3.11 |

   Voynich fits no better than unigram noise, so the rejection holds.
4. **The test cannot see beyond the exact language in the model.** Dante enciphered and solved against the clean Latin model scores −3.14, the same as Voynich. What is rejected is "simple substitution of Bede-like Latin or Dante-like Italian, under this glyph tokenization", not other languages.
5. **The Italian control is corrupted in every round.** Cleaning deletes `z` and accented vowels instead of mapping them (`scripts/02_baseline_stats.py:39-40`, `scripts2/10_build_corpora2.py:137-138`): mezzo→`meo`, più→`pi`, and `è` disappears. That hits 7.9% of tokens, and Gutenberg boilerplate is left in.
6. **The word-length argument is Latin-only.** "Word length alone kills every cipher-of-Latin variant" rests on Bede (6.1). Dante as cleaned averages 3.86, shorter than Voynich's 4.29. The layer battery (`04_layer_tests.py:29-36`) uses Bede only, with one parameter set per cipher (columnar width 13, Vigenère key "lupus").
7. **The near-duplicate "signature" is mostly vocabulary.** Within-page shuffles of Voynich give 3.39% ± 0.14 over 8 seeds, against 4.57% in order. The report compares only to encrypted Latin at 0.2%.

**Overclaims:** "any depth" and "no letter-level cipher" go beyond what was run. Nulls, homophones, abbreviation and space manipulation were never tested. The project owner's words are not quoted in REPORT.md, so fidelity to his idea cannot be checked.

## Round 2: partly flawed

**CONFIRMED**
1. **The function-word validation is empty.** Log-frequency alone gives AUC 0.9986 (Latin) and 0.9945 (Italian), at or above the 8-feature score (0.9975, 0.9923). The centroid is also built from the same eight words it is scored on (`11_behavioral.py:223-237, 261-263`). "the project owner's premise confirmed" is a frequency ranking.
2. **Cluster stability measures line position, not word order.**
   - It was one split and one k-means seed. Over 8 seeds Voynich is 0.186 ± 0.016 (the reported 0.151 is the minimum) and Latin 0.156 ± 0.019.
   - Fresh shuffles range 0.074–0.146, so one shuffle matches the reported Voynich value.
   - With the three line/paragraph-position features removed, Voynich scores 0.100 against 0.100–0.111 for its shuffles.
   - Latin and Italian also fall to their own shuffle level, so the metric cannot detect word order even in real language.
3. **"Statistically on top of the shuffle" is a saturation artifact.** The median neighbor diversity sits at its 1.0 ceiling. The repeated word-bigram share is 0.223 for Voynich against 0.180 ± 0.001 for its shuffles.

   | Corpus | Lift over own shuffle |
   |---|---|
   | Voynich | 1.24× |
   | Italian | 1.43× |
   | Latin | 2.45× |

   Voynich's word order is weak but clearly non-random. No shuffled Latin or Italian baseline was ever built.

**VADUGWI bank substitution:** the bank is eight features Carl chose, five of them blind to word order. The project owner's actual design and weights were never tested, and his words are not quoted, so the round says nothing about his bank.

## Round 3: column test solid; direction claims unreliable

The column operationalization is fair: he referred to sentences, the test used transcription lines, and columns are by word index rather than physical position. Row order beats column order on every metric, and Dante shows the test has power.

**CONFIRMED**
1. **Bigram entropy cannot tell direction.** True reversal of the glyph stream leaves it unchanged: 2.6225 against 2.6224 for Voynich, and identical for Dante and Bede. REV-ALL reverses words only (`21_rev_streams.py` `stream_rev_all`). Its +0.062 rise matches plain word-order shuffling (+0.068), so it reflects lost word-boundary coupling. What survives is that glyph order within words is consistent with word order along the line. "Glyphs run forward" and "does not read backwards" are unsupported.
2. **The Timm inference is backwards.** I held column membership fixed and permuted rows:

   | Ordering | One-edit adjacent pairs |
   |---|---|
   | Row order | 4.57% |
   | Column order | 4.29% |
   | Columns kept, rows permuted | 3.85% ± 0.09 |
   | Page shuffle | 3.39% ± 0.14 |

   Vertical neighbours are enriched about 5 sd beyond the vocabulary effect. That is what copying from the lines above predicts. The report's fake, a known sequential copier, shows the same "flatness", so flatness cannot count against copying.
3. **Minor:** column-read Voynich is not "indistinguishable from shuffle" (repeated bigrams 0.193 against 0.180 ± 0.001).

## Re-tests that would close the gaps

- Replace Caesar with real Latin and fix the Dante cleaning, then rebuild `corpora2.json` and re-derive every Italian number.
- Rerun the solver with disjoint training and control text, at least 5 seeds, a noise floor, and more languages (German, Occitan, Hebrew, Greek); also many-to-one and verbose mappings and alternative glyph carvings.
- Run the layer battery on Italian as well as Latin.
- Report order metrics as lift over at least 20 own-shuffles for every corpus, and drop the ceiling-bound median.
- Test the project owner's actual bank, with his verbatim spec, against a frequency-only baseline.
- Test direction with an asymmetric statistic (prefix versus suffix branching), validated on reversed Dante.
- Test line-above copying directly: one-edit rate by vertical offset against the column-preserving null.

## Beyond rounds 1–3

- Rounds 4–9 inherit the English "Latin" bulk wherever Caesar is used, the corrupted Dante, and the crude generator. That generator (uniform top-15 glyph edits, 40-word window, H2 3.89) is not Timm's.
- The README's "copy-and-mutate is cut against by rounds 3, 4, 7" is wrong for round 3, and "reads forward" should be withdrawn.
- Round 6's "0.972 is unreachable" leans on the same saturated metric.
