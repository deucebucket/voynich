# Round 166 Addendum A: rank-1 decision rule (written after the preregistered controls failed; before any Voynich-vs-cipher number)

Merged before `1662_eval.py` was run. No Voynich glyph had been used as a query, and no Voynich-vs-cipher distance existed when this was written. The preregistration (`PREREG166_PROPOSAL_Y_CIPHER_GLYPH_SHAPES.md`, PR #598) is unchanged. **Its verdict stays the round's verdict.** This addendum adds a second, repaired verdict that is reported alongside it.

## What failed, and why (controls only)

The full preregistered controls (`results166/controls_166.json`, 30 PC seeds, 60 NC seeds) results:

| Control | Seeds | Preregistered rule rate | Gate | Median d (F1 / F2 / F3) | Median T / null mean (F1 / F2 / F3) |
|---|---|---|---|---|---|
| PC-ROTATED-COPY | 30 | **0.00** | >= 0.90 | 2.54 / 2.15 / 6.47 | 0.44 / 0.29 / 0.33 |
| PC-CROSSFONT | 30 | **0.00** | >= 0.80 | 1.85 / 1.54 / 6.21 | 0.57 / 0.39 / 0.48 |
| NC-PAIRS | 60 | 0.00 | <= 0.05 | | |
| PC-8-COPY (gallows T1) | 30 | **0.067** | >= 0.80 | 2.84 / 2.04 / 5.46 | 0.54 / 0.42 / 0.47 |
| PC-CURSIVE (gallows T2) | 30 | **0.00** | >= 0.80 | 1.68 / 1.17 / 1.98 | |
| NC-PAIRS-T2 | 60 | 0.00 | <= 0.05 | | |
| PC-PARTIAL 50% / 25% | 30 / 30 | 0.00 / 0.00 | not gated | | |
| NC-TARGET L / P | 31 / 31 | 0.00 / 0.00 | qualifier | | |

So the preregistered main status is **INSTRUMENT_BLIND (PC-ROTATED-COPY and PC-CROSSFONT fail); gallows T1 UNCERTIFIED; gallows T2 NOT_INTERPRETABLE**.

Why the instrument fails: the jittered copies are far closer to their source than any null alphabet is. The ratio T/null-mean is about 0.3-0.5, the empirical rank is first in every family, and d against F3 is 5-8. But the preregistered detection needs p_norm < 0.01/12, which means z < -3.15 against **each** family. Family F2 has only 8 pre-1450 sign systems, and they are very heterogeneous: neumes, merchants' marks with rings and shields, Hausmarken, runes, and others. That gives an sd of about 0.26-0.33, against about 0.1 for F1 and about 0.05 for F3. With that spread, even an exact rotated copy reaches only d of about 2 against F2. The normal-approximation p over a family of 8 cannot reach the Bonferroni level. The prereg's p_holm < 0.01 is also unreachable with any rank-based p over 93 alphabets, since the minimum p_emp is 1/94.

## The repair (rule A)

A *detection* (control) or a *SUPPORTED* call (evaluation), in a mode, requires both of the following:
1. **Rank 1 against every null alphabet.** The statistic is lower than every alphabet of F1 (25 scripts), F2 (8 systems) and F3 (60 synthetic). Equivalently, p_emp = 1/(N_f + 1) in each family, and the pooled p_emp is 1/94 = 0.0106 under exchangeability.
2. **d >= 0.8 against each of F1, F2 and F3** (unchanged from the prereg).

Everything else is unchanged: distances, families, complexity matching, k, B, seeds, statistics, the F4 and NC-TARGET qualifiers, the per-glyph table, and the control gates (PC-ROTATED-COPY >= 0.90, PC-CROSSFONT >= 0.80, NC-PAIRS <= 0.05, PC-8-COPY >= 0.80, PC-CURSIVE >= 0.80, NC-PAIRS-T2 <= 0.05).
- Rule-A **GEOMETRIC_COINCIDENCE**: in dihedral mode (gallows: the tier in question), the pooled p_emp over F1-F3 is >= 0.05, i.e. the target is not in the closest 5% of the 94.
- Anything else is **EXCESS_NOT_SUPPORTED**.

`scripts166/1663_addendumA_controls.py` re-decides the stored control rows under rule A. It computes no new distances. Output: `results166/controls_166A.json`.

Rule-A rates on the same stored rows (`controls_166A.json`):

| Control | Rule-A rate | Gate | Pass |
|---|---|---|---|
| PC-ROTATED-COPY | **1.00** (30/30) | >= 0.90 | yes |
| PC-CROSSFONT | **0.90** (27/30) | >= 0.80 | yes |
| NC-PAIRS | **0.00** (0/60) | <= 0.05 | yes |
| PC-8-COPY | **1.00** | >= 0.80 | yes |
| PC-CURSIVE | **0.60** | >= 0.80 | **no**, so Tier 2 is NOT_INTERPRETABLE |
| NC-PAIRS-T2 | 0.00 | <= 0.05 | yes |
| PC-PARTIAL 50% / 25% | 0.70 / 0.17 | not gated | |
| NC-TARGET L / P | 0.00 / 0.032 | qualifier (> 0.05 triggers) | not triggered |

Rule-A status: main arm **PASS**, gallows Tier 1 **PASS**, gallows Tier 2 **NOT_INTERPRETABLE**. Power statement fixed in advance: a rule-A null rules out wholesale borrowing (every glyph a copy, power 1.00) and is weak for half borrowing (0.70). It says nothing about borrowing of a quarter of the glyphs or fewer (0.17).

The multiplicity cost is stated in advance: 4 target x mode combinations at p_emp 0.0106 give a Bonferroni bound of 0.043 for the main arm. Rule A therefore claims at most the 0.05 level, not the 0.01 the proposal asked for.

## Deviations from the prereg text found while running the controls (no effect on any gate)

- **F1 has 25 scripts, not 37.** The prereg described the round-27/45 script pool as 37 scripts. On this machine, 25 scripts have fonts that cover at least 20 signs.
- **Deduplication merged nothing.** IoU >= 0.90 on 48x48 masks merged no Lavinde or Petrus sorts (294 -> 294, 32 -> 32). Repeated printed sorts differ by scan noise at that resolution. Repeated sorts stay in the target pool, which makes the target's random 20-subsets less diverse. That is conservative for a "closer" call.
- **`run_queries` uses 10 worker processes, not 15**, and `cv2.setNumThreads(0)` is set. The first full run deadlocked in forked workers. Results are identical: everything is deterministic and seeded.
