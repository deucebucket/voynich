# Round 77: token-matched section comparison (genre-like or parameter-like?)

Preregistration: `scripts77/PREREG77_SECTION_SCALING.md` (merged before any section comparison, PR #317). Code: `scripts77/common77.py`, `analysis77.py`, `771_run.py`, `772_controls.py`, `773_report.py`. Numbers: `results77/*.json`, all tables in `results77/tables.md`, figure `results77/scaling.png`. Refs #293. No decipherment is claimed and no meanings are assigned; everything below is a number against a control.

## Verdict

1. **The pre-registered test cannot decide genre-like versus parameter-like. The method fails its parameter-like positive control, so every Voynich class below is exploratory.** The planted control (round-53 generator, one 6-bifolium section with its line-start prefix+stem rule and line-end marker removed: prefix share 0.166 to 0.045 and m/g share 0.311 to 0.099 in stars B at N=2000, against 0.185 and 0.285 in herbal A) was classified genre-like or none in 3 of 3 tiers instead of parameter-like. Cause: the stars/recipes section is only **6 bifolia** (biological 5, pharmaceutical 3, herbal B 7, herbal A 24, text-only B 2), so a bifolium-block label permutation scatters 6 odd units and a 4-fold planted shift reaches only z -2.5 (prefix) and -2.3 (m/g); Holm over 100+ tests needs about 3.5. The block null is honest about how few independent units a section is, and at that size it cannot separate "section label" from "this contiguous block of the manuscript".
2. **At equal token counts, sections differ a lot in size of effect but little against the block null.** Holm-significant pair-metric tests (primary null, blocks of 2 bifolia, 1,000 replicates): N=1000: 0 of 155; N=2000: 0 of 104; N=5000: 2 of 33 (biological B vs herbal A, h2 -0.55 bits, z -3.4; herbal A vs stars B, mean word length -0.69, z -3.5). With single-bifolium blocks 6 tests pass (2, 1, 3 by tier); with blocks of 4 none do. So most section differences in this battery are **not distinguishable from drift along the writing order at this sample**, with the caveat of point 1 that the same null also misses a planted effect.
3. **Descriptive, not decisive (post hoc profile, below):** at matched N the frequency profile (hapax rate, Heaps exponent, Zipf slope, top-50 concentration) is nearly the same in herbal A, herbal B, pharmaceutical A, stars B and text-only B (hapax 0.74 to 0.75 at N=1000, 0.72 to 0.735 at N=2000), while glyph-form and line-edge measures move (N=1000: h2 2.29 to 2.61, mean word length 3.85 to 4.57, m/g share 0.12 to 0.29). That profile (for herbal A against the others, form shifts of 2.2 to 3.6 draw sd and frequency shifts of 0.3 to 0.6) is unlike the real compendium control (Culpeper simples vs compounds: frequency and form shifts of similar size, form/frequency ratio 1.2 to 1.5 against about 5 to 7 for herbal A against the others). It resembles the pure round-53 generator with its per-section tables (form-dominated, frequency flat). It does **not** separate "different parameters" from "different tables of one generator", because that generator's section tables differ in form by construction. Biological B is different: its frequency profile also moves (hapax 0.67 vs 0.72 to 0.75, top-50 0.49 to 0.53 vs 0.37 to 0.42).
4. Positive control 1 (Culpeper genre-like) passed under the preregistered criterion, and all within-source halves came out none (10 of 10), so the false-positive side of the method is clean; the failure is power.

## Controls

Criteria from the prereg: Culpeper genre-like in at least 2 of 3 tiers and never parameter-like in 2 or more; planted pair parameter-like in at least 2 of 3 tiers; every within-source half split none.

| control | result | criterion met |
|---|---|---|
| Culpeper simples vs compounds (letters as units, 2-page blocks) | N=1000 genre-like (wlen), N=2000 genre-like (wlen), N=5000 parameter-like (f1, h2, hapax, wlen; only wlen survives the lexicon restriction) | yes (2 of 3 genre-like, 1 of 3 parameter-like). At N=5000 the rule flips with power, which is a warning about the rule |
| planted line-grammar hybrid, stars B vs herbal A | N=1000 genre-like (f1), N=2000 genre-like (f1), N=5000 genre-like (f1) | **no** (0 of 3 parameter-like). The prefix and m/g shifts are z -2.6 and -2.3 at N=2000 and -2.5, -2.3 at 5000; the f1 hit (+0.14) also appears in the unplanted run |
| same pair in the pure run (no plant) | none, none, genre-like (f1) | information |
| halves: herbal A, biological B, stars B (N=1000, 2000), pure-run herbal A (1000, 2000), Culpeper compounds (1000, 2000) | none in 10 of 10 | yes |

Full rows: Controls table in `results77/tables.md` (also below).

## Method summary

Cells are section x Currier labels per bifolium (51 units, ZL `$Q`/`$B`), contiguous circular token windows of N = 1,000 / 2,000 / 5,000 tokens (200 draws per cell), nine metrics (hapax, Heaps exponent, Zipf slope on ranks 1-100, top-50 share, h2, mean word length, one-glyph boundary F1, line-initial prefix+stem share, m/g line-end share) plus h2 and word length on a shared-lexicon restriction. Null: label sequence cut into blocks of b bifolia and the blocks permuted (b=2 primary), 1,000 replicates with 10 draws per pseudo-cell, z from the null sd, normal p, Holm across all pairs x metrics of a tier. Class rule exactly as in the prereg.

## Results (primary null, b = 2)

Cell means at N=2000 (sd of 200 overlapping draws in brackets; bifolium cells):

| cell | tokens | hapax | heaps | zipf | top50 | h2 | wlen | f1 | prefix | mg |
|---|---|---|---|---|---|---|---|---|---|---|
| biological_B | 6820 | 0.669 (0.014) | 0.718 (0.031) | -0.769 (0.051) | 0.506 (0.018) | 2.137 (0.049) | 4.243 (0.096) | 0.867 (0.007) | 0.212 (0.030) | 0.080 (0.023) |
| herbal_A | 8244 | 0.735 (0.017) | 0.789 (0.033) | -0.721 (0.035) | 0.396 (0.035) | 2.670 (0.058) | 3.852 (0.110) | 0.859 (0.006) | 0.161 (0.038) | 0.128 (0.033) |
| herbal_B | 3275 | 0.720 (0.006) | 0.775 (0.027) | -0.706 (0.033) | 0.394 (0.013) | 2.469 (0.015) | 4.197 (0.042) | 0.859 (0.004) | 0.220 (0.018) | 0.238 (0.026) |
| pharmaceutical_A | 2339 | 0.730 (0.006) | 0.775 (0.018) | -0.733 (0.013) | 0.414 (0.005) | 2.454 (0.011) | 4.298 (0.028) | 0.860 (0.004) | 0.236 (0.012) | 0.162 (0.011) |
| stars_B | 10890 | 0.730 (0.015) | 0.781 (0.041) | -0.648 (0.067) | 0.367 (0.054) | 2.358 (0.087) | 4.554 (0.135) | 0.846 (0.020) | 0.231 (0.081) | 0.247 (0.031) |

z of the pair differences against the block null at N=2000 (* Holm-significant, + unadjusted p_emp < 0.01, r_ = restricted to shared vocabulary):

Pairs, z against the block null (b=2); * = Holm-significant over 104 tests, no mark = not; unadjusted two-sided p_emp < 0.01 shown as +

| pair | class | hapax | heaps | zipf | top50 | h2 | wlen | f1 | prefix | mg | r_h2 | r_wlen |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| biological_B|herbal_A | none | -2.6+ | -1.6 | -0.9 | +1.9 | -3.1+ | +1.5 | +0.7 | +1.0 | -0.9 | -0.3 | -0.7 |
| biological_B|herbal_B | none | -1.8 | -1.0 | -0.8 | +1.6 | -1.7 | +0.0 | +0.5 | -0.3 | -2.4+ | -2.0 | +1.3 |
| biological_B|pharmaceutical_A | none | -2.1 | -1.2 | -0.4 | +1.2 | -2.4 | +0.2 | +0.3 | -0.3 | -0.8 | n/a | n/a |
| biological_B|stars_B | none | -2.2 | -1.3 | -1.9 | +2.2 | -1.3 | -1.1 | +1.5 | +0.0 | -2.0 | -0.9 | -0.3 |
| herbal_A|herbal_B | none | +0.8 | +0.5 | -0.1 | -0.1 | +1.4 | -1.7 | -0.1 | -1.5 | -2.2 | -0.8 | -0.1 |
| herbal_A|pharmaceutical_A | none | -0.1 | +0.0 | +0.3 | -0.2 | +0.6 | -1.3 | -0.3 | -1.1 | -0.3 | -0.5 | -0.3 |
| herbal_A|stars_B | none | +0.2 | +0.1 | -1.5 | +0.7 | +1.5 | -2.8+ | +1.1 | -0.9 | -1.7 | +0.9 | -0.9 |
| herbal_B|pharmaceutical_A | none | -0.7 | -0.4 | +0.3 | -0.1 | -0.7 | +0.2 | -0.2 | -0.0 | +1.1 | n/a | n/a |
| herbal_B|stars_B | none | -0.4 | -0.3 | -1.1 | +0.7 | +0.3 | -1.2 | +1.0 | +0.3 | +0.2 | +1.0 | -1.1 |
| pharmaceutical_A|stars_B | none | +0.3 | +0.1 | -1.2 | +0.6 | +0.9 | -1.3 | +1.0 | +0.3 | -0.9 | n/a | n/a |

N=5000 (three cells):

### N = 5000: cell means (sd of 200 overlapping draws), bifolium cells; null reps 1000, permutations rejected for size 19705

| cell | tokens | hapax | heaps | zipf | top50 | h2 | wlen | f1 | prefix | mg |
|---|---|---|---|---|---|---|---|---|---|---|
| biological_B | 6820 | 0.672 (0.005) | 0.696 (0.026) | -0.752 (0.023) | 0.491 (0.007) | 2.171 (0.018) | 4.230 (0.040) | 0.866 (0.009) | 0.210 (0.013) | 0.082 (0.009) |
| herbal_A | 8244 | 0.720 (0.006) | 0.762 (0.044) | -0.734 (0.018) | 0.380 (0.022) | 2.722 (0.036) | 3.851 (0.062) | 0.860 (0.003) | 0.161 (0.019) | 0.128 (0.016) |
| stars_B | 10890 | 0.704 (0.013) | 0.752 (0.058) | -0.670 (0.046) | 0.363 (0.042) | 2.377 (0.071) | 4.543 (0.076) | 0.846 (0.016) | 0.253 (0.062) | 0.248 (0.013) |

Pairs, z against the block null (b=2); * = Holm-significant over 33 tests, no mark = not; unadjusted two-sided p_emp < 0.01 shown as +

| pair | class | hapax | heaps | zipf | top50 | h2 | wlen | f1 | prefix | mg | r_h2 | r_wlen |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| biological_B|herbal_A | genre-like | -2.9+ | -1.6 | -0.5 | +1.8 | -3.4* | +0.9 | +0.8 | +0.5 | -1.3 | +0.5 | -1.5 |
| biological_B|stars_B | none | -2.0 | -1.5 | -1.4 | +2.0 | -1.6 | -2.1 | +1.4 | -0.4 | -2.2 | -0.8 | -1.2 |
| herbal_A|stars_B | genre-like | +0.6 | -0.1 | -1.3 | +0.7 | +1.6 | -3.5* | +1.2 | -1.1 | -1.6 | +0.1 | -0.1 |

N=1000 (six cells, including text-only B): see `results77/tables.md`; no pair is Holm-significant, 4 of 155 tests reach unadjusted p < 0.01 and 22 reach p < 0.05.

### Sensitivity to the block size

### Sensitivity to block size b (class per pair)

| N | pair | b=1 | b=2 | b=4 |
|---|---|---|---|---|
| 1000 | biological_B|herbal_A | genre-like (2) | none (0) | none (0) |
| 1000 | biological_B|herbal_B | none (0) | none (0) | none (0) |
| 1000 | biological_B|pharmaceutical_A | none (0) | none (0) | none (0) |
| 1000 | biological_B|stars_B | none (0) | none (0) | none (0) |
| 1000 | biological_B|text_only_B | none (0) | none (0) | none (0) |
| 1000 | herbal_A|herbal_B | none (0) | none (0) | none (0) |
| 1000 | herbal_A|pharmaceutical_A | none (0) | none (0) | none (0) |
| 1000 | herbal_A|stars_B | none (0) | none (0) | none (0) |
| 1000 | herbal_A|text_only_B | none (0) | none (0) | none (0) |
| 1000 | herbal_B|pharmaceutical_A | none (0) | none (0) | none (0) |
| 1000 | herbal_B|stars_B | none (0) | none (0) | none (0) |
| 1000 | herbal_B|text_only_B | none (0) | none (0) | none (0) |
| 1000 | pharmaceutical_A|stars_B | none (0) | none (0) | none (0) |
| 1000 | pharmaceutical_A|text_only_B | none (0) | none (0) | none (0) |
| 1000 | stars_B|text_only_B | none (0) | none (0) | none (0) |
| 2000 | biological_B|herbal_A | genre-like (1) | none (0) | none (0) |
| 2000 | biological_B|herbal_B | none (0) | none (0) | none (0) |
| 2000 | biological_B|pharmaceutical_A | none (0) | none (0) | none (0) |
| 2000 | biological_B|stars_B | none (0) | none (0) | none (0) |
| 2000 | herbal_A|herbal_B | none (0) | none (0) | none (0) |
| 2000 | herbal_A|pharmaceutical_A | none (0) | none (0) | none (0) |
| 2000 | herbal_A|stars_B | none (0) | none (0) | none (0) |
| 2000 | herbal_B|pharmaceutical_A | none (0) | none (0) | none (0) |
| 2000 | herbal_B|stars_B | none (0) | none (0) | none (0) |
| 2000 | pharmaceutical_A|stars_B | none (0) | none (0) | none (0) |
| 5000 | biological_B|herbal_A | genre-like (2) | genre-like (1) | none (0) |
| 5000 | biological_B|stars_B | none (0) | none (0) | none (0) |
| 5000 | herbal_A|stars_B | genre-like (1) | genre-like (1) | none (0) |

Number of unadjusted hits (p_emp < 0.05) by tier for b=2: 22 of 155, 12 of 104, 7 of 33 (about 5% expected under a null, but the tests are strongly correlated, so these counts are descriptive).

### Shift profile (post hoc, descriptive)

### Shift profile, mean |delta| / pooled draw sd per family (descriptive, post hoc; draws overlap so sd is understated, the comparison across rows is what matters)

| source | N | pair | frequency (hapax, heaps, zipf, top50) | form (h2, wlen, f1) | line (prefix, mg) |
|---|---|---|---|---|---|
| Voynich | 1000 | biological_B|herbal_A | 2.64 | 3.86 | 0.80 |
| Voynich | 1000 | biological_B|herbal_B | 2.88 | 2.54 | 2.12 |
| Voynich | 1000 | biological_B|pharmaceutical_A | 3.03 | 2.74 | 1.50 |
| Voynich | 1000 | biological_B|stars_B | 2.45 | 1.84 | 2.33 |
| Voynich | 1000 | biological_B|text_only_B | 3.18 | 2.68 | 3.36 |
| Voynich | 1000 | herbal_A|herbal_B | 0.34 | 2.21 | 1.88 |
| Voynich | 1000 | herbal_A|pharmaceutical_A | 0.55 | 2.58 | 1.33 |
| Voynich | 1000 | herbal_A|stars_B | 0.47 | 2.94 | 1.86 |
| Voynich | 1000 | herbal_A|text_only_B | 0.63 | 2.60 | 2.51 |
| Voynich | 1000 | herbal_B|pharmaceutical_A | 0.39 | 0.72 | 1.08 |
| Voynich | 1000 | herbal_B|stars_B | 0.30 | 1.81 | 0.31 |
| Voynich | 1000 | herbal_B|text_only_B | 0.45 | 1.07 | 0.85 |
| Voynich | 1000 | pharmaceutical_A|stars_B | 0.54 | 1.43 | 1.16 |
| Voynich | 1000 | pharmaceutical_A|text_only_B | 0.94 | 0.58 | 2.31 |
| Voynich | 1000 | stars_B|text_only_B | 0.16 | 1.17 | 0.72 |
| Culpeper genre control | 1000 | compounds|simples | 0.97 | 1.47 | nan |
| planted line-grammar | 1000 | stars_B|herbal_A | 2.13 | 4.48 | 5.91 |
| planted line-grammar | 1000 | biological_B|herbal_A | 0.38 | 3.35 | 0.63 |
| planted line-grammar | 1000 | biological_B|stars_B | 1.57 | 4.66 | 5.03 |
| pure generator | 1000 | stars_B|herbal_A | 0.93 | 3.52 | 0.42 |
| pure generator | 1000 | biological_B|herbal_A | 0.28 | 3.05 | 0.49 |
| pure generator | 1000 | biological_B|stars_B | 0.77 | 1.08 | 0.61 |
| Voynich | 2000 | biological_B|herbal_A | 2.88 | 4.99 | 1.57 |
| Voynich | 2000 | biological_B|herbal_B | 3.85 | 3.76 | 3.37 |
| Voynich | 2000 | biological_B|pharmaceutical_A | 3.99 | 3.67 | 2.77 |
| Voynich | 2000 | biological_B|stars_B | 2.87 | 2.41 | 3.18 |
| Voynich | 2000 | herbal_A|herbal_B | 0.56 | 2.99 | 2.86 |
| Voynich | 2000 | herbal_A|pharmaceutical_A | 0.53 | 3.64 | 2.02 |
| Voynich | 2000 | herbal_A|stars_B | 0.64 | 3.61 | 2.41 |
| Voynich | 2000 | herbal_B|pharmaceutical_A | 1.28 | 1.41 | 2.42 |
| Voynich | 2000 | herbal_B|stars_B | 0.73 | 2.09 | 0.24 |
| Voynich | 2000 | pharmaceutical_A|stars_B | 0.81 | 1.73 | 1.86 |
| Culpeper genre control | 2000 | compounds|simples | 1.35 | 1.85 | nan |
| planted line-grammar | 2000 | stars_B|herbal_A | 2.61 | 6.46 | 8.52 |
| planted line-grammar | 2000 | biological_B|herbal_A | 0.48 | 4.87 | 0.94 |
| planted line-grammar | 2000 | biological_B|stars_B | 1.98 | 7.71 | 8.34 |
| pure generator | 2000 | stars_B|herbal_A | 1.14 | 5.18 | 0.70 |
| pure generator | 2000 | biological_B|herbal_A | 0.62 | 4.89 | 1.10 |
| pure generator | 2000 | biological_B|stars_B | 0.94 | 1.75 | 0.85 |
| Voynich | 5000 | biological_B|herbal_A | 4.56 | 9.23 | 3.32 |
| Voynich | 5000 | biological_B|stars_B | 2.78 | 3.54 | 7.97 |
| Voynich | 5000 | herbal_A|stars_B | 1.00 | 5.76 | 5.21 |
| Culpeper genre control | 5000 | compounds|simples | 2.00 | 2.40 | nan |
| planted line-grammar | 5000 | stars_B|herbal_A | 3.81 | 12.74 | 17.69 |
| planted line-grammar | 5000 | biological_B|herbal_A | 1.26 | 9.89 | 1.86 |
| planted line-grammar | 5000 | biological_B|stars_B | 3.11 | 19.44 | 18.56 |
| pure generator | 5000 | stars_B|herbal_A | 1.75 | 10.39 | 1.03 |
| pure generator | 5000 | biological_B|herbal_A | 1.39 | 10.33 | 1.83 |
| pure generator | 5000 | biological_B|stars_B | 1.95 | 4.05 | 1.29 |

### Controls, full rows

### Controls

| control | N | pair | class | Holm-significant | restricted-significant | cells (tokens) |
|---|---|---|---|---|---|---|
| culp_N1000 | 1000 | compounds|simples | genre-like | wlen | wlen | {'compounds': 92230, 'simples': 26312} |
| culp_N2000 | 2000 | compounds|simples | genre-like | wlen | wlen | {'compounds': 92230, 'simples': 26312} |
| culp_N5000 | 5000 | compounds|simples | parameter-like | f1, h2, hapax, wlen | wlen | {'compounds': 92230, 'simples': 26312} |
| culphalf_N1000 | 1000 | h1|h2 | none | - | - | {'h1': 46550, 'h2': 45680} |
| culphalf_N2000 | 2000 | h1|h2 | none | - | - | {'h1': 46550, 'h2': 45680} |
| plant_N1000 | 1000 | stars_B|herbal_A | genre-like | f1 | - | {'biological_B': 6820, 'herbal_A': 8244, 'stars_B': 10890} |
| plant_N1000 | 1000 | biological_B|herbal_A | none | - | - | {'biological_B': 6820, 'herbal_A': 8244, 'stars_B': 10890} |
| plant_N1000 | 1000 | biological_B|stars_B | none | - | - | {'biological_B': 6820, 'herbal_A': 8244, 'stars_B': 10890} |
| plant_N2000 | 2000 | stars_B|herbal_A | genre-like | f1 | - | {'biological_B': 6820, 'herbal_A': 8244, 'stars_B': 10890} |
| plant_N2000 | 2000 | biological_B|herbal_A | none | - | - | {'biological_B': 6820, 'herbal_A': 8244, 'stars_B': 10890} |
| plant_N2000 | 2000 | biological_B|stars_B | none | - | - | {'biological_B': 6820, 'herbal_A': 8244, 'stars_B': 10890} |
| plant_N5000 | 5000 | stars_B|herbal_A | genre-like | f1 | - | {'biological_B': 6820, 'herbal_A': 8244, 'stars_B': 10890} |
| plant_N5000 | 5000 | biological_B|herbal_A | genre-like | wlen | - | {'biological_B': 6820, 'herbal_A': 8244, 'stars_B': 10890} |
| plant_N5000 | 5000 | biological_B|stars_B | none | - | - | {'biological_B': 6820, 'herbal_A': 8244, 'stars_B': 10890} |
| pure_N1000 | 1000 | stars_B|herbal_A | none | - | - | {'biological_B': 6820, 'herbal_A': 8244, 'stars_B': 10890} |
| pure_N1000 | 1000 | biological_B|herbal_A | none | - | - | {'biological_B': 6820, 'herbal_A': 8244, 'stars_B': 10890} |
| pure_N1000 | 1000 | biological_B|stars_B | none | - | - | {'biological_B': 6820, 'herbal_A': 8244, 'stars_B': 10890} |
| pure_N2000 | 2000 | stars_B|herbal_A | none | - | - | {'biological_B': 6820, 'herbal_A': 8244, 'stars_B': 10890} |
| pure_N2000 | 2000 | biological_B|herbal_A | genre-like | f1 | - | {'biological_B': 6820, 'herbal_A': 8244, 'stars_B': 10890} |
| pure_N2000 | 2000 | biological_B|stars_B | none | - | - | {'biological_B': 6820, 'herbal_A': 8244, 'stars_B': 10890} |
| pure_N5000 | 5000 | stars_B|herbal_A | genre-like | f1 | - | {'biological_B': 6820, 'herbal_A': 8244, 'stars_B': 10890} |
| pure_N5000 | 5000 | biological_B|herbal_A | genre-like | f1 | - | {'biological_B': 6820, 'herbal_A': 8244, 'stars_B': 10890} |
| pure_N5000 | 5000 | biological_B|stars_B | none | - | - | {'biological_B': 6820, 'herbal_A': 8244, 'stars_B': 10890} |
| purehalf_N1000 | 1000 | h1|h2 | none | - | - | {'h1': 4302, 'h2': 3942} |
| purehalf_N2000 | 2000 | h1|h2 | none | - | - | {'h1': 4302, 'h2': 3942} |
| vhalf_biological_B_N1000 | 1000 | h1|h2 | none | - | - | {'h1': 4221, 'h2': 2599} |
| vhalf_biological_B_N2000 | 2000 | h1|h2 | none | - | - | {'h1': 4221, 'h2': 2599} |
| vhalf_herbal_A_N1000 | 1000 | h1|h2 | none | - | - | {'h1': 4302, 'h2': 3942} |
| vhalf_herbal_A_N2000 | 2000 | h1|h2 | none | - | - | {'h1': 4302, 'h2': 3942} |
| vhalf_stars_B_N1000 | 1000 | h1|h2 | none | - | - | {'h1': 6855, 'h2': 4035} |
| vhalf_stars_B_N2000 | 2000 | h1|h2 | none | - | - | {'h1': 6855, 'h2': 4035} |

## Figure

`results77/scaling.png`: each metric's cell means at the three tiers, error bars the sd over 200 contiguous windows.

![scaling](../results77/scaling.png)

## Limits

- Sections, Currier language, hand and quire are confounded (stars B is nearly all hand 3). A section is 2 to 24 bifolia; the effective number of independent units is about 25 and for stars B, biological B, pharmaceutical A and text-only B it is 2 to 6. The block null reflects that and is low-power for any effect carried by a few units, as the planted control shows.
- Draws overlap heavily when N is a large share of a cell (N=5000 against 6.8k to 10.9k tokens), so the within-cell draw sd understates sampling noise; the p values do not rely on it. Conditioning the null on every pseudo-cell reaching N tokens rejects many permutations at N=5000 (19,705 rejected for 1,000 accepted), which narrows the null for the largest tier.
- The genre/parameter rule reads vocabulary re-weighting as genre-like and is operational; Culpeper at N=5000 shows it flips to parameter-like with sample size when the effect is real and the null is narrow.
- Culpeper has no line breaks, so line-edge measures have no real-text control for genre; the planted generator is the only line-edge positive control and it failed on power. One-glyph F1 differs between cells even in a single-parameter generator (pure run, f1 hits at N=2000 and 5000), so an F1 hit alone is weak evidence of anything.
- The ZL bifolium structure is bound order, not original order. Normal-approximation p values are used for Holm (1,000 replicates cannot resolve 1/155 corrections); empirical p values are in the JSON beside them, and null tail shares at |z| >= 1.96 are stored per metric.
- Nothing here bears on what the text says or whether it carries meaning.

## Deviations from the prereg (dated 2026-11-21)

1. The null replicate rule: the prereg said a replicate with a pseudo-cell below N tokens is skipped. First run skipped 75% of replicates for the small cells and conditioned the null on cell sizes by accident of the permutation, so the permutation is redrawn (up to 1,000 tries) until every pseudo-cell holds at least N tokens, the same inclusion rule as the observed cells. The number of rejected permutations is in each JSON (`permutations_rejected_for_size`).
2. Sensitivity runs (b=1, 4) use 200 replicates; the prereg fixed 1,000 only for the primary.
3. The secondary "within-section page-block resampling" null is implemented as the within-source half-split control (first half versus second half in bifolium order), run at N=1000 and where halves hold at least 2,200 tokens at N=2000; it is not a separate metric null.
4. The shift-profile table (frequency versus form versus line family, |delta| / pooled draw sd) was added after seeing the pair tables; it is descriptive and gets no class.
5. Culpeper blocks are 2 pages (about 1.7k tokens), a token-size match to 2 bifolia (about 1.4k tokens) rather than a literal bifolium.
