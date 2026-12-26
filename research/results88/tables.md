# Round 88 tables

Calibration (Voynich FIT, LM): N 1697, R_prereg 0.253, R_code 0.231, r_u s 0.097, d 0.114, t 0.042, o 0.000, sh 0.001; SET q 0.381, |V| 328.

SPELL map (10 stems; pi, prefix distribution): aiin 1.00 (s 0.30, d 0.54, t 0.06, o 0.09, sh 0.01); ar 1.00 (s 0.34, d 0.44, t 0.16, o 0.06, sh 0.00); ain 1.00 (s 0.43, d 0.40, t 0.01, o 0.10, sh 0.06); r 0.73 (o 1.00); l 0.42 (o 1.00); al 0.57 (s 1.00); chol 0.06 (o 1.00); cheey 0.07 (o 1.00); chey 0.04 (o 1.00); y 0.05 (sh 1.00)

## Model distributions (calibration seeds, EVAL scope; mean ± sd over 30)

| model | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 |
|---|---|---|---|---|---|
| SPELL | 1.002 ± 0.013 | 1.758 ± 2.062 | 0.314 ± 1.075 | 0.269 ± 0.054 | 14.733 ± 1.461 |
| SET | 0.989 ± 0.017 | 50.959 ± 10.198 | 25.342 ± 5.873 | 0.627 ± 0.082 | 5.233 ± 1.382 |
| WRAP | 1.109 ± 0.017 | -0.178 ± 0.925 | -0.013 ± 1.013 | 0.254 ± 0.046 | 14.133 ± 1.613 |
| SPELL+WRAP | 1.119 ± 0.013 | 0.995 ± 1.060 | 0.217 ± 1.046 | 0.282 ± 0.057 | 13.867 ± 1.525 |
| SET+WRAP | 1.115 ± 0.013 | 53.708 ± 12.179 | 26.182 ± 5.794 | 0.635 ± 0.044 | 4.967 ± 1.520 |

## Instrument gates (validation seeds)

Own-model fit share: SPELL 1.00, SET 0.97, WRAP 0.97, SPELL+WRAP 0.83, SET+WRAP 0.90

Spelling vs set (wrong model rejected on M3 or M4): SPELL->SET 1.00, SPELL+WRAP->SET+WRAP 1.00, SET->SPELL 1.00, SET+WRAP->SPELL+WRAP 1.00 -> G-ss True

Layout: WRAP->SPELL&SET 1.00, SPELL->WRAP(M2) 0.27, SET->WRAP(M2) 1.00 -> G-lay False

## Controls and references (EVAL scope unless stated; medians over seeds)

| corpus | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 | nearest model |
|---|---|---|---|---|---|---|
| shuffled | 0.985 | -0.632 | -0.395 | 0.236 | 15.000 | {'SPELL': 30, 'SET': 0, 'WRAP': 0, 'SPELL+WRAP': 0, 'SET+WRAP': 0} |
| ADD | 0.990 | 0.077 | 2.710 | 0.289 | 12.000 | {'SPELL': 30, 'SET': 0, 'WRAP': 0, 'SPELL+WRAP': 0, 'SET+WRAP': 0} |
| LEX_freq | 0.983 | 12.028 | 2.158 | 0.352 | 12.000 | {'SPELL': 17, 'SET': 13, 'WRAP': 0, 'SPELL+WRAP': 0, 'SET+WRAP': 0} |
| SPELL5 | 1.001 | 1.026 | 0.214 | 0.248 | 15.000 | {'SPELL': 30, 'SET': 0, 'WRAP': 0, 'SPELL+WRAP': 0, 'SET+WRAP': 0} |
| SPELL20 | 1.002 | 1.373 | 0.176 | 0.259 | 15.000 | {'SPELL': 30, 'SET': 0, 'WRAP': 0, 'SPELL+WRAP': 0, 'SET+WRAP': 0} |
| timm|eval (N 1613) | 1.053 | 0.217 | -1.352 | 0.192 | 8.000 | WRAP |
| timm|full (N 3311) | 1.007 | 2.042 | 0.325 | 0.258 | 8.000 | - |
| herbarium_de (N 1615) | 1.217 | 0.194 | 1.143 | 0.306 | 14.000 | WRAP |
| pittura_it (N 1990) | 1.302 | -2.512 | 1.774 | 0.299 | 12.000 | WRAP |
| pliny_la (N 1604) | 1.260 | -1.069 | -0.844 | 0.249 | 5.000 | WRAP |

