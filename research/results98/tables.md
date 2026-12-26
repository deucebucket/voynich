# Round 98 tables

Headline (EVAL, spelling vs set): **prefix-set dependent (PFX4: neither a spelling rule nor a selected set as modelled; PFX6: selected set)**.

FIT rule (first units, line-start / mid-line share > 1.5, >= 30 line starts): ['d', 's', 't', 'y'] (equals PFX4: True).

| unit | LS n | LS share | mid share | ratio |
|---|---|---|---|---|
| d | 340 | 0.209 | 0.064 | 3.24 |
| y | 305 | 0.187 | 0.032 | 5.82 |
| o | 266 | 0.163 | 0.225 | 0.72 |
| s | 188 | 0.115 | 0.011 | 10.59 |
| qo | 169 | 0.104 | 0.155 | 0.67 |
| t | 119 | 0.073 | 0.015 | 4.74 |
| sh | 86 | 0.053 | 0.079 | 0.67 |
| ch | 70 | 0.043 | 0.215 | 0.20 |
| l | 29 | 0.018 | 0.043 | 0.41 |
| k | 15 | 0.009 | 0.042 | 0.22 |
| p | 12 | 0.007 | 0.001 | 11.88 |

# PFX4 ('s', 'd', 't', 'y')

Calibration (FIT pooled, LM): N 1697, R_prereg 0.503, r_u s 0.106, d 0.171, t 0.063, y 0.164; SET q 0.488, |V| 407; SPELL map 16 stems, residual s 0.071, d 0.104, t 0.054, y 0.194.

## PFX4 eval: model distributions (30 calibration seeds) and Voynich

| model | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 |
|---|---|---|---|---|---|
| SPELL | 1.004 ± 0.015 | 10.510 ± 3.481 | -0.023 ± 1.040 | 0.263 ± 0.049 | 14.733 ± 1.461 |
| SET | 0.991 ± 0.017 | 59.628 ± 11.527 | 23.370 ± 5.994 | 0.653 ± 0.076 | 6.133 ± 1.279 |
| WRAP | 1.112 ± 0.009 | -0.628 ± 1.065 | 0.236 ± 0.923 | 0.260 ± 0.040 | 14.467 ± 1.676 |
| SPELL+WRAP | 1.124 ± 0.012 | 8.651 ± 2.165 | 0.219 ± 1.152 | 0.278 ± 0.052 | 13.967 ± 1.377 |
| SET+WRAP | 1.109 ± 0.013 | 62.469 ± 13.411 | 25.833 ± 5.988 | 0.705 ± 0.074 | 5.067 ± 1.202 |
| **Voynich** | 1.040 | 47.280 | 6.173 | 0.381 | 11.000 |

| measure | SPELL | SET | WRAP | SPELL+WRAP | SET+WRAP | models that fit |
|---|---|---|---|---|---|---|
| lambda (length) | z +2.3 (p 0.081) | z +3.0 (p 0.022) | z -7.9 (p 3.5e-14) | z -6.9 (p 8.4e-11) | z -5.3 (p 1.5e-06) | SPELL |
| z_S (prefix-specific) | z +10.6 (p 8e-25) | z -1.1 (p 0.51) | z +45.0 (p 0) | z +17.8 (p 5.8e-70) | z -1.1 (p 0.51) | SET, SET+WRAP |
| z_Cs (stem conservation) | z +6.0 (p 3.5e-08) | z -2.9 (p 0.025) | z +6.4 (p 1.9e-09) | z +5.2 (p 2.8e-06) | z -3.3 (p 0.0092) | none |
| D (ratio dispersion) | z +2.4 (p 0.074) | z -3.6 (p 0.0037) | z +3.1 (p 0.018) | z +2.0 (p 0.14) | z -4.3 (p 0.00015) | SPELL, SPELL+WRAP |

Spelling vs set: **neither a spelling rule nor a selected set as modelled** (raw: neither a spelling rule nor a selected set as modelled); layout: False (raw False); models fitting all four: none; nearest: SET; gates from eval.

## PFX4 full: model distributions (30 calibration seeds) and Voynich

| model | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 |
|---|---|---|---|---|---|
| SPELL | 1.007 ± 0.010 | 19.970 ± 4.638 | 0.157 ± 1.020 | 0.210 ± 0.036 | 16.333 ± 1.241 |
| SET | 0.985 ± 0.014 | 106.693 ± 23.501 | 34.617 ± 6.544 | 0.598 ± 0.040 | 6.567 ± 1.223 |
| WRAP | 1.108 ± 0.009 | 0.030 ± 1.149 | 0.184 ± 1.158 | 0.214 ± 0.052 | 16.000 ± 1.462 |
| SPELL+WRAP | 1.131 ± 0.010 | 18.460 ± 2.754 | -0.355 ± 1.185 | 0.199 ± 0.043 | 16.533 ± 1.279 |
| SET+WRAP | 1.112 ± 0.011 | 125.067 ± 17.777 | 43.201 ± 7.874 | 0.671 ± 0.049 | 4.900 ± 1.398 |
| **Voynich** | 1.033 | 99.356 | 29.181 | 0.692 | 7.000 |

| measure | SPELL | SET | WRAP | SPELL+WRAP | SET+WRAP | models that fit |
|---|---|---|---|---|---|---|
| lambda (length) | z +2.6 (p 0.059) | z +3.6 (p 0.0027) | z -8.3 (p 7e-16) | z -10.0 (p 1.3e-22) | z -7.0 (p 1.9e-11) | SPELL |
| z_S (prefix-specific) | z +17.1 (p 1.7e-64) | z -0.3 (p 1) | z +86.4 (p 0) | z +29.4 (p 2.4e-188) | z -1.4 (p 0.59) | SET, SET+WRAP |
| z_Cs (stem conservation) | z +28.5 (p 8e-177) | z -0.8 (p 1) | z +25.0 (p 3.7e-137) | z +24.9 (p 5.3e-136) | z -1.8 (p 0.37) | SET, SET+WRAP |
| D (ratio dispersion) | z +13.6 (p 7.5e-41) | z +2.4 (p 0.11) | z +9.2 (p 3.5e-19) | z +11.5 (p 2.6e-29) | z +0.4 (p 1) | SET, SET+WRAP |

