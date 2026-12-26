# PREREG51R: line-start prefix and first-glyph alternation (rule-10 rerun of round 51, parts A2, D1, A3)

Written 2026-11-28 and committed before any round-51r Voynich number is computed. Never edited after results
exist; changes go in `PREREG51R_ADDENDUM_A.md`. Scripts `rounds_rerun/R51r/scripts/`, results `results51r/`
(round key `51r`), report `rounds_rerun/R51r/REPORT51R_LINE_START_RERUN.md`. No decipherment is claimed and no
meanings are assigned.

## 1. What is rerun and why

- Original: `scripts51/PREREG51_LINE_START_TWINS.md`, `scripts51/REPORT51_LINE_START_TWINS.md`,
  `results51/partA.json`, `results51/alternation.json`. Supports C3a / C3c (K44: line-start front unit with bare
  stems depleted; first glyphs of adjacent lines alternate, "exploratory, not certified") and C1 (K42).
- Scope review (round 51), rerun_what: "alternation (C3c) with >=1,000 perms per stratum, Holm, 4 transcriptions
  and two carvings; prefix test separately in A and B (17 of 20 types are Currier B only)". Reason: "the break
  null is solid ... the prefix reading is not separated from a line-start vocabulary and rests almost wholly on
  Currier B". Also flagged: the preregistered shuffle gate failed (PSTRIP +2.04 against |z| < 2) and the verdict
  was kept; the alternation (D1) was added after the prereg; strata used 300 permutations.
- The line-break null (A3, C1 claim) is kept as its own family here and is not mixed into the C3 Holm family.
  Its full rerun with edge stripping is round 70r.
- Statistics, imported (`importlib` of `scripts51/511_lineinit.py` and `scripts51/515_alternation.py`), not
  reimplemented:
  * **ALT1** (C3c): `515.repeat_test(line_rows(tokens, first_unit), lag=1)`: share of consecutive
    non-paragraph-initial line pairs on a page whose first words share the first unit; null = first units
    permuted among the page's qualifying lines with the pair structure fixed. Two-sided (round 51 D1).
    Secondary: lag 2 (ALT2), lag 1 with line-initial-excess units removed (ALT1_noexc), lag 1 including
    paragraph starts (ALT1_pi), unit after the first unit (ALT1_rem).
  * **PSTRIP** (C3a): `511.A2Data`: share of line-first words (>= 2 units, eligible lines) whose remainder after
    the first unit occurs >= 2 times at line-middle positions; null = word order permuted within each line
    (`A2Data.perm`). One-sided greater (round 51 rule z >= 3). Secondary: VNEW, PLINE (same null).
  * **A3** (C1, separate family): `511.a3` C1 MI (last unit -> first unit), C2 join, C3 copy; null = next-line
    first words permuted among the page's breaks.
  * A1 enrichment (`511.enrich`, round-19 rule) per stratum: descriptive only.
  The rerun wraps these functions only to keep every permutation draw (`null_values`); the permutation is the
  same. `repeat_test` keys first units with Python's salted `hash()` but compares them only for equality, so the
  result does not depend on PYTHONHASHSEED; the rerun keys them with `lib_r10.fixhash.stable_hash` anyway.

## 2. Rule-10 checklist

Data and scope
- [x] Transcriptions: **zl** (primary), **it**, **rf**, **gc** (the four main transcriptions). cd (41% of lines)
      and fg (75%) are not run: their partial coverage removes whole line neighbourhoods, which changes which
      lines are consecutive (ALT1) and which words are line-first.
- [x] Carvings: `glyph` (primary) and `s3` (round 8: splits word-initial dch/tch/sch/pch/fch into d/t/s/p/f + ch,
      keeps qo; this is the round-98 correction of the prefix carving) on zl, it, rf; `raw` on gc (v101 native
      symbols, EVA carvings do not apply). Spaces `split`; zl / glyph / `merge` pooled as one robustness cell.
- [x] Strata: all; Currier A, B; hand 1-5; sections herbal, stars, biological, pharmaceutical, text_only.
      Minimum: 60 eligible lines (round 51); cells under that are reported only.
- [x] View `running`.
- [x] Power (`lib_r10.power.n_for_power_from_pilot`, round-51 effect as pilot, alpha 0.05/11 = the primary Holm
      family; ALT1 two-sided, PSTRIP one-sided), zl line / pair counts from `lib_r10.transcriptions`:

| cell | ALT1 pilot z (pairs) | n for 90% | available | power | PSTRIP pilot z (lines) | n for 90% | available | power |
|---|---|---|---|---|---|---|---|---|
| all | -11.2 (2,642) | 363 | 2,644 | 1.00 | +9.0 (3,305) | 627 | 3,306 | 1.00 |
| Currier A | -9.5 (1,083) | 207 | 1,083 | 1.00 | +4.3 (1,277) | 1,062 | 1,277 | 0.95 |
| Currier B | -6.9 (1,518) | 549 | 1,520 | 1.00 | +6.8 (1,970) | 655 | 1,971 | 1.00 |
| hand 1 | -9.4 (1,017) | 198 | 1,017 | 1.00 | +4.9 (1,204) | 771 | 1,204 | 0.99 |
| hand 2 | -6.5 (906) | 369 | 906 | 1.00 | +4.3 (1,044) | 868 | 1,044 | 0.95 |
| hand 3 | -3.3 (596) | 942 | 598 | 0.67 | +6.2 (887) | 355 | 888 | 1.00 |
| hand 4 / 5 | -1.5 / -0.8 (42 / 62) | 321 / 1,666 | 42 / 62 | 0.09 / 0.02 | +2.1 / +0.9 (60 / 78) | 210 / 1,480 | 60 / 78 | 0.30 / 0.04 |

  (computed at alpha 0.05/12; the family of 11 is slightly less strict.) **ALT1 hand 3, hands 4 and 5 (both
  statistics) are below 90% and are descriptive**; sections are robustness cells.

