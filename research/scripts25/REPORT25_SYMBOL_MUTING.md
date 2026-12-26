> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 25: muting one symbol at a time

Preregistration: `scripts25/PREREG25_SYMBOL_MUTING.md` (#161). PR #192, tag `round-25`.

## Verdict

By the rules written before the runs, the method did not pass its positive control, so **no Voynich muting number was computed**. A pseudo-glyph was planted as a hidden linker in Latin (Bede), Italian (Dante) and English (UD English-EWT, first 34,873 words), inside words, at word edges, or in place of a space, at three Voynich glyph frequencies, 30 seeds per cell.

- Scored as move toward the clean original (the prereg wording), the planted glyph came first in every seed of all 45 cells; this is nearly automatic, since muting it restores the clean text exactly.
- Scored with the round's actual test statistic (distance to the nearest natural language in the round-15b pool), it came first in ≥ 90% of seeds in only **24 of 45 cells**: Latin 14/15, Italian 7/15, English 3/15.
- In English, deleting almost any real letter (s, t, r, y) moves the text nearer a pool language than removing a planted linker does.

So "lower distance to the nearest language" cannot tell a linker from a letter in known languages. Voynich was not run. Nothing is claimed about any Voynich glyph, in either direction.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

Later: the "8" glyph (EVA d) [project hypothesis, see Research Questions in the ledger]

## What was run

- Text: corpus 10b `voynich_running`, first 34,873 tokens (the round-15b battery text). Inventory: 29 glyphs with ≥ 100 tokens (e o y a d i l k ch r n qo t sh s m tch cth ckh pch p dch h cph f fch c q g), a pooled rare group (398 tokens), and "q alone" (qo → o).
- Modes: M1 delete everywhere; M2 delete mid-word only; M3 split the word at the glyph; M4 delete at word edges only.
- Self-tests passed: transforms correct; every planted text restored exactly by its matching mode; the clean Voynich text reproduces the round-15b feature vector exactly (nearest Classical Chinese, D = 1.443, tau = 1.090).
- Measures: round-15b battery imported unchanged (F1-F7, F9; F8 weight 0; 30-seed nulls); core statistics from `vstats`/`lib10`; Zipf slope (top 100 ranks) and Heaps exponent newly defined.
- Compute: CPU only, 12 workers, 1,795 battery runs, 0 errors, ~100 min.

## Positive control (the gate)

Planting frequencies: 0.115%, 1.06%, 8.9% of glyphs (10th/50th/90th percentile of muted classes). Plant kinds and matching modes: mid-word (M1, M2); word edge (M1, M4); in place of a space, "join" (M3). The planted glyph competes in each seed with every real letter muted under the same mode.

| Cells | Passed (≥ 90% of seeds) | What beat the planted glyph |
|---|---|---|
| Bede | 14/15 | Only join/M3/low failed: muting g won all 30 seeds (+0.042 vs +0.024) |
| Dante | 7/15 | Low-frequency cells failed (q, o, e, m won); some median cells too (mid/M2 0.43, edge/M4 0.33, join/M3 0.00) |
| English | 3/15 | Every low and median cell failed: planted move −0.018 to +0.019 vs best real letter +0.04 to +0.11 (s, t, r, y); edge/high failed too (y won) |

All high-frequency cells passed except English edge (0.00 under M1, 0.07 under M4). Real-letter mutes of planted texts were approximated in feature space; against 698 exact runs the median error was 0.003 (median move 0.18), and seed-0 pass/fail agreed in 27 of 30 cells. The failure holds in the exact runs.

## Real-letter negative control

Improvement = distance to the nearest language before minus after muting (own corpus left out).

95th percentile of improvement over letters:

| | M1 | M2 | M3 | M4 |
|---|---|---|---|---|
| Bede | −0.003 | −0.003 | +0.017 | +0.008 |
| Dante | +0.016 | +0.052 | +0.020 | +0.037 |
| English | +0.073 | +0.069 | +0.035 | +0.021 |

Share of letters whose muting improves the distance:

| | M1 | M2 | M3 | M4 |
|---|---|---|---|---|
| Bede | 0% | 0% | 36% | 36% |
| Dante | 18% | 91% | 45% | 48% |
| English | 96% | 100% | 65% | 85% |

Nearest neighbours of the clean texts: Bede → Caesar 0.389, Dante → Old French 0.339, English → Old French 0.547 (English not in the pool). Moving toward "some language" reflects the pool layout, not whether a symbol is a letter.

## Not run after the gate

Random-deletion null; shuffled and Timm-style texts; Voynich itself. The analysis code with the full pass rule (z ≥ 3 with Holm, real-letter 95th percentile, core statistics) is committed; `252_run.py` refuses these stages while the gate stands failed.

## Candidates

None reported, none ruled out.

## Exploratory (not run; stop rule applied)

- dy/da merge: descriptive check of the project owner's premise only: EVA d 11,583 tokens, followed by y 55.3% and a 32.0%, in 32.3% of words, word-final 5.0%. Merging would make 10,112 merges.
- p→t, f→k: would touch 1,497 p and 421 f strokes incl. bench forms.

## Compatibility

`results25/compat_matrix.json`: M1-M4 combine with U1, U3, U4; with U2 only M1, M2. Round 25 used U1.

## Deviations (2026-11-21)

1. Measure 3 (round-23 frame scores) not applicable: round 23 passed no variant.
2. Inventory counted on the 34,873-token battery text; "q alone" = qo → o, its null replaces as many random glyphs with o.
3. Three planting frequency levels instead of one per glyph class (compute).
4. Added the "join" plant so M3 has a positive control.
5. Control scored two ways, both required: the literal wording and the round's own statistic (fixed in code before the run).
6. Real-letter mutes of planted texts approximated in feature space, checked against exact runs.
7. Pass-rule details set but never reached (Holm on one-sided normal p; control range = min-max of Bede/Dante/English; new Zipf/Heaps definitions).
8. Shuffled and fake nulls planned at 10 seeds, never run.
9. English: UD EWT train, lowercased, a-z only, on the 15b skeleton (seed 15999).
10. Stop applied to exploratory runs.

## Lesson for a rerun

The language-distance statistic is the wrong yardstick for "is this a linker". A rerun needs a statistic that the planted control passes in all three languages before any Voynich number, e.g. the restoration of word-level structure (type/token, word-length distribution, within-line repeat profile) rather than nearness to a language pool.

Files: `scripts25/` (m25.py, 250-255), `results25/` (pc_verdict.json, negative_control.json, inventory.json, compat_matrix.json, selftest.json, muting_effects.png).
