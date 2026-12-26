# Round 72 preregistration: conservation at the line start, prefix operation vs line-start vocabulary (issue #289)

Written 2026-11-21 and merged before any round-72 statistic is computed on the Voynich text. Refs #289 (review proposal 2, `review/REVIEW_37_68.md` section 5 test 2; longer spec `review/parts/PART_B_text_statistics_44_50_51_52_62_63.md` section 5 T1). Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Why

Round 51's headline 1 says the line-initial enriched words are "ordinary words with one unit added in front" (s, d, t, o, sh + aiin, ain, air, ar, or, ol, shedy). The review (#298) found this is not separated from the alternative that line starts use a distinct vocabulary: the PSTRIP test passes for any lexicon of real s-/d-initial Voynich words, and round 51's own B4 found a fixed line-start vocabulary reproduces M11 while prefixing does not.

The two readings make different predictions about token mass. If a unit is **added** to the word that would have stood there anyway, the line start is the mid-line word distribution pushed through a prefix operation: for every stem X, the bare X lost at the line start reappears one-for-one as u+X, so the family total count(X) + count(u+X) is conserved, and the stems found under the prefix follow the mid-line word distribution. A **line-start vocabulary** replaces words, so family totals depart from expectation and the stems under the prefix follow whatever the vocabulary contains.

Known before this file (disclosure): the review's exploratory, unpreregistered family counts on all pages (ar 97 vs 97.2, shedy 53 vs 53.5, aiin-family 253 vs 166, ain 98 vs 48, air 47 vs 19, chedy 21 vs 81, al 21 vs 65, edy-family 64 vs 128; naive ratio without the operation correction below); round 51's A1 tables (enriched and depleted line-initial types, first-unit ratios by Currier); and, from a setup probe for this round, the first-unit counts of line-initial words on eligible lines (y 580, o 513, qo 488, d 475, s 374, sh 184, t 157, dch 133, ch 129) and the eligible-line counts per quire half and Currier. No conservation, stem-distribution or predictability statistic has been computed by the author of this round.

## Data

- **Voynich**: corpus 10b `voynich_running` via `scripts51/common51.py::voynich()` (35,070 tokens, lib10 units).
- **Eligible lines**: exactly round 51 (`common51.eligible_lines`): paragraph text, at least 3 words, first token not paragraph-initial, no `@` unit in the first word. **LS** = the first token of an eligible line; **MID** = tokens at positions 2 to n-1 of eligible lines (first and last excluded, as round 51 and the review's check).
- **FIT / EVAL**: round 53's quire split (`scripts53/common53.py`: FIT quires D E G N O S T, EVAL quires A B C F H I J M Q; `QUIRE_FIX`). FIT is used only to calibrate the simulated scribes and the data-defined prefix set. **EVAL is the primary scored set** (the review's exploratory look used all pages). Full corpus and FIT are scored as secondary.
- **Strata** (full corpus): Currier A, Currier B, hand 1, hand 2, hand 3, by the first token of the line. A stratum is tested if it has at least 300 eligible lines.

## The operation model (what "a prefix is added" predicts)

Prefix set: Voynich-type corpora PFX = {s, d, t, o, sh} (round 51's set, primary). Letter corpora (Bede, Dante, real-line prose) PFX_P = {s, d, t, o, h} (as round 70). A word is **P-initial** if its first unit is in PFX and it has at least 2 units; every other word (including single-unit words) is **non-P**.

Model: each line-start word is a draw w from the MID distribution m; with probability r_u (u in PFX) the unit u is prepended; otherwise it is left. R = sum r_u. Then
- P_LS(non-P word w) = (1 - R) m(w);
- P_LS(u + w) = (1 - R) m(u + w) + r_u m(w).

**Fit (from the first unit only, not from stems):** 1 - R = P_LS(non-P) / m(non-P); r_u = P_LS(P-initial with first unit u) - (1 - R) m(P-initial with first unit u), clipped at 0; R recomputed as the sum. Because the fit uses only the first-unit margin, the stem-level tests below are not fitted to.

**Stems and families.** Stems X are unit strings whose first unit is not in PFX and contain no `@` unit. Family F(X) = {X} plus {u + X : u in PFX}. Families of such stems are disjoint. Tested stems S = stems with expected line-start family count N m(F(X)) >= 10 in the scored set (N = number of eligible lines), at most the top 40 by that count. S is chosen from MID counts only (no line-start data). The model predicts for each X in S:
- bare: E_bare(X) = N (1 - R) m(X);
- prefixed (sum over u): E_pfx(X) = N [(1 - R) m(PX) + R m(X)], where m(PX) = sum_u m(u + X);
- family: E_fam(X) = E_bare + E_pfx = N [m(F(X)) - R m(PX)];
- prefixed cell: E(u, X) = N [(1 - R) m(u + X) + r_u m(X)].

## Statistics (one value per scored set)

- **C conservation** (primary): G = 2 sum O ln(O / E) over the families of S plus one remainder category (all other line-start words; E = N - sum E_fam).
- **B bare depletion**: G over bare X (X in S) plus "other non-P words", expectation N (1 - R) m(.); conditional on the observed non-P total (equal to it by the fit).
- **S stems under the prefix**: G over the prefixed counts sum_u O(u + X) (X in S) plus "other P-initial", expectation E_pfx rescaled to the observed P-initial total. Also reported: KL = G / (2 n_P) (bits via /ln 2) and the KL between the stem distribution of the line-start excess (O_pfx - N (1 - R) m(PX), negatives set to 0) and m restricted to S, descriptive.
- **P prefix predictable from the stem**: G over the cells (u, X), u in PFX, X in S, expectation E(u, X) rescaled to the observed total of those cells. Descriptive: mutual information MI(u; X) on those line-start cells and on MID P-initial words with X in S, each minus its own label-permutation mean (200 permutations).
- **Effect size phi** = 0.5 sum |O - E| / N over the C categories (share of line-start tokens that must be moved to restore conservation). phi_ex = phi - mean phi under the null. **rho = phi_ex / R** (the vocabulary share relative to the operation share; about 0 for an added prefix, near the total-variation distance between the vocabulary and the mid-line words for a vocabulary). rho is not computed if R < 0.02.
- **E line-start effect**: R against the own-shuffle null without any added prefix (is there a line-start first-unit shift at all).
- Per stem (reported, not tested): O_bare, E_bare, O_pfx, E_pfx, O_fam, E_fam, family ratio O_fam / E_fam with the null sd of the ratio.

## Null (own shuffle under the operation hypothesis)

For each scored set: the corpus shuffled within page (positions and all metadata fixed, words moved; seeded), then the operation applied to the first word of every eligible line with that scored set's own fitted r_u (so conservation holds by construction), then R refitted and C, B, S, P, phi recomputed. The same lines, MID definition, stem rule (re-derived from each null's MID) and scored-set filter are used. Voynich (EVAL, full, FIT, strata): 200 seeds (72000-72199). Every other corpus and every control seed: 30 seeds. For E the null is the own shuffle without the operation (same seeds).

