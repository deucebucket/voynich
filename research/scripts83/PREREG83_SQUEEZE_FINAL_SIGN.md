> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 83 preregistration: many-to-one squeeze with a partial final sign and a word-length-matched, line-bounded source (issues #330, #155)

Written 2026-11-21 and merged before any round-83 number is computed. Source: review 2 proposal 7 (issue #330; `review/REVIEW_69_79.md` section 5; `review/parts69/PART_B_text_encodings_49_74_75_76_77.md` sections 5 and 8, test T2; check script `review/checks69/B/check76.py`). Follows round 76 (`scripts76/REPORT76_T9_SQUEEZE.md`). Registry entry `hypotheses/registry/many-to-one-t9-squeeze.yaml`. Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. A partition and a final-sign rate are statistical settings, not a key to a reading. Results are numbers against controls.

## The owner's hypothesis (verbatim)

the project owner (issue #155 comment): [project hypothesis, see Research Questions in the ledger]

the project owner (relayed in the round-76 brief): [project hypothesis, see Research Questions in the ledger]

Read here as: (1) each glyph stands for several letters, as on a phone keypad; (2) the ambiguity is resolved by an ending sign. Round 76 tested the ending sign only at rates 0% and 100%. This round tests a partial rate p: the ending sign is written in a fraction p of words.

## Why (what round 76 could not read)

1. **The positive control failed.** The number of keys K was not identifiable (FIT J flat for K 8-14). Caesar and Bede differ in word length and type/token by more than a squeeze can change. A squeeze never changes word length.
2. **F1 was 0 or 1 by construction** in the tested variants. The review check (`check76.py`, the published Italian 7-key partition) gives F1 0.670 / 0.825 / 0.888 at final-sign rates 0.50 / 0.70 / 0.80. Voynich is 0.855.
3. **Word length was a source filter, not a test.** Bede (6.01) and Dante (3.99) do not have Voynich's 4.24 units per word.
4. **Every source was running prose on the Voynich skeleton,** so it carried over line breaks (round 70; review note C1). The source here is line-bounded.

New constraints since round 76, which this round adds as metrics:
- Rounds 80 and 82: neighbouring lines share one-edit variants beyond a within-page line shuffle (ED1 lag-1 obs/null about 1.19, z +12.2 on the full corpus). The coupling is undirected and position-free, and there is no rhyme.
- Round 79: vocabulary much richer than syllable languages (here: type/token and hapax).
- Round 81: the word breaks are in the ink (so the transcription's word division is data, and F1 is read on it).

## Known before this file (disclosure)

- All round-76 numbers, including the Voynich halves, yardstick and metric values: EVAL h2 2.595, wl 4.24, ttr 0.432, hapax 0.713, dbl 9.03, F1 0.855, edge 0.533; FIT wl 4.29.
- The review's check76 table above.
- Rounds 80 and 82 Voynich line-coupling values on the full corpus.
- **Source-only numbers computed for this file**, to fix the length-matching rules. Mean units per word over the full texts:
  - `italian_prose` (Decameron): 4.57 letters; 4.43 with digraph units only; **4.26 with the digraph + geminate rule below**.
  - `italian_dante`: 3.72 under the same rule.
  - `latin_bede`: 5.10 under the abbreviation rule below. Adding contraction of words longer than T units gives 3.91 / 4.35 / 4.67 / 4.87 at T = 5 / 6 / 7 / 8.
  - `latin_caesar`: 5.22 under the abbreviation rule.

No round-83 metric has been computed on any squeezed text, on Voynich, or on any control.

## Data

- **Voynich**: corpus 10b `voynich_running`, round-44 units, via `scripts76/common76.py::voynich_tokens`. Halves as round 76 (`common76.split_pages`): inside each (section, Currier) stratum, alternating pages in manuscript order, FIT (18,254 tokens) and EVAL (16,816 tokens).
- **Two source arms, each one fixed length-matched family.** Words are lowercased and non-[a-z] is removed (`common76.source_words`); Latin is folded v->u and j->i.
  - **Arm IT, Italian prose with orthographic units.** Text `italian_prose` (Decameron, wikisource). Units come from a greedy left-to-right match over `sch ch gh gn gl qu sc`. Otherwise a doubled letter (geminate, e.g. `ll`, `tt`) is one unit; otherwise a single letter. No parameter is tuned. Full-text mean 4.26 units per word.
  - **Arm LA, Latin with scribal abbreviation and contraction.** Text `latin_bede`. Rules apply in this order:
    - (i) **Whole-word sigla**, each one fixed unit sequence: `et est quod qui quae que enim autem non per pro esse sunt sed cum dominus deus sanctus eius nobis uel quia secundum`.
    - (ii) **Prefix signs**, one unit each, if the word is at least 2 letters longer than the prefix: `prae per pro con com`.
    - (iii) **Ending signs**: `-orum -arum` give 2 units (vowel + r-sign); `-ibus` gives 2 units (i + bus-sign); `-tur` gives 1; `-que` gives 1; `-us` gives 1; `-um -am -em` give 1 (vowel with a nasal bar). `-is` stays 2 letters. Endings apply only if at least one letter is left in front of them.
    - (iv) **Inside the word**: `qu` is 1 unit; `ae` and `oe` become `e`; a vowel followed by m/n and then a consonant becomes one barred-vowel unit.
    - (v) **Contraction**: a word with more than T units becomes its first T-2 units, a contraction mark and its last unit (as in `dns` for `dominus`). T is the integer in 4..9 whose mean units per word on the FIT text is closest to the Voynich FIT mean (4.29). The code is `scripts83/common83.py::latin_units`; the rule lists above are copied there verbatim.
- **Text pieces.** Each arm's word list is cut in half: the first half is the **FIT text** and the second half the **held-out text**.
- **Line-bounded laying.** A text is laid on a Voynich half's own tokens in running order: pages, lines and paragraphs are kept, and only the words change. After each Voynich line, one source word is skipped. So no adjacent source word pair straddles a line break (review note C1). Running laying with no skipped word is computed only for the closure instrument check below.

## Squeeze settings

- **Partition**: every unit of the arm's alphabet maps to one of K keys, and every key is used. K = 6, 7, ..., 14.
- **Final sign with rate p**: in a fraction p of words, the word's last unit is written from a **separate final alphabet** instead of as its key. Two variants:
  - `fin_letter`: the final sign is the unsqueezed unit, one sign per unit (the project owner's ending-letter idea).
  - `fin_key`: the final sign is the unit's key, written from a separate set of K final signs.
  A one-unit word's only unit counts as final.
- **Mode**, i.e. which words get the final sign:
  - `token`: each running word independently, with probability p. The uniform draws are fixed per arm and half (seed 8301).
  - `type`: each source word type independently, with probability p, so a word is always spelled the same way. Draws fixed per arm (seed 8302).
- **p grid**: 0.50, 0.55, ..., 0.90 (9 values) in the search. p = 0 (plain squeeze) and p = 1 (always) are evaluated as references.
- A setting is (arm, variant, mode, K, partition, p).

## Partition families

All partitions are built per (target, arm, variant, mode, K):

- **(a) random**: 30 random surjective partitions (seeds 8310+), each at its own FIT-best p on the grid. These 30 are the partition null.
- **(b) frequency-balanced**: 30, built as in round 76 (`common76.balance`, unit counts of the FIT text), each at its FIT-best p.
- **(c) optimized**: simulated annealing on the FIT text against the target's FIT half, minimising J_fit. Moves:
  - move one unit to another key (no key left empty), probability 0.6;
  - swap two units on different keys, 0.25;
  - p up or down one grid step, 0.15.

  Each restart runs 1,200 steps, temperature geometric from 0.5 to 0.005. There are two restarts, one from the best (b) and one from the best (a); the best state seen is kept.
- **Per (target, arm, variant, mode)**: the reported K is the one whose (c) has the lowest FIT J. The per-arm **FIT-selected setting** is the (variant, mode, K) with the lowest FIT J of (c) over all of them.

## Metrics

Each metric is invariant to renaming symbols.

The seven word-level metrics are round 76's, code `common76.metrics` unchanged:
1. h2;
2. wl (mean units per word);
3. ttr (types/tokens over 2000-token windows);
4. hapax (over the same windows);
5. dbl (same-line identical adjacent words per 1000);
6. F1 (one-glyph boundary F1, round-44/74 definition, mean of 10 folds);
7. edge (I(unit; first/interior/last) / H(position)).

Two line-level metrics, read on the laid tokens:

8. **close**: line closure. This is the round-53 Y1 cross-line word-edge dependence, `common53.y_break`: the mutual information between the last unit of a line's last word and the first unit of the next line's first word, at eligible breaks inside a paragraph. It is given as the **excess** over the mean of 200 within-page permutations of the next-line first units (bits; the second return value). Excess is used, not z, because z grows with sample size and the yardstick halvings are half-size.
9. **cpl**: lag-1 one-edit line coupling, the round-80/82 ED1 measure. Lines are built with `common80.lines_from_tokens` and `common80.analyze(lines, block="pg", strat=True, n_null=200, seed=8001)`. The metric is the ED1 lag-1 obs/null ratio: one-edit pairs between the interior words of consecutive lines in a paragraph, stoplist of the top 10 words, divided by the mean of the position-stratified within-page line-shuffle null.

Reported beside them, not in any distance: the ED1 lag-1 z; the LEX lag-1 ratio and z; h1; inventory; and doubling against a 10-seed within-page shuffle (as round 76, with the 10-seed mean; review note on round 76's single shuffle).

## Distances

- **Yardstick s_m(h)**: for each Voynich half h and each of the 9 metrics, 20 random page halvings of that half (seeds 8320-8339), with s_m(h) = sd(A - B) / 2.
- **Source spread s_src,m** (per arm; the review's widening). The planted generator of the positive control below is applied to the arm's FIT text on the Voynich FIT skeleton and to its held-out text on the EVAL skeleton. Then s_src,m = |m(FIT) - m(EVAL)| / 2.
- **Widened yardstick**: s_w,m(h) = sqrt(s_m(h)^2 + s_src,m^2). It is used for every verdict distance. z on s_m alone (strict) is reported beside it.
- **z_m** = (x_m - T_m(h)) / s_w,m(h), where T is the target half.
- **J** = sqrt(mean over metrics of min(|z_m|, 10)^2). The search uses **J_fit**, J on the FIT half over the seven word-level metrics only, because the two line metrics are too slow for the annealing loop. **J_eval9** is J on the held-out half over all 9 metrics.
- **Own-half allowance**: z_own,m = (T_m(FIT) - T_m(EVAL)) / s_w,m(EVAL). A metric **matches** if |z_m| <= max(2, |z_own,m|).
- **Clear miss**: two-sided normal p of z_m, with Holm at alpha 0.01 over the 9 metrics x 2 arms (18 tests) for the Voynich verdict settings. A metric that neither matches nor is a clear miss is **grey**.

## Positive control (gate, per arm)

- **Target**: a planted squeeze of the same arm family. Random 9-key partition (seed 8309), p = 0.75, `fin_letter`, `token`.
- **Cross-assigned so the search never reads the plant's own text**: the target FIT half is the plant applied to the arm's held-out text laid on the Voynich FIT skeleton. The target EVAL half is the plant applied to the arm's FIT text laid on the Voynich EVAL skeleton. The search (all variants, modes and K, families a/b/c) then fits its FIT text to the target FIT half and is read with its held-out text on the target EVAL half, exactly as for Voynich. Every comparison therefore pairs two different pieces of the same source family.
- **Readout: a joint metric match, not K identification.** The arm's PC passes if the FIT-selected setting:
  - (i) matches the target on held-out on all 9 metrics (s_w, own-half allowance of the target);
  - (ii) has a fitted p within ±0.10 of 0.75.

  K, variant and mode recovery are reported but not required.
- If an arm's PC fails, that arm cannot give a positive verdict. Its negatives are read only on the metrics its PC matched.

## Negative controls and instrument checks

- **N1, within-page word-shuffled Voynich** (`lib10.shuffle_tokens(half, "within_page", 8340)`), used two ways:
  - as a candidate against Voynich EVAL. **Instrument check**: cpl detects line coupling if N1's cpl z_w <= -3.
  - as a target for the full search in both arms.
- **N2, Timm-style fake** (`sf23.nulls.timm_tokens(voynich, 8)`): as a candidate, and as a target for the full search in both arms.
- **Plain squeeze (p = 0)** at each arm's Voynich FIT-selected partition: as a candidate (F1 is expected near 0).
- **Closure instrument check**: the arm's Voynich FIT-selected setting laid in running order (no skipped word) must give close z_w >= +3 against Voynich EVAL. That would show close detects carry-over. If it fails, close is reported as uninformative.
- **Pipeline check**: the unsqueezed laid source, an identity partition with p = 0 and one key per unit, equals the plain laid source on all 9 metrics.
- **Specificity**: if the Voynich FIT-selected setting of an arm also matches the N1 or N2 target on all 9 metrics, when searched against that target, any Voynich match in that arm is reported as not specific.

## Overfitting guard

Per (arm, variant, mode) at the reported K: the (c) held-out J_eval9 must be below that of the FIT-selected (b) partition. Otherwise (b) is reported. Also reported: the rank of (c)'s held-out J among the 30 (a) partitions.

## One p for F1 and edge (the issue's discriminating prediction)

At each arm's FIT-selected partition (variant, mode and K fixed), p is swept over 0, 0.25, 0.50, 0.55, ..., 0.90, 1.0:
- p_F1 = the p minimising |z_F1| on FIT;
- p_edge = the p minimising |z_edge| on FIT.

**Split p** fires if |p_F1 - p_edge| > 0.10, or if h2 does not match on held-out at p_F1. The same sweep runs on each arm's positive control, which must not fire (if it fires, split p is reported as uninformative for that arm).

## Verdict rules (fixed now)

For the Voynich target, per arm, at the FIT-selected setting (the reported family per the overfitting guard):

- **Family viable on these metrics**: PC passed, all 9 metrics match, split p does not fire, and the specificity rule does not fire.
- **Family fails on its own terms**: PC passed, and either at least one metric is a clear miss (Holm) or split p fires (validated by the PC sweep). The failing metrics are named.
- **Inconclusive**: PC failed, or only grey metrics are left. When the PC failed, metrics the PC matched may still be called clear misses (named as such).

Round verdict: the best category over the two arms. Also reported, descriptively, without selection on held-out: whether any (arm, variant, mode, K) (c) setting matches the word triangle (h2, wl, ttr), F1 and cpl together on held-out, and the held-out argmin setting.

## Outputs

- `scripts83/common83.py`: sources, units, squeeze with final sign, laying, line metrics, distances.
- `831_calibrate.py`: Voynich halves, yardstick, source spread, PC targets, controls, instrument checks.
- `832_search.py`: the a/b/c search on all targets; jobs in parallel, at most 3 processes.
- `833_lines.py`: line metrics and J_eval9 for the reported settings; the p sweep.
- `834_verdict.py`: tables and verdict.

Results go in `results83/` (new files only); the report is `scripts83/REPORT83_SQUEEZE_FINAL_SIGN.md`. The run is CPU only, at most 3 processes, `nice -n 10`, with no network calls, on Python 3 stdlib + numpy. Afterwards the registry entry `many-to-one-t9-squeeze` is updated and `hypotheses/SCOREBOARD.md` is regenerated with `hypotheses/scoreboard.py`.