Spelling vs set: **selected set** (raw: selected set); layout: False (raw False); models fitting all four: none; nearest: SET; gates from eval.

## PFX4 evalA: model distributions (30 calibration seeds) and Voynich

| model | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 |
|---|---|---|---|---|---|
| SPELL | 0.991 ± 0.031 | 2.126 ± 1.836 | 0.170 ± 1.002 | 0.288 ± 0.107 | 5.567 ± 1.591 |
| SET | 0.995 ± 0.021 | 11.144 ± 5.805 | 4.743 ± 3.166 | 0.512 ± 0.097 | 3.133 ± 1.137 |
| WRAP | 1.142 ± 0.022 | -0.834 ± 0.782 | -0.822 ± 0.609 | 0.284 ± 0.105 | 3.500 ± 0.938 |
| SPELL+WRAP | 1.140 ± 0.025 | 1.779 ± 1.962 | -0.519 ± 0.572 | 0.325 ± 0.087 | 3.633 ± 1.189 |
| SET+WRAP | 1.152 ± 0.023 | 4.152 ± 2.717 | 1.033 ± 1.276 | 0.497 ± 0.124 | 2.000 ± 1.438 |
| **Voynich** | 1.085 | 5.065 | 1.726 | 0.506 | 3.000 |

| measure | SPELL | SET | WRAP | SPELL+WRAP | SET+WRAP | models that fit |
|---|---|---|---|---|---|---|
| lambda (length) | z +3.0 (p 0.039) | z +4.2 (p 0.00041) | z -2.6 (p 0.14) | z -2.2 (p 0.39) | z -2.8 (p 0.066) | WRAP, SPELL+WRAP, SET+WRAP |
| z_S (prefix-specific) | z +1.6 (p 0.87) | z -1.0 (p 1) | z +7.5 (p 9.5e-13) | z +1.7 (p 0.85) | z +0.3 (p 1) | SPELL, SET, SPELL+WRAP, SET+WRAP |
| z_Cs (stem conservation) | z +1.6 (p 0.87) | z -1.0 (p 1) | z +4.2 (p 0.00052) | z +3.9 (p 0.0015) | z +0.5 (p 1) | SPELL, SET, SET+WRAP |
| D (ratio dispersion) | z +2.0 (p 0.42) | z -0.1 (p 1) | z +2.1 (p 0.42) | z +2.1 (p 0.42) | z +0.1 (p 1) | SPELL, SET, WRAP, SPELL+WRAP, SET+WRAP |

Spelling vs set: **inconclusive (instrument)** (raw: undecided (both fit)); layout: inconclusive (instrument) (raw True); models fitting all four: ['SET+WRAP']; nearest: SET+WRAP; gates from evalA.

## PFX4 evalB: model distributions (30 calibration seeds) and Voynich

| model | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 |
|---|---|---|---|---|---|
| SPELL | 1.014 ± 0.019 | 6.745 ± 3.085 | -0.019 ± 1.492 | 0.256 ± 0.063 | 11.100 ± 1.423 |
| SET | 1.009 ± 0.020 | 57.027 ± 11.624 | 29.974 ± 6.289 | 0.803 ± 0.082 | 4.100 ± 1.242 |
| WRAP | 1.105 ± 0.014 | -0.692 ± 0.945 | -0.523 ± 0.885 | 0.252 ± 0.062 | 11.133 ± 1.525 |
| SPELL+WRAP | 1.120 ± 0.019 | 4.183 ± 1.773 | -0.636 ± 1.258 | 0.250 ± 0.071 | 9.800 ± 2.058 |
| SET+WRAP | 1.100 ± 0.018 | 64.843 ± 15.803 | 29.057 ± 6.565 | 0.860 ± 0.127 | 3.033 ± 1.273 |
| **Voynich** | 1.038 | 49.986 | 11.671 | 0.696 | 8.000 |

| measure | SPELL | SET | WRAP | SPELL+WRAP | SET+WRAP | models that fit |
|---|---|---|---|---|---|---|
| lambda (length) | z +1.3 (p 0.95) | z +1.4 (p 0.92) | z -4.7 (p 3.1e-05) | z -4.3 (p 0.00021) | z -3.5 (p 0.0038) | SPELL, SET |
| z_S (prefix-specific) | z +14.0 (p 2.3e-43) | z -0.6 (p 0.95) | z +53.6 (p 0) | z +25.8 (p 7.8e-146) | z -0.9 (p 0.95) | SET, SET+WRAP |
| z_Cs (stem conservation) | z +7.8 (p 7e-14) | z -2.9 (p 0.029) | z +13.8 (p 5.3e-42) | z +9.8 (p 2.2e-21) | z -2.6 (p 0.057) | SET+WRAP |
| D (ratio dispersion) | z +7.0 (p 4.2e-11) | z -1.3 (p 0.95) | z +7.2 (p 1.1e-11) | z +6.2 (p 5.3e-09) | z -1.3 (p 0.95) | SET, SET+WRAP |

Spelling vs set: **selected set** (raw: selected set); layout: False (raw False); models fitting all four: none; nearest: SET; gates from evalB.

## PFX4 instrument gates (validation seeds)

| scope | own-fit SPELL/SET/WRAP/S+W/SET+W | G-ss shares | G-lay shares | G-pos (SPELL10 -> spelling) |
|---|---|---|---|---|
| eval | 0.90/1.00/0.87/0.83/0.97 | 1.00, 1.00, 1.00, 1.00 (pass) | 1.00, 1.00, 1.00 (pass) | 0.90 (pass) |
| evalA | 0.93/0.97/0.77/0.90/0.97 | 0.37, 0.07, 0.67, 0.50 (FAIL) | 1.00, 0.60, 1.00 (FAIL) | 0.00 (FAIL) |
| evalB | 0.93/0.93/0.97/0.97/0.97 | 1.00, 1.00, 1.00, 1.00 (pass) | 1.00, 1.00, 1.00 (pass) | 0.83 (pass) |