Shuffled: S and Cs not Holm-significant in 0.93 of seeds, |lambda - 1| <= 0.03 in 0.77; Timm EVAL pass True, full pass False.

## Natural-text vocabulary gate (part A)

| text | N | R_prereg | phi_ex LM (sd) | phi_ex unmatched | z C / B / S / P / Cs (LM) |
|---|---|---|---|---|---|
| herbarium_de | 1615 | 0.025 | -0.004 (0.007) | 0.098 | +1.2 / +0.4 / -0.1 / -1.5 / +0.4 |
| pittura_it | 1990 | 0.005 | 0.000 (0.005) | 0.133 | +0.4 / +1.5 / -2.8 / -2.8 / +1.8 |
| pliny_la | 56736 | 0.001 | -0.000 (0.001) | 0.115 | +1.8 / +2.2 / -1.1 / -1.6 / +1.2 |

g_nat = 0.011; Voynich EVAL phi_ex (LM) = 0.090 -> beyond the natural layout range.

## Voynich part A (R_prereg; null: own shuffle + operation, 200 replicates)

| scored set | N | R_prereg | R_code | E z | C z | B z | S z | P z | Cs z | phi_ex | rho (uncal.) | Holm max p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| eval|LM | 1608 | 0.184 | 0.120 | +13.2 | +27.4 | +15.3 | +26.7 | +20.9 | +21.5 | 0.090 | 0.49 | 4.1e-53 |
| eval|unmatched | 1608 | 0.179 | 0.114 | +13.4 | +37.4 | +24.5 | +32.9 | +21.7 | +28.6 | 0.121 | 0.68 | 2.2e-104 |
| full|LM | 3305 | 0.222 | 0.183 | +23.5 | +60.4 | +42.9 | +70.4 | +41.5 | +47.3 | 0.112 | 0.51 | 0 |
| full|unmatched | 3305 | 0.219 | 0.182 | +24.2 | +67.9 | +58.8 | +73.9 | +42.1 | +55.9 | 0.141 | 0.64 | 0 |
| fit|LM | 1697 | 0.253 | 0.231 | +21.8 | +49.1 | +36.6 | +61.2 | +34.6 | +47.5 | 0.090 | 0.35 | 8.4e-263 |
| fit|unmatched | 1697 | 0.251 | 0.236 | +22.1 | +49.1 | +49.0 | +66.5 | +37.4 | +44.1 | 0.101 | 0.40 | 7.2e-307 |
| currier_A|LM | 1277 | 0.151 | 0.151 | +11.4 | +14.5 | +22.0 | +4.5 | +3.3 | +16.3 | 0.054 | 0.36 | 0.00052 |
| currier_B|LM | 1970 | 0.290 | 0.195 | +22.0 | +59.8 | +30.3 | +79.4 | +49.9 | +54.3 | 0.118 | 0.41 | 1.2e-201 |

## Voynich part B: measures and model fit (EVAL, LM)

