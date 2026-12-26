> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Round 11: paragraph role consensus

**Verdict in one paragraph.** By the criteria written down before the runs, the hypothesis **did not pass**, so the Voynich phase **was not run**. The direction of the idea is right: with the correct sentence-structure model, role accuracy rises steadily as the context grows (Italian: sentence 0.437, paragraph 0.494, document 0.567, whole text 0.632), the posterior narrows, and repeated words gain more than words seen once. But three things stop it from passing. The fully blind version shows the same direction only inside its seed noise (Italian +0.040, 2.5 sd; Latin +0.019, 1.8 sd). The version that is given the right structure also shows a gain on word-shuffled text, which the criteria forbid. And at paragraph size the accuracy is far below what simply counting word frequency gives (Italian 0.494 against 0.625; Latin 0.371 against 0.485). No Voynich number, role or meaning is produced in this round.

## The user's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

Added during the run (verbatim): [project hypothesis, see Research Questions in the ledger]

## What was tested

Every word of a text is replaced by an opaque number, so only placement is visible. Each word must then be given one of six role slots: SELF (1st-person pronoun), OTHER (2nd/3rd-person pronoun), ENTITY (noun), ACTION (verb), MODIFIER (adjective, adverb, numeral), FUNCTION (the glue words). The rule from the idea is that **one word keeps one slot inside a context window**. The window is a sentence, a paragraph, a document, or the whole text. The question is whether a bigger window gives better roles, mostly for repeated words, and whether that disappears when the words are shuffled.

## Data (Phase 1)

Universal Dependencies treebanks, downloaded to `data11/raw/` (15 treebanks). Punctuation is removed, since Voynich has none. A fused written word (Italian `del`) stays one token and takes the role of its content part. Each treebank is split by whole documents into eval (about 40,000 tokens, the size of the Voynich running text), dev (about 20,000, for settings) and struct (the rest, for learning the structure).

**Paragraphs are mostly proxies.** Real paragraph marks are nearly absent: only English-EWT has usable ones, and Arabic-PADT's are the same size as its sentences. Everywhere else a paragraph is a run of consecutive sentences from the same source, joined until it holds at least 100 words; a document is a real chapter, charter, canto or article where the treebank marks one, otherwise a run of at least 1,000 words. The rules are in `scripts11/rolecons/segment.py`, the counts in `results11/build_log.json`.

A check on those proxies: do adjacent sentences share more rare words than random sentence pairs?

| Treebank | Order measured in its own trees | Adjacent / random word overlap | Structure information (bits per word) |
|---|---|---|---|
| Latin PROIEL (primary Latin) | SOV 39%, SVO 31% (mixed) | 18.7 | 0.089 |
| Latin ITTB | SVO 43%, SOV 38% (mixed) | 14.7 | 0.089 |
| Latin LLCT | mixed | 14.7 | 0.151 |
| Italian ISDT (primary Italian) | SVO 83% | 27.2 | 0.277 |
| Italian Old (Dante) | SVO 39%, SOV 36% | 2.2 | 0.187 |
| English EWT | SVO 95% | 21.4 | 0.167 |
| Spanish AnCora | SVO 81% | 20.0 | 0.193 |
| Hindi HDTB | SOV 56% | 19.5 | 0.334 |
| Korean Kaist | SOV 96% | 35.4 | 0.197 |
| Turkish BOUN | SOV 86% | 2.0 | 0.129 |
| Irish IDT | VSO 72% | 1.7 | 0.270 |
| Arabic PADT | SVO 54%, VSO 36% | 31.2 | 0.093 |

Turkish, Irish and Dante have weakly connected "paragraphs" (ratio near 2); their sentence order in the treebank is not reliable running text. The last column is how many bits per word the placement of the six roles carries when the roles are **known** (gold). Latin carries a third of what Italian does. That one number explains most of the Latin results below.

Korean and Japanese treebanks carry no person feature, so SELF and OTHER are empty there.

## The model (Phase 2)

