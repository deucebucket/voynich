# Round 14r: paragraph-opener once-only rate, rule-10 rerun of round 14

Preregistration: `rounds_rerun/R14r/PREREG14R_OPENER.md` (committed before any Voynich cell was evaluated, commit 42af9b59).
Code: `rounds_rerun/R14r/scripts/` (`stats14r.py`, `r14r_run.py`, `r14r_tables.py`). Results: `results14r/eval_14r.json`
(81 tested cells, every null draw saved, schema `lib_r10/results/v1`) and `results14r/eval_14r.md`. Full counts: 3,000 draws per
Voynich cell, 200 per control cell, 1,000 per natural-segmentation control, 200 per detection null, 30 seeds per planted effect.
No meaning is assigned to any word; the numbers say only that paragraph-first words are unlike the rest of the text in the
way the statistic measures.

## Verdict: REPLICATES (opener effect only)

All 27 gates passed, every one on its own. The six primary cells (ZL, split spaces, once-only share of paragraph-first words
against a within-page shuffle: all pages, Currier A, Currier B, hands 1, 2, 3) each have z between +15 and +28 and a
primary-family Holm p of 0.0020 (the floor of 3,000 draws; every cell's empirical p is 1/3,001, no shuffle draw reached the
observed value). Every replication cell (RF, IT and v101, split, all / A / B, nine cells; ZL, RF and v101 with uncertain
spaces merged, three cells) has the same sign and p_emp = 0.0003. Round 14's headline (0.490 against 0.146, z +29.4) is
reproduced on a second and third transliteration and on a different alphabet.

What this does not cover: the name, title, label and key-indicator nulls of round 14 (N1-N3, test 5) were not rerun; see
"Constraint and grade".

## Primary cells (ZL, split spaces, `once_pi`; 3,000 draws; p_emp floor 0.00033)

| Stratum | P_first starts | observed | within-page null | z | p_holm (primary 6) | p_holm (all 81 cells) |
|---|---|---|---|---|---|---|
| all | 738 | 0.508 | 0.149 | +27.9 | 0.0020 | 0.027 |
| Currier A | 234 | 0.598 | 0.201 | +15.4 | 0.0020 | 0.027 |
| Currier B | 478 | 0.546 | 0.154 | +24.3 | 0.0020 | 0.027 |
| hand 1 | 227 | 0.604 | 0.201 | +15.3 | 0.0020 | 0.027 |
| hand 2 | 161 | 0.627 | 0.165 | +16.1 | 0.0020 | 0.027 |
| hand 3 | 293 | 0.580 | 0.199 | +17.0 | 0.0020 | 0.027 |

(Round 14: 0.490 vs 0.146, z +29.4; A +11.4, B +22.5; hands +11.8, +18.7, +16.6, from 30-seed nulls on its own corpus. The
harness takes word-type counts inside each stratum and uses 3,000 draws, so the z values are not directly comparable; the
excess over the null is 0.36 to 0.46 in every primary stratum.) The sample-size rule (111 starts for 90% power at half the
original excess, alpha 0.05/85) is met by all six; hands 4 and 5 (28 and 16 starts), the biological, pharmaceutical,
text-only and cosmological sections (86, 44, 31, 23 starts) are pilot cells and are descriptive only (hand 4 and the
cosmological section do not reach p < 0.05; hand 5 has 16 starts).

## Across transcriptions and space policies (stratum all; z / observed vs null)

| Transcription | split | merge (uncertain spaces joined) |
|---|---|---|
| ZL | 0.508 vs 0.149, z +27.9 | 0.566 vs 0.189, z +27.4 |
| RF | 0.562 vs 0.180, z +27.6 | 0.569 vs 0.188, z +26.7 |
| IT | 0.456 vs 0.148, z +23.7 | identical to split (no uncertain spaces) |
| v101 (GC) | 0.523 vs 0.173, z +26.5 | 0.572 vs 0.206, z +25.3 |

By dialect and hand the other transcriptions give the same pattern (RF A +14.5, B +23.6; IT A +14.2, B +20.9; v101 A +14.6,
B +22.9; hands 1-3 +13.6 to +16.8 in every transcription). The glyph carving cannot matter for this statistic and does not:
ZL gives the identical value under glyph, s3, stolfi and raw carvings (gate G-INV); the word-space policy is the carving
that changes the data, and the effect is slightly larger in share with spaces merged.

## Controls (all seven, in every cell)