| measure | Voynich | SPELL | SET | WRAP | SPELL+WRAP | SET+WRAP | models that fit |
|---|---|---|---|---|---|---|---|
| lambda (length) | 1.083 | z +6.0 (p 2.4e-08) | z +5.5 (p 3.3e-07) | z -1.6 (p 0.35) | z -2.8 (p 0.037) | z -2.5 (p 0.078) | WRAP, SET+WRAP |
| z_S (prefix-specific) | 26.676 | z +12.1 (p 1.8e-32) | z -2.4 (p 0.086) | z +29.0 (p 4.7e-184) | z +24.2 (p 2.3e-128) | z -2.2 (p 0.11) | SET, SET+WRAP |
| z_Cs (stem conservation) | 21.545 | z +19.8 (p 1.2e-85) | z -0.6 (p 0.85) | z +21.3 (p 3.6e-99) | z +20.4 (p 3.1e-91) | z -0.8 (p 0.85) | SET, SET+WRAP |
| D (ratio dispersion) | 0.892 | z +11.5 (p 2.4e-29) | z +3.2 (p 0.0099) | z +13.8 (p 7.5e-42) | z +10.8 (p 5.2e-26) | z +5.8 (p 5.4e-08) | none |

M5 B18 = 11 of 18 (EVAL), 3 (full). Layout component: inconclusive (instrument); WRAP fits M2: False; spelling vs set: neither a spelling rule nor a selected set as modelled; models fitting all four: none.

Full corpus against full-scope model distributions (secondary):

| measure | Voynich full | models that fit |
|---|---|---|
| lambda (length) | 1.095 | WRAP, SET+WRAP |
| z_S (prefix-specific) | 70.412 | SET, SET+WRAP |
| z_Cs (stem conservation) | 47.295 | SET, SET+WRAP |
| D (ratio dispersion) | 0.849 | none |

Full: spelling vs set neither a spelling rule nor a selected set as modelled; layout True; fitting all: none. Currier A: neither a spelling rule nor a selected set as modelled, per measure {'M1': ['SPELL+WRAP', 'SET+WRAP'], 'M2': ['SPELL', 'SPELL+WRAP'], 'M3': [], 'M4': []}; Currier B: neither a spelling rule nor a selected set as modelled, per measure {'M1': [], 'M2': ['SET', 'SET+WRAP'], 'M3': ['SET', 'SET+WRAP'], 'M4': []} (exploratory).

## Per-stem families, Voynich eval|LM (top 18 by LM family expectation; E = N m_LM(F), no operation correction)

| stem | bare O | prefixed O | family O / E | ratio | Poisson sd | E op-corrected | preferred prefix (share) | s/d/t/o/sh |
|---|---|---|---|---|---|---|---|---|
| aiin | 0 | 80 | 80 / 63.7 | 1.26 | 0.13 | 54.5 | d (0.72) | 19/58/3/0/0 |
| edy | 0 | 4 | 4 / 43.2 | 0.09 | 0.15 | 35.3 | sh (1.00) | 0/0/0/0/4 |
| chedy | 4 | 0 | 4 / 37.8 | 0.11 | 0.16 | 37.7 | - (-) | 0/0/0/0/0 |
| qokeedy | 24 | 0 | 24 / 29.5 | 0.81 | 0.18 | 29.5 | - (-) | 0/0/0/0/0 |
| qokedy | 16 | 0 | 16 / 27.7 | 0.58 | 0.19 | 27.7 | - (-) | 0/0/0/0/0 |
| qokain | 21 | 1 | 22 / 27.3 | 0.81 | 0.19 | 27.3 | o (1.00) | 0/0/0/1/0 |
| l | 2 | 17 | 19 / 25.7 | 0.74 | 0.20 | 22.1 | o (0.94) | 0/1/0/16/0 |
| y | 22 | 5 | 27 / 24.8 | 1.09 | 0.20 | 22.7 | o (0.40) | 1/1/0/2/1 |
| chol | 5 | 2 | 7 / 20.4 | 0.34 | 0.22 | 20.4 | o (1.00) | 0/0/0/2/0 |
| ar | 1 | 26 | 27 / 19.8 | 1.36 | 0.22 | 17.2 | s (0.46) | 12/7/4/1/2 |
| qokaiin | 16 | 0 | 16 / 18.9 | 0.85 | 0.23 | 18.9 | - (-) | 0/0/0/0/0 |
| ain | 0 | 40 | 40 / 18.9 | 2.12 | 0.23 | 16.0 | d (0.55) | 13/22/1/2/2 |
| qokal | 13 | 0 | 13 / 17.3 | 0.75 | 0.24 | 17.3 | - (-) | 0/0/0/0/0 |
| r | 1 | 15 | 16 / 17.1 | 0.93 | 0.24 | 15.5 | o (1.00) | 0/0/0/15/0 |
| al | 0 | 13 | 13 / 15.9 | 0.82 | 0.25 | 13.5 | s (0.46) | 6/4/2/1/0 |
| kaiin | 0 | 7 | 7 / 15.6 | 0.45 | 0.25 | 13.5 | o (0.86) | 1/0/0/6/0 |
| qokeey | 16 | 0 | 16 / 15.4 | 1.04 | 0.26 | 15.4 | - (-) | 0/0/0/0/0 |
| kedy | 1 | 0 | 1 / 14.8 | 0.07 | 0.26 | 12.8 | - (-) | 0/0/0/0/0 |