The chance of a role at a position mixes two parts: the role's preference for the position in the unit (first, second, middle, second-last, last), and the influence of the roles before it, weighted by distance with a geometric decay `rho^(d-1)` and cut off at weight 0.1 as in VADUGWI. The sampler is a small Rust crate (`scripts11/kernel_rs`); it moves all occurrences of a word inside a window together.

Three ways of using it:

- **P-blind (primary).** The structure is learned without any gold labels on separate documents. Then each window of the eval text is solved as its own puzzle, with no word list shared between windows. This is the idea as stated: nothing is known about a word except where it sits inside the window. The six classes have no names, so the score is many-to-one accuracy.
- **P-own.** The same, but the structure comes from gold labels of other documents in the same language ([project hypothesis, see Research Questions in the ledger] and we guessed Italian). Slots have names, so the score is plain accuracy.
- **U-joint.** The model the brief sketched: structure and a global word list learned together on the text itself, with one-slot-per-window as a hard constraint.

**The decay rate was fitted, and it is not 0.90.** Measured on gold roles, the information one role carries about another drops by a factor of 0.16 to 0.45 per word of distance (0.61 in formulaic charter Latin). The kernel fitted by held-out likelihood chose `rho` between 0 and 0.5 in every language. Forcing 0.90 costs between 0.012 and 0.177 bits per word. Role influence in real languages is short-range.

**Machinery checks** (`results11/selftest.json`), all passed before the main runs:
- The sampler matches brute-force enumeration on a toy text (largest error 0.006).
- A letter-substitution cipher on the spellings leaves the model input identical.
- On a text generated from the model itself, accuracy rises 0.423, 0.486, 0.600, 0.656 with context (8.0 sd for paragraph over sentence), and stays flat when shuffled (0.385 to 0.392, 2.2 sd). Even when the model is exactly true, six roles from placement alone top out near 0.66.

## Criteria, written before the runs

Stored in `results11/preregistration.json` (written 2026-11-18, before any eval-document result of the final split).

- 30 seeds. Gain = mean(paragraph) minus mean(sentence). It is **present** if it exceeds 3 times the pooled seed sd.
- **Pass** needs, in Latin PROIEL **and** Italian ISDT: (i) gain present on the real text, (ii) gain not present on the text with words shuffled inside each paragraph, with the whole pipeline re-run on the shuffled text, (iii) real gain minus shuffled gain above 3 sd.
- Reported separately: accuracy at paragraph context must beat a frequency-only baseline to count as useful.
- Positive controls: the word-order template of a language's measured order must fit its blinded text best by more than 3 sd; true sentences must fit better than arbitrary line breaks by more than 3 sd.
- Voynich runs only if (i) to (iii) hold for P-blind or P-own.

## Results (Phase 3)

All numbers are mean ± sd over 30 seeds on the eval documents. Full tables for 12 languages are in `results11/tables.md`.

### Accuracy against context size, the two primary languages

| Model | Language | Text | Sentence | Paragraph | Document | Whole text | Par − sent | In sd |
|---|---|---|---|---|---|---|---|---|
| P-blind | Italian | real | 0.424±0.009 | 0.463±0.020 | 0.479±0.043 | 0.466±0.087 | +0.040 | 2.5 |
| P-blind | Italian | shuffled | 0.384±0.001 | 0.390±0.009 | 0.393±0.015 | 0.387±0.006 | +0.006 | 1.0 |
| P-blind | Latin | real | 0.332±0.011 | 0.351±0.010 | 0.365±0.012 | 0.421±0.041 | +0.019 | 1.8 |
| P-blind | Latin | shuffled | 0.295±0.001 | 0.300±0.007 | 0.300±0.007 | 0.296±0.002 | +0.005 | 1.1 |
| P-own | Italian | real | 0.437±0.002 | 0.494±0.002 | 0.567±0.009 | 0.632±0.034 | +0.057 | 30.0 |
| P-own | Italian | shuffled | 0.384±0.001 | 0.397±0.001 | 0.401±0.002 | 0.393±0.001 | +0.012 | 9.6 |
| P-own | Latin | real | 0.342±0.002 | 0.371±0.002 | 0.393±0.002 | 0.449±0.024 | +0.030 | 17.2 |
| P-own | Latin | shuffled | 0.295±0.002 | 0.315±0.001 | 0.321±0.002 | 0.315±0.004 | +0.020 | 13.1 |
| U-joint | Italian | real | 0.646±0.013 | 0.644±0.011 | 0.511±0.044 | 0.647±0.013 | −0.002 | n/a |
| U-joint | Latin | real | 0.466±0.021 | 0.462±0.026 | 0.413±0.026 | 0.483±0.016 | −0.004 | n/a |

