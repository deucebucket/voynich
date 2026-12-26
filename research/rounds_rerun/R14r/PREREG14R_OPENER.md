# PREREG14R: paragraph-opener once-only rate (rule-10 rerun of round 14)

Status: written and committed before any Voynich cell of this round was evaluated. Never edited after results exist;
changes go in `PREREG14R_ADDENDUM_A.md`. Scripts: `rounds_rerun/R14r/scripts/` (`stats14r.py`, `r14r_run.py`).
Results: `results14r/eval_14r.json` (the folder the ledger reads), report `rounds_rerun/R14r/REPORT14R.md`.

## 0. Disclosures (before the design)

- While building the pipeline the full script `r14r_run.py --scale ci` was started once on the real transcriptions
  before this file was committed. It was stopped within about two minutes, wrote nothing, and its output was never
  read. No Voynich number of this round has been seen. The pipeline has been tested only on non-Voynich texts (the
  language, encrypted, Timm and shuffled controls) and on planted data built from within-page shuffles.
- For round 19r (a separate prereg) the author printed raw counts of adjacent identical words for four
  transcriptions while checking the token format. That is not a round 14 number.
- Round 14's own numbers are known from `scripts14/REPORT14_RARE_WORDS.md` and are used below only to size the test.

## 1. What is rerun and why

- Original: `scripts14/REPORT14_RARE_WORDS.md`, criterion C1 and C5: the once-only share of paragraph-first words is
  0.490 against a within-page shuffle mean of 0.146 (z +29.4, 712 paragraphs; Currier A +11.4, B +22.5; hands 1-3
  +11.8, +18.7, +16.6). One transcription (ZL via lib10), one word segmentation, 30 seeds, single-draw planted
  controls, a reversal gate of "3 of 4" language texts, and N4 (the decoration test) failed by the letter (z +3.6).
  The hypothesis is the owner's; the wording is referenced to the ledger's Research Questions sheet and is not repeated.
- Scope-review row (round 14): "Opener once-only rate on RF, IT and v101 transcriptions and 2 carvings; 200+ shuffle
  seeds with saved draws; 30 seeds per planted control at 100/50/25/10%; replace the 3-of-4 reversal gate with all
  four; add encrypted-Latin and Timm controls; split the ledger row into the effect and the name/title/key nulls."
  Current grade Holds; recommended Partial Support, restoring Holds for the opener effect after this rerun.
- Constraint: C12 (R91, K01, K02, K28), "Paragraph openers are unique and do not set paragraph alphabet or reading
  order". This rerun tests only the "openers are unique" part (the opener once-only excess). The key-indicator tests
  (round 14 test 5) and the name, title and label nulls (N1-N3) are not rerun here; see section 9.
- Statistic, defined by the original function it reuses: `once` at position `P_first` of
  `scripts14/positional/profile.py` / `positions.py`. `stats14r.once_pi` expresses it on a `lib_r10.frame.Frame`
  (paragraph-first tokens of paragraphs with at least 5 words; share whose word type occurs once in the stratum).
  Equivalence is a gate (G-EQ): identical to `profile_stat(tokens)["all|P_first|once"]` to 1e-12 on the four language
  texts, the Timm fake and the shuffled Voynich (checked before this commit on Bede, Decameron, the Timm fake and the
  shuffled Voynich: exact agreement).
- Companion (descriptive, not in the verdict): `once_strip`, the same share after the leading gallows letter of
  paragraph-first words is removed (`p`/`t` deleted, `pch`/`tch` reduced to `ch`) and the text recounted. This is the
  "strict" arm of round 14's N4 de-decoration written on word strings, so it does not depend on the glyph carving.
  EVA transcriptions only (ZL, RF, IT); not defined for v101.

## 2. Cells

Carving. `once_pi` and `once_strip` are functions of word identity, so they are invariant under the glyph carving
(glyph, s3, stolfi, raw). They are therefore not crossed with glyph carvings; gate G-INV checks that ZL gives the
same `once_pi` under the four carvings. The carving that does change the data is the word segmentation: the
`split` policy (uncertain spaces are word breaks, as lib10) and `merge` (uncertain spaces joined). Those are the two
"carvings" of this rerun. IT has no uncertain spaces (its split and merge token streams are identical), so IT has one
policy.

