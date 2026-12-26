> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 166: Proposal Y (Wave 5k). Do the Voynich core glyphs look like the Lavinde 1379 and Petrus of Naples 1363/64 cipher signs once rotations and reflections are allowed?

- Preregistration: `scripts166/PREREG166_PROPOSAL_Y_CIPHER_GLYPH_SHAPES.md`, PR #598, merged before any Voynich-vs-cipher number.
- Addendum A (rank-1 rule, controls only): `scripts166/ADDENDUM166A_RANK_RULE.md`, PR #603, merged before evaluation.
- Code: `common166.py` (imports the round-27 `Shape` and the round-45 `descriptor`/`DB`/`Metric`), `1661_controls.py`, `1663_addendumA_controls.py`, `1662_eval.py`.
- Results, in the order they were written: `results166/controls_166.json`, then `controls_166A.json`, then `eval_166.json`, plus the contact sheet `best_matches.png`.

This test is visual only. A shape distance is not a reading. No Voynich glyph gets a letter, sound, number or meaning. Cipher-sign ids such as `lavinde1379.k12.pt_q` carry the plaintext column Meister printed above the sign. That is the dataset's id, not a value given to any Voynich glyph.

## Verdict

| Arm | Preregistered rule (**the round's verdict**) | Addendum A rank-1 rule (alongside) |
|---|---|---|
| Main arm: 27 core glyphs vs **Lavinde 1379** | **INSTRUMENT_BLIND** | **GEOMETRIC_COINCIDENCE** |
| Main arm: 27 core glyphs vs **Petrus 1363/64** | **INSTRUMENT_BLIND** | **GEOMETRIC_COINCIDENCE** |
| Gallows Tier 1 (rigid, 8 orientations): vs Lavinde / Petrus / Cistercian | UNCERTIFIED | **GEOMETRIC_COINCIDENCE** for all three. Cistercian numerals are *farther* than every null alphabet |
| Gallows Tier 2 (cursive-ductus elastic) | NOT_INTERPRETABLE | **NOT_INTERPRETABLE** (PC-CURSIVE 0.60 < 0.80) |

In plain words:
- **Rigid matching:** the instrument detects whole-alphabet copying under random rotation, reflection and jitter (30/30 seeds) and has 0/60 false positives. Under the same 8-way freedom, the Lavinde and Petrus printed signs sit in the middle of complexity-matched unrelated alphabets. They are no closer to the Voynich core glyphs than the scripts and sign systems are. With the same freedom, 25 of the 93 null alphabets are at least as close as Lavinde (rank 26 of 94, pooled p_emp 0.28), and 15 are at least as close as Petrus (rank 16, 0.17).
- **Latin repertoire:** the Latin-script alphabets (F4) are closer to the Voynich glyphs than Lavinde is, in every mode.
- **Rotation:** allowing rotation helps Lavinde no more than it helps the null alphabets.

## Controls

The source, query and target alphabets are always removed from the nulls. "Prereg" detection requires p_norm < 0.01/12 and d >= 0.8 against each of F1, F2 and F3. "Rule A" detection requires rank 1 against every alphabet of F1, F2 and F3, plus d >= 0.8 against each.

| Control | Seeds | Prereg rate | Rule-A rate | Gate | Notes |
|---|---|---|---|---|---|
| PC-ROTATED-COPY (27 jittered rotated/reflected copies vs source) | 30 | **0.00** | **1.00** | >= 0.90 | median d 2.54 / 2.15 / 6.47 (F1/F2/F3); T is 0.29-0.44 of the null mean |
| PC-CROSSFONT (Latin lowercase, font A copies vs font B) | 30 | **0.00** | **0.90** | >= 0.80 | median d 1.85 / 1.54 / 6.21 |
| NC-PAIRS (unrelated alphabet vs unrelated alphabet, upright + dihedral) | 60 | 0.00 | **0.00** | <= 0.05 | max d vs F1 1.84; no rank-1 case |
| PC-PARTIAL 50% / 25% copied | 30 / 30 | 0.00 / 0.00 | 0.70 / 0.17 | not gated | power curve |
| NC-TARGET: each F1/F2 alphabet as query vs L / vs P | 31 / 31 | 0.00 / 0.00 | 0.00 / 0.032 | qualifier (> 0.05) | the one hit is Cistercian vs Petrus (both stave signs) |
| PC-8-COPY (gallows T1, 8 copies, NN) | 30 | 0.067 | **1.00** | >= 0.80 | |
| PC-CURSIVE (LJS 174 Bastarda vs textura font, Tier 2) | 30 | 0.00 | **0.60** | >= 0.80 | **fails**: Grenze Gotisch is too far from the Bastarda letters; Tier 2 is NOT_INTERPRETABLE |
| NC-PAIRS-T2 (8 signs, Tier 2) | 60 | 0.00 | 0.00 | <= 0.05 | |

**Why the prereg failed.** F2 has only 8 pre-1450 sign systems, and they are very heterogeneous: neumes, merchants' marks, Hausmarken, runes, Cistercian, Greek alchemical, masons' marks and planetary signs. Its sd is about 0.26, against 0.09 for F1 and 0.05 for F3. A normal-approximation p of < 0.01/12 needs z < -3.15, and even an exact rotated copy reaches only d of about 2 against F2. The prereg's p_holm < 0.01 is also out of reach for any rank-based p over 93 alphabets, whose minimum is 1/94. The rank-1 rule keeps everything else fixed. Its multiplicity bound, stated in advance, is 4 x 0.0106 = 0.043.

## Main arm: Hungarian-matched set statistic H (k = 20, 200 target and 100 null subsets per alphabet)

Lower H is closer. The F4 Latin-script repertoire is shown for comparison only.

| Target | Mode | H | F1 scripts (25): mean / sd / z | F2 sign systems (8) | F3 synthetic (60) | F4 Latin repertoire (14) | pooled p_emp (of 94) | Rule A |
|---|---|---|---|---|---|---|---|---|
| Lavinde | upright | 0.630 | 0.661 / 0.086 / -0.36 | 0.824 / 0.257 / -0.76 | 0.714 / 0.047 / -1.78 | 0.607 / 0.075 / **+0.30** | 0.160 | not rank 1 |
| Lavinde | dihedral | 0.568 | 0.591 / 0.085 / -0.28 | 0.752 / 0.263 / -0.70 | 0.612 / 0.050 / -0.88 | 0.536 / 0.074 / **+0.44** | **0.277** | COINCIDENCE |
| Petrus | upright | 0.638 | 0.663 / 0.086 / -0.30 | 0.836 / 0.252 / -0.79 | 0.742 / 0.055 / -1.90 | 0.612 / 0.071 / +0.36 | 0.160 | not rank 1 |
| Petrus | dihedral | 0.560 | 0.594 / 0.084 / -0.40 | 0.765 / 0.259 / -0.79 | 0.637 / 0.056 / -1.36 | 0.537 / 0.067 / +0.34 | **0.170** | COINCIDENCE |

- **Prereg Holm** (12 tests): the smallest p_holm is 0.34 (Petrus, upright vs F3). Every F1 and F2 cell has p_holm = 1.00.
- **Nearest-neighbour statistic (secondary):** Lavinde dihedral NN is 0.561 vs F1 0.562 (z -0.01), pooled p_emp 0.585. For Petrus it is 0.609 vs 0.565 (z +0.99), p_emp 0.82.
- **Rotation inflation** (H_up - H_e8): Lavinde 0.062 vs F1 0.069 ± 0.020 (z -0.36) and F2 0.072 ± 0.011. Petrus 0.078 vs F1 0.069 (z +0.43). The only family that gains less from rotation is F3 (0.102), which is synthetic and has no preferred orientation. The 8-way freedom therefore buys Lavinde nothing beyond what it buys real alphabets. The project owner's rotation hypothesis, [project hypothesis, see Research Questions in the ledger], adds no excess here.

## Per-glyph table (27 glyphs x 2 targets x 2 modes; null = 93 F1-F3 alphabets complexity-matched to the target)

Here g is the mean over target 20-subsets of the minimum distance from the glyph, and z and p are against the 93 null alphabets. **No glyph has p_holm < 1.00, and no glyph is a candidate.** One raw p_emp <= 0.05 occurs in 108 tests (Petrus upright `r`, 0.043), where about 5 are expected by chance. The "best sign" column is the single nearest sign of the whole target set. It is descriptive and untested. Rows are sorted by z.

Lavinde 1379, dihedral (the mode the project owner asked about):

| glyph | g | null mean | sd | z | p_emp | p_holm | nearest Lavinde sign (id) | D |
|---|---|---|---|---|---|---|---|---|
| d | 0.441 | 0.528 | 0.115 | -0.75 | 0.245 | 1.00 | k12.pt_m | 0.332 |
| l | 0.448 | 0.503 | 0.083 | -0.66 | 0.266 | 1.00 | k14.null_3 | 0.325 |
| p | 0.475 | 0.527 | 0.108 | -0.48 | 0.277 | 1.00 | k12.pt_q | 0.324 |
| r | 0.350 | 0.401 | 0.117 | -0.43 | 0.372 | 1.00 | k12.pt_f | 0.260 |
| t | 0.431 | 0.469 | 0.093 | -0.41 | 0.362 | 1.00 | k12.pt_q | 0.313 |
| ch | 0.422 | 0.450 | 0.070 | -0.39 | 0.404 | 1.00 | k02.pt_r | 0.355 |
| k | 0.469 | 0.504 | 0.101 | -0.35 | 0.351 | 1.00 | k12.pt_s | 0.383 |
| ckh | 0.595 | 0.630 | 0.110 | -0.32 | 0.340 | 1.00 | k12.pt_s | 0.306 |
| a | 0.563 | 0.587 | 0.103 | -0.24 | 0.404 | 1.00 | k08.pt_u | 0.417 |
| m | 0.555 | 0.573 | 0.087 | -0.21 | 0.351 | 1.00 | k05.pt_x | 0.419 |
| g | 0.413 | 0.430 | 0.092 | -0.18 | 0.468 | 1.00 | k23.pt_f | 0.292 |
| cfh | 0.573 | 0.588 | 0.114 | -0.12 | 0.394 | 1.00 | k12.pt_q | 0.343 |
| v | 0.480 | 0.494 | 0.112 | -0.12 | 0.521 | 1.00 | k24.pt_f | 0.252 |
| f | 0.399 | 0.403 | 0.080 | -0.05 | 0.511 | 1.00 | k26.pt_a | 0.316 |
| e | 0.599 | 0.603 | 0.087 | -0.05 | 0.511 | 1.00 | k08.pt_u | 0.422 |
| x | 0.541 | 0.544 | 0.093 | -0.03 | 0.511 | 1.00 | k12.pt_r | 0.374 |
| h | 0.614 | 0.616 | 0.098 | -0.02 | 0.479 | 1.00 | k13.pt_b | 0.517 |
| n | 0.445 | 0.446 | 0.091 | -0.01 | 0.596 | 1.00 | k14.pt_b | 0.258 |
| cph | 1.091 | 1.077 | 0.194 | +0.07 | 0.479 | 1.00 | k14.null_2 | 0.794 |
| cth | 0.966 | 0.929 | 0.185 | +0.20 | 0.660 | 1.00 | k05.pt_q | 0.538 |
| s | 0.440 | 0.420 | 0.087 | +0.23 | 0.681 | 1.00 | k13.pt_b | 0.340 |
| o | 0.802 | 0.760 | 0.161 | +0.26 | 0.574 | 1.00 | k02.null_3 | 0.695 |
| y | 0.519 | 0.486 | 0.086 | +0.39 | 0.702 | 1.00 | k14.pt_b | 0.400 |
| q | 0.532 | 0.493 | 0.092 | +0.43 | 0.787 | 1.00 | k23.null_1 | 0.468 |
| c | 0.544 | 0.502 | 0.082 | +0.51 | 0.713 | 1.00 | k13.pt_b | 0.448 |
| i | 0.759 | 0.673 | 0.137 | +0.62 | 0.723 | 1.00 | k13.pt_b | 0.412 |
| sh | 0.687 | 0.587 | 0.108 | +0.93 | 0.851 | 1.00 | k23.null_5 | 0.557 |

The extremes of the other three cells (full rows in `eval_166.json` -> `per_glyph`):

| Cell | closest glyphs (z, p_emp) | farthest (z) |
|---|---|---|
| Lavinde upright | r -1.23 (0.106), d -1.02 (0.160), l -0.85, g -0.74, p -0.73 | sh +0.93 |
| Petrus dihedral | t -1.01 (0.160), p -0.89, ckh -0.82, f -0.80, r -0.78, k -0.78 | e +1.55, o +1.50 |
| Petrus upright | f -1.75 (0.053), r -1.56 (0.043), k -1.34, t -1.30, x -1.23, p -1.15 | v +1.68 |

The gallows and `r`/`f` sit at the closer end for Petrus, whose lower rows are stave signs. That is a mild tendency, and no Holm-corrected value comes near significance. The contact sheet `best_matches.png` (glyph | nearest Lavinde | nearest Petrus, in the matched orientation) shows what "nearest" means. It is mostly generic: d ~ the Arabic-numeral-like 8 sort, gallows ~ T- or ⊥-shaped staves, minims ~ dots on a diagonal stroke.

## Gallows sub-arm (Addendum Y.1): NN statistic over the 8 gallows `k t p f cth ckh cph cfh`, Cistercian removed from F2

| Target | Tier | NN | F1 mean / z | F2 mean / z | F3 mean / z | pooled p_emp | Rule A |
|---|---|---|---|---|---|---|---|
| Lavinde | T1 rigid 8-way | 0.617 | 0.593 / +0.26 | 0.571 / +0.59 | 0.661 / -0.77 | 0.333 | COINCIDENCE |
| Petrus | T1 | 0.636 | 0.600 / +0.36 | 0.598 / +0.37 | 0.699 / -1.04 | 0.333 | COINCIDENCE |
| Cistercian | T1 | 1.145 | 0.603 / **+5.09** | 0.613 / +4.95 | 0.735 / +6.73 | 1.000 (farthest of all) | COINCIDENCE |
| Lavinde | T2 elastic | 0.450 | 0.464 / -0.16 | 0.414 / +0.67 | 0.496 / -0.92 | 0.280 | NOT_INTERPRETABLE |
| Petrus | T2 | 0.477 | 0.472 / +0.05 | 0.439 / +0.49 | 0.531 / -1.21 | 0.269 | NOT_INTERPRETABLE |
| Cistercian | T2 | 0.835 | 0.471 / +3.94 | 0.446 / +4.65 | 0.552 / +6.16 | 1.000 | NOT_INTERPRETABLE |

- **Prereg Holm** (18 tests): every p_holm is 1.00.
- **The Hungarian version agrees** (Lavinde T1 0.673 vs F1 0.631; Cistercian 1.161 vs 0.646).
- **Tier 2 is not interpretable**, but even ungated it would be no closer: the elastic budget lowers every alphabet's distance by about the same amount.
- **Cistercian numerals:** a thin vertical stave with small corner flags. They are the least gallows-like target tested, farther than every null alphabet under rigid and under elastic matching. This agrees with round 45 (Cistercian rank 35 of 36).
- **Nearest signs (T1, descriptive):**
  - k, ckh -> Lavinde `k12.pt_s`
  - t, p, cfh -> `k12.pt_q`
  - f -> `k26.pt_a`
  - Petrus: `p99.lower_u`, `p36.lower_u`, `p25.lower_o` (stave forms)
  - Cistercian: `8`, `9`

## Data used and not used

- **Used:**
  - `data101/cipher_alphabets_1379_1450`: 294 Lavinde signs (keys 1-5, 8, 12-14, 23, 24, 26, the bracketed variants of keys 6, 9, 15 and 17, and the null lists of keys 1, 2, 5, 8, 12, 14, 22, 23, 25 and 27) and 32 Petrus signs (pp. 25, 36, 99, upper and lower rows). These are Meister 1906 typeset sorts, OpenCV contours, verified IoU 1.000.
  - Voynich: `results30/glyphs` (round-30 traced prototypes; 27 core glyphs, all status good/fair/derived).
  - F1: the round-27 `script_pool` (25 scripts render on this machine).
  - F2: `data32` runes, planetary, Cistercian and masons pre-1450; `data31` merchants pre-1450; `data101` Hausmarken pre-1450 and Greek alchemical; `data45` adiastematic neumes.
  - F3: 60 synthetic alphabets.
  - F4: `data45` textura and Fraktur fonts and Cappelli; `data101` Bastarda LJS 174; system Latin fonts.
- **Not used:**
  - The 14th-c. H-sign slip (6 signs, too few).
  - Simeone de Crema 1401 and the other 15th-c. keys: not in the dataset (HathiTrust only, scripted access blocked, see the data101 README).
  - Meister's dot vowel systems (dots only).
  - Notarial signs (8).
  - Astro signs (12 are pre-1450).
  - The font-v3 crops that R160b found missing are not needed: this round uses the round-30 traced glyphs.
- **Nothing was drawn by hand.**

## Limits

1. **Typeset sorts against traced prototypes.** Meister's printed sorts stand in for the 1379 hand. The Voynich glyphs are round-30 median prototypes: thick, blob-like minims and loops (see `best_matches.png`). Both are second-hand renderings, and a borrowing visible only in scribal ductus is not tested. Tier 2 was meant to cover ductus and is not interpretable.
2. **Power covers only large borrowing.** It is 1.00 for wholesale copying, 0.70 for half the glyphs and 0.17 for a quarter. A handful of borrowed signs, for example only the gallows, is below the instrument's resolution at the alphabet level. The per-glyph table has no Holm power for single glyphs either.
3. **The preregistered instrument is blind.** The certified call rests on the Addendum A rank-1 rule, which was designed after seeing the controls fail. Its significance level is about 0.05 (multiplicity bound 0.043), not the 0.01 the proposal asked for. All the Voynich numbers point the same way under both rules: nothing is close to rank 1, and every z is between -0.4 and +0.4 against real scripts.
4. **Null coverage.** F1 has 25, not 37, scripts. F2 has only 8 systems, and they are heterogeneous. Deduplication at IoU 0.90 merged none of the repeated Lavinde sorts, so repeats stay in the pool. That is conservative for a "closer" call.
5. **Fixed metric.** The distance is the round-27/45 Hu + chamfer + structure metric. Another metric, for example a learned embedding, could rank the targets differently.

## What this does and does not say

- **It says:** under identical rotation, reflection and complexity matching, the Lavinde and Petrus cipher-sign repertoires (as Meister printed them) are no closer to the Voynich core glyphs or gallows than unrelated scripts and sign systems are. They are also not closer than ordinary Latin letterforms, which are themselves slightly closer. Apparent "dead ringers" under rotation are what any alphabet of simple 2-4 stroke signs produces.
- **It does not say:** that no Voynich glyph was ever modelled on a cipher sign (partial borrowing below about 50% is not resolved). It also says nothing about ductus, and nothing about meaning.

## Not done

- Tier 2 could not be certified, because PC-CURSIVE reached 0.60.
- No 15th-c. cipher keys (data gate: an openly licensed scan of Meister 1902 is needed).
- No re-tracing of the 1379 manuscript itself (Vat. Arch. Collect. 393).
- `CHANGELOG.md`, `README.md` and `hypotheses/convergence.md` are not edited here (other agents' rounds are running). A suggested convergence line is in the round summary.