Baselines on the same eval text:

| Language | Most common slot | Frequency only | Random by word type | Random by token |
|---|---|---|---|---|
| Italian | 0.383 | 0.625 | 0.418±0.016 | 0.383 |
| Latin | 0.295 | 0.487 | 0.339±0.014 | 0.295 |

### The pre-registered tests

| Model | Language | (i) gain on real | (ii) no gain on shuffled | (iii) real − shuffled > 3 sd | Beats frequency at paragraph | Result |
|---|---|---|---|---|---|---|
| P-blind | Latin | no (1.8 sd) | yes | no (+0.014, 1.7 sd) | no (0.351 vs 0.487) | fail |
| P-blind | Italian | no (2.5 sd) | yes | no (+0.033, 2.8 sd) | no (0.463 vs 0.625) | fail |
| P-own | Latin | yes (17 sd) | **no** (13 sd) | yes (+0.009, 5.8 sd) | no (0.371 vs 0.485) | fail |
| P-own | Italian | yes (30 sd) | **no** (9.6 sd) | yes (+0.045, 27.7 sd) | no (0.494 vs 0.625) | fail |
| U-joint | both | no | not applicable | not applicable | not applicable | fail |

**The hypothesis did not pass.** Neither regime meets (i) to (iii) in both languages.

### What did happen

1. **More context does help when the structure is right.** In P-own the accuracy climbs at every step in Italian, Latin PROIEL, Latin ITTB, Dante, Spanish and English, with seed spreads of 0.001 to 0.003 up to paragraph size. The posterior narrows as predicted: Italian entropy per word goes 1.87, 1.55, 0.40 bits from sentence to paragraph to whole text.
2. **Repeated words gain more, as predicted, in the two primary languages.** P-own, paragraph minus sentence: Latin +0.052 for words repeated in the paragraph against +0.013 for words seen once; Italian +0.060 against +0.049. In Spanish and Dante it is the other way round.
3. **Part of the gain is not about word order.** The shuffled text also gains (Latin +0.020 of the +0.030; Italian +0.012 of the +0.057). A frequent word keeps landing next to itself and next to other frequent words even after shuffling, and frequent words are mostly glue words. So a larger window partly just tells the model how common a word is. The order-specific part is what is left: about +0.045 in Italian and +0.009 in Latin. Adding an explicit repetition prior (`+rep` rows in `tables.md`) makes this plainer: Italian shuffled then gains +0.070, the same as real (+0.068).
4. **The blind version points the same way but cannot be told from noise.** Its seed spread is five to ten times larger, because each seed learns a slightly different structure. The gain is positive or zero in 11 of 12 languages and never reaches 3 sd.
5. **A paragraph is too small to beat a frequency count.** Italian needs the whole 40,000-word text and the correct structure to reach 0.632, level with frequency alone at 0.625. Latin never gets there (0.449 against 0.485).
6. **With a word list, the paragraph constraint adds nothing.** U-joint scores the same at sentence, paragraph and whole-text level (Italian 0.646, 0.644, 0.647). Once the model may remember a word across the text, forcing consistency inside a paragraph is redundant. Its document-level dip is a sampler failure, not a finding: the whole-text solution is a legal document-level state with a higher probability, and the sampler did not find it.
7. **Latin is the hard case.** Its word order is loose, so placement carries 0.089 bits per word against Italian's 0.277. Every method scores close to its baselines on Latin.

### Positive controls