Shuffled Voynich: S and Cs not Holm-significant in 0.93 of seeds (pass); median lambda 0.989. Timm EVAL pass True, full pass True.

## PFX4 controls and references (EVAL; medians over 30 seeds or single corpus)

| corpus | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 | nearest model |
|---|---|---|---|---|---|---|
| shuffled | 0.989 | -0.334 | -0.040 | 0.259 | 15.000 | {'SPELL': 30, 'SET': 0, 'WRAP': 0, 'SPELL+WRAP': 0, 'SET+WRAP': 0} |
| ADD | 0.987 | -0.287 | 4.667 | 0.324 | 11.500 | {'SPELL': 23, 'SET': 7, 'WRAP': 0, 'SPELL+WRAP': 0, 'SET+WRAP': 0} |
| LEX_freq | 0.994 | 100.122 | 47.987 | 0.755 | 5.000 | {'SPELL': 0, 'SET': 30, 'WRAP': 0, 'SPELL+WRAP': 0, 'SET+WRAP': 0} |
| SPELL10 | 1.022 | 22.153 | 0.750 | 0.290 | 14.000 | {'SPELL': 28, 'SET': 2, 'WRAP': 0, 'SPELL+WRAP': 0, 'SET+WRAP': 0} |
| timm|eval (N 1613) | 1.053 | -1.971 | -0.932 | 0.270 | 6.000 | SPELL |
| timm|full (N 3311) | 1.008 | 0.235 | -0.511 | 0.205 | 10.000 | - |
| herbarium_de (N 1615) | 1.206 | -0.150 | 0.922 | 0.309 | 14.000 | SPELL+WRAP |
| pittura_it (N 1990) | 1.297 | -2.424 | 1.710 | 0.308 | 11.000 | SPELL+WRAP |
| pliny_la (N 1604) | 1.253 | -0.789 | -1.117 | 0.263 | 5.000 | SPELL+WRAP |

## PFX4 natural-text gate (part A, full text, letter prefix set)

| text | N | R_prereg | phi_ex LM (sd) | phi_ex unmatched | z C / B / S / P / Cs (LM) |
|---|---|---|---|---|---|
| herbarium_de | 1615 | 0.024 | -0.003 (0.008) | 0.102 | +0.5 / -0.1 / -0.3 / -1.2 / +0.4 |
| pittura_it | 1990 | 0.003 | -0.000 (0.005) | 0.136 | +0.3 / +1.4 / -2.7 / -2.0 / +1.8 |
| pliny_la | 56736 | 0.001 | 0.000 (0.001) | 0.116 | +1.8 / +1.6 / -1.6 / -1.3 / +1.5 |

g_nat = 0.012; Voynich EVAL phi_ex LM = 0.058 -> beyond natural layout.

#371 predictions on EVAL: {'spelling_B18_ge14': False, 'spelling_Cs_within_SPELL_2sd': False, 'set_D_gt_0.6': False, 'set_Cs_far_outside_SPELL_(>4sd)': True}

## PFX4 Voynich part A (R_prereg; 200-replicate null)

| scored set | N | R_prereg | C z | B z | S z | P z | Cs z | phi_ex | Holm max p |
|---|---|---|---|---|---|---|---|---|---|
| eval|LM | 1608 | 0.385 | +15.5 | +14.5 | +47.3 | +28.5 | +6.2 | 0.058 | 6.5e-48 |
| eval|unmatched | 1608 | 0.382 | +11.9 | +18.0 | +40.7 | +24.6 | +5.8 | 0.047 | 1.1e-32 |
| full|LM | 3305 | 0.448 | +52.2 | +28.9 | +99.4 | +56.7 | +29.2 | 0.091 | 3e-184 |
| fit|LM | 1697 | 0.503 | +44.0 | +18.5 | +71.0 | +42.8 | +32.7 | 0.101 | 1.3e-76 |
| evalA|LM | 696 | 0.278 | +1.1 | +6.7 | +5.1 | +1.2 | +1.7 | -0.005 | 0.22 |
| evalB|LM | 854 | 0.430 | +18.8 | +6.3 | +50.0 | +24.8 | +11.7 | 0.092 | 1.5e-10 |
| fullA|LM | 1277 | 0.326 | +20.3 | +21.4 | +19.2 | +7.4 | +16.8 | 0.069 | 5.3e-14 |
| fullB|LM | 1970 | 0.501 | +76.7 | +24.0 | +123.0 | +68.7 | +55.6 | 0.129 | 5.8e-128 |

### PFX4 per-stem families, eval|LM (top 18; E = N m_LM(F))

