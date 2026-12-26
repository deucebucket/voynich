# Round 110 T1 tables

Headline: **prefix-set dependent (PFX4: inconclusive (instrument); PFX6: selected set)**

Mix TVD (section x hand, eligible lines): balanced split 0.118; round-98 quire split within B 0.897.

## d1|PFX4: model distributions (30 calibration seeds) and Voynich EVAL half

| model | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 |
|---|---|---|---|---|---|
| SPELL | 1.032 ± 0.016 | 9.258 ± 4.248 | 1.029 ± 1.348 | 0.334 ± 0.076 | 6.533 ± 1.408 |
| SET | 1.005 ± 0.017 | 26.579 ± 6.538 | 12.359 ± 4.721 | 0.643 ± 0.133 | 3.967 ± 1.273 |
| WRAP | 1.107 ± 0.014 | -0.996 ± 0.810 | -0.277 ± 0.907 | 0.272 ± 0.082 | 7.600 ± 1.453 |
| SPELL+WRAP | 1.135 ± 0.020 | 3.616 ± 2.891 | -0.167 ± 1.122 | 0.292 ± 0.088 | 6.400 ± 1.404 |
| SET+WRAP | 1.108 ± 0.021 | 29.706 ± 8.101 | 12.529 ± 5.098 | 0.695 ± 0.106 | 2.100 ± 1.398 |
| **Voynich** | 1.030 | 65.936 | 33.977 | 1.400 | 2.000 |

| measure | SPELL | SET | WRAP | SPELL+WRAP | SET+WRAP | fit |
|---|---|---|---|---|---|---|
| lambda (length) | z -0.1 (p 0.89) | z +1.5 (p 0.29) | z -5.4 (p 5.6e-07) | z -5.4 (p 5.6e-07) | z -3.7 (p 0.00071) | SPELL, SET |
| z_S (prefix-specific) | z +13.3 (p 1.7e-39) | z +6.0 (p 1.7e-08) | z +82.6 (p 0) | z +21.6 (p 7e-102) | z +4.5 (p 3.9e-05) | none |
| z_Cs (stem conservation) | z +24.4 (p 9.7e-131) | z +4.6 (p 2.8e-05) | z +37.8 (p 4.5e-311) | z +30.4 (p 2.6e-202) | z +4.2 (p 0.0001) | none |
| D (ratio dispersion) | z +14.1 (p 7.2e-44) | z +5.7 (p 1e-07) | z +13.7 (p 1.6e-41) | z +12.7 (p 1.2e-35) | z +6.6 (p 3.3e-10) | none |

Spelling vs set: **inconclusive (instrument)** (raw neither a spelling rule nor a selected set as modelled); layout False; nearest SET. Gates: own 0.87/0.87/0.93/0.93/0.90; G-ss FAIL (0.23, 0.90, 1.00, 1.00); G-lay pass; G-pos 0.20; shuffled 0.97. Timm pass True. phi_ex LM 0.104 vs g_nat size-matched 0.006 / round 98 0.012. Controls: {'shuffled': {'SPELL': 30}, 'shuffled_labels': {'undecided (both fit)': 18, 'spelling rule': 12}, 'ADD': {'SPELL': 29, 'SET': 1}, 'ADD_labels': {'undecided (both fit)': 24, 'spelling rule': 5, 'selected set': 1}, 'SPELL10': {'SET': 13, 'SPELL': 16, 'SET+WRAP': 1}, 'SPELL10_labels': {'undecided (both fit)': 23, 'spelling rule': 6, 'selected set': 1}}

## d1|PFX6: model distributions (30 calibration seeds) and Voynich EVAL half

| model | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 |
|---|---|---|---|---|---|
| SPELL | 1.031 ± 0.034 | 15.769 ± 4.888 | 1.828 ± 2.167 | 0.364 ± 0.106 | 7.933 ± 1.388 |
| SET | 1.000 ± 0.028 | 22.334 ± 5.161 | 11.975 ± 3.166 | 0.729 ± 0.104 | 2.267 ± 1.202 |
| WRAP | 1.113 ± 0.017 | -0.448 ± 0.999 | 0.107 ± 1.101 | 0.293 ± 0.074 | 9.000 ± 1.682 |
| SPELL+WRAP | 1.140 ± 0.035 | 10.170 ± 3.953 | 1.005 ± 1.556 | 0.343 ± 0.093 | 8.167 ± 1.724 |
| SET+WRAP | 1.120 ± 0.028 | 28.397 ± 7.701 | 14.066 ± 4.694 | 0.775 ± 0.127 | 1.533 ± 1.306 |
| **Voynich** | 1.032 | 43.266 | 25.510 | 0.688 | 2.000 |