**Word order.** With gold roles, the SVO, SOV and VSO templates (built from other languages) pick the right order for every clear-order language: Italian, Dante, English, Spanish pick SVO; Hindi, Korean, Turkish pick SOV; Irish picks VSO. On **blinded** text this breaks down:

| Language | Measured order | Best template on blinded text | Margin in sd | Recovered |
|---|---|---|---|---|
| Italian ISDT | SVO | SVO | 1.0 | no |
| English EWT | SVO | VSO | 0.2 | no |
| Hindi HDTB | SOV | SOV | 1.4 | no |
| Korean Kaist | SOV | SOV | 1.6 | no |
| Turkish BOUN | SOV | SOV | 4.0 | yes |
| Irish IDT | VSO | SVO | 0.7 | no |

The right template comes first in 4 of 6 but clears the 3 sd bar in 1 of 6. **This control failed.** A freely learned structure always fits better than any template. Latin, Dante and Arabic have mixed order in their own trees and were not scored. Spanish and Latin LLCT were left out of this run to fit the machine's 4-worker cap.

**Unit.** True sentences fit better than arbitrary line breaks of the same average length in all 6 languages tested, by more than 3 sd in 3 of them (Latin PROIEL 4.1, Latin ITTB 4.8, Hindi 3.8) and not in Italian (1.7), Dante (1.2) or Irish (1.0). **Partly passed.** On shuffled text the difference is zero in every language, as it should be.

**A gold-free read-out that would have been needed for Voynich does not work.** The plan was to measure, without gold labels, how often the same word gets the same slot in two different paragraphs. On the known languages this agreement rises more on shuffled text than on real text (Italian +0.44 against +0.17), because shuffled puzzles collapse to the most common slot and so agree with each other. It cannot stand in for accuracy.

### The SELF slot ([project hypothesis, see Research Questions in the ledger]) on known languages

Run with the language's own gold structure, the most favourable case (`results11/self_slot_known.json`). First-person pronouns are 0.2% to 3.3% of words in the seven languages below; Arabic-PADT has no first-person form with 5 or more uses in its eval text.

| Language | True 1st-person words (≥ 5 uses) | SELF precision / recall (best decoder) | Best rank of a true form by SELF posterior | Chance a true form outranks another word |
|---|---|---|---|---|
| Latin PROIEL | nobis, me, ego, nos, mihi, nostris, nostros | 0 / 0 | 81 of 1,122 | 0.17 to 0.50 |
| Latin ITTB | me, ego, nos, nobis, mihi | 0 / 0 | 7 of 1,122 | 0.41 to 0.50 |
| Italian ISDT | io, me, mi, noi | 0 / 0 | 11 of 1,205 | 0.50 to 0.86 |
| Italian Old | mi, io, ci, noi and 5 more | 0.01 / 0.01 | 16 of 959 | 0.21 to 0.50 |
| English EWT | i, me, my, us, our, we and 2 more | 0.13 / 0.18 | 21 of 1,228 | 0.50 to 0.56 |
| Hindi HDTB | 5 forms | 0 / 0 | 3 of 1,269 | 0.50 to 0.75 |
| Irish IDT | mé, mise, muid, sinn | 0 / 0 | 39 of 1,046 | 0.50 to 0.75 |

Ranges cover the three decoders (paragraph puzzles, whole-text puzzle, whole text with a word list). The whole-text puzzle gives every word a SELF posterior of zero, which is where the 0.50 values come from. **The model does not find the word for "I".** It almost never chooses SELF, because the slot is rare and its placement is not distinctive enough among six coarse roles. In Latin PROIEL the true forms rank below chance in two of three decoders. The Voynich half of this request (top SELF, OTHER and statement-initial ACTION candidates) was not run: the gate is closed, and this table shows such a list would not be evidence.

## Phase 4: Voynich

**Not run.** The gate written before the runs required (i) to (iii) in Latin and Italian for P-blind or P-own, and neither met it. No `results11/voynich_role_posteriors.json` exists. `scripts11/08_voynich.py` is written, has never been executed, and refuses to start while `results11/verdict.json` says the gate is closed.