Reported for every statistic: obs, null mean, null sd, z, ratio obs/mean, Gaussian one-sided p = 1 - Phi(z) (resolution; 30 seeds cannot give small empirical p), and for Voynich the empirical p = (1 + #null >= obs) / 201. **Holm over the 4 tests {C, B, S, P} within a scored set; Holm over strata x 4 for the strata.**

## Controls (all on the Voynich skeleton; rates calibrated on FIT; scored on EVAL as the primary, full corpus also reported)

- **ADD positive control (an added prefix; conservation must be detected as holding)**: within-page shuffled Voynich (seed s); on every eligible line the first word gets unit u prepended with probability r_u = the Voynich FIT fit. 30 seeds (72200-72229). It is round 51's SIGN scribe with the Voynich prefix set and FIT rates (SIGN itself used p, t, s, d, y at 0.5 and is reported too, 30 seeds 72230-72259, with PFX = {p, t, s, d, y}).
- **LEX-real vocabulary control (must be classified as vocabulary)**: within-page shuffled Voynich; on each eligible line, with probability q = R_FIT the first word is replaced by a word from a lexicon of 24 real P-initial Voynich types drawn at random (per seed) from the types with FIT MID count >= 5, weights 1/(rank+1) in random order. 30 seeds (72300-72329).
- **LEX-freq (harder vocabulary, power reported, not a gate)**: as LEX-real, but the lexicon is every P-initial FIT MID type, weighted by its FIT MID frequency (the line start draws from the existing s/d/t/o/sh-initial words at their own rates). 30 seeds (72400-72429).
- **Negatives**: shuffled Voynich (within page, 30 seeds 72500-72529); Latin Bede and Italian Dante on the skeleton (`common51.control`), and the Timm fake (`common51.timm`), each with its own 30-seed null.
- **References (not gates)**: texts with their own line breaks (`common51.real_text`: German Herbarium 1485, Della Pittura, Pliny), to show how much non-conservation natural line starts (word wrap, layout) produce with PFX_P.

Control gates (EVAL scope):
- ADD passes if in at least 80% of seeds C is not Holm-significant and the median rho is below 0.2, and the median fitted R is within 0.03 of the injected R.
- LEX-real passes if in at least 80% of seeds C is Holm-significant and the median rho is at least 0.5.
- Negatives pass if no test of C, B, S, P is Holm-significant (shuffled Voynich: in at most 10% of seeds) and E has z < 3 (shuffled: in at least 90% of seeds). A negative whose E has z >= 3 has a line-start effect of its own and is reported as such, not as a failure of the instrument.
- If ADD or LEX-real fails, no Voynich verdict beyond "inconclusive (the instrument cannot separate an added prefix from a vocabulary at this size)".

## Voynich decision rule (EVAL primary)

- **Prefix operation (round 51 headline 1 survives)**: C not Holm-significant, or rho < 0.2 with C significant (then "survives with a small vocabulary component").
- **Mixed (headline 1 overstated)**: C Holm-significant and 0.2 <= rho < 0.5.
- **Line-start vocabulary (headline 1 falsified)**: C Holm-significant and rho >= 0.5.

B and S say where the departure sits (bare stems missing unevenly vs stems under the prefix not following the mid-line distribution); P says whether the prefix is chosen by the stem beyond what the mid-line u+X words already show. The full corpus and FIT must agree in class with EVAL for an unqualified statement; otherwise the disagreement is reported. Per stratum: same rule, Holm over strata x 4; a stratum that differs in class from the pooled result is reported as such (rounds 42/51: the prefix effect is Currier B).

**Sensitivity (reported, not in the verdict)**: PFX_data = units whose share among line-initial words of eligible lines exceeds their MID share by at least 1 percentage point on FIT (data-defined, may add y, qo, dch, p ...). The whole battery is repeated on EVAL with PFX_data.

## Outputs

`scripts72/721_conservation.py` (library, Voynich, nulls), `scripts72/722_controls.py`, `scripts72/723_verdict.py`; results in `results72/` (new files only). CPU only, at most 3 processes, `nice -n 10`. No network calls.