| stem | bare O | prefixed O | family O / E | ratio | Poisson sd | by prefix |
|---|---|---|---|---|---|---|
| aiin | 0 | 80 | 80 / 52.4 | 1.53 | 0.14 | s 19, d 58, t 3 |
| ol | 16 | 42 | 58 / 46.4 | 1.25 | 0.15 | s 27, d 8, t 6, y 1 |
| shedy | 4 | 35 | 39 / 32.9 | 1.19 | 0.17 | s 4, d 23, t 2, y 6 |
| chedy | 4 | 26 | 30 / 32.5 | 0.92 | 0.18 | s 4, d 10, t 8, y 4 |
| qokeedy | 24 | 0 | 24 / 30.5 | 0.79 | 0.18 | - |
| ar | 1 | 24 | 25 / 25.1 | 1.00 | 0.20 | s 12, d 7, t 4, y 1 |
| chol | 5 | 13 | 18 / 24.2 | 0.74 | 0.20 | d 6, t 1, y 6 |
| qokedy | 16 | 0 | 16 / 23.6 | 0.68 | 0.21 | - |
| qokain | 21 | 0 | 21 / 23.4 | 0.90 | 0.21 | - |
| or | 15 | 31 | 46 / 22.4 | 2.06 | 0.21 | s 17, d 10, t 4 |
| qokaiin | 16 | 0 | 16 / 19.5 | 0.82 | 0.23 | - |
| al | 0 | 12 | 12 / 19.2 | 0.62 | 0.23 | s 6, d 4, t 2 |
| ain | 0 | 36 | 36 / 16.7 | 2.16 | 0.24 | s 13, d 22, t 1 |
| chey | 3 | 10 | 13 / 15.8 | 0.82 | 0.25 | s 1, d 4, t 1, y 4 |
| qokal | 13 | 0 | 13 / 14.4 | 0.90 | 0.26 | - |
| shey | 3 | 17 | 20 / 14.1 | 1.42 | 0.27 | s 5, d 4, t 2, y 6 |
| chy | 1 | 6 | 7 / 14.1 | 0.50 | 0.27 | d 4, y 2 |
| qol | 13 | 0 | 13 / 13.4 | 0.97 | 0.27 | - |

Spearman(log ratio, log mid-line family frequency) = +0.29; B18 = 11.

### PFX4 per-stem families, full|LM (top 18; E = N m_LM(F))

| stem | bare O | prefixed O | family O / E | ratio | Poisson sd | by prefix |
|---|---|---|---|---|---|---|
| aiin | 0 | 226 | 226 / 132.2 | 1.71 | 0.09 | s 54, d 155, t 12, y 5 |
| ol | 32 | 69 | 101 / 69.6 | 1.45 | 0.12 | s 35, d 14, t 19, y 1 |
| ar | 2 | 80 | 82 / 58.3 | 1.41 | 0.13 | s 30, d 36, t 13, y 1 |
| chedy | 6 | 45 | 51 / 54.9 | 0.93 | 0.13 | s 6, d 17, t 15, y 7 |
| qokeedy | 29 | 0 | 29 / 45.2 | 0.64 | 0.15 | - |
| or | 31 | 60 | 91 / 44.9 | 2.03 | 0.15 | s 30, d 19, t 9, y 2 |
| chol | 16 | 18 | 34 / 44.3 | 0.77 | 0.15 | s 1, d 8, t 1, y 8 |
| al | 1 | 17 | 18 / 42.0 | 0.43 | 0.15 | s 10, d 5, t 2 |
| shedy | 7 | 43 | 50 / 39.5 | 1.27 | 0.16 | s 5, d 29, t 2, y 7 |
| qokaiin | 29 | 0 | 29 / 37.8 | 0.77 | 0.16 | - |
| qokeey | 30 | 0 | 30 / 37.3 | 0.81 | 0.16 | - |
| l | 3 | 1 | 4 / 37.1 | 0.11 | 0.16 | d 1 |
| chey | 5 | 25 | 30 / 37.1 | 0.81 | 0.16 | s 3, d 11, t 2, y 9 |
| qokain | 25 | 0 | 25 / 35.8 | 0.70 | 0.17 | - |
| qokedy | 20 | 0 | 20 / 33.3 | 0.60 | 0.17 | - |
| okaiin | 15 | 1 | 16 / 30.9 | 0.52 | 0.18 | s 1 |
| ain | 0 | 83 | 83 / 29.4 | 2.82 | 0.18 | s 34, d 47, t 2 |
| o | 19 | 2 | 21 / 29.3 | 0.72 | 0.18 | s 1, t 1 |

Spearman(log ratio, log mid-line family frequency) = +0.65; B18 = 7.

### PFX4 per-stem families, evalA|LM (top 18; E = N m_LM(F))

| stem | bare O | prefixed O | family O / E | ratio | Poisson sd | by prefix |
|---|---|---|---|---|---|---|
| aiin | 0 | 28 | 28 / 35.8 | 0.78 | 0.17 | s 3, d 23, t 2 |
| chol | 4 | 12 | 16 / 22.4 | 0.72 | 0.21 | d 5, t 1, y 6 |
| chy | 1 | 5 | 6 / 13.7 | 0.44 | 0.27 | d 3, y 2 |
| chor | 4 | 20 | 24 / 12.7 | 1.89 | 0.28 | s 1, d 6, t 3, y 10 |
| ar | 0 | 8 | 8 / 10.2 | 0.78 | 0.31 | s 2, d 4, t 2 |

Spearman(log ratio, log mid-line family frequency) = -0.10; B18 = 3.

### PFX4 per-stem families, evalB|LM (top 18; E = N m_LM(F))

| stem | bare O | prefixed O | family O / E | ratio | Poisson sd | by prefix |
|---|---|---|---|---|---|---|
| qokeedy | 24 | 0 | 24 / 29.4 | 0.82 | 0.18 | - |
| ol | 10 | 33 | 43 / 29.2 | 1.47 | 0.19 | s 24, d 5, t 4 |
| qokedy | 16 | 0 | 16 / 22.0 | 0.73 | 0.21 | - |
| qokain | 21 | 0 | 21 / 21.4 | 0.98 | 0.22 | - |
| shedy | 4 | 34 | 38 / 20.7 | 1.83 | 0.22 | s 4, d 22, t 2, y 6 |
| chedy | 4 | 26 | 30 / 20.7 | 1.45 | 0.22 | s 4, d 10, t 8, y 4 |
| aiin | 0 | 45 | 45 / 19.3 | 2.33 | 0.23 | s 16, d 28, t 1 |
| qokaiin | 14 | 0 | 14 / 16.5 | 0.85 | 0.25 | - |
| ar | 1 | 16 | 17 / 12.2 | 1.39 | 0.29 | s 10, d 3, t 2, y 1 |
| r | 1 | 0 | 1 / 11.0 | 0.09 | 0.30 | - |
| qokeey | 14 | 0 | 14 / 10.9 | 1.28 | 0.30 | - |
| al | 0 | 10 | 10 / 10.7 | 0.94 | 0.31 | s 6, d 4 |
| shey | 3 | 11 | 14 / 10.5 | 1.34 | 0.31 | s 2, d 3, t 2, y 4 |
| or | 3 | 21 | 24 / 10.3 | 2.33 | 0.31 | s 12, d 5, t 4 |
| chey | 3 | 3 | 6 / 10.3 | 0.58 | 0.31 | d 1, t 1, y 1 |