Three further reasons a Voynich run would not have been interpretable even with the gate open: the word-order control failed on blinded known languages, the gold-free agreement measure is inflated by shuffling, and the SELF slot is not recoverable on languages where the answer is known.

## Limitations

- **Paragraphs are proxies** of about 100 words in 11 of 12 eval treebanks. Real authored paragraphs might hold topic better. English, the one treebank with real paragraphs (median 19 words), behaved like the rest.
- **The primary rule (ii) is strict.** P-own's order-specific gain is real by rule (iii) (27.7 sd in Italian, 5.8 in Latin). It fails because the shuffled text gains too. A reader who thinks rule (iii) alone is the fair test would call P-own a pass on direction; it would still be below the frequency baseline.
- **The decay kernel shares one transition table across all distances.** A kernel with a separate table for distant words was not built. The model-free measurement (role information by distance) does not depend on that choice and also shows fast decay.
- **Six coarse roles only.** Finer part-of-speech and subject/object labels were stored but not analysed.
- **The lexicon setting sits on the edge of its grid** (0.01 of {0.01, 0.1}) in every language and the grid was not extended.
- **The sampler does not mix well** at document and whole-text size: seed spreads there reach 0.03 to 0.14, and U-joint at document size did not converge.
- **Disclosure of what was seen early.** Single-seed smoke tests touched the first eval split of Italian ISDT before the criteria were written; the split was then re-drawn with a new seed. Those tests are why P, not U, became the primary analysis. A 2-seed timing pilot on the final split ran after the criteria were written; its output was deleted unread. After the criteria file was written, `runner.py` and the language lists of three secondary scripts were edited to meet a 4-worker cap, so their hashes differ from the ones recorded. The main ladder ran unchanged.
- **Reduced coverage under the cap:** U-joint ran on the two primary languages only; the order fit on 10 languages; the unit fit on 6. All kept 30 seeds.
- In `tables.md` the "recovered" column on shuffled rows and on Arabic is not meaningful and should be ignored.

## Next steps

1. **Use frequency and placement together, at whole-text size.** The only setting that matched the frequency baseline was the whole text with the right structure. The useful question is whether placement adds anything on top of frequency, not whether it beats it.
2. **Finer placement evidence than six roles.** Word-to-word neighbour statistics (which exact words a word sits next to) carry far more than role-to-role statistics; the 0.09 to 0.33 bits measured here is the ceiling for this design.
3. **A cross-language structure test with a shuffle-proof score** before any Voynich use: the word-order control must pass on blinded Italian, Hindi and Irish first.
4. **Real paragraphs.** Re-run P-own on a corpus with authored paragraphs (for example the round-10 Bede and Decameron texts, once tagged) to see whether the proxy cost the effect.
5. **For "I" specifically:** test first-person as a property of verb endings as well as pronouns. Latin and Italian drop the pronoun, so "I" lives mostly in the verb, and a word-level slot cannot see it.

## Files

| Path | Content |
|---|---|
| `scripts11/rolecons/` | The package: reader, slots, segmentation, blinding, structure model, kernel wrapper, metrics, baselines |
| `scripts11/kernel_rs/` | Rust sampler |
| `scripts11/00_selftest.py` to `10_self_slot.py` | Run order: 01 build, 02 gold facts, 03 tuning, 04 criteria, 00 self-test, 05 ladder, 06 order fit, 07 unit fit, 05b joint, 10 SELF, 09 summary |
| `results11/preregistration.json`, `hyper.json` | Criteria and frozen settings |
| `results11/verdict.json` | The rules applied mechanically |
| `results11/ladder_summary.json`, `ladder_raw.json`, `joint_summary.json` | Accuracy, V-measure and entropy by context, all languages |
| `results11/order_fit_summary.json`, `unit_fit_summary.json` | Positive controls |
| `results11/gold_structure.json`, `build_log.json`, `tuning.json`, `selftest.json` | Gold facts, data build, settings search, machinery checks |
| `results11/self_slot_known.json` | SELF recovery on known languages |
| `results11/tables.md` | Every table in full |

`README.md` was not edited (existing files were left alone); it still needs a round-11 entry.
