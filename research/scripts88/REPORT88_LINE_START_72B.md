# Round 88: line-start forms, stem-dependent spelling rule vs selected set vs layout (round 72b; #327, #289)

Preregistration: `scripts88/PREREG88_LINE_START_72B.md` (PR #351, merged before any round-88 statistic was computed on the Voynich text). Code: `scripts88/880_lib.py` (library), `881_partA.py` (natural-text gate), `882_models.py` (simulated scribes, controls, references), `883_voynich.py` (Voynich), `884_verdict.py` (gates, Holm, tables). Outputs: `results88/` (`models.json`, `natural_gate.json`, `voynich.json`, `verdict.json`, `tables.md`, run logs). Order kept: 882 and 881 were written before 883 ran.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Verdict

1. **Preregistered spelling vs set statement: "neither a spelling rule nor a selected set as modelled"; the data sit on the set side, beyond it.** The instrument gate for this contrast passed (validation seeds: the wrong model rejected in 30/30 seeds in all four directions). On EVAL (length-matched, prereg R) the stem-dependent **spelling rule** is rejected on every prefix measure: prefix-specific selection z_S 26.7 against the rule's 1.8 ± 2.1, stem conservation z_Cs 21.5 against 0.3 ± 1.1, family-ratio dispersion D 0.89 against 0.27 ± 0.05 (Holm p < 1e-25 each). The **selected set** fits z_S (z -2.4, Holm p 0.09) and z_Cs (z -0.6, p 0.85) but is rejected on D: the Voynich family ratios are more uneven than a set that replaces random line-start words (0.89 vs 0.63 ± 0.08; z +3.2, p 0.010 for SET; +5.8, p 5e-8 for SET+WRAP). Line-start stem mass is not conserved after length matching (stems do not keep their family mass with only the prefix changed): ratios run from 0.07-0.11 (kedy, edy, chedy) to 1.26-2.12 (aiin, ain) and are unrelated to mid-line frequency (Spearman +0.07 EVAL, +0.26 full). The best model is set + wrap, which fits three of four measures and fails only the dispersion: some families (the ch-/edy-families, with no prefixed partner) are avoided at the line start beyond uniform replacement.
2. **Layout: preregistered statement "inconclusive (instrument)"; descriptively a wrap component is present and wrap alone is rejected.** G-lay failed: on a spelling-rule seed, WRAP was rejected on z_S in only 8 of 30 (a 10-stem rule produces too little prefixed mass at EVAL size, R 0.03, to separate from wrap on S). Exploratory reading: the length signature lambda = 1.083 fits WRAP (z -1.6) and SET+WRAP (z -2.5, Holm 0.08) and rejects the pure SPELL and SET models (z +6.0, +5.5); WRAP alone is rejected on z_S, z_Cs and D (z +29, +21, +14).
3. **Round 72's "natural texts also break conservation at Voynich's size" is a word-length effect; Voynich's departure is not.** Unmatched, the natural line-broken texts have phi_ex 0.10-0.13 and C z up to +580 (reproduced). Length-matched, their departure vanishes (phi_ex -0.004 to 0.000; C z +0.4 to +1.8; S z -2.8 to -0.1). The preregistered natural gate is g_nat = 0.011; Voynich EVAL phi_ex after length matching is 0.090: **beyond the natural layout range**. Length matching removes about a quarter of Voynich's departure (0.121 to 0.090), as the review found.
4. **The round-72 battery with the preregistered R** (sum of the clipped r_u; EVAL 0.179 unmatched / 0.184 LM, against the published code's 1 - one_r = 0.114 / 0.120): EVAL length-matched C z +27.4, B +15.3, S +26.7, P +20.9; full +60.4 / +42.9 / +70.4 / +41.5; FIT +49.1 / +36.6 / +61.2 / +34.6; all Holm-significant (empirical p 0.005, the 200-null minimum). Round 72 verdicts 2-4 (stem-selected forms, stem-dependent prefix, no o/sh excess) stand with the corrected R and with length matching.
5. **Band share (the #327 statistic):** 11 of the 18 top stems are within 0.7-1.4 on EVAL, 3 of 18 on the full corpus. A spelling rule predicted >= 14 (spelling simulations: 14.7 ± 1.5); the in-band stems are mostly qok- words (6 of 11 on EVAL). Set simulations: 5.2 ± 1.4.

Short form: line-start s/d/t/o forms behave like a **selected line-start vocabulary laid over ordinary word wrap**, with additional family-specific avoidance that the set model does not capture; they do not behave like a spelling rule applied to whatever word starts the line, and they are not a pure layout effect. Under the preregistered rule this is "neither as modelled" (spelling vs set) and "inconclusive (instrument)" (layout).

## Measures and model fit (EVAL, length-matched; Holm over 20 cells)

| measure | Voynich | SPELL | SET | WRAP | SPELL+WRAP | SET+WRAP | models that fit |
|---|---|---|---|---|---|---|---|
| M1 lambda (length) | 1.083 | z +6.0 (p 2e-8) | z +5.5 (p 3e-7) | z -1.6 (p 0.35) | z -2.8 (p 0.037) | z -2.5 (p 0.078) | WRAP, SET+WRAP |
| M2 z_S (prefix-specific) | 26.7 | z +12.1 (p 2e-32) | z -2.4 (p 0.086) | z +29.0 | z +24.2 | z -2.2 (p 0.11) | SET, SET+WRAP |
| M3 z_Cs (stem conservation) | 21.5 | z +19.8 | z -0.6 (p 0.85) | z +21.3 | z +20.4 | z -0.8 (p 0.85) | SET, SET+WRAP |
| M4 D (ratio dispersion) | 0.892 | z +11.5 | z +3.2 (p 0.010) | z +13.8 | z +10.8 | z +5.8 (p 5e-8) | none |

Model distributions (30 calibration seeds, EVAL scope, mean ± sd):

| model | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 |
|---|---|---|---|---|---|
| SPELL | 1.002 ± 0.013 | 1.76 ± 2.06 | 0.31 ± 1.08 | 0.269 ± 0.054 | 14.7 ± 1.5 |
| SET | 0.989 ± 0.017 | 51.0 ± 10.2 | 25.3 ± 5.9 | 0.627 ± 0.082 | 5.2 ± 1.4 |
| WRAP | 1.109 ± 0.017 | -0.18 ± 0.93 | -0.01 ± 1.01 | 0.254 ± 0.046 | 14.1 ± 1.6 |
| SPELL+WRAP | 1.119 ± 0.013 | 1.00 ± 1.06 | 0.22 ± 1.05 | 0.282 ± 0.057 | 13.9 ± 1.5 |
| SET+WRAP | 1.115 ± 0.013 | 53.7 ± 12.2 | 26.2 ± 5.8 | 0.635 ± 0.044 | 5.0 ± 1.5 |

Full corpus against the full-scope model distributions (secondary): same pattern (M1 fits WRAP, SET+WRAP; M2 and M3 fit SET, SET+WRAP; M4 fits none, Voynich 0.849); layout statement on full "present"; spelling vs set "neither as modelled". Currier strata (full scope, exploratory): **Currier B** is the pooled pattern, stronger (z_S +79, z_Cs +54; M2/M3 fit SET and SET+WRAP; M1 and M4 fit none). **Currier A** differs: z_S only +4.5, which fits SPELL and SPELL+WRAP, but stem conservation still fails (z_Cs +16.3, D 1.12; no model fits) and lambda is 1.14. Currier A's departure is mainly bare-word depletion (round-72 B), not prefixed forms.

## Controls (run and checked before any Voynich number)

Calibration on Voynich FIT (length-matched): R_prereg 0.253 (R_code 0.231); r_s 0.101, r_d 0.109, r_t 0.043, r_o = r_sh = 0. SET: q 0.381, set of 328 P-initial types. SPELL map (10 stems; rate, prefixes): aiin 1.00 (d .54, s .30, o .09, t .06), ar 1.00, ain 1.00, r 0.73 (o), al 0.57 (s), l 0.42 (o), chol / cheey / chey / y 0.04-0.07.

| gate | result | pass |
|---|---|---|
| G-own: each model fits its own validation seeds >= 80% | SPELL 1.00, SET 0.97, WRAP 0.97, SPELL+WRAP 0.83, SET+WRAP 0.90 | yes |
| G-ss: wrong model of spelling/set rejected on M3 or M4 >= 80% | 1.00 in all four directions | yes |
| G-lay: WRAP seeds reject pure SPELL and SET on M1 or M2 | 1.00 | yes |
| G-lay: SPELL seeds reject WRAP on M2 | 0.27 | **no** |
| G-lay: SET seeds reject WRAP on M2 | 1.00 | yes |
| Shuffled Voynich: S and Cs not Holm-significant >= 90% | 0.93 | yes |
| Shuffled Voynich: abs(lambda - 1) <= 0.03 >= 90% | 0.77 (median 0.985) | **no** (D1) |
| Timm EVAL: S, Cs not Holm-significant | z_S +0.2, z_Cs -1.4 | yes |
| Timm full: S, Cs not Holm-significant | z_S +2.04 (Holm p 0.04), z_Cs +0.3 | **no**, marginal (D2) |

References and #327's negatives (EVAL scope; medians over 30 seeds or single corpus):

| corpus | M1 lambda | M2 z_S | M3 z_Cs | M4 D | B18 | nearest model |
|---|---|---|---|---|---|---|
| shuffled Voynich | 0.985 | -0.63 | -0.40 | 0.236 | 15 | SPELL (30/30) |
| ADD (free prefix, FIT rates) | 0.990 | 0.08 | 2.71 | 0.289 | 12 | SPELL (30/30) |
| LEX-freq | 0.983 | 12.0 | 2.16 | 0.352 | 12 | SPELL 17 / SET 13 |
| SPELL, 5-stem map | 1.001 | 1.03 | 0.21 | 0.248 | 15 | SPELL |
| SPELL, 20-stem map | 1.002 | 1.37 | 0.18 | 0.259 | 15 | SPELL |
| Timm EVAL | 1.053 | 0.22 | -1.35 | 0.192 | 8 | WRAP |
| Herbarium 1485 (1,615 lines) | 1.217 | 0.19 | 1.14 | 0.306 | 14 | WRAP |
| Della Pittura (1,990) | 1.302 | -2.51 | 1.77 | 0.299 | 12 | WRAP |
| Pliny, first pages (1,604) | 1.260 | -1.07 | -0.84 | 0.249 | 5 | WRAP |

Reading: all three natural line-broken texts sit with WRAP (long line-start words, no prefix-specific selection, stem mass conserved once length is matched). The re-flow model (greedy wrap into the real Voynich line widths) gives lambda 1.11, Voynich 1.08, natural texts 1.22-1.30. ADD conserves stem mass and shows no selection beyond its operation, as #327 expected; LEX-freq is weak at this rate (z_S 12). The spelling rule is insensitive to map size (5 / 10 / 20 stems): its prefixed mass is bounded by the bare mass of the mapped stems, so it cannot produce the line-start shift Voynich has (R 0.03 against Voynich 0.18).

Natural-text gate (part A, full text, PFX_P, own 30-replicate null):

| text | N lines | R_prereg | phi_ex LM (null sd) | phi_ex unmatched | z C / B / S / P / Cs (LM) |
|---|---|---|---|---|---|
| Herbarium 1485 | 1,615 | 0.000 | -0.004 (0.007) | 0.098 | +1.2 / +0.4 / -0.1 / -1.5 / +0.4 |
| Della Pittura | 1,990 | 0.011 | 0.000 (0.005) | 0.133 | +0.4 / +1.5 / -2.8 / -2.8 / +1.8 |
| Pliny (full) | 56,736 | 0.022 | -0.000 (0.001) | 0.115 | +1.8 / +2.2 / -1.1 / -1.6 / +1.2 |

g_nat = max(phi_ex LM + 2 sd) = 0.011. Voynich EVAL phi_ex LM = 0.090.

## Voynich part A (R_prereg; null: own within-page shuffle + operation at the clipped rates, 200 replicates)

| scored set | N | R_prereg | R_code | C z | B z | S z | P z | Cs z | phi_ex | rho (uncalibrated) |
|---|---|---|---|---|---|---|---|---|---|---|
| **EVAL, LM (primary)** | 1,608 | 0.184 | 0.120 | **+27.4** | +15.3 | +26.7 | +20.9 | +21.5 | 0.090 | 0.49 |
| EVAL, unmatched | 1,608 | 0.179 | 0.114 | +37.4 | +24.5 | +32.9 | +21.7 | +28.6 | 0.121 | 0.68 |
| full, LM | 3,305 | 0.222 | 0.183 | +60.4 | +42.9 | +70.4 | +41.5 | +47.3 | 0.112 | 0.50 |
| full, unmatched | 3,305 | 0.219 | 0.182 | +67.9 | +58.8 | +73.9 | +42.1 | +55.9 | 0.141 | 0.64 |
| FIT, LM | 1,697 | 0.253 | 0.231 | +49.1 | +36.6 | +61.2 | +34.6 | +47.5 | 0.090 | 0.36 |
| Currier A, LM | 1,277 | | | +14.5 | +22.0 | +4.5 | +3.3 | +16.3 | | |
| Currier B, LM | 1,970 | | | +59.8 | +30.3 | +79.4 | +49.9 | +54.3 | | |

Every C, B, S, P test is Holm-significant in every scored set. The unmatched EVAL rerun with the prereg R reproduces the review (rho 0.68; C z close to its +35.5 with 30 nulls). E z and all rows with null means and sds: `results88/tables.md`.

### Per-stem families, EVAL (length-matched, E = N m_LM(F), no operation correction)

| stem | bare O | prefixed O | family O / E | ratio (Poisson sd) | s/d/t/o/sh |
|---|---|---|---|---|---|
| aiin | 0 | 80 | 80 / 63.7 | 1.26 (0.13) | 19/58/3/0/0 |
| edy | 0 | 4 | 4 / 43.2 | 0.09 (0.15) | 0/0/0/0/4 |
| chedy | 4 | 0 | 4 / 37.8 | 0.11 (0.16) | 0 |
| qokeedy | 24 | 0 | 24 / 29.5 | 0.81 (0.18) | 0 |
| qokedy | 16 | 0 | 16 / 27.7 | 0.58 (0.19) | 0 |
| qokain | 21 | 1 | 22 / 27.3 | 0.81 (0.19) | 0/0/0/1/0 |
| l | 2 | 17 | 19 / 25.7 | 0.74 (0.20) | 0/1/0/16/0 |
| y | 22 | 5 | 27 / 24.8 | 1.09 (0.20) | 1/1/0/2/1 |
| chol | 5 | 2 | 7 / 20.4 | 0.34 (0.22) | 0/0/0/2/0 |
| ar | 1 | 26 | 27 / 19.8 | 1.36 (0.22) | 12/7/4/1/2 |
| qokaiin | 16 | 0 | 16 / 18.9 | 0.85 (0.23) | 0 |
| ain | 0 | 40 | 40 / 18.9 | 2.12 (0.23) | 13/22/1/2/2 |
| qokal | 13 | 0 | 13 / 17.3 | 0.75 (0.24) | 0 |
| r | 1 | 15 | 16 / 17.1 | 0.93 (0.24) | 0/0/0/15/0 |
| al | 0 | 13 | 13 / 15.9 | 0.82 (0.25) | 6/4/2/1/0 |
| kaiin | 0 | 7 | 7 / 15.6 | 0.45 (0.25) | 1/0/0/6/0 |
| qokeey | 16 | 0 | 16 / 15.4 | 1.04 (0.26) | 0 |
| kedy | 1 | 0 | 1 / 14.8 | 0.07 (0.26) | 0 |

Full corpus (in `results88/tables.md`): ain 3.05, ar 2.17, y 1.80, aiin 1.54 above 1; chedy 0.12, edy 0.14, chey 0.22, kaiin 0.33, keey 0.38 far below; qok- words 0.54-0.72 (about the depletion implied by the length-matched remainder share); o-stems l 0.71, r 0.87, below 1 rather than conserved.

## Deviations (2026-11-21)

- **D1. The shuffled lambda gate failed (0.77 of seeds within 0.03, required 0.90).** The within-page shuffled base has median lambda 0.985 (range 0.957-1.021), not 1; the cause was not investigated (a candidate is the eligible-line filter, which drops lines whose first word has an `@` unit). The gate assumed lambda = 1 for a shuffled base. Every simulated model starts from the same shuffled base and the gates are calibrated against those distributions, so the M1 classification is unaffected. The M2/M3 half of the shuffled gate passed (0.93).
- **D2. Timm full-corpus S z +2.04 (Holm p 0.04 over S and Cs), marginally failing its negative gate.** Timm EVAL passes (z_S +0.2). Round 72 had Timm full S z +1.7. The effect is far below Voynich (+70) and below LEX-freq; nothing in the verdict depends on Timm.
- **D3. File roles.** Part A's Voynich battery is run in `883_voynich.py` together with the part-B measures (same 200-replicate runs); `881_partA.py` holds the natural-text gate only. The prereg listed the part-A Voynich battery under 881. No statistic changed.
- **D4.** `881_partA.py` stopped once on a bookkeeping error after printing (it computed g_nat over a dictionary that already held the g_nat key); rerun with the same seeds, identical outputs. Timm full has no "nearest model" entry (no full-scope distributions used for it).

## Limits

- One transliteration (ZL, corpus 10b), one line definition (round 51 eligible lines), round 53's section-confounded quire split.
- Each model is one simple instance: the spelling rule maps 10 FIT stems (5, 20 checked) to a prefix distribution applied to bare words; the set replaces line-start words uniformly at rate q with a FIT excess-weighted vocabulary; wrap is a greedy re-flow into the real line widths. A set that also avoids specific families (ch-, edy-, kedy) would likely fit D; that model was not preregistered and is not claimed.
- Length matching corrects one margin (total unit length of non-P words). In natural texts it removes the whole departure; other layout effects (first-glyph alternation K44, line-start glyph shapes) are not modelled.
- The layout statement is formally inconclusive because the gate separating a weak spelling rule from wrap on S failed; Voynich itself is far from WRAP on S, Cs and D, so the power problem concerns spelling-rule seeds, not the Voynich value.
- Strata are exploratory; Currier A's S fits the spelling rule while its conservation does not.

## No meanings

Nothing here assigns a sound, sense or function to s, d, t, o, sh or to any stem. "Selected set" means a restricted distribution of word forms at the line start, nothing more.