Controls, `lib_r10.controls.load_set(transcription, carving)`, cut to the stratum through skeleton metadata,
1,000 permutations each, in every cell. Expected behaviour (round 51 values in brackets):

| control | ALT1 expected | PSTRIP expected |
|---|---|---|
| latin_bede, latin_caesar, italian_dante, italian_prose | no avoidance (Bede +0.4, Dante -1.2) | no excess (Bede -0.9, Dante +0.1) |
| latin_encrypted | as Bede | as Bede |
| timm_generated | no avoidance (round 51: +5.1, repetition) | no excess (-1.5) |
| voynich_shuffled (30 seeds, 20261117 + k) | no avoidance | no excess (round 51 single seed +2.04: the failed gate) |

Gates on controls (each on its own; Holm because 84 control checks at 5% would fail by chance):
- **K-<control>-<stat>**: in the primary cells (zl / glyph x the 11 primary tests), a language / encrypted / Timm
  control fails if it shows the Voynich-direction effect (ALT1: z < 0; PSTRIP: z > 0) with Holm-adjusted p <= 0.05,
  Holm over all control checks of that statistic in the primary cells.
- **SH-<stat>**: the shuffled Voynich over 30 seeds in each primary cell: share of seeds with p_emp < 0.05 in the
  Voynich direction <= 0.10 and median z within +-1. (This replaces round 51's single-seed |z| < 2.)

Nulls
- [x] Voynich cells: 2,000 permutations (>= 1,000 per stratum), every draw saved. The primary family of 11 has
      floor 1/2,001 < 0.05/11. Seeds: ALT 5150 + lag, PSTRIP 5110, A3 5120 (round 51's seeds).
- [x] Saturation flag checked (shares 0.07-0.8, far from bounds).

Positive and negative controls (power curves, `lib_r10.power.power_curve`, 30 seeds each, effects 0.02, 0.05,
0.10, 0.25, 0.50 and 0 = false-positive rate), base = within-page shuffled zl / glyph Voynich (shuffle seed = plant
seed), run on the pooled corpus and on Currier A:
- [x] **PC-ALT** (round 51 ALT scribe at rate e): each eligible line gets, with probability e, an opening unit from
      {p, t, s, d, y} (round-51 weights) different from the previous line's first unit. Detection: ALT1 z < 0 and
      two-sided p_emp < 0.05, 1,000 permutations.
- [x] **PC-PSTRIP** (round 51 SIGN scribe at rate e): first word of each eligible line gets, with probability e, a
      prefix from {p, t, s, d, y}. Detection: PSTRIP z > 0 and one-sided p_emp < 0.05, 1,000 permutations.
- [x] **NC-LEX** (round 51 LEX scribe, rate 0.3, 30 seeds): detection rate of PC-PSTRIP's rule must be <= 0.10.
- Gate per curve: rate >= 0.90 at e = 0.50 and false-positive rate <= 0.10.

Decision rules (per constraint; every gate on its own)
- **Primary family** (Holm on p_emp, 11 tests): zl / glyph / split: ALT1 in all, A, B, hand 1, hand 2; PSTRIP in
  all, A, B, hand 1, hand 2, hand 3.
- **Full grid** (everything else, all statistics incl. secondary, all transcriptions, carvings, strata): Holm on
  the parametric p_z (stated in advance: the grid has several hundred tests).
- **A3 family** (C1, separate): C1 MI, C2 join, C3 copy in zl / glyph all, A, B, hands 1-3 and it, rf, gc pooled,
  Holm over that family on p_emp (2,000 permutations).
- A primary test **replicates** if each of it / glyph, rf / glyph, gc / raw and zl / s3 shows, in the same stratum,
  the same sign and p_emp < 0.05 (each one, not k of n).
- **C3c (ALT1)** and **C3a (PSTRIP)**, separately:
  * REPLICATES: every gate passes; the pooled test is Holm-significant in the original direction and replicates;
    every powered primary stratum of that statistic is Holm-significant and replicates.
  * NARROWER: gates pass; pooled Holm-significant and replicates; at least one powered stratum does not (named).
    For C3a the Currier A and Currier B cells are stated separately whatever the outcome.
  * DOES_NOT_REPLICATE: gates pass; the pooled test is not Holm-significant or does not replicate in one of the
    four alternatives (named).
  * BLIND: a positive-control curve gate, NC-LEX, a K gate or an SH gate of that statistic fails.
- **A3 (C1)**: "break null replicated" if no A3 test is Holm-significant positive in its family and the pooled
  C1 MI |z| < 2 in each of zl, it, rf, gc; otherwise the hit is named.

## 3. Runtime

Round 51 D1: 11 corpora at 2,000 permutations in minutes. Here about 7 transcription x carving blocks x 15 strata
x (Voynich + 7 controls) at 1,000-2,000 permutations, 30-seed shuffles in 11 primary cells, 4 power curves of
180 runs: about 1-2 h on 4 cores, nice 10.

## 4. Deviations

None at registration.
