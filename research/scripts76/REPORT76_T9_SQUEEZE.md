> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 76: many-to-one (T9) squeeze of Latin and Italian, with held-out halves (issue #155)

Preregistered in `scripts76/PREREG76_T9_SQUEEZE.md` (PR #313, merged before any round-76 number was computed). Code `scripts76/`, results `results76/` (`calibration.json`, `sweep.jsonl`, `linegrammar.json`, `verdict.json`, `tables.md`). No decipherment is claimed and no meanings are assigned. A partition is a statistical setting, not a key to a reading.

## Verdict

**Inconclusive as a positive test, because the positive control failed. On the metrics the control could read, no squeeze matches.** Under the preregistered rule the round verdict is "inconclusive as a positive test; best category reached: fails the triangle".

1. **No letter-to-key squeeze of Bede or Dante reaches the word-level triangle (h2, word length, type/token).** That held for all 3,294 evaluated partitions (random, frequency-balanced and optimized; K = 6-14; plain, first-letter and last-letter variants). The reason is mechanical. Merging letters into keys never changes how many letters a word has, so mean word length stays at the source's value: Bede 6.01 and Dante 3.99, against Voynich EVAL 4.24 (z +43.7 and -6.2; the allowance is 2). No partition can fix that.
2. **One-glyph boundary F1 is never reached.** Plain and first-letter squeezes give F1 0.00 (a key never predicts a word end). Last-letter squeezes give 1.00 (the separate final alphabet marks every end). Voynich is 0.855 +- 0.003, and the closest any partition got was |z| = 57. The positive control matched F1, so this negative can be read.
3. **The doubling level can be matched, but it is not a word-order signature.** An optimized Italian squeeze at K = 7 gives h2 2.610, type/token 0.422 and same-line doubling 7.35 per 1000 (Voynich 2.595 / 0.432 / 9.03). It fails only word length (3.99) and F1 (0.00). That corrects the issue #155 probe ("at most 1.3"). With Dante and a frequency-aware merge, the short function words collide often enough. However, the instrument check failed: shuffling Voynich's words within each page leaves doubling at 7.82 (z -1.27). So Voynich's doubling level mostly follows from its word frequencies, not from word order. Matching it shows nothing about order.
4. **The project owner's first-letter / last-letter fix does what it predicts for the edges and nothing more.** It brings edge lock-in to the Voynich value (0.538 / 0.529 against 0.533; plain squeezes 0.03-0.09). The first-letter variant brings Latin h2 to 2.598. But it drops doubling to about 1 per 1000, pushes type/token up (0.49), and sends F1 to 0.00 (first) or 1.00 (last). Neither variant comes near both F1 and word length.
5. **The positive control failed for an informative reason: the number of keys cannot be identified from these metrics.** The 9-key squeezed Caesar was fitted about equally well at every K from 8 to 14 (FIT J 0.98-1.26). h2 is the only metric that moves with K, and a partition can be tuned to hit a given h2 at any K >= 8. The FIT-selected K was 13 (held-out argmin 7). The control also missed word length and type/token, because Caesar and Bede differ there (6.23 vs 6.01 letters per word) and a squeeze cannot change either. The method can therefore not certify a match, and a "best K" for Voynich has no meaning.
6. **Through the round-53 line grammar (closed lines)**, every best setting keeps cross-line dependence null (Y1 |z| <= 0.8). Before the grammar, running text carries over lines by up to z +13.9. Settings reproduce the line-start alternation (Y6, Y7) and bare-stem depletion (Y5) in most cases. They still miss the paragraph-opener once-only share (M20, z about -15), the line-start prefix+stem share (Y3, z about -3), within-line junction dependence (Y2) and word length. Line rules do not repair the word-level failures.

The overfitting guard passed in all six settings: the optimized partition beats the FIT-selected balanced partition on held-out J, and it falls below all 30 random partitions on held-out J in 5 of 6 settings (Italian d_first: 3 of 30 random partitions are lower). The optimization therefore generalizes. It is simply bounded by word length and F1.

## The owner's hypothesis (verbatim)

the project owner (issue #155 comment): [project hypothesis, see Research Questions in the ledger]

the project owner (round-76 brief): [project hypothesis, see Research Questions in the ledger]

Read here as: (1) each glyph stands for several letters, as on a phone keypad; (2) the ambiguity is resolved by writing the first or last letter of each word unsqueezed, from a separate set of signs. Both readings are tested: the "plain" variant for (1) and the "d_first" / "d_last" variants for (2).

## Design (short)

- Voynich: corpus 10b running text, round-44 units. Halves by alternating pages inside each section x Currier stratum: FIT 18,254 tokens on 107 pages, EVAL 16,816 tokens on 100 pages.
- Sources: Bede (Latin, v->u, j->i) and Dante (Italian), full texts. The first half is the FIT text and the second half is the held-out text. Each is laid on the matching Voynich half's own lines.
- Partitions over all letters, K = 6..14:
  - (a) 30 random per K (also the null);
  - (b) 30 frequency-balanced per K;
  - (c) simulated annealing on FIT, 2 x 1500 steps.
- Variants:
  - plain;
  - d_first (word-initial letter unsqueezed, from a separate alphabet);
  - d_last (the same with the final letter).
- Seven metrics:
  - h2, the round-1 definition;
  - wl, mean units per word;
  - ttr and hapax, means over 2000-token windows;
  - dbl, same-line identical adjacent words per 1000;
  - F1, the round-44/74 one-glyph boundary F1 averaged over 10 folds;
  - edge, I(unit; first/interior/last) / H(position).
- Distance: z = (x - target) / s_m, where s_m is the Voynich half's own spread from 20 page halvings (sd(A - B)/2), with no seed sd. The joint J is the RMS of |z| capped at 10. A metric matches if |z| <= max(2, |own-half z|). No "N of 23"-style count is used (`review/REVIEW_37_68.md` problem 1).

## Controls and instrument checks

| check | result |
|---|---|
| Vectorised F1 equals `lm44.KN(train, 2)` (Voynich, Bede, Dante; folds 0 and 5) | exact (difference 0.0) |
| Fast h2 / windowed ttr, hapax / line doubling equal lib10 | exact (<= 4e-15) |
| Substitution-encrypted Bede equals plain Bede on all 7 metrics | yes (pipeline check) |
| Doubling detects word order (within-page shuffled Voynich, EVAL dbl z <= -3) | **fails**: 7.82 vs 9.03, z -1.27. dbl is read as a frequency-level metric, not an order signature |
| Positive control: known 9-key squeezed Caesar, searched with Bede | **fails**: FIT-selected K = 13 (needs 8-10); matched h2, dbl, F1, edge; missed wl (z -5.4), ttr (-4.7), hapax (-6.3); held-out J 3.61 vs Voynich J_own 2.18 |
| N1 within-page shuffled Voynich as target (plain Bede search) | best K 14: fails the triangle (wl, ttr) |
| N2 Timm fake as target | best K 8: fails the triangle (h2, wl, ttr) |

Controls as candidates against Voynich EVAL. Cells: value (z).

| control | h2 | wl | ttr | hapax | dbl | F1 | edge | J |
|---|---|---|---|---|---|---|---|---|
| Bede, plain | 3.479 (+27.1) | 6.01 (+43.7) | 0.563 (+12.8) | 0.756 (+10.2) | 0.20 (-9.2) | 0.253 (-236) | 0.120 (-50.7) | 9.90 |
| Dante, plain | 3.383 (+24.2) | 3.99 (-6.2) | 0.439 (+0.7) | 0.739 (+6.0) | 0.94 (-8.5) | 0.261 (-233) | 0.195 (-41.5) | 7.99 |
| shuffled Voynich | 2.665 (+2.1) | 4.24 (0.0) | 0.432 (0.0) | 0.715 (+0.5) | 7.82 (-1.3) | 0.855 (0.0) | 0.533 (0.0) | 0.96 |
| Timm fake | 3.904 (+40.2) | 5.49 (+30.9) | 0.658 (+22.2) | 0.761 (+11.4) | 11.12 (+2.2) | 0.000 (-336) | 0.011 (-64.0) | 9.30 |

## Voynich own-half spread (self-ceiling)

| metric | FIT | EVAL | s_m (EVAL) | own-half z | allowance |
|---|---|---|---|---|---|
| h2 | 2.603 | 2.595 | 0.033 | +0.3 | 2.00 |
| wl | 4.29 | 4.24 | 0.040 | +1.2 | 2.00 |
| ttr | 0.455 | 0.432 | 0.010 | +2.2 | 2.25 |
| hapax | 0.735 | 0.713 | 0.004 | +5.1 | 5.10 |
| dbl | 9.38 | 9.03 | 0.956 | +0.4 | 2.00 |
| F1 | 0.855 | 0.855 | 0.003 | +0.3 | 2.00 |
| edge | 0.528 | 0.533 | 0.008 | -0.7 | 2.00 |

Own-half joint distance J_own = 2.18.

## Best setting per variant (held-out text on the Voynich EVAL half)

Best K is chosen by FIT J of the optimized partition (c). The overfitting guard passed everywhere, so (c) is reported. Cells: held-out value (z); `*` = within the own-half allowance.

| source | variant | K (FIT) | K argmin held-out | h2 | wl | ttr | hapax | dbl | F1 | edge | J_eval | (b) J_eval | (a) null median / min | category |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Latin | plain | 6 | 6 | 1.618 (-30.0) | 6.01 (+43.7) | 0.432 (0.0)* | 0.711 (-0.6)* | 9.98 (+1.0)* | 0.000 (-336) | 0.038 (-60.8) | 7.57 | 9.03 | 9.29 / 8.33 | fails triangle (h2, wl) |
| Latin | d_first | 8 | 13 | 2.598 (+0.1)* | 6.01 (+43.7) | 0.488 (+5.5) | 0.710 (-0.7)* | 0.74 (-8.7) | 0.000 (-336) | 0.538 (+0.6)* | 6.61 | 9.14 | 9.09 / 8.77 | fails triangle (wl, ttr) |
| Latin | d_last | 10 | 9 | 2.528 (-2.1) | 6.01 (+43.7) | 0.490 (+5.7) | 0.721 (+1.8)* | 1.21 (-8.2) | 1.000 (+57.1) | 0.529 (-0.6)* | 6.63 | 9.15 | 9.08 / 8.88 | fails triangle (h2, wl, ttr) |
| Italian | plain | 7 | 12 | 2.610 (+0.5)* | 3.99 (-6.2) | 0.422 (-1.0)* | 0.736 (+5.4) | 7.35 (-1.8)* | 0.000 (-336) | 0.035 (-61.2) | 6.23 | 6.51 | 6.82 / 6.33 | fails triangle (wl) |
| Italian | d_first | 7 | 8 | 3.324 (+22.4) | 3.99 (-6.2) | 0.430 (-0.2)* | 0.732 (+4.4)* | 1.42 (-8.0) | 0.088 (-301) | 0.539 (+0.7)* | 6.78 | 7.00 | 6.94 / 6.69 | fails triangle (h2, wl) |
| Italian | d_last | 10 | 8 | 3.220 (+19.2) | 3.99 (-6.2) | 0.414 (-1.7)* | 0.727 (+3.4)* | 4.65 (-4.6) | 1.000 (+57.1) | 0.544 (+1.3)* | 6.27 | 6.82 | 6.96 / 6.75 | fails triangle (h2, wl) |

Partitions (letters sharing a key), for reproduction only:
- Latin plain K=6: l / dehinoqstux / r / bcz / fgp / akmy
- Latin d_first K=8: bhqy / p / cn / df / gk / eilmostux / rz / a
- Latin d_last K=10: k / t / x / z / cdfhilmnopqsu / gy / r / e / b / a
- Italian plain K=7: bfu / dpryz / els / agv / t / hmnoqx / cij
- Italian d_first K=7: atv / bflrx / jq / p / hmosz / cegn / diuy
- Italian d_last K=10: v / frz / dhilmns / co / epy / g / aq / tu / j / bx

The Italian d variants' high h2 (3.2-3.3) reflects the 21-24 extra edge symbols. Their J is dominated by the capped F1 and wl terms, so the optimizer did not trade h2 down.

**Closest held-out value per metric over all 3,294 partitions** (each metric on its own):

| metric | Voynich EVAL | closest | min abs z | allowance |
|---|---|---|---|---|
| h2 | 2.595 | 2.595 (Latin d_first K=10, c) | 0.0 | 2.00 |
| wl | 4.24 | 3.99 (any Italian) | 6.2 | 2.00 |
| ttr | 0.432 | 0.432 (Italian d_first K=6, a) | 0.0 | 2.25 |
| hapax | 0.713 | 0.713 (Italian d_first K=8, a) | 0.0 | 5.10 |
| dbl | 9.03 | 8.97 (Italian plain K=7, a) | 0.1 | 2.00 |
| F1 | 0.855 | 1.000 (any d_last) | 57.0 | 2.00 |
| edge | 0.533 | 0.533 (Latin d_last K=8, a) | 0.0 | 2.00 |

Triangle (h2, wl, ttr) matched together: 0 of 3,294. All five verdict metrics: 0. Per-K tables for every setting are in `results76/tables.md`.

## Line grammar (round 53, LG_abbr rules, closed lines), EVAL half

The run calls `sim53.generate` unchanged, with the skeleton and word stream redirected. Tables come from this round's FIT half. Keys are named by Voynich units through frequency rank. Means over 10 seeds; cells give z against Voynich EVAL (s from 20 halvings); `*` = within the allowance.

| metric | Voynich EVAL | own z | Lat plain | Lat d_first | Lat d_last | It plain | It d_first | It d_last |
|---|---|---|---|---|---|---|---|---|
| M10 line-final enriched | 6.0 | -2.0 | -0.9* | -2.7 | -3.1 | -0.8* | +0.6* | -3.8 |
| M11 line-initial enriched | 8.0 | -0.7 | -2.8 | -3.9 | -3.8 | -2.4 | -3.9 | -3.6 |
| M20 paragraph-opener once-only | 0.588 | +0.3 | -14.9 | -14.0 | -14.5 | -15.1 | -14.8 | -15.2 |
| M21 line-first JS | 0.153 | -1.4 | +2.9 | +2.3 | +1.6* | +0.6* | +3.1 | +3.2 |
| M22 line-last JS | 0.063 | +1.3 | +90.7 | +95.2 | +4.1 | +41.5 | +33.9 | -1.8* |
| Y1 cross-line dependence z | 0.11 | +1.4 | +0.6* | -0.8* | -0.1* | -0.2* | -0.3* | -0.3* |
| Y2 within-line dependence z | 96.1 | +0.9 | -11.3 | -9.8 | -9.9 | -10.8 | -2.5 | -5.4 |
| Y3 line-start prefix+stem share | 0.215 | -0.6 | -3.2 | -2.8 | -2.7 | -2.5 | -2.6 | -3.1 |
| Y5 bare-stem ratio | 0.346 | -0.7 | -0.3* | +1.1* | +102 | -0.2* | -1.7* | +0.9* |
| Y6 first-glyph alternation lag 1 | 0.478 | +1.9 | +1.5* | +1.6* | +1.5* | +2.2 | +1.8* | +1.1* |
| Y7 lag 2 | 1.111 | +1.5 | -0.3* | -0.3* | -0.3* | -0.3* | -0.4* | -0.6* |
| h2 | 2.597 | +0.3 | -23.0 | +3.7 | +0.3* | +6.8 | +24.2 | +21.6 |
| wl | 4.23 | +1.0 | +42.4 | +42.5 | +42.7 | -4.8 | -5.1 | -5.3 |
| dbl | 9.03 | +0.4 | -0.8* | -8.9 | -8.1 | -3.2 | -8.3 | -4.9 |
| F1 | 0.855 | +0.3 | -267 | -271 | +40.2 | -291 | -268 | +40.4 |

M23 and Y4 use a +0.5-smoothed ratio. They explode whenever a unit or prefix+stem word never occurs line-medially (values in the thousands), so they are listed only in `results76/tables.md`. The line grammar closes the lines: before it, running text carried over the line break at Y1 z up to +13.9. It does not repair word length, F1 or the paragraph-opener statistic. It also costs the Italian plain setting its doubling match (7.35 -> 5.98, z -3.2) and its h2 (2.61 -> 2.82), because the line-start rules rewrite first words.

## Limits

- **The positive control failed.** The method cannot recover K, and two texts in the same language differ in word length and type/token by more than a squeeze can change. Any positive match would therefore be uncertifiable. The negatives on F1, h2, dbl and edge are read because the control matched those four. The word-length negative is analytical (letter-to-key merges preserve letter counts) and holds for any source text with Bede's or Dante's word lengths.
- **Only pure letter-to-key merges are tested.** Merges of letter groups ("pieces as keys"), squeezes combined with abbreviation or re-spacing, other source languages and other genres were not run. A source whose mean word length is near 4.24 letters with Voynich-like word frequencies was not sought. Rounds 37/47/54/58 tested verbose and chunked variants with their own failures.
- **Doubling here is a level, not a sequence signature** (the instrument check failed). It should not be counted as evidence for or against any word-order mechanism.
- **J is dominated by capped terms** (F1, and wl for Latin), so the optimizer had little gradient on them. Since squeezing cannot change wl and F1 sits at 0 or 1 for every partition, this does not change the conclusion.
- One Voynich split (alternating pages within section x Currier). The round-53 quire split was not rerun (a section split; review problem 1).
- The line-grammar scalars come from round 53's quire FIT half (a disclosed small leak). The line metrics are descriptive.

## Deviations (2026-11-21)

- **D1** `763_linegrammar.py`: symbols that occur only in the held-out text, not the FIT text (rare edge letters in the d variants), had no Voynich unit name. The script crashed on the first run, before any line-grammar number was produced. Fix: such symbols rank after all FIT symbols. If the Voynich units run out, placeholder units `X<i>` are used.
- **D2** In the line-grammar step, `common37.fingerprint` is called with fewer permutations for its twin and slot-constraint parts (`n_perm_twin=5`, `n_perm_t1=20`). Those metrics (M12-M19) are not reported. M10, M11 and M20-M23 do not depend on these permutation counts.

No other deviation. All counts, seeds, metrics and rules follow the preregistration.

## Files

- `scripts76/common76.py`: data, split, squeeze, metrics, distances.
- `761_calibrate.py`: Voynich halves, yardstick, controls, instrument checks.
- `762_sweep.py`: the (a)/(b)/(c) sweep, 81 jobs.
- `763_linegrammar.py`: the line-grammar step.
- `764_verdict.py`: tables and verdict.
- Results in `results76/`.