Spearman(log ratio, log mid-line family frequency) = +0.55; B18 = 8.

# PFX6 ('s', 'd', 't', 'y', 'o', 'sh')

Calibration (FIT pooled, LM): N 1697, R_prereg 0.618, r_u s 0.107, d 0.177, t 0.065, y 0.167, o 0.075, sh 0.027; SET q 0.605, |V| 572; SPELL map 16 stems, residual s 0.132, d 0.170, t 0.102, y 0.288, o 0.000, sh 0.000.

## PFX6 eval: model distributions (30 calibration seeds) and Voynich

| model | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 |
|---|---|---|---|---|---|
| SPELL | 1.000 ± 0.028 | 24.225 ± 5.379 | 0.740 ± 1.281 | 0.298 ± 0.060 | 13.200 ± 1.955 |
| SET | 0.989 ± 0.021 | 61.471 ± 13.893 | 26.745 ± 7.328 | 0.777 ± 0.082 | 3.500 ± 1.280 |
| WRAP | 1.116 ± 0.016 | -0.095 ± 1.154 | 0.350 ± 1.055 | 0.273 ± 0.051 | 13.400 ± 1.886 |
| SPELL+WRAP | 1.131 ± 0.029 | 21.132 ± 4.398 | 0.493 ± 1.088 | 0.293 ± 0.047 | 13.267 ± 1.574 |
| SET+WRAP | 1.113 ± 0.025 | 57.958 ± 11.417 | 28.248 ± 7.066 | 0.807 ± 0.098 | 3.700 ± 1.119 |
| **Voynich** | 1.053 | 32.430 | 14.891 | 0.719 | 10.000 |

| measure | SPELL | SET | WRAP | SPELL+WRAP | SET+WRAP | models that fit |
|---|---|---|---|---|---|---|
| lambda (length) | z +1.9 (p 0.35) | z +3.0 (p 0.033) | z -4.0 (p 0.00074) | z -2.7 (p 0.075) | z -2.4 (p 0.14) | SPELL, SPELL+WRAP, SET+WRAP |
| z_S (prefix-specific) | z +1.5 (p 0.42) | z -2.1 (p 0.26) | z +28.2 (p 1.5e-173) | z +2.6 (p 0.1) | z -2.2 (p 0.2) | SPELL, SET, SPELL+WRAP, SET+WRAP |
| z_Cs (stem conservation) | z +11.0 (p 3.8e-27) | z -1.6 (p 0.42) | z +13.8 (p 6.4e-42) | z +13.2 (p 9.6e-39) | z -1.9 (p 0.35) | SET, SET+WRAP |
| D (ratio dispersion) | z +7.1 (p 2.1e-11) | z -0.7 (p 0.74) | z +8.7 (p 4.5e-17) | z +9.1 (p 1.5e-18) | z -0.9 (p 0.74) | SET, SET+WRAP |

Spelling vs set: **selected set** (raw: selected set); layout: False (raw False); models fitting all four: ['SET+WRAP']; nearest: SET+WRAP; gates from eval.

## PFX6 full: model distributions (30 calibration seeds) and Voynich

| model | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 |
|---|---|---|---|---|---|
| SPELL | 1.009 ± 0.016 | 45.215 ± 6.105 | 0.849 ± 1.146 | 0.227 ± 0.035 | 15.833 ± 0.950 |
| SET | 0.986 ± 0.016 | 104.624 ± 20.164 | 39.441 ± 7.480 | 0.715 ± 0.051 | 3.933 ± 1.172 |
| WRAP | 1.116 ± 0.010 | 0.386 ± 0.990 | 0.110 ± 0.934 | 0.205 ± 0.044 | 16.033 ± 1.299 |
| SPELL+WRAP | 1.140 ± 0.021 | 45.665 ± 9.051 | -0.041 ± 1.239 | 0.200 ± 0.045 | 16.100 ± 1.373 |
| SET+WRAP | 1.118 ± 0.016 | 113.452 ± 16.936 | 43.527 ± 7.634 | 0.737 ± 0.052 | 4.233 ± 0.971 |
| **Voynich** | 1.028 | 81.017 | 35.017 | 0.654 | 4.000 |

| measure | SPELL | SET | WRAP | SPELL+WRAP | SET+WRAP | models that fit |
|---|---|---|---|---|---|---|
| lambda (length) | z +1.2 (p 1) | z +2.7 (p 0.061) | z -8.6 (p 1.2e-16) | z -5.5 (p 5e-07) | z -5.4 (p 5.1e-07) | SPELL, SET |
| z_S (prefix-specific) | z +5.9 (p 5.4e-08) | z -1.2 (p 1) | z +81.5 (p 0) | z +3.9 (p 0.00084) | z -1.9 (p 0.39) | SET, SET+WRAP |
| z_Cs (stem conservation) | z +29.8 (p 6.5e-194) | z -0.6 (p 1) | z +37.4 (p 1.6e-304) | z +28.3 (p 7.2e-175) | z -1.1 (p 1) | SET, SET+WRAP |
| D (ratio dispersion) | z +12.2 (p 5.6e-33) | z -1.2 (p 1) | z +10.2 (p 2.1e-23) | z +10.1 (p 5.2e-23) | z -1.6 (p 0.67) | SET, SET+WRAP |

Spelling vs set: **selected set** (raw: selected set); layout: False (raw False); models fitting all four: ['SET']; nearest: SET; gates from eval.

## PFX6 evalA: model distributions (30 calibration seeds) and Voynich