`once_pi` z for the all stratum (full table in `results14r/eval_14r.md` and the run output): across the seven blocks Bede
-0.2 to +0.7, Caesar -1.4 to +1.1, Dante -1.8 to +1.3, Decameron -0.4 to +0.8, encrypted Latin = Bede, Timm fake -0.7 to
+0.6, shuffled Voynich -1.1 to +0.7. Gate G-NC held in all 35 non-pilot cells for each of the seven controls (largest |z|
below 4; none close).

Natural-segmentation language texts (round 14's "languages show the reverse", 1,000 draws): Bede -4.6, Caesar -3.6, Dante
-8.1, Decameron -0.1 (round 14: -4.8, -3.3, -9.4, +0.2). Each text passes its own no-excess gate (z < 4); all four are at or
below the null, so the reverse holds for all four, not three of four. The sign was not a gate (section 4 of the prereg).

## Planted controls (30 seeds per effect, base = within-page shuffled ZL)

| Planted | Statistic | Detected / 30 at 1, 2, 5, 10, 25, 50, 100% |
|---|---|---|
| unique titles | `once_pi` | 0, 0, 6, 29, 30, 30, 30 |
| unique titles | `once_strip` | 0, 0, 5, 29, 30, 30, 30 |
| `p` prefix on openers | `once_pi` | 25%: 30, 50%: 30, 100%: 30 |
| `p` prefix on openers | `once_strip` | 25%: 0, 50%: 0, 100%: 0 |

The edge of detection is 5 to 10% of openers carrying a unique token (6 of 30 at 5%, 29 of 30 at 10%; the 25 / 50 / 100%
levels the original gated on are all 30 of 30). The false-positive rate is 0 of 30 for effect 0 and for each of Bede,
Caesar, Dante, Decameron, encrypted Latin and the Timm fake. The decoration plant is removed completely by the strip
(0 of 30 detected after stripping, 30 of 30 before), which validates the decomposition below.

## Decoration split (descriptive, `once_strip`)

Stripping the leading gallows letter (`p`, `t`; `pch`, `tch` to `ch`) from paragraph-first words and recounting leaves the
opener excess significant everywhere it can be tested: ZL all 0.355 vs 0.145 (z +16.6), RF +16.8, IT +13.9. The share of the
excess that the strip removes (excess_raw minus excess_strip, over excess_raw) is 41% (ZL), 39% (RF), 42% (IT) for all pages,
and 31% to 51% by dialect (A lower, B higher). Round 14's strict arm removed 50% against a different baseline (the
line-first level), so the two figures are not the same quantity. Reading: about 40% of the opener once-only excess is the
removable gallows decoration and about 60% remains after it, in all three EVA transcriptions. N4's threshold failure in
round 14 (z +3.6 against 4) is not recomputed here.

## Constraint and grade

- C12 (R91, K01, K02, K28), "Paragraph openers are unique and do not set paragraph alphabet or reading order": the first
  clause (the opener once-only excess) now stands on three transliterations, two space policies, both dialects and hands
  1-3, with all seven controls clean and detection shown down to 10% of openers. K01's own caveat (no second
  transliteration) is removed. The second clause (they do not set the paragraph alphabet or reading order) rests on round
  14's test 5 and later rounds, none of which this rerun touches.
- Grade. The opener effect stands as **Holds** (the original grade was Holds, recommended Partial Support until this rerun).
  The row should be split: the opener effect (this rerun, Holds) and the name / title / key nulls (round 14 N1-N3 and
  test 5, original MIXED grade, unchanged and not rerun here). The decoration account remains a partial one: about 40% of the
  excess is removable decoration, the rest is not.

## Deviations and limits

- None from the preregistration. The statistic is the opener's once-only share at P_first (paragraphs of at least five
  words), which is what round 14 used; the equivalence gate agrees with the original function to 1e-12 on six non-Voynich
  texts.
- The pipeline start before the prereg commit, described in section 0 of the prereg, produced no output and no number.
- The harness Holm family has 81 cells (the prereg said about 85); every non-pilot cell has p_holm < 0.05.
- Tokens are the ZL, RF, IT and v101 running text (labels, circles and radii excluded); IT hand 4 (489 tokens) is below the
  500-token minimum and is not tested. Sections other than ZL were not run.
- Nothing here tests whether the openers are titles or names; the planted-title control shows only that a unique token at
  10% or more of openers would be seen.
