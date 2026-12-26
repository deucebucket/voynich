# Round 51r: line-start prefix and first-glyph alternation (rule-10 rerun of round 51, parts A2, D1, A3)

Prereg `rounds_rerun/R51r/PREREG51R_LINE_START_RERUN.md` (commit 4826c7da, pushed before any round-51r Voynich
number). Scripts `rounds_rerun/R51r/scripts/` (`common51r.py`, `51r1_grid.py`, `51r2_seeded.py`, `51r3_verdict.py`);
results `results51r/` (`grid_<tid>_<carving>_<spaces>.json` in the lib_r10 schema with every permutation draw,
`seeded.json`, `eval_51r.json`, `tables.md`). Round 51's own functions were imported (`scripts51/511_lineinit.py`,
`scripts51/515_alternation.py`); the draw-keeping wrappers were checked against the originals on the same seeds
(`check_equivalence`, exact). No meanings are assigned; results are numbers against controls.

## Verdict

- **C3c (first-glyph alternation of consecutive lines): REPLICATES.** Consecutive non-paragraph-first lines share
  their first unit 7.6% of the time against 14.7% under the within-page line permutation (zl / glyph, 2,644 pairs,
  z -11.4, 2,000 permutations, Holm p 0.0055 = the floor of an 11-test family). Every powered primary stratum is
  Holm-significant and replicates with the same sign and p < 0.05 in each of it / glyph, rf / glyph, gc / raw and
  zl / s3: Currier A -9.3 (it -9.7, rf -8.8, gc -9.4, s3 -9.5), Currier B -6.8 (-7.0, -5.9, -7.5, -7.3), hand 1 -9.4
  (-9.7, -8.6, -9.2, -9.5), hand 2 -6.6 (-6.6, -6.2, -7.1, -6.9); pooled it -11.6, rf -10.1, gc -12.0, s3 -11.9, merge
  -11.4. Hand 3 (descriptive, 67% power) -3.0, in every transcription -2.4 to -3.5. Lag 2 is again above chance
  (+3.7 pooled). It survives removing the line-initial-excess units (ALT1_noexc -12.2) and including paragraph starts
  (-12.4); the unit after the first shows none in Currier B (+0.6) and a weak one in A (-2.8). Every control gate
  passes: no language, encrypted or Timm control shows avoidance after Holm (Timm leans the other way, +3.8 pooled),
  the 30 within-page shuffles give p < 0.05 in the avoidance direction in 0-3% of seeds with medians -0.01 to +0.16,
  and the planted ALT scribe is found in 30/30 seeds at a 50% rate (26/30 at 25%, 4-5/30 at 5-10%) with a 3%
  false-positive rate (Currier A: 30/30 at 50%, 0% false positives). Rule 10's fixes (1,000+ permutations per
  stratum, four transcriptions, two carvings, Holm, 30-seed shuffles) remove the reasons C3c was exploratory except
  its post hoc origin in round 50.
- **C3a (PSTRIP, line-first word = front unit + mid-line word): BLIND under the preregistered rule**, though every
  Voynich cell is significant. Two gates failed: (1) the planted SIGN scribe (a front unit added to any word) is not
  detected in Currier A at any rate (3/30 seeds even at 50%, median z +0.9, while pooled it reaches 30/30 at 50%);
  (2) the 30 shuffles give PSTRIP p < 0.05 in 5 of 30 seeds (17%) in Currier B against the 10% limit (other strata
  3-7%). The Voynich values: pooled 78.9% against 72.4% (z +8.6), Currier A +4.3, Currier B +6.8, hands 1-3 +4.8,
  +4.4, +6.4, each at the Holm floor and each replicating in it, rf, gc and zl / s3 (gc / raw Currier B is the
  weakest, +2.7). Under s3 (dch/tch split) the excess is larger (pooled +11.2, Currier B +9.7). Read with the failed
  gates, PSTRIP's within-line null is mildly anti-conservative in Currier B, and the statistic barely reacts to a
  front unit added to random words in Currier A, so the Currier A value (+4.3) is larger than any planted "prefix on
  any word" produces there: whatever drives it is not a free front unit, which is what round 72's stem selection
  says. The prereg makes this BLIND, not a rejection.
- **A3 break null (C1), separate family: replicated.** C1 MI z -0.32 (zl), -0.63 (it), -0.28 (rf), +0.48 (gc); no A3
  test is Holm-significant in its 15-test family (smallest 0.36: C3 copy z +2.21 zl pooled, +2.16 Currier A, as
  round 51's +2.2).
- **Prefix types by Currier language (descriptive, round-19 rule):** 20 enriched line-initial types pooled; Currier A
  2 (dchor, sho), Currier B 17 (saiin, dshedy, daiin, sain, sor, sol, sar, y, dchedy, dair, dain, tchedy, sair, tol,
  ykaiin, taiin, dor); unchanged under s3. The type-level prefix pattern is a Currier B pattern; the token-level
  excess (PSTRIP) is present in A as well.

Constraint impact. **C3c should rise from "exploratory, not certified" to certified** (replicates in every powered
stratum, four transcriptions, two carvings, all controls pass), with the stated caveat that its origin is post hoc.
**C3a stays at its present grade**: the Voynich numbers replicate everywhere, but this rerun could not certify
PSTRIP as an instrument (Currier A power, Currier B shuffle rate), so it adds no certification; the scope review's
question "prefix in A and B separately" is answered descriptively (token-level excess in both, type-level enrichment
almost only in B). **C1** gains another independent replication of the break null.

## Controls

| gate | rule | result |
|---|---|---|
| K language / encrypted / Timm, ALT1 and PSTRIP, 5-6 primary strata each | no Voynich-direction effect with Holm p <= 0.05 over the statistic's control checks | all 12 pass (ALT1 z -2.05 to +4.18, Timm positive; PSTRIP -1.90 to +1.19) |
| SH ALT1, 30 shuffles x 5 strata | share p < 0.05 in Voynich direction <= 0.10, abs median z <= 1 | pass (0-3%, medians -0.01 to +0.16) |
| SH PSTRIP, 30 shuffles x 6 strata | same | **fails in Currier B (17%)**; all / A / hands 3-7%, medians +0.02 to +0.29 |
| PC-ALT pooled / Currier A | rate >= 0.90 at e = 0.50, false positives <= 0.10 | pass / pass (30/30; FPR 0.03 / 0.00) |
| PC-PSTRIP pooled / Currier A | same | pass (30/30, FPR 0.10) / **fail (3/30, FPR 0.07)** |
| NC-LEX (line-start vocabulary, 30 seeds) | PSTRIP detection <= 0.10 | pass (0/30 pooled and Currier A) |

## Limits

- C3c's origin is post hoc (round 50 exploratory, added as round 51 deviation D1); this rerun is its first
  preregistered test.
- Hands 4 and 5 (42 and 62 pairs) and ALT1 in hand 3 are below 90% power and descriptive; sections are robustness
  cells (all Holm on p_z: 296 of 556 secondary tests significant, `eval_51r.json`).
- cd and fg not run (partial coverage breaks consecutive-line structure, prereg).
- PSTRIP's positive control in Currier A failing means the statistic is weakly sensitive there, not that the Voynich
  value is spurious; the reverse is also not shown.

## Deviations

None from the preregistered tests or criteria.