| model | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 |
|---|---|---|---|---|---|
| SPELL | 0.979 ± 0.038 | 4.080 ± 2.780 | 0.505 ± 1.274 | 0.278 ± 0.110 | 4.600 ± 1.354 |
| SET | 0.991 ± 0.025 | 6.039 ± 3.483 | 3.423 ± 1.602 | 0.491 ± 0.107 | 2.300 ± 0.952 |
| WRAP | 1.154 ± 0.025 | -0.575 ± 0.797 | -0.556 ± 0.632 | 0.275 ± 0.098 | 3.267 ± 0.740 |
| SPELL+WRAP | 1.146 ± 0.039 | 4.615 ± 2.506 | 0.114 ± 1.117 | 0.315 ± 0.122 | 3.267 ± 1.081 |
| SET+WRAP | 1.158 ± 0.040 | 5.397 ± 2.836 | 3.330 ± 2.421 | 0.563 ± 0.155 | 1.533 ± 1.137 |
| **Voynich** | 1.079 | 4.325 | 1.846 | 0.475 | 2.000 |

| measure | SPELL | SET | WRAP | SPELL+WRAP | SET+WRAP | models that fit |
|---|---|---|---|---|---|---|
| lambda (length) | z +2.7 (p 0.13) | z +3.5 (p 0.009) | z -3.0 (p 0.043) | z -1.7 (p 1) | z -2.0 (p 0.69) | SPELL, SPELL+WRAP, SET+WRAP |
| z_S (prefix-specific) | z +0.1 (p 1) | z -0.5 (p 1) | z +6.2 (p 1.5e-08) | z -0.1 (p 1) | z -0.4 (p 1) | SPELL, SET, SPELL+WRAP, SET+WRAP |
| z_Cs (stem conservation) | z +1.1 (p 1) | z -1.0 (p 1) | z +3.8 (p 0.0027) | z +1.5 (p 1) | z -0.6 (p 1) | SPELL, SET, SPELL+WRAP, SET+WRAP |
| D (ratio dispersion) | z +1.8 (p 0.93) | z -0.1 (p 1) | z +2.1 (p 0.6) | z +1.3 (p 1) | z -0.6 (p 1) | SPELL, SET, WRAP, SPELL+WRAP, SET+WRAP |

Spelling vs set: **inconclusive (instrument)** (raw: undecided (both fit)); layout: inconclusive (instrument) (raw False); models fitting all four: ['SPELL', 'SPELL+WRAP', 'SET+WRAP']; nearest: SET+WRAP; gates from evalA.

## PFX6 evalB: model distributions (30 calibration seeds) and Voynich

| model | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 |
|---|---|---|---|---|---|
| SPELL | 1.025 ± 0.033 | 21.546 ± 5.436 | 1.546 ± 1.920 | 0.342 ± 0.092 | 10.067 ± 2.625 |
| SET | 1.009 ± 0.032 | 59.873 ± 13.293 | 35.812 ± 9.032 | 0.983 ± 0.126 | 1.767 ± 0.858 |
| WRAP | 1.107 ± 0.023 | -0.350 ± 0.838 | -0.306 ± 0.938 | 0.265 ± 0.061 | 12.367 ± 1.790 |
| SPELL+WRAP | 1.128 ± 0.037 | 17.095 ± 6.215 | 1.069 ± 2.471 | 0.331 ± 0.078 | 10.167 ± 2.069 |
| SET+WRAP | 1.097 ± 0.026 | 62.844 ± 10.900 | 36.398 ± 6.558 | 0.994 ± 0.107 | 1.333 ± 0.922 |
| **Voynich** | 1.031 | 28.450 | 15.463 | 0.752 | 6.000 |

| measure | SPELL | SET | WRAP | SPELL+WRAP | SET+WRAP | models that fit |
|---|---|---|---|---|---|---|
| lambda (length) | z +0.2 (p 0.98) | z +0.7 (p 0.98) | z -3.3 (p 0.012) | z -2.7 (p 0.08) | z -2.5 (p 0.099) | SPELL, SET, SPELL+WRAP, SET+WRAP |
| z_S (prefix-specific) | z +1.3 (p 0.61) | z -2.4 (p 0.14) | z +34.4 (p 1.6e-257) | z +1.8 (p 0.34) | z -3.2 (p 0.018) | SPELL, SET, SPELL+WRAP |
| z_Cs (stem conservation) | z +7.2 (p 7.1e-12) | z -2.3 (p 0.17) | z +16.8 (p 4e-62) | z +5.8 (p 9.1e-08) | z -3.2 (p 0.017) | SET |
| D (ratio dispersion) | z +4.5 (p 0.00012) | z -1.8 (p 0.34) | z +8.0 (p 2.1e-14) | z +5.4 (p 1e-06) | z -2.3 (p 0.17) | SET, SET+WRAP |

Spelling vs set: **inconclusive (instrument)** (raw: selected set); layout: False (raw False); models fitting all four: ['SET']; nearest: SET; gates from evalB.

## PFX6 instrument gates (validation seeds)

| scope | own-fit SPELL/SET/WRAP/S+W/SET+W | G-ss shares | G-lay shares | G-pos (SPELL10 -> spelling) |
|---|---|---|---|---|
| eval | 0.90/0.87/0.97/0.93/1.00 | 1.00, 1.00, 1.00, 1.00 (pass) | 1.00, 1.00, 1.00 (pass) | 1.00 (pass) |
| evalA | 0.93/0.70/0.73/0.97/0.97 | 0.23, 0.03, 0.50, 0.23 (FAIL) | 1.00, 0.80, 0.97 (pass) | 0.03 (FAIL) |
| evalB | 0.77/1.00/0.93/0.90/0.77 | 1.00, 1.00, 1.00, 1.00 (pass) | 1.00, 1.00, 1.00 (pass) | 1.00 (pass) |

Shuffled Voynich: S and Cs not Holm-significant in 0.93 of seeds (pass); median lambda 0.989. Timm EVAL pass True, full pass True.

