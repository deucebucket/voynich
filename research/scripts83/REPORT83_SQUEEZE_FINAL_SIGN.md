> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 83: many-to-one squeeze with a partial final sign, from a length-matched, line-bounded source (issues #330, #155)

Preregistered in `scripts83/PREREG83_SQUEEZE_FINAL_SIGN.md` (PR #342), merged before any round-83 number was computed.
- Code: `scripts83/` (`common83.py`, `831_calibrate.py`, `832_search.py`, `833_lines.py`, `834_verdict.py`, `835_extras.py`).
- Results: `results83/` (`calibration.json`, `search.jsonl`, `lines.json`, `verdict.json`, `extras.json`, `tables.md`, run logs).

This round is review 2 proposal 7 (test T2 in `review/parts69/PART_B_text_encodings_49_74_75_76_77.md`) and follows round 76 (`scripts76/REPORT76_T9_SQUEEZE.md`).

No decipherment is claimed and no meanings are assigned. A partition and a final-sign rate are statistical settings, not a key to a reading.

## Verdict

**Preregistered verdict: inconclusive.** The positive control failed narrowly in both arms, on type/token. Under the preregistered rule, neither arm can reach "viable" or "fails on its own terms".

On the metrics the controls *did* validate, the squeeze-plus-partial-final-sign family misses Voynich in both source arms:

1. **One final-sign rate cannot give both F1 and edge lock-in (the issue's own failure condition).** The positive-control sweeps validate this test: the planted texts give p_F1 = p_edge (0.75/0.75 for IT, 0.70/0.70 for LA), so split p does not fire on them. At each arm's Voynich FIT-selected partition:

   | | F1 | edge lock-in |
   |---|---|---|
   | Voynich EVAL | 0.855 | 0.533 |
   | squeeze at p = 0.75 | 0.857 | 0.371 (IT, z -20.3) / 0.341 (LA, z -24.4) |
   | squeeze at p = 1.0 | 1.000 (z +29) | 0.563 / 0.539 |

   The FIT p sweep puts p_F1 at 0.75 and p_edge at 1.00 in both arms, so **split p fires in both arms**. Edge lock-in is matched by the planted control in both arms, and at the FIT-selected setting it is a Holm clear miss in both arms. Voynich's word edges are more fixed than a squeeze can make them while still leaving about one word end in four unmarked.
2. **Line coupling is not reproduced by the FIT-selected settings.** Voynich's ED1 lag-1 ratio is 1.184 (round 80/82 measure, EVAL half). The selected settings give 0.999 (IT, z -7.8) and 1.033 (LA, z -4.8). Both are Holm clear misses. For LA the planted control matched cpl, so that miss is validated. Over all 72 Voynich settings, cpl matches in 11. A squeeze of line-bounded prose keeps only weak neighbour-line one-edit sharing.
3. **Word triangle.** Length matching removes round 76's word-length failure: IT 4.25 and LA 4.33 units against Voynich 4.24, both matched. h2 is also matched (2.626 / 2.623 against 2.595). Type/token misses narrowly (IT 0.391, z -3.3; LA 0.462, z +2.2; the allowance is 2), so no FIT-selected setting matches the full triangle.
4. **Doubling** can be matched (fin_key token: 8.09 and 7.15 against 9.03), but only as a level. The squeezed settings double *less* than their own within-page shuffle (ratio 0.49 IT, 0.72 LA, against Voynich 1.25). In Voynich, adjacent repeats exceed the shuffle; in the squeeze they fall below it.
5. **Any setting, descriptive** (all 72 FIT-optimized Voynich settings, held-out, no selection): **0 of 72 match the word triangle + F1 + cpl together, and 0 of 72 match all 9.**
   - The held-out argmin (LA fin_key token K6, p 0.75, J9 3.76) matches 6 of 9 (h2, wl, dbl, F1, close, cpl). It misses ttr (+2.4), hapax (-3.7) and edge (-25.0).
   - The nearest triangle miss is LA fin_key token K8 (h2 z +2.0, ttr +2.1), which also misses edge (-24.6).

**Grade.** The family fails on these metrics. The preregistered category stays "inconclusive" only because the controls failed by small margins (type/token in both arms; hapax and cpl in IT).

**Answers to the round's questions:**
- Is the final-sign rate identifiable? Yes: the planted p 0.75 was recovered as 0.75 (IT) and 0.70 (LA).
- Is K identifiable? No, as in round 76: K 9 was planted and K 14 was recovered in both arms. K is not part of the readout.
- Does any setting match the word triangle + F1 + coupling? No.

## The owner's hypothesis (verbatim)

the project owner (issue #155 comment): [project hypothesis, see Research Questions in the ledger]

the project owner (relayed in the round-76 brief): [project hypothesis, see Research Questions in the ledger]

This round reads the ending-letter fix as partial: the last unit is written from a separate final alphabet in a fraction p of words, either unsqueezed (`fin_letter`) or as its key in a separate set of K final signs (`fin_key`). The choice is made per running word (`token`) or per word type (`type`). Round 76 tested only p = 0 and p = 1.

## Design (short; full detail in the prereg)

- **Voynich**: corpus 10b running text, round-44 units. Halves as in round 76 (alternating pages in each section x Currier stratum): FIT 18,254 tokens, EVAL 16,816.
- **Two length-matched source arms**, each one family fixed before scoring:
  - **IT**: Decameron prose with orthographic units (`sch ch gh gn gl qu sc` and geminates as one unit). 4.29 / 4.23 units per word on the FIT / held-out text. No tuning.
  - **LA**: Bede with Cappelli-style abbreviation (sigla, prefix and ending signs, nasal bar, `qu`, `ae`->`e`), plus contraction of words longer than T units. T = 6 was chosen on FIT, giving 4.37 / 4.33.
- **Line-bounded laying**: one source word is skipped after every Voynich line (review note C1).
- **Search** per (target, arm, variant, mode, K = 6..14), p in 0.50..0.90:
  - (a) 30 random and (b) 30 frequency-balanced partitions, each at its FIT-best p;
  - (c) annealing over partition and p, 2 x 1,200 steps.
  - J_fit uses the 7 word-level metrics on FIT. The 9 metrics are read on held-out.
  - 288 jobs in all.
- **Metrics**:
  - round 76's seven: h2, wl, ttr, hapax, dbl, F1, edge;
  - **close**: round-53 Y1 cross-line word-edge MI, excess over 200 page permutations;
  - **cpl**: round-80/82 ED1 lag-1 obs/null ratio.
- **Yardstick**: s_w = sqrt(s_m^2 + s_src^2). s_m is the Voynich page-halving spread. s_src is the half-to-half spread of the planted control on the arm's two text halves. A metric matches if |z| <= max(2, |own-half z|). A clear miss is Holm-significant at alpha 0.01 over 9 metrics x 2 arms.

## Voynich halves and yardstick

| metric | FIT | EVAL | s_m (EVAL) | s_w IT | s_w LA | own z (IT s_w) | own z (LA s_w) |
|---|---|---|---|---|---|---|---|
| h2 | 2.603 | 2.595 | 0.0264 | 0.0266 | 0.0273 | +0.32 | +0.31 |
| wl | 4.29 | 4.24 | 0.0362 | 0.0392 | 0.0624 | +1.19 | +0.75 |
| ttr | 0.455 | 0.432 | 0.0086 | 0.0124 | 0.0137 | +1.85 | +1.67 |
| hapax | 0.735 | 0.713 | 0.0054 | 0.0106 | 0.0065 | +2.03 | +3.32 |
| dbl | 9.38 | 9.03 | 0.9761 | 0.9891 | 0.9790 | +0.35 | +0.35 |
| F1 | 0.855 | 0.855 | 0.0041 | 0.0049 | 0.0050 | +0.13 | +0.13 |
| edge | 0.528 | 0.533 | 0.0076 | 0.0080 | 0.0079 | -0.71 | -0.72 |
| close | +0.0109 | +0.0008 | 0.0134 | 0.0139 | 0.0251 | +0.72 | +0.40 |
| cpl | 1.192 | 1.184 | 0.0236 | 0.0237 | 0.0315 | +0.33 | +0.25 |

## Controls and instrument checks

| check | result |
|---|---|
| Pipeline: identity partition, p 0 equals the plain laid source on all 9 metrics | pass (difference 0.0, both arms) |
| cpl detects line coupling (N1 shuffled Voynich cpl z_w <= -3) | **pass**: N1 cpl 1.021, z -6.9 (IT s_w) / -5.2 (LA) |
| close detects carry-over (running laying of the selected setting, z_w >= +3) | **fail**: +1.1 (IT), +0.1 (LA). close is **uninformative**. Squeezed running prose shows no measurable last-unit/first-unit dependence across the break, so the line-bounded requirement is met by construction, not shown by this metric |
| Positive control IT (planted K 9, p 0.75, fin_letter, token; cross-assigned halves) | **FAIL**: recovered p 0.75 (pass), K 14, fin_key token. Held-out matched h2, wl, dbl, F1, edge, close. Missed ttr (z -2.9), hapax (-4.5; allowance 3.0), cpl (-2.6). J9 2.09 |
| Positive control LA | **FAIL (narrow)**: recovered p 0.70 (pass), K 14, fin_key token. Matched 8 of 9. Missed ttr only (z -2.1, allowance 2.0). J9 1.26 |
| Split-p test on the planted controls (must not fire) | pass: IT p_F1 0.75 = p_edge 0.75; LA 0.70 = 0.70; h2 matched at p_F1 |
| Overfitting guard ((c) beats FIT-selected (b) on held-out J9) | pass in all 8 (arm x variant x mode) groups; (c) beats all 30 random partitions on held-out J7 in all 8 |
| Specificity (N1 / N2 target searches matching all 9) | does not fire: no negative target is matched on all 9 |

Why the controls failed: both missed type/token on held-out. The plant and the search used different text halves (cross-assigned), and the two halves of Decameron and of Bede differ in vocabulary richness by more than the s_w allowance absorbs. This is the same kind of failure as round 76's (a source-half difference, not a mechanism failure), but much smaller. The squeeze mechanism itself was recovered: p within 0.05, and F1, edge, h2 and dbl all matched.

Controls as candidates against Voynich EVAL. Cells: value (z on s_w of arm IT; LA rows on LA s_w); `*` = within the allowance.

| candidate | h2 | wl | ttr | hapax | dbl | F1 | edge | close | cpl |
|---|---|---|---|---|---|---|---|---|---|
| N1 shuffled Voynich | 2.664 (+2.6) | 4.24 (+0.0)* | 0.432 (+0.0)* | 0.714 (+0.1)* | 6.81 (-2.2) | 0.854 (-0.1)* | 0.533 (+0.0)* | -0.0048 (-0.4)* | 1.021 (-6.9) |
| N2 Timm | 3.904 (+49.3) | 5.49 (+31.8) | 0.658 (+18.2) | 0.761 (+4.5) | 11.12 (+2.1) | 0.000 (-173.5) | 0.011 (-65.4) | +0.0141 (+1.0)* | 1.911 (+30.6) |
| plain source IT (unsqueezed) | 3.451 (+32.3) | 4.25 (+0.2)* | 0.371 (-4.9) | 0.659 (-5.1) | 0.20 (-8.9) | 0.001 (-173.3) | 0.226 (-38.6) | +0.0078 (+0.5)* | 1.034 (-6.3) |
| plain source LA (unsqueezed) | 4.034 (+52.6) | 4.33 (+1.3)* | 0.555 (+9.0) | 0.744 (+4.8) | 0.27 (-9.0) | 0.469 (-77.1) | 0.208 (-41.3) | +0.0157 (+0.6)* | 1.118 (-2.1) |

## Results: FIT-selected setting per arm (held-out EVAL)

Cells: value (z on s_w); `*` = match; `!` = Holm clear miss.

| arm | setting | p | h2 | wl | ttr | hapax | dbl | F1 | edge | close | cpl | J9 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IT | fin_key token K6 (c) | 0.75 | 2.626 (+1.2)* | 4.25 (+0.2)* | 0.391 (-3.3) | 0.706 (-0.7)* | 8.09 (-1.0)* | 0.857 (+0.5)* | 0.371 (-20.3)! | -0.0032 (-0.3)* | 0.999 (-7.8)! | 4.40 |
| LA | fin_key token K7 (c) | 0.75 | 2.623 (+1.0)* | 4.33 (+1.3)* | 0.462 (+2.2) | 0.691 (-3.5)! | 7.15 (-1.9)* | 0.857 (+0.5)* | 0.341 (-24.4)! | +0.0017 (0.0)* | 1.033 (-4.8)! | 4.04 |

Clear misses on metrics the arm's positive control matched:
- IT: edge.
- LA: hapax, edge and cpl.

z on s_m alone (strict) is in `verdict.json`. Partitions are in `extras.json`, for reproduction only.

Every (variant, mode) at its FIT-best K. Held-out values; reported family (c), guard passed everywhere; wl and close match in every row.

| arm | variant | mode | K | p | h2 | ttr | hapax | dbl | F1 | edge | cpl | J9 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IT | fin_letter | token | 6 | 0.75 | 2.642 (+1.8)* | 0.400 (-2.6) | 0.681 (-3.0) | 1.69 (-7.4) | 0.857 (+0.5)* | 0.354 (-22.5) | 0.997 (-7.9) | 5.12 |
| IT | fin_letter | type | 8 | 0.50 | 2.606 (+0.4)* | 0.348 (-6.8) | 0.663 (-4.7) | 5.26 (-3.8) | 0.569 (-57.9) | 0.195 (-42.4) | 1.037 (-6.2) | 5.98 |
| IT | fin_key | token | 6 | 0.75 | 2.626 (+1.2)* | 0.391 (-3.3) | 0.706 (-0.7)* | 8.09 (-1.0)* | 0.857 (+0.5)* | 0.371 (-20.3) | 0.999 (-7.8) | 4.40 |
| IT | fin_key | type | 6 | 0.80 | 2.645 (+1.9)* | 0.336 (-7.7) | 0.653 (-5.6) | 7.42 (-1.6)* | 0.821 (-6.7) | 0.372 (-20.2) | 1.032 (-6.4) | 5.62 |
| LA | fin_letter | token | 9 | 0.75 | 2.631 (+1.3)* | 0.442 (+0.7)* | 0.617 (-14.9) | 1.35 (-7.8) | 0.857 (+0.4)* | 0.359 (-22.1) | 1.045 (-4.4) | 5.63 |
| LA | fin_letter | type | 6 | 0.75 | 3.067 (+17.3) | 0.500 (+5.0) | 0.703 (-1.6)* | 0.81 (-8.4) | 0.871 (+3.3) | 0.359 (-22.1) | 1.071 (-3.6) | 6.00 |
| LA | fin_key | token | 7 | 0.75 | 2.623 (+1.0)* | 0.462 (+2.2) | 0.691 (-3.5) | 7.15 (-1.9)* | 0.857 (+0.5)* | 0.341 (-24.4) | 1.033 (-4.8) | 4.04 |
| LA | fin_key | type | 6 | 0.75 | 2.626 (+1.2)* | 0.434 (+0.1)* | 0.636 (-11.8) | 5.80 (-3.3) | 0.872 (+3.4) | 0.358 (-22.2) | 1.132 (-1.7)* | 5.03 |

Two patterns stand out:
- Per-type ("deterministic") final signs fit F1 worse than per-token ones.
- Only `fin_key` reaches Voynich's doubling level: a small final alphabet makes more short words collide.

## The one-p test (p sweep at the FIT-selected partition, held-out)

| p | IT h2 | IT F1 | IT edge | LA h2 | LA F1 | LA edge |
|---|---|---|---|---|---|---|
| 0.00 | 2.057 | 0.000 | 0.076 | 2.048 | 0.000 | 0.024 |
| 0.50 | 2.519 | 0.667 | 0.251 | 2.513 | 0.666 | 0.214 |
| 0.70 | 2.607 | 0.822 | 0.343 | 2.605 | 0.825 | 0.315 |
| 0.75 | 2.626 | **0.857** | 0.371 | 2.623 | **0.857** | 0.341 |
| 0.80 | 2.643 | 0.889 | 0.400 | 2.638 | 0.889 | 0.372 |
| 0.90 | 2.669 | 0.948 | 0.467 | 2.665 | 0.947 | 0.441 |
| 1.00 | 2.688 | 1.000 | **0.563** | 2.681 | 1.000 | **0.539** |
| Voynich | 2.595 | 0.855 | 0.533 | 2.595 | 0.855 | 0.533 |

F1 moves about 0.03 per 0.05 of p near 0.75, which confirms the review's identifiability estimate. Edge reaches Voynich's 0.533 only at p of about 0.97 (IT) or 1.0 (LA). At that rate F1 is 0.98-1.00, more than 25 s_w away. The planted controls give p_F1 = p_edge, because their target was made at a partial rate. The full sweep tables, including dbl, ttr and cpl, are in `results83/tables.md`.

## Negative targets

| target | arm | FIT-selected setting | matches all 9 | misses |
|---|---|---|---|---|
| N1 shuffled | IT | fin_key token K11, p 0.75 | no | ttr -3.6, hapax -2.1, edge -22.0 |
| N1 shuffled | LA | fin_key token K6, p 0.75 | no | ttr +3.1, edge -24.9 |
| N2 Timm | IT | fin_key token K12, p 0.65 | no | 8 of 9 (all but close) |
| N2 Timm | LA | fin_letter token K13, p 0.90 | no | wl, ttr, dbl, F1, edge, cpl |

A shuffled-Voynich target fails on the same metric (edge) as Voynich. That is expected: edge lock-in is a within-word property that shuffling words leaves unchanged.

## Descriptive numbers beside the metrics (`extras.json`)

| | h1 | inventory | plain ttr | dbl / 10-seed shuffle |
|---|---|---|---|---|
| Voynich EVAL | 4.00 | 79 | 0.252 | 1.25 |
| IT selected (K6 + 6 final keys) | 2.73 | 12 | 0.204 | 0.49 |
| LA selected (K7 + 7 final keys) | 2.70 | 14 | 0.206 | 0.72 |

The FIT-selected settings reach Voynich's h2 with an alphabet of 12-14 signs and a unigram entropy of 2.7 bits. Voynich has 4.0 bits. h1 was reported, not fitted, so the optimizer was free to trade it away. A setting that matches h2 this way does not match the glyph inventory.

## Limits

- **Both positive controls failed**, narrowly and on type/token. The preregistered verdict is therefore inconclusive. The edge-lock-in miss, the split-p result and the LA cpl/hapax misses are on metrics the controls validated, but they do not change the category.
- **close is uninformative** (instrument check failed).
- **Two source families only**, one text each (Decameron, Bede), with one fixed length-matching rule per arm. The LA abbreviation and contraction rules are one choice among many. Other languages, genres and line-composed sources (entries, verse) were not run.
- **Only letter-to-key partitions.** No letter-group keys, no positional key sets beyond the single final alphabet, and no initial sign. The project owner's preceding-letter idea was tested in round 76 at 100% only.
- **J_fit excludes the line metrics** (cost), so the search did not optimise cpl. Over all 72 settings, cpl matched in 11 without being targeted.
- **J is dominated by capped terms** (edge for every setting, dbl for fin_letter), so the optimizer had little gradient on them.
- K is not identifiable (K 14 recovered for a planted 9), as in round 76.
- One Voynich split and one transliteration.

## Deviations (2026-11-21)

- **D1** The planted control's random draws (token seeds 8390-8393, type seed 8391) are not given in the prereg. They are fixed in `831_calibrate.py`, distinct from the search's draws (8301+, 8302), so the search cannot reuse the plant's final-sign positions.
- **D2** Specificity was implemented as: the FIT-selected setting of the N1 or N2 target search matches its own target on all 9 metrics.
- **D3** For the line metrics, squeezed units are named `s<id>`. The round-51 eligibility test skips first words containing `@` units, which only Voynich and N1/N2 tokens have.
- **D4** `835_extras.py` was added for the "reported beside them" numbers (h1, inventory, plain ttr, doubling vs a 10-seed shuffle). It was run after the verdict script and changes no verdict number.
- **D5** Two Voynich line-metric values (EVAL Y1 and ED1 ratio) were printed once while testing the round-53/80 imports, after the prereg was merged and before the calibration run. They are the same numbers the calibration produced.

No other deviation.