| measure | SPELL | SET | WRAP | SPELL+WRAP | SET+WRAP | fit |
|---|---|---|---|---|---|---|
| lambda (length) | z +0.0 (p 1) | z +1.1 (p 1) | z -4.7 (p 3.8e-05) | z -3.1 (p 0.016) | z -3.1 (p 0.016) | SPELL, SET |
| z_S (prefix-specific) | z +5.6 (p 2.8e-07) | z +4.1 (p 0.00055) | z +43.7 (p 0) | z +8.4 (p 9e-16) | z +1.9 (p 0.27) | SET+WRAP |
| z_Cs (stem conservation) | z +10.9 (p 1.5e-26) | z +4.3 (p 0.00023) | z +23.1 (p 1.9e-116) | z +15.7 (p 1.3e-54) | z +2.4 (p 0.089) | SET+WRAP |
| D (ratio dispersion) | z +3.1 (p 0.016) | z -0.4 (p 1) | z +5.3 (p 1.5e-06) | z +3.7 (p 0.0021) | z -0.7 (p 1) | SET, SET+WRAP |

Spelling vs set: **selected set** (raw selected set); layout False; nearest SET+WRAP. Gates: own 0.97/0.87/1.00/0.97/0.93; G-ss pass (0.90, 0.80, 0.97, 1.00); G-lay pass; G-pos 0.80; shuffled 0.93. Timm pass True. phi_ex LM 0.061 vs g_nat size-matched 0.006 / round 98 0.011. Controls: {'shuffled': {'SPELL': 30}, 'shuffled_labels': {'spelling rule': 26, 'undecided (both fit)': 4}, 'ADD': {'SPELL': 29, 'SET': 1}, 'ADD_labels': {'spelling rule': 24, 'selected set': 1, 'undecided (both fit)': 5}, 'SPELL10': {'SPELL': 30}, 'SPELL10_labels': {'spelling rule': 24, 'undecided (both fit)': 6}}

## d2|PFX4: model distributions (30 calibration seeds) and Voynich EVAL half

| model | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 |
|---|---|---|---|---|---|
| SPELL | 1.021 ± 0.016 | 11.944 ± 4.190 | 0.762 ± 1.372 | 0.282 ± 0.065 | 11.833 ± 1.464 |
| SET | 1.000 ± 0.018 | 80.180 ± 14.656 | 42.533 ± 7.218 | 0.782 ± 0.096 | 4.333 ± 1.539 |
| WRAP | 1.109 ± 0.010 | -0.568 ± 0.781 | 0.002 ± 1.181 | 0.264 ± 0.068 | 11.833 ± 1.744 |
| SPELL+WRAP | 1.135 ± 0.020 | 12.002 ± 4.052 | 0.495 ± 1.204 | 0.282 ± 0.057 | 11.367 ± 2.008 |
| SET+WRAP | 1.121 ± 0.014 | 93.048 ± 22.477 | 50.050 ± 15.261 | 0.855 ± 0.097 | 2.533 ± 1.548 |
| **Voynich** | 1.040 | 60.579 | 24.362 | 0.878 | 9.000 |

| measure | SPELL | SET | WRAP | SPELL+WRAP | SET+WRAP | fit |
|---|---|---|---|---|---|---|
| lambda (length) | z +1.2 (p 0.74) | z +2.2 (p 0.18) | z -6.6 (p 5.7e-10) | z -4.8 (p 1.8e-05) | z -5.7 (p 9.4e-08) | SPELL, SET |
| z_S (prefix-specific) | z +11.6 (p 5.6e-30) | z -1.3 (p 0.74) | z +78.3 (p 0) | z +12.0 (p 6.5e-32) | z -1.4 (p 0.74) | SET, SET+WRAP |
| z_Cs (stem conservation) | z +17.2 (p 4.6e-65) | z -2.5 (p 0.095) | z +20.6 (p 2.9e-93) | z +19.8 (p 3.3e-86) | z -1.7 (p 0.55) | SET, SET+WRAP |
| D (ratio dispersion) | z +9.2 (p 5.8e-19) | z +1.0 (p 0.74) | z +9.0 (p 1.7e-18) | z +10.5 (p 1.2e-24) | z +0.2 (p 0.81) | SET, SET+WRAP |