## PFX6 controls and references (EVAL; medians over 30 seeds or single corpus)

| corpus | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 | nearest model |
|---|---|---|---|---|---|---|
| shuffled | 0.989 | -0.134 | -0.280 | 0.257 | 15.000 | {'SPELL': 30, 'SET': 0, 'WRAP': 0, 'SPELL+WRAP': 0, 'SET+WRAP': 0} |
| ADD | 0.990 | 0.063 | 12.732 | 0.466 | 8.000 | {'SPELL': 2, 'SET': 28, 'WRAP': 0, 'SPELL+WRAP': 0, 'SET+WRAP': 0} |
| LEX_freq | 0.993 | 51.947 | 13.705 | 0.691 | 6.000 | {'SPELL': 0, 'SET': 30, 'WRAP': 0, 'SPELL+WRAP': 0, 'SET+WRAP': 0} |
| SPELL10 | 1.003 | 12.559 | 0.111 | 0.275 | 14.000 | {'SPELL': 30, 'SET': 0, 'WRAP': 0, 'SPELL+WRAP': 0, 'SET+WRAP': 0} |
| timm|eval (N 1613) | 1.063 | -0.400 | -1.140 | 0.189 | 8.000 | WRAP |
| timm|full (N 3311) | 1.009 | 0.275 | 0.013 | 0.230 | 8.000 | - |
| herbarium_de (N 1615) | 1.217 | 0.192 | 1.155 | 0.306 | 14.000 | SPELL+WRAP |
| pittura_it (N 1990) | 1.302 | -2.512 | 1.774 | 0.299 | 12.000 | SPELL+WRAP |
| pliny_la (N 1604) | 1.260 | -1.069 | -0.844 | 0.249 | 5.000 | SPELL+WRAP |

## PFX6 natural-text gate (part A, full text, letter prefix set)

| text | N | R_prereg | phi_ex LM (sd) | phi_ex unmatched | z C / B / S / P / Cs (LM) |
|---|---|---|---|---|---|
| herbarium_de | 1615 | 0.026 | -0.004 (0.007) | 0.098 | +1.2 / +0.4 / -0.1 / -1.6 / +0.4 |
| pittura_it | 1990 | 0.005 | 0.000 (0.005) | 0.133 | +0.4 / +1.5 / -2.8 / -2.8 / +1.8 |
| pliny_la | 56736 | 0.001 | -0.000 (0.001) | 0.115 | +1.8 / +2.2 / -1.1 / -1.6 / +1.2 |

g_nat = 0.011; Voynich EVAL phi_ex LM = 0.035 -> beyond natural layout.

#371 predictions on EVAL: {'spelling_B18_ge14': False, 'spelling_Cs_within_SPELL_2sd': False, 'set_D_gt_0.6': True, 'set_Cs_far_outside_SPELL_(>4sd)': True}

## PFX6 Voynich part A (R_prereg; 200-replicate null)

| scored set | N | R_prereg | C z | B z | S z | P z | Cs z | phi_ex | Holm max p |
|---|---|---|---|---|---|---|---|---|---|
| eval|LM | 1608 | 0.419 | +13.8 | +8.7 | +32.4 | +19.2 | +14.9 | 0.035 | 1.4e-18 |
| eval|unmatched | 1608 | 0.417 | +17.4 | +15.9 | +37.3 | +20.0 | +16.7 | 0.054 | 3.1e-57 |
| full|LM | 3305 | 0.527 | +48.1 | +20.6 | +81.0 | +53.2 | +35.0 | 0.078 | 1.3e-94 |
| fit|LM | 1697 | 0.618 | +50.6 | +11.9 | +72.2 | +37.9 | +33.2 | 0.112 | 4.6e-33 |
| evalA|LM | 696 | 0.519 | +2.2 | +1.3 | +4.3 | +1.7 | +1.8 | 0.015 | 0.091 |
| evalB|LM | 854 | 0.416 | +12.0 | +7.0 | +28.4 | +16.0 | +15.5 | 0.040 | 1.7e-12 |
| fullA|LM | 1277 | 0.517 | +10.6 | +13.5 | +19.1 | +9.4 | +8.3 | 0.045 | 2.7e-21 |
| fullB|LM | 1970 | 0.519 | +56.7 | +17.0 | +90.7 | +42.7 | +54.8 | 0.091 | 3.6e-65 |

### PFX6 per-stem families, eval|LM (top 18; E = N m_LM(F))

| stem | bare O | prefixed O | family O / E | ratio | Poisson sd | by prefix |
|---|---|---|---|---|---|---|
| aiin | 0 | 80 | 80 / 62.2 | 1.29 | 0.13 | s 19, d 58, t 3 |
| edy | 0 | 4 | 4 / 37.3 | 0.11 | 0.16 | sh 4 |
| l | 2 | 17 | 19 / 35.4 | 0.54 | 0.17 | d 1, o 16 |
| chedy | 4 | 26 | 30 / 34.4 | 0.87 | 0.17 | s 4, d 10, t 8, y 4 |
| qokeedy | 24 | 0 | 24 / 33.5 | 0.72 | 0.17 | - |
| qokedy | 16 | 0 | 16 / 27.8 | 0.57 | 0.19 | - |
| qokain | 21 | 1 | 22 / 27.8 | 0.79 | 0.19 | o 1 |
| r | 1 | 15 | 16 / 24.4 | 0.66 | 0.20 | o 15 |
| qokaiin | 16 | 0 | 16 / 21.4 | 0.75 | 0.22 | - |
| chol | 5 | 15 | 20 / 20.9 | 0.96 | 0.22 | d 6, t 1, y 6, o 2 |
| ar | 1 | 27 | 28 / 20.7 | 1.35 | 0.22 | s 12, d 7, t 4, y 1, o 1, sh 2 |
| kaiin | 0 | 8 | 8 / 19.9 | 0.40 | 0.22 | s 1, y 1, o 6 |
| ain | 0 | 40 | 40 / 16.5 | 2.42 | 0.25 | s 13, d 22, t 1, o 2, sh 2 |
| kedy | 1 | 1 | 2 / 16.1 | 0.12 | 0.25 | y 1 |
| al | 0 | 13 | 13 / 15.9 | 0.82 | 0.25 | s 6, d 4, t 2, o 1 |
| qokeey | 16 | 0 | 16 / 15.4 | 1.04 | 0.25 | - |
| keedy | 0 | 6 | 6 / 15.2 | 0.39 | 0.26 | y 4, o 2 |
| qokal | 13 | 0 | 13 / 14.9 | 0.87 | 0.26 | - |

