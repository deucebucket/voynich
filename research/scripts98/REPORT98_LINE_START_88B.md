# Round 98: line-start forms with a corrected carving and prefix set (round 88b; #371, #327)

Preregistration: `scripts98/PREREG98_LINE_START_88B.md` (PR #382, merged before any round-98 statistic was computed on the Voynich text). Code: `scripts98/980_lib.py` (carving, prefix sets, any-word spelling rule, base corpora; round-88 statistics imported), `981_rule_natural.py` (FIT rule, natural gate), `982_models.py` (simulated scribes, Currier models, planted rule, controls, references), `982b_gates.py` (instrument gates from simulations only), `983_voynich.py`, `984_verdict.py`, `985_explore_add.py` (exploratory). Outputs: `results98/` (`rule_natural.json`, `models_PFX4.json`, `models_PFX6.json`, `gates_pre.json`, `voynich.json`, `verdict.json`, `explore_add.json`, `tables.md`, run logs). Order kept: 981, 982 (both prefix sets) and 982b were written before 983 ran.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Verdict

1. **Preregistered headline: prefix-set dependent.** With the primary prefix set **PFX4 (s, d, t, y)** the EVAL label is **"neither a spelling rule nor a selected set as modelled"**. With **PFX6 (s, d, t, y, o, sh)** it is **"selected set"**. Every instrument gate passed on EVAL for both sets: own-model fit 0.83 to 1.00, the wrong one of spelling and set rejected in 30 of 30 validation seeds in all four directions, the planted 10-stem rule labelled "spelling rule" in 0.90 (PFX4) and 1.00 (PFX6) of seeds, and the shuffled gate 0.93.
2. **PFX4 EVAL, measure by measure.** Prefix-specific selection z_S is 47.3. That fits the set (z -1.1) and rejects the spelling rule (10.5 ± 3.5, z +10.6). Stem conservation z_Cs is 6.2, and **no model fits**: it is 6.0 sd above the any-word spelling rule (0.0 ± 1.0) and 2.9 sd below the set (23.4 ± 6.0). Family-ratio dispersion D is 0.38. That **fits the spelling rule** (0.26 ± 0.05, Holm p 0.07) and rejects the set (0.65 ± 0.08, z -3.6). The length signature lambda is 1.04 and fits only the unwrapped spelling model. So, with the corrected family, the EVAL half sits between the two models. It is set-like on which stems take a prefix, and close to a spelling rule on how unevenly the stem families depart. Round 88's "spelling rule rejected on every prefix measure (Holm p < 1e-25)" no longer holds.
3. **The full corpus and Currier B read "selected set" under both prefix sets.** PFX4, full corpus: z_S 99.4, z_Cs 29.2 and D 0.69 all fit SET and SET+WRAP; the spelling rule is rejected at z +17, +28 and +14. PFX4, Currier B on EVAL pages (gates pass): selected set. Under PFX6, Currier B's raw label is also selected set, but a G-own gate failed (SPELL 0.77), so the formal label is inconclusive. The EVAL half differs from the rest of the book: the FIT half gives z_Cs 32.7 and D 1.23. The quire split is confounded with section, as review 3 noted.
4. **Currier A: inconclusive (instrument).** At 696 EVAL lines, with only 5 stems above the family floor, the spelling/set gate and the planted-rule gate fail (G-ss 0.07 to 0.67, G-pos 0.00 to 0.03). Currier A's EVAL departure is small anyway: C z +1.1, S z +5.1, phi_ex -0.005. On the full corpus it is larger (C z +20.3, z_Cs +16.8), so even A's halves differ.
5. **Caveat on the PFX6 "selected set" (exploratory, `985_explore_add.py`).** Under PFX6 the free prefix control ADD has no stem selection, yet it reaches z_Cs 12.7 and D 0.47, is nearest SET in 28 of 30 seeds, and gets the "selected set" label in 6 of 30. ADD adds a prefix to any line-start word, including words that already begin with o or sh. With o and sh in the prefix set, such a word (d + ol, for example) has a stem that starts with a prefix unit, so it falls out of every family. Voynich PFX6 shows the same trace: the edy family is 0.11 and kedy 0.12, while chedy under the same set is 0.87. Under PFX6, then, stem conservation and dispersion are not specific to selection. Under PFX4, ADD gives z_Cs 4.7 and D 0.32 (nearest SPELL 23 of 30; labels: neither 24, spelling 6). This check was not preregistered. It does not change the headline, but it is the reason PFX6's "selected set" should not be read without PFX4's "neither".
6. **The departure is still not layout.** Natural line-broken texts lose their whole departure under length matching: phi_ex is -0.003 to 0.000 against unmatched 0.10 to 0.14, so g_nat is 0.012 (PFX4) and 0.011 (PFX6). Voynich EVAL phi_ex after length matching is 0.058 (PFX4) and 0.035 (PFX6): **beyond the natural layout range**. Round 88's wrap component did not come back under the corrected sets. lambda is 1.04 (PFX4) and 1.05 (PFX6) against 1.08 in round 88, and the layout statement is "no" (the wrap models are rejected on M1).
7. **Part A with the corrected carving (PFX4, length-matched, 200 nulls).** EVAL: R_prereg 0.385, C z +15.5, B +14.5, S +47.3, P +28.5, Cs +6.2. Full corpus: C +52.2, S +99.4, P +56.7, Cs +29.2. All of these are Holm-significant. The stems under the prefix are selected and the prefix depends on the stem; that still stands. Per-stem ratios on EVAL: aiin 1.53, ain 2.16, or 2.06, ol 1.25, shedy 1.19, chedy 0.92, ar 1.00, chol 0.74, al 0.62, chy 0.50, qok- words 0.68 to 0.97. B18 is 11 of 18, against ≥ 14 predicted by a spelling rule (spelling simulations 14.7 ± 1.5, set 6.1 ± 1.3).

Short form: once d/t/s + ch is split and y is counted as a front unit, the EVAL half no longer favours a selected set. It sits between a stem-dependent spelling rule and a selected set: set-like in which stems carry the front unit, spelling-like in the dispersion of the family ratios. The full corpus and Currier B remain set-like. Currier A cannot be judged at this size. Spelling rule versus selected set is open on the primary scope, and the answer differs between the halves of the book.

## Carving rule and prefix sets

- **Carving.** In every word, at every position, a word-initial lib10 unit `dch`, `tch` or `sch` is split into d + ch, t + ch, s + ch. Word-internal ones, and `pch` and `fch`, stay as they are. Voynich has 308 `dch`, 922 `tch` and 63 `sch` units in all positions. The same carving is applied to the mid-line reference, so both sides of every comparison are carved alike.
- **FIT rule check (#371).** These are first units of re-carved FIT line starts with at least 30 occurrences and a line-start/mid-line share ratio above 1.5: **d 3.24, y 5.82, s 10.59, t 4.74**. That equals PFX4. Depleted at the line start: o 0.72, qo 0.67, sh 0.67, ch 0.20. p is 11.9 but has only 12 line starts.

## Model fit per measure (EVAL, length-matched; Holm over 20 cells; models that fit)

| measure | PFX4 Voynich | PFX4 fits | PFX6 Voynich | PFX6 fits |
|---|---|---|---|---|
| M1 lambda | 1.040 | SPELL | 1.053 | SPELL, SPELL+WRAP, SET+WRAP |
| M2 z_S | 47.3 | SET, SET+WRAP | 32.4 | SPELL, SET, SPELL+WRAP, SET+WRAP |
| M3 z_Cs | 6.2 | none | 14.9 | SET, SET+WRAP |
| M4 D | 0.381 | SPELL, SPELL+WRAP | 0.719 | SET, SET+WRAP |
| label | | neither as modelled; no layout component | | selected set; SET+WRAP fits all four |

Model distributions, PFX4 EVAL (30 calibration seeds, mean ± sd):

| model | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 |
|---|---|---|---|---|---|
| SPELL (any word) | 1.004 ± 0.015 | 10.5 ± 3.5 | -0.02 ± 1.04 | 0.263 ± 0.049 | 14.7 ± 1.5 |
| SET | 0.991 ± 0.017 | 59.6 ± 11.5 | 23.4 ± 6.0 | 0.653 ± 0.076 | 6.1 ± 1.3 |
| WRAP | 1.112 ± 0.009 | -0.6 ± 1.1 | 0.24 ± 0.92 | 0.260 ± 0.040 | 14.5 ± 1.7 |
| SPELL+WRAP | 1.124 ± 0.012 | 8.7 ± 2.2 | 0.22 ± 1.15 | 0.278 ± 0.052 | 14.0 ± 1.4 |
| SET+WRAP | 1.109 ± 0.013 | 62.5 ± 13.4 | 25.8 ± 6.0 | 0.705 ± 0.074 | 5.1 ± 1.2 |
| **Voynich EVAL** | 1.040 | 47.3 | 6.2 | 0.381 | 11 |

Unlike round 88's rule, the any-word spelling rule makes as much prefixed mass as the data have: median R is 0.46 on EVAL seeds, against 0.50 for SET and 0.385 for Voynich. Round 88's rule made 0.03. So the spelling rule is no longer rejected on S merely because it is too small. It is rejected on S because its stems under the prefix follow the mid-line distribution and Voynich's do not.

## Full corpus and Currier A / B

| scope | prefix set | label (gated) | per measure: models that fit (M1 / M2 / M3 / M4) | Voynich M1 / M2 / M3 / M4 / B18 |
|---|---|---|---|---|
| full | PFX4 | **selected set** | SPELL / SET, SET+WRAP / SET, SET+WRAP / SET, SET+WRAP | 1.033 / 99.4 / 29.2 / 0.692 / 7 |
| full | PFX6 | **selected set** | SPELL, SET / SET, SET+WRAP / SET, SET+WRAP / SET, SET+WRAP | 1.028 / 81.0 / 35.0 / 0.654 / 4 |
| Currier A (EVAL pages) | PFX4 | inconclusive (instrument); raw "both fit" | wrap models / all but WRAP / SPELL, SET, SET+WRAP / all | 1.085 / 5.1 / 1.7 / 0.506 / 3 |
| Currier A (EVAL pages) | PFX6 | inconclusive (instrument); raw "both fit" | SPELL, SPELL+WRAP, SET+WRAP / all but WRAP / all but WRAP / all | 1.079 / 4.3 / 1.8 / 0.475 / 2 |
| Currier B (EVAL pages) | PFX4 | **selected set** | SPELL, SET / SET, SET+WRAP / SET+WRAP / SET, SET+WRAP | 1.038 / 50.0 / 11.7 / 0.696 / 8 |
| Currier B (EVAL pages) | PFX6 | inconclusive (G-own SPELL 0.77); raw "selected set" | SPELL, SET, S+W, SET+W / SPELL, SET, SPELL+WRAP / SET / SET, SET+WRAP | 1.031 / 28.5 / 15.5 / 0.752 / 6 |

The Currier models are calibrated on FIT pages of the same language and scored on EVAL pages of that language. Currier A (FIT N 581) supports only 3 mapped stems for the spelling rule and 5 top stems for M3 to M5, which is why its gates fail. Part A for Currier on the full corpus, PFX4: A C z +20.3, S +19.2, P +7.4, Cs +16.8, D 1.11; B C z +76.7, S +123.0, P +68.7, Cs +55.6, D 1.07. In B the departure is strong and prefix-specific. In A it is weaker and more bare-word (B z +21.4), as round 88 found with the old family.

## Controls (all checked before any Voynich number; `results98/gates_pre.json`)

| gate | PFX4 EVAL | PFX6 EVAL | pass |
|---|---|---|---|
| G-own (≥ 0.80) | SPELL 0.90, SET 1.00, WRAP 0.87, S+W 0.83, SET+W 0.97 | 0.90, 0.87, 0.97, 0.93, 1.00 | yes / yes |
| G-ss (≥ 0.80, four directions) | 1.00 each | 1.00 each | yes / yes |
| G-lay (WRAP rejects SPELL & SET; SPELL, SET reject WRAP on S) | 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00 | yes / yes (round 88 failed this) |
| G-pos planted 10-stem rule labelled spelling (≥ 0.80) | 0.90 | 1.00 | yes / yes |
| Shuffled Voynich: S, Cs not Holm-significant (≥ 0.90) | 0.93 (lambda median 0.989) | 0.93 | yes / yes |
| Timm EVAL / full: S, Cs not Holm-significant | z_S -2.0 / +0.2; z_Cs -0.9 / -0.5 | -0.4 / +0.3; -1.1 / 0.0 | yes / yes |
| Currier A gates | G-ss 0.37/0.07/0.67/0.50, G-pos 0.00, G-lay fail, G-own WRAP 0.77 | G-ss fail, G-pos 0.03 | **no** |
| Currier B gates | all pass (G-pos 0.83) | G-own SPELL 0.77, SET+WRAP 0.77 | yes / **no** |

References (EVAL scope; medians over 30 seeds, or single corpus):

| corpus | PFX4 M1 / M2 / M3 / M4 / B18 | PFX4 nearest | PFX6 M3 / M4 | PFX6 nearest |
|---|---|---|---|---|
| shuffled Voynich | 0.989 / -0.3 / -0.0 / 0.259 / 15 | SPELL 30 | -0.3 / 0.257 | SPELL 30 |
| ADD (free prefix, any word) | 0.987 / -0.3 / 4.7 / 0.324 / 12 | SPELL 23, SET 7 | 12.7 / 0.466 | SET 28 |
| LEX-freq | 0.994 / 100.1 / 48.0 / 0.755 / 5 | SET 30 | 13.7 / 0.691 | SET 30 |
| SPELL10 (planted) | 1.022 / 22.2 / 0.75 / 0.290 / 14 | SPELL 28 | 0.11 / 0.275 | SPELL 30 |
| Timm EVAL | 1.053 / -2.0 / -0.9 / 0.270 / 6 | SPELL | -1.1 / 0.189 | WRAP |
| Herbarium 1485 (1,615 lines) | 1.206 / -0.2 / 0.9 / 0.309 / 14 | SPELL+WRAP | 1.2 / 0.306 | SPELL+WRAP |
| Della Pittura (1,990) | 1.297 / -2.4 / 1.7 / 0.308 / 11 | SPELL+WRAP | 1.8 / 0.299 | SPELL+WRAP |
| Pliny, first pages (1,604) | 1.253 / -0.8 / -1.1 / 0.263 / 5 | SPELL+WRAP | -0.8 / 0.249 | SPELL+WRAP |

Natural-text gate (part A, full text, letter prefix set PFX4_P = s, d, t, y):

| text | N lines | R_prereg | phi_ex LM (null sd) | phi_ex unmatched | z C / B / S / P / Cs (LM) |
|---|---|---|---|---|---|
| Herbarium 1485 | 1,615 | 0.024 | -0.003 (0.008) | 0.102 | +0.5 / -0.1 / -0.3 / -1.2 / +0.4 |
| Della Pittura | 1,990 | 0.003 | -0.000 (0.005) | 0.136 | +0.3 / +1.4 / -2.7 / -2.0 / +1.8 |
| Pliny (full) | 56,736 | 0.001 | 0.000 (0.001) | 0.116 | +1.8 / +1.6 / -1.6 / -1.3 / +1.5 |

g_nat = 0.012 (PFX4), 0.011 (PFX6). The natural texts are nearest SPELL+WRAP, not WRAP. Their lambda (1.21 to 1.30) is beyond every model, and wrap-plus-something is the closest. They show no prefix-specific selection and no departure from conservation.

## Voynich part A (R_prereg; null: own within-page shuffle + operation at the clipped rates, 200 replicates)

| scored set | PFX4 N | R_prereg | C z | B z | S z | P z | Cs z | phi_ex | PFX6 R / S z / Cs z |
|---|---|---|---|---|---|---|---|---|---|
| **EVAL, LM (primary)** | 1,608 | 0.385 | +15.5 | +14.5 | +47.3 | +28.5 | +6.2 | 0.058 | 0.419 / +32.4 / +14.9 |
| EVAL, unmatched | 1,608 | 0.382 | +11.9 | +18.0 | +40.7 | +24.6 | +5.8 | 0.047 | 0.417 / +37.3 / +16.7 |
| full, LM | 3,305 | 0.448 | +52.2 | +28.9 | +99.4 | +56.7 | +29.2 | 0.091 | 0.527 / +81.0 / +35.0 |
| FIT, LM | 1,697 | 0.503 | +44.0 | +18.5 | +71.0 | +42.8 | +32.7 | 0.101 | 0.618 / +72.2 / +33.2 |
| Currier A, EVAL pages | 696 | 0.278 | +1.1 | +6.7 | +5.1 | +1.2 | +1.7 | -0.005 | 0.519 / +4.3 / +1.8 |
| Currier B, EVAL pages | 854 | 0.430 | +18.8 | +6.3 | +50.0 | +24.8 | +11.7 | 0.092 | 0.416 / +28.4 / +15.5 |
| Currier A, full | 1,277 | 0.326 | +20.3 | +21.4 | +19.2 | +7.4 | +16.8 | 0.069 | 0.517 / +19.1 / +8.3 |
| Currier B, full | 1,970 | 0.501 | +76.7 | +24.0 | +123.0 | +68.7 | +55.6 | 0.129 | 0.519 / +90.7 / +54.8 |

Every C, B, S and P is Holm-significant except Currier A on EVAL pages (C, P and Cs not significant). With the corrected family, length matching no longer lowers EVAL C (unmatched +11.9, matched +15.5).

Per-stem families, EVAL, PFX4 (length-matched, E = N m_LM(F)): aiin 80/52.4 (1.53; s 19, d 58, t 3), ol 58/46.4 (1.25), shedy 39/32.9 (1.19; d 23, y 6), chedy 30/32.5 (0.92; d 10, t 8, s 4, y 4), qokeedy 0.79, ar 1.00, chol 18/24.2 (0.74; d 6, y 6), qokedy 0.68, qokain 0.90, or 46/22.4 (2.06), qokaiin 0.82, al 0.62, ain 36/16.7 (2.16), chey 0.82, qokal 0.90, shey 1.42, chy 0.50, qol 0.97. Spearman(log ratio, log mid-line frequency) is +0.29 on EVAL and +0.65 on the full corpus. The full corpus has: ain 2.82, or 2.03, aiin 1.71, ol 1.45, ar 1.41, shedy 1.27, chedy 0.93, and low al 0.43, l 0.11, okaiin 0.52. Full tables for both sets, all scopes: `results98/tables.md`.

**#371 predictions (EVAL, PFX4).** For the spelling rule: B18 ≥ 14, observed 11, no; z_Cs inside the rule's spread, no (6.0 sd). For the set: D > 0.6, observed 0.38, no; z_Cs far outside the rule's spread (> 4 sd), yes. Each model meets part of its prediction and misses the rest.

## Deviations (2026-11-22)

- **D1. Extra scripts.** `982b_gates.py` computes the preregistered instrument gates from the simulations alone and wrote `gates_pre.json` before 983 ran; 984 recomputes the same gates from the same files. `985_explore_add.py` (labels of ADD, LEX-freq, SPELL10 and shuffled under the preregistered classifier) is post hoc and exploratory. Neither changes a preregistered statistic.
- **D2.** The FIT rule returned PFX4, so the prereg's extra "RULE" sensitivity row does not exist.
- **D3.** Part A for Currier was run on EVAL pages (the model scope) as well as on the full corpus. The prereg named the full corpus; both are reported.
- **D4.** The Currier A families: at N 696 and FIT N 581 only 5 stems (EVAL) and 3 mapped stems (FIT) pass round 72's family floor (N m(F) ≥ 10). M3 to M5 for A rest on 5 families. This is why A's gates fail; the prereg did not anticipate it.

## Limits

- One transliteration (ZL, corpus 10b), one line definition (round 51 eligible lines), and round 53's section-confounded quire split. EVAL and full disagree in this round, and the FIT half alone is the most set-like (z_Cs 32.7, D 1.23).
- The carving rule fixes the first unit only. A d/t/s + gallows-ch reading of a word-internal `tch` or `dch` is not explored, and `pch` / `fch` stay single units.
- Each model is one simple instance. The spelling rule is stem-specific for up to 16 FIT stems with a residual stem-independent rate, and it never touches words that already carry a prefix. The set replaces line-start words at rate q from a FIT-excess vocabulary. Wrap is a greedy re-flow. A mixture (a spelling rule plus a small selected vocabulary) was not modelled. The EVAL numbers, set-like on S and spelling-like on D, are what such a mixture would be expected to give, but that is a reading, not a test.
- Stem conservation and dispersion assume that a prefixed word has exactly one front unit. With o and sh in the set, words such as d + ol fall out of every family, and that breaks conservation for any operation that acts on any word (point 5). PFX4 avoids most of this, but it still assumes a single front unit, for example for y + ch- and qo- words.
- Currier A has no power at this size. The Currier statements are stratified, not causal (A and B also differ by section and hand).

## No meanings

Nothing here assigns a sound, sense or function to s, d, t, y, o, sh or to any stem. "Spelling rule" and "selected set" name two ways of producing a line-start distribution; neither implies a language or a code.