Spelling vs set: **inconclusive (instrument)** (raw selected set); layout False; nearest SET. Gates: own 0.97/0.93/0.87/0.87/0.93; G-ss pass (1.00, 1.00, 1.00, 1.00); G-lay pass; G-pos 0.90; shuffled 0.83. Timm pass True. phi_ex LM 0.078 vs g_nat size-matched 0.012 / round 98 0.012. Controls: {'shuffled': {'SPELL': 30}, 'shuffled_labels': {'spelling rule': 30}, 'ADD': {'SPELL': 30}, 'ADD_labels': {'spelling rule': 27, 'neither a spelling rule nor a selected set as modelled': 3}, 'SPELL10': {'SPELL': 23, 'SET': 6, 'SET+WRAP': 1}, 'SPELL10_labels': {'spelling rule': 27, 'neither a spelling rule nor a selected set as modelled': 3}}

## d2|PFX6: model distributions (30 calibration seeds) and Voynich EVAL half

| model | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 |
|---|---|---|---|---|---|
| SPELL | 1.022 ± 0.042 | 21.062 ± 6.211 | 1.870 ± 2.373 | 0.330 ± 0.075 | 10.767 ± 2.079 |
| SET | 1.007 ± 0.022 | 71.474 ± 16.499 | 39.456 ± 6.899 | 0.856 ± 0.104 | 3.167 ± 1.440 |
| WRAP | 1.116 ± 0.014 | -0.093 ± 0.995 | 0.075 ± 1.105 | 0.274 ± 0.056 | 12.967 ± 1.671 |
| SPELL+WRAP | 1.125 ± 0.042 | 19.551 ± 5.993 | 2.603 ± 2.803 | 0.367 ± 0.109 | 10.767 ± 2.661 |
| SET+WRAP | 1.120 ± 0.025 | 73.993 ± 21.419 | 44.918 ± 13.005 | 0.909 ± 0.118 | 2.500 ± 1.432 |
| **Voynich** | 0.993 | 38.090 | 25.617 | 0.732 | 5.000 |

| measure | SPELL | SET | WRAP | SPELL+WRAP | SET+WRAP | fit |
|---|---|---|---|---|---|---|
| lambda (length) | z -0.7 (p 0.98) | z -0.6 (p 0.98) | z -8.7 (p 5e-17) | z -3.2 (p 0.017) | z -5.0 (p 6.6e-06) | SPELL, SET |
| z_S (prefix-specific) | z +2.7 (p 0.055) | z -2.0 (p 0.34) | z +38.4 (p 3.9e-321) | z +3.1 (p 0.02) | z -1.7 (p 0.56) | SPELL, SET, SET+WRAP |
| z_Cs (stem conservation) | z +10.0 (p 2.5e-22) | z -2.0 (p 0.34) | z +23.1 (p 5.9e-117) | z +8.2 (p 3.5e-15) | z -1.5 (p 0.67) | SET, SET+WRAP |
| D (ratio dispersion) | z +5.3 (p 1.3e-06) | z -1.2 (p 0.69) | z +8.1 (p 6.7e-15) | z +3.4 (p 0.0092) | z -1.5 (p 0.67) | SET, SET+WRAP |

Spelling vs set: **selected set** (raw selected set); layout False; nearest SET. Gates: own 0.97/0.87/0.93/0.90/1.00; G-ss pass (1.00, 0.97, 1.00, 1.00); G-lay pass; G-pos 1.00; shuffled 0.93. Timm pass True. phi_ex LM 0.050 vs g_nat size-matched 0.013 / round 98 0.011. Controls: {'shuffled': {'SPELL': 30}, 'shuffled_labels': {'spelling rule': 30}, 'ADD': {'SPELL+WRAP': 7, 'SPELL': 23}, 'ADD_labels': {'spelling rule': 24, 'neither a spelling rule nor a selected set as modelled': 5, 'selected set': 1}, 'SPELL10': {'SPELL': 30}, 'SPELL10_labels': {'spelling rule': 30}}

## Part A, PFX4 (200-replicate null)