Spearman(log ratio, log mid-line family frequency) = +0.16; B18 = 10.

### PFX6 per-stem families, full|LM (top 18; E = N m_LM(F))

| stem | bare O | prefixed O | family O / E | ratio | Poisson sd | by prefix |
|---|---|---|---|---|---|---|
| aiin | 0 | 238 | 238 / 145.3 | 1.64 | 0.08 | s 54, d 155, t 12, y 5, o 10, sh 2 |
| l | 3 | 33 | 36 / 75.8 | 0.47 | 0.11 | d 1, o 32 |
| r | 1 | 31 | 32 / 55.8 | 0.57 | 0.13 | o 31 |
| kaiin | 0 | 27 | 27 / 54.9 | 0.49 | 0.13 | s 1, y 11, o 15 |
| chedy | 6 | 46 | 52 / 54.4 | 0.96 | 0.14 | s 6, d 17, t 15, y 7, o 1 |
| qokeedy | 29 | 0 | 29 / 51.1 | 0.57 | 0.14 | - |
| ar | 2 | 87 | 89 / 45.8 | 1.94 | 0.15 | s 30, d 36, t 13, y 1, o 4, sh 3 |
| qokaiin | 29 | 0 | 29 / 42.7 | 0.68 | 0.15 | - |
| qokeey | 30 | 0 | 30 / 42.0 | 0.71 | 0.15 | - |
| edy | 0 | 7 | 7 / 41.8 | 0.17 | 0.15 | sh 7 |
| chol | 16 | 21 | 37 / 41.7 | 0.89 | 0.15 | s 1, d 8, t 1, y 8, o 3 |
| qokain | 25 | 1 | 26 / 40.5 | 0.64 | 0.16 | o 1 |
| qokedy | 20 | 0 | 20 / 37.5 | 0.53 | 0.16 | - |
| keey | 0 | 22 | 22 / 35.9 | 0.61 | 0.17 | y 11, o 11 |
| chey | 5 | 27 | 32 / 35.3 | 0.91 | 0.17 | s 3, d 11, t 2, y 9, o 2 |
| al | 1 | 18 | 19 / 33.6 | 0.57 | 0.17 | s 10, d 5, t 2, o 1 |
| ain | 0 | 95 | 95 / 28.6 | 3.32 | 0.19 | s 34, d 47, t 2, o 7, sh 5 |
| keedy | 0 | 9 | 9 / 28.3 | 0.32 | 0.19 | y 5, o 4 |

Spearman(log ratio, log mid-line family frequency) = +0.29; B18 = 4.

### PFX6 per-stem families, evalA|LM (top 18; E = N m_LM(F))

| stem | bare O | prefixed O | family O / E | ratio | Poisson sd | by prefix |
|---|---|---|---|---|---|---|
| aiin | 0 | 28 | 28 / 43.4 | 0.64 | 0.15 | s 3, d 23, t 2 |
| chol | 4 | 14 | 18 / 22.8 | 0.79 | 0.21 | d 5, t 1, y 6, o 2 |
| chor | 4 | 21 | 25 / 12.7 | 1.96 | 0.28 | s 1, d 6, t 3, y 10, o 1 |
| ain | 0 | 12 | 12 / 10.7 | 1.12 | 0.31 | d 9, o 2, sh 1 |

Spearman(log ratio, log mid-line family frequency) = -0.80; B18 = 2.

### PFX6 per-stem families, evalB|LM (top 18; E = N m_LM(F))

| stem | bare O | prefixed O | family O / E | ratio | Poisson sd | by prefix |
|---|---|---|---|---|---|---|
| l | 1 | 11 | 12 / 38.2 | 0.31 | 0.16 | d 1, o 10 |
| qokeedy | 24 | 0 | 24 / 29.4 | 0.82 | 0.18 | - |
| qokedy | 16 | 0 | 16 / 23.2 | 0.69 | 0.21 | - |
| qokain | 21 | 1 | 22 / 22.8 | 0.96 | 0.21 | o 1 |
| edy | 0 | 4 | 4 / 22.4 | 0.18 | 0.21 | sh 4 |
| chedy | 4 | 26 | 30 / 21.0 | 1.43 | 0.22 | s 4, d 10, t 8, y 4 |
| aiin | 0 | 45 | 45 / 20.1 | 2.24 | 0.22 | s 16, d 28, t 1 |
| r | 1 | 3 | 4 / 20.1 | 0.20 | 0.22 | o 3 |
| qokaiin | 14 | 0 | 14 / 16.4 | 0.85 | 0.25 | - |
| keedy | 0 | 6 | 6 / 13.2 | 0.45 | 0.28 | y 4, o 2 |
| kedy | 1 | 1 | 2 / 12.7 | 0.16 | 0.28 | y 1 |
| qol | 13 | 0 | 13 / 12.6 | 1.03 | 0.28 | - |
| ar | 1 | 16 | 17 / 12.1 | 1.40 | 0.29 | s 10, d 3, t 2, y 1 |
| lchedy | 5 | 1 | 6 / 11.8 | 0.51 | 0.29 | o 1 |
| qokeey | 14 | 0 | 14 / 11.5 | 1.21 | 0.29 | - |
| al | 0 | 10 | 10 / 10.2 | 0.98 | 0.31 | s 6, d 4 |

Spearman(log ratio, log mid-line family frequency) = +0.07; B18 = 6.