| Block | Transcription | Policy | Strata | Statistics |
|---|---|---|---|---|
| 1 | ZL | split | all, Currier A, B, hands 1-5, 7 sections | once_pi, once_strip |
| 2 | ZL | merge | all, Currier A, B | once_pi, once_strip |
| 3 | RF | split | all, Currier A, B, hands 1-5 | once_pi, once_strip |
| 4 | RF | merge | all, Currier A, B | once_pi, once_strip |
| 5 | IT | split | all, Currier A, B, hands 1-5 | once_pi, once_strip |
| 6 | v101 (gc) | split | all, Currier A, B, hands 1-5 | once_pi |
| 7 | v101 (gc) | merge | all, Currier A, B | once_pi |

Strata are whole pages (hand, Currier language and section are page-level). A stratum under 500 tokens is not tested.

Primary (confirmatory) family, Holm over 6 cells: ZL, split, `once_pi`, strata all, Currier A, Currier B, hand 1,
hand 2, hand 3. Everything else is robustness or descriptive. Holm is also reported over every tested cell of the
file (`p_holm`, family about 85; with 3,000 draws the empirical floor 1/3,001 times 85 is 0.028, so the family is
feasible).

Replication criterion (stated in advance, no "k of n"): the effect replicates across transcriptions and
segmentations only if all of the following cells have the same sign (once-only share above the within-page null) and
`p_emp < 0.05`: RF, IT and v101, split, strata all / Currier A / Currier B (9 cells); ZL, RF and v101, merge, stratum
all (3 cells).

## 3. Power and sample size (rule 10)

- Effect that matters: half of round 14's pooled excess, 0.172 over the within-page null 0.146 (once-only share
  0.318). Two-sided alpha 0.05 / 85 (Holm over the whole file), power 0.90, one-sample proportion test:
  **111 paragraph starts** (`n = ((z_a sqrt(p0 q0) + z_b sqrt(p1 q1)) / delta)^2`). For the original effect itself the
  need is 30; the pilot-z route from round 14's z +29.4 on 712 starts gives 19.
  `lib_r10.power.n_for_power_proportions` (two-sample, conservative) gives 266 per group at the half effect and is
  not used. A stratum with fewer than 111 P_first starts is labelled **pilot / descriptive in advance** (cell field
  `pilot`); its numbers are reported and not used in the verdict. From round 14's counts that already covers hands 4
  and 5 and the biological, pharmaceutical, text-only and cosmological sections; the script applies the rule to the
  counts of each transcription.
- Planted controls (section 5) are sized to show where detection fails, including effects below 10%.

## 4. Nulls and controls