| scored set | N | R_prereg | C z | B z | S z | P z | Cs z | phi_ex |
|---|---|---|---|---|---|---|---|---|
| d1|eval|LM | 789 | 0.546 | +42.5 | +10.5 | +65.9 | +35.6 | +34.0 | 0.104 |
| d1|eval|unmatched | 789 | 0.543 | +35.7 | +10.0 | +66.5 | +28.4 | +24.5 | 0.124 |
| d1|fit|LM | 1181 | 0.469 | +32.7 | +12.6 | +60.6 | +33.4 | +24.4 | 0.078 |
| d2|eval|LM | 1181 | 0.469 | +32.7 | +12.6 | +60.6 | +33.4 | +24.4 | 0.078 |
| d2|eval|unmatched | 1181 | 0.468 | +14.1 | +18.6 | +50.5 | +26.8 | +8.8 | 0.055 |
| d2|fit|LM | 789 | 0.546 | +42.5 | +10.5 | +65.9 | +35.6 | +34.0 | 0.104 |
| B|LM | 1970 | 0.501 | +70.1 | +25.0 | +116.9 | +69.7 | +47.3 | 0.129 |

### PFX4 per-stem families, d1 EVAL half (H2)

| stem | family O / E | ratio | by prefix |
|---|---|---|---|
| aiin | 74 / 20.7 | 3.58 | s 31, d 38, t 4, y 1 |
| qokeedy | 12 / 20.6 | 0.58 | - |
| l | 0 / 17.7 | 0.00 | - |
| ol | 38 / 16.9 | 2.25 | s 18, d 4, t 4 |
| chedy | 20 / 16.3 | 1.22 | s 2, d 9, t 6, y 2 |
| qokeey | 10 / 16.2 | 0.62 | - |
| qokain | 11 / 14.6 | 0.75 | - |
| ar | 23 / 12.7 | 1.80 | s 10, d 6, t 6 |
| qokaiin | 8 / 12.4 | 0.65 | - |
| qokedy | 4 / 11.5 | 0.35 | - |
| shedy | 17 / 11.5 | 1.48 | s 3, d 8, t 1, y 3 |
| al | 6 / 10.7 | 0.56 | s 3, d 3 |
| okaiin | 1 / 10.1 | 0.10 | - |
| r | 0 / 10.0 | 0.00 | - |

## Part A, PFX6 (200-replicate null)

| scored set | N | R_prereg | C z | B z | S z | P z | Cs z | phi_ex |
|---|---|---|---|---|---|---|---|---|
| d1|eval|LM | 789 | 0.570 | +26.9 | +8.8 | +43.3 | +25.0 | +25.5 | 0.061 |
| d1|eval|unmatched | 789 | 0.560 | +36.5 | +11.8 | +64.7 | +30.2 | +30.0 | 0.110 |
| d1|fit|LM | 1181 | 0.482 | +21.7 | +13.6 | +38.1 | +19.1 | +25.6 | 0.050 |
| d2|eval|LM | 1181 | 0.482 | +21.7 | +13.6 | +38.1 | +19.1 | +25.6 | 0.050 |
| d2|eval|unmatched | 1181 | 0.473 | +18.2 | +17.9 | +42.4 | +23.3 | +27.1 | 0.054 |
| d2|fit|LM | 789 | 0.570 | +26.9 | +8.8 | +43.3 | +25.0 | +25.5 | 0.061 |
| B|LM | 1970 | 0.519 | +53.1 | +17.1 | +77.7 | +42.4 | +51.2 | 0.091 |

### PFX6 per-stem families, d1 EVAL half (H2)

| stem | family O / E | ratio | by prefix |
|---|---|---|---|
| l | 12 / 28.6 | 0.42 | o 12 |
| qokeedy | 12 / 24.1 | 0.50 | - |
| aiin | 77 / 21.3 | 3.61 | s 31, d 38, t 4, y 1, o 2, sh 1 |
| qokeey | 10 / 17.1 | 0.58 | - |
| chedy | 20 / 16.1 | 1.24 | s 2, d 9, t 6, y 2 |
| kaiin | 4 / 15.7 | 0.26 | y 3, o 1 |
| qokain | 11 / 15.5 | 0.71 | - |
| r | 5 / 15.1 | 0.33 | o 5 |
| qokaiin | 8 / 14.5 | 0.55 | - |
| qokedy | 4 / 12.2 | 0.33 | - |
| keedy | 5 / 12.1 | 0.41 | y 1, o 4 |
| edy | 2 / 11.5 | 0.17 | sh 2 |
| kain | 5 / 10.7 | 0.47 | y 1, o 4 |
| keey | 6 / 10.3 | 0.58 | y 2, o 4 |