Spearman(log ratio, log mid-line family frequency) = +0.07.

## Per-stem families, Voynich full|LM (top 18 by LM family expectation; E = N m_LM(F), no operation correction)

| stem | bare O | prefixed O | family O / E | ratio | Poisson sd | E op-corrected | preferred prefix (share) | s/d/t/o/sh |
|---|---|---|---|---|---|---|---|---|
| aiin | 0 | 233 | 233 / 151.3 | 1.54 | 0.08 | 128.5 | d (0.67) | 54/155/12/10/2 |
| chedy | 6 | 1 | 7 / 58.8 | 0.12 | 0.13 | 58.5 | o (1.00) | 0/0/0/1/0 |
| qokeedy | 29 | 0 | 29 / 51.2 | 0.57 | 0.14 | 51.2 | - (-) | 0/0/0/0/0 |
| l | 3 | 33 | 36 / 50.9 | 0.71 | 0.14 | 44.9 | o (0.97) | 0/1/0/32/0 |
| kaiin | 0 | 16 | 16 / 48.3 | 0.33 | 0.14 | 40.3 | o (0.94) | 1/0/0/15/0 |
| edy | 0 | 7 | 7 / 48.3 | 0.14 | 0.14 | 37.6 | sh (1.00) | 0/0/0/0/7 |
| qokaiin | 29 | 0 | 29 / 42.8 | 0.68 | 0.15 | 42.8 | - (-) | 0/0/0/0/0 |
| qokeey | 30 | 0 | 30 / 41.8 | 0.72 | 0.15 | 41.8 | - (-) | 0/0/0/0/0 |
| ar | 2 | 86 | 88 / 40.5 | 2.17 | 0.16 | 35.1 | d (0.42) | 30/36/13/4/3 |
| qokain | 25 | 1 | 26 / 40.1 | 0.65 | 0.16 | 40.1 | o (1.00) | 0/0/0/1/0 |
| y | 62 | 8 | 70 / 38.8 | 1.80 | 0.16 | 35.6 | sh (0.38) | 1/2/0/2/3 |
| chol | 16 | 3 | 19 / 37.6 | 0.51 | 0.16 | 37.6 | o (1.00) | 0/0/0/3/0 |
| qokedy | 20 | 0 | 20 / 37.3 | 0.54 | 0.16 | 37.3 | - (-) | 0/0/0/0/0 |
| r | 1 | 31 | 32 / 37.0 | 0.87 | 0.16 | 33.0 | o (1.00) | 0/0/0/31/0 |
| chey | 5 | 2 | 7 / 31.6 | 0.22 | 0.18 | 31.5 | o (1.00) | 0/0/0/2/0 |
| ain | 0 | 95 | 95 / 31.1 | 3.05 | 0.18 | 26.4 | d (0.49) | 34/47/2/7/5 |
| al | 1 | 18 | 19 / 30.0 | 0.63 | 0.18 | 25.6 | s (0.56) | 10/5/2/1/0 |
| keey | 0 | 11 | 11 / 29.3 | 0.38 | 0.18 | 24.2 | o (1.00) | 0/0/0/11/0 |

Spearman(log ratio, log mid-line family frequency) = +0.26.

