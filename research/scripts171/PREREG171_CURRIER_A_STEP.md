> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 171: Does the line-break step (C1) exist in Currier A on the collider-immune statistic?

- **Issue**: `source issue #634` (lead T1-3 in `docs/leads/LEADS_2026-11-28.md`)
- **Date**: 2026-11-28. Written and committed before any Voynich number of this round is computed.
- **Scope**: numbers against controls only. No decipherment, no meanings.

## 1. Question

Round 126 certified a step in Currier B: the collider-immune interior statistic P stays flat
across in-line gap quintiles (+0.108 to +0.113 bits) and drops to null at drawing gaps (-0.072) and line breaks
(-0.048). In Currier A the same P row reads +0.057 (U), +0.006, +0.033, +0.044, +0.018, +0.022 across the line
and +0.039 (z +2.3) at the break, with a PC-SPLIT power of 40% for P. Is the step really absent in A, or is the
instrument blind there?

## 2. Statistics (reused from round 126, not redefined)

- **P** (`scripts126/common126.py`, `mi_int`, `eval_bin_metrics`): MI in bits between the penultimate unit of the
  left word and the second unit of the right word (`_` when the word has fewer than two units), minus the mean
  of the same MI after permuting the right-hand words within page. "Excess" = observed minus null mean.
- **W** (`AttestationIndex`): leave-one-page-out attestation rate of the (left word, right word) pair among
  ordinary certain in-line pairs, minus its exact permutation expectation (within-page right-word permutation).
- **Step** = excess(in-line) minus excess(line break), per stratum. In-line and break junctions are pooled over
  the stratum (no quintiles; the quintile curve is flat in round 126 and pooling is what gives A its power).
- **Interval**: page-cluster bootstrap of the step (resample pages with replacement, both sets together),
  600 replicates, null mean per replicate from 12 within-page permutations. Observed values use 499 permutations.

## 3. Two arms

- **Arm 1 (exact round-126 junction set)**: the 90 measured pages; in-line = certain non-joined spaces S, break =
  BRK records, exactly the `junctions_cache126` records (rebuilt by `common126.load_or_build_cache`).
  Strata: Currier A (this is Hand 1 only on these pages), Currier B, B by hand (2, 3, 5).
- **Arm 2 (text-only extension, all pages)**: `voynich_running`, corpus 10b. In-line = adjacent tokens in a line
  with `sa == certain`; break = last token of a line and first token of the next line on the same page; pairs
  touching a `brk`-flagged token are dropped. The same P and W definitions. This is not the round-126 page
  set; it is the lead's "text-only for all pages" extension and is labelled as such. Strata: Currier A, by
  hand (A/Hand 1 is the bulk; A/Hand 3 is the 753-token stars set, descriptive), B/Hand 2, B/Hand 3 (comparison).
  Hands with fewer than 30 break junctions are marked n/a and carry no verdict.

## 4. Controls and gates (run and audited BEFORE Voynich)

1. **Reproduction gate**: Arm 1 pooled in-line and break P excess for Currier B must match the round-126 quintile
   mean within 0.03 bits and the B break must be below the B in-line (the B step). Otherwise stop.
2. **Standard controls (Arm 2 skeleton, A-sized and full)**: Bede Latin, Dante Italian, substitution-encrypted Bede,
   Timm-style generated, within-page shuffled Voynich (20261117). Each is poured over the Voynich line skeleton
   (continuous text, so no line-composition). Required: shuffled Voynich step CI contains 0 and in-line and break
   excess within +-2 sd of 0; Latin, Italian, encrypted, Timm: step lower 95% bound not above 0 in at least 80%
   of 30 A-sized page draws (no step when text continues across the break).
3. **Own-shuffle null (>= 30 seeds)** for the observed step: within-page shuffle of right words, in-line and break
   sets separately, 40 seeds; report mean, sd, z, ratio of the observed step against the shuffled steps.
4. **Positive control, planted step (power analysis)**: take the A stratum, shuffle right words within page
   (in-line and break separately, so both excesses are 0 on expectation). Plant dependence in the in-line
   junctions only: with probability q the right word is redrawn from an empirical conditional
   (second unit given penultimate unit) taken from Currier B in-line junctions. q is calibrated so the mean planted
   in-line P excess equals each target level. Targets: (a) Currier A's own observed in-line P excess;
   (b) half of Currier B's in-line P excess; (c) Currier B's pooled in-line P excess ("B-size");
   (d) Currier B's step (in-line minus break). The break set is left unplanted. 40 seeds per level, the same
   decision rule as for the real data (step lower 95% bound above 0 and break within its own null,
   upper-tail p >= 0.05). A matching W plant (redraw the pair from a real in-line pair of another page,
   q calibrated to B's in-line W excess) is run with the same rule. 40 seeds also on the unplanted shuffle
   (false-positive rate; must be at most 10%).
5. **Line-composed fake and poured-text controls** use the same planted-step machinery (4); poured Latin and
   Italian must show no step (2).

## 5. Power gate and verdicts (per stratum, per arm, on P)

- **Power gate**: detection rate at the B-size planted step (level c) in at least 80% of the seeds, and false
  positive rate at most 10%. If the gate fails the stratum is `BLIND` and no null is claimed.
- **STEP (PASS)**: step lower 95% bound > 0 and break excess within its own null (upper-tail p >= 0.05) and the in-line
  excess is above its own shuffle null (p < 0.05).
- **NO_STEP_POWERED**: not STEP, and the power gate passes. This restricts C1 under P to Currier B.
- **BLIND**: not STEP and the power gate fails.
- **FAIL-INCONCLUSIVE guard**: if the in-line P excess itself is not above its null (p >= 0.05) there is no
  in-line dependence to close; the verdict is `NO_INLINE_DEPENDENCE` and the step question is moot for that stratum.
- W is reported with the same rule and its own power; it is secondary. The headline verdict for "C1 exists in
  Currier A on the collider-immune statistic" is the P verdict of Arm 1 and Arm 2 together. If the arms disagree the
  report says so and does not merge them.
- The anchored drawing-gap arm (D) is not run (round 126: fewer than 30 anchored junctions).
- No hand other than those listed is invented; hands with n < 30 breaks are n/a.