- Null: within-page word shuffle (round 14's headline null; `lib_r10.frame`, seeded, every draw saved). 3,000 draws per
  Voynich cell (p-values, Holm), 200 per control cell, 1,000 per natural-segmentation control, 200 per detection null.
  Seeds `14000 + s` for cells, fixed in the script. Saturation is flagged (`saturated`); none expected.
- Controls, built by `lib_r10.controls.load_set` in the same call as each Voynich block, cut to each stratum through
  the skeleton metadata: Bede, Caesar, Dante, Decameron (matched skeleton, equal token count), substitution-encrypted
  Latin (seed 1), Timm-style fake (seed 8), within-page shuffled Voynich (seed 20261117). All seven, in every cell.
- Expected behaviour of each control for `once_pi` (before running): no paragraph-opener excess in any of them,
  |z| < 4.

| Control | Expected `once_pi` |
|---|---|
| Bede, Caesar, Dante, Decameron on the Voynich skeleton | opener words are arbitrary text words: share equals the null, \|z\| < 4 (round 14: \|z\| <= 2.8) |
| Encrypted Latin | same word structure as Bede: same z as Bede, \|z\| < 4 |
| Timm fake | words are one-edit copies, once-only is high everywhere (about 0.40 at openers) but position carries nothing: \|z\| < 4 |
| Shuffled Voynich | is the null shape: \|z\| < 4 |

- Natural-segmentation reversal controls (round 14's "languages show the reverse"): the four language texts in their
  natural paragraphs, `once_pi` against a 1,000-draw within-page null. The 3-of-4 reversal gate is **replaced** by one
  gate per text that no text shows an opener excess (z < 4). The sign (whether the share falls below the null, as round
  14 found for three of four) is reported and is not a gate; round 14's own Decameron value was +0.2, so a gate on
  "z <= 0 for all four" would be a claim the original did not support.

## 5. Positive and negative controls (planted), 30 seeds per effect, every seed reported

Base: ZL (split), within-page shuffled per seed (so unplanted data are exactly the null shape).
- Titles: round 14's own planter `positional.controls.inject_titles(mode="replace")` (a unique name-shaped token
  replaces the paragraph-first word) at 1, 2, 5, 10, 25, 50 and 100% of paragraph starts. Detection: z > 4 against a
  200-draw within-page null of the planted text (round 14's C1 rule).
- Decoration: round 14's `decorate_starts` with the glyph `p` prefixed to paragraph-first words at 25, 50 and 100%.
- False-positive rate: from effect 0 (shuffled ZL, same seeds) and from each of the six negative controls (Bede,
  Caesar, Dante, Decameron, encrypted Latin, Timm) on the same seeds; maximum 0.10.
- Curves are reported for `once_pi` (titles, decoration) and for `once_strip` (titles, decoration). The minimum
  detectable effect is the smallest planted effect detected in at least 90% of 30 seeds (`power.power_curve`).

## 6. Gates (each evaluated on its own; every run recorded; no k-of-n, no best run)

| Gate | Threshold | Runs |
|---|---|---|
| G-EQ `once_pi` equals round 14 `profile_stat` | abs diff <= 1e-12 | 6 non-Voynich texts |
| G-INV `once_pi` identical under glyph, s3, stolfi, raw | identical | ZL split all |
| G-NC one gate per control (7 gates) | `once_pi` \|z\| < 4 | every non-pilot cell of the file |
| G-NAT one gate per language text (4 gates) | natural paragraphs, z < 4 | 1 run each |
| G-PCT titles at 100%, 50%, 25% (`once_pi`) | detection >= 0.90 of 30 seeds | 3 runs |
| G-PCS titles at 100%, 50% (`once_strip`) | detection >= 0.90 | 2 runs |
| G-PCD decoration at 100%: `once_pi` detected, `once_strip` not | >= 0.90 and <= 0.10 | 2 runs |
| G-FPR effect 0, and each of 6 negatives (7 gates) | detection rate <= 0.10 | 7 runs |

The 10%, 5%, 2% and 1% title plants and the 25% / 50% decoration plants are reported, not gated: they locate the
edge of detection. A gate failure is reported by name.

## 7. Verdict (fixed in advance)

- BLIND: any gate fails (the failed gates are named; no verdict on the effect).
- DOES_NOT_REPLICATE: all gates pass and the ZL split all-stratum primary cell has z <= 4 or primary-family
  `p_holm >= 0.05`.
- REPLICATES: all gates pass; all six primary cells have z > 4 and primary-family `p_holm < 0.05`; and every cell of the
  replication criterion (section 2) passes.
- NARROWER: all gates pass, the ZL all-stratum cell passes, and at least one other primary cell or replication cell
  fails. The report names every failing cell and transcription.
- Pilot cells are never required for REPLICATES. The residual (`once_strip`) cells are descriptive; the report gives the
  share of the excess removed by stripping, (excess_raw - excess_strip) / excess_raw, from the observed values and null
  means, and says whether the stripped residual stays above its null (z > 4).
- Wording of the grade statement: REPLICATES supports restoring Holds for the opener effect only; NARROWER or
  DOES_NOT_REPLICATE keeps Partial Support or lowers it; BLIND leaves the grade unchanged.

## 8. Runtime

Full scale: seven grid blocks in at most 4 worker processes (about 10-20 minutes) plus four planted-control curves
(about 10-15 minutes), on the shared machine.

## 9. Not rerun, and why

Round 14's name, title, label and key-indicator nulls (N1, N2, N3, test 5, the post-hoc start-bound vocabulary) are
not rerun in this round. The ledger row is split into the opener effect (graded by this rerun) and those nulls (keep
the original MIXED grade). The decoration test N4 is represented only by the descriptive `once_strip` residual; its
failed-by-the-letter threshold (z +3.6 against 4) is not recomputed.

## 10. Deviations

None at registration.
