## Family ranking (best single setting)

| rank | family | best setting | metrics reproduced (of 23) | D | union over settings | 15b D best (tau 1.090) |
|---|---|---|---|---|---|---|
| 1 | F4 table/grille (Rugg-style) | grille_R40_cell | 9 | 6.86 | 10 | 1.90 |
| 2 | F2 Latin abbreviation shorthand | abbr_heavy | 8 | 6.78 | 8 | 2.07 |
| 3 | F1 verbose/squeezed encoding | t9_bede | 6 | 6.79 | 7 | 1.67 |
| 4 | F3 self-citation (Timm-style) | sc_k3 | 5 | 6.80 | 10 | 1.89 |
| 5 | F5 round-34 log (known negative) | log_nomoon | 5 | 7.78 | 6 | 1.44 |

## Per setting

| setting | family | reproduced | D | 15b D |
|---|---|---|---|---|
| grille_R40_cell | F4 | 9 | 6.86 | 23.13 |
| abbr_heavy | F2 | 8 | 6.78 | 2.07 |
| abbr_light | F2 | 7 | 6.95 | 2.30 |
| t9_bede | F1 | 6 | 6.79 | 1.96 |
| grille_R40_step | F4 | 6 | 6.89 | 65.68 |
| verbose_bede | F1 | 6 | 7.07 | 2.63 |
| abbr_gb | F2 | 6 | 7.11 | 2.32 |
| verbose_ital | F1 | 6 | 7.27 | 2.08 |
| t9_ital | F1 | 6 | 7.31 | 1.71 |
| squeeze_ital | F1 | 6 | 7.76 | 1.67 |
| grille_R40_rand | F4 | 5 | 6.50 | 1.90 |
| sc_k3 | F3 | 5 | 6.80 | 2.03 |
| squeeze_bede | F1 | 5 | 7.40 | 1.74 |
| log_nomoon | F5 | 5 | 7.78 | 1.59 |
| grille_R15_step | F4 | 5 | 8.15 | 49.50 |
| sc_k3_fresh30 | F3 | 4 | 6.57 | 1.89 |
| sc_k1 | F3 | 4 | 7.14 | 2.07 |
| timm_r23 | F3 | 4 | 7.30 | 3.14 |
| log | F5 | 4 | 7.90 | 1.62 |
| sc_k3_opener | F3 | 3 | 7.01 | 2.07 |
| log_week | F5 | 3 | 8.35 | 1.44 |
| flat_bede | F1 | 2 | 8.38 | 2.00 |

## Per metric: Voynich value, family reproduce (R) / fail (-) using the best setting for that metric

| metric | Voynich | sd_V | F1 | F2 | F3 | F4 | F5 | shuffle ctl | settings reproducing |
|---|---|---|---|---|---|---|---|---|---|
| M1 h1 unit entropy | 3.989 | 0.008 | - (3.675, z 2.7) | R (4.050, z -1.6) | R (3.996, z -0.4) | R (3.953, z 1.6) | - (3.683, z 7.0) | R (3.989) | 8 |
| M2 h2 conditional entropy | 2.607 | 0.017 | R (2.654, z -0.4) | - (3.671, z -22.1) | - (3.569, z -33.0) | R (2.570, z 0.6) | - (3.258, z -13.8) | - (2.677) | 6 |
| M3 type/token | 0.206 | 0.008 | - (0.280, z -4.8) | R (0.266, z -1.9) | - (0.564, z -9.6) | - (0.012, z 24.4) | - (0.080, z 15.6) | R (0.206) | 1 |
| M4 hapax share | 0.687 | 0.004 | - (0.644, z 4.9) | R (0.601, z 0.9) | R (0.700, z -1.7) | - (0.066, z 82.5) | - (0.544, z 12.3) | R (0.687) | 5 |
| M5 word length mean | 4.253 | 0.024 | R (4.269, z -0.1) | - (4.899, z -5.1) | R (4.304, z -1.8) | R (4.267, z -0.1) | R (4.184, z 0.5) | R (4.253) | 9 |
| M6 word length sd | 1.542 | 0.009 | - (5.037, z -5.3) | - (2.132, z -9.0) | - (1.601, z -3.3) | R (1.555, z -0.1) | R (1.555, z -0.2) | R (1.542) | 7 |
| M7 Zipf slope | -0.649 | 0.013 | - (-0.766, z 5.8) | - (-0.764, z 3.2) | R (-0.620, z -1.3) | - (-0.291, z -9.7) | - (-0.746, z 5.6) | R (-0.649) | 3 |
| M8 doubling ratio vs page shuffle | 1.273 | 0.071 | - (0.063, z 12.8) | - (0.208, z 10.4) | R (1.179, z 0.7) | - (0.979, z 3.6) | R (1.160, z 1.2) | - (1.007) | 5 |
| M9 one-glyph twin adjacency ratio | 1.366 | 0.038 | - (0.569, z 3.5) | - (0.749, z 4.1) | R (1.436, z -0.7) | R (1.266, z 0.2) | R (1.306, z 0.6) | - (0.994) | 5 |
| M10 line-final enriched words | 15.000 | 0.725 | - (0.100, z 18.8) | - (0.000, z 20.7) | - (0.000, z 20.7) | - (0.000, z 20.7) | - (0.200, z 17.6) | - (0.100) | 0 |
| M11 line-initial enriched words | 17.000 | 1.754 | - (0.000, z 9.7) | - (0.100, z 9.5) | - (0.000, z 9.7) | - (0.000, z 9.7) | - (21.000, z -2.3) | - (0.000) | 0 |
| M12 qo/o twin pair share | 0.535 | 0.017 | - (0.019, z 19.9) | - (0.029, z 18.3) | - (0.399, z 7.1) | - (0.105, z 2.7) | - (1.000, z -27.9) | R (0.535) | 0 |
| M13 ch/sh twin pair share | 0.252 | 0.007 | - (0.011, z 14.6) | - (0.020, z 14.1) | - (0.209, z 4.2) | - (0.039, z 2.4) | - (0.000, z 36.8) | R (0.252) | 0 |
| M14 qo/o twins on page (obs/null) | 0.962 | 0.021 | R (0.883, z 0.1) | R (0.806, z 0.4) | - (0.788, z 4.0) | R (0.581, z 1.1) | R (0.933, z 0.7) | R (0.962) | 11 |
| M15 ch/sh twins on page (obs/null) | 0.995 | 0.021 | R (0.977, z 0.1) | R (0.769, z 0.4) | R (1.256, z -1.3) | R (1.000, z -0.1) | - (n/a, z n/a) | R (1.003) | 12 |
| M16 qo/o positional asymmetry | 0.065 | 0.010 | R (0.084, z -0.2) | R (0.068, z -0.1) | R (0.038, z 1.2) | R (0.044, z 0.8) | - (0.006, z 3.1) | - (0.015) | 12 |
| M17 ch/sh positional asymmetry | 0.103 | 0.011 | R (0.107, z -0.0) | R (0.098, z 0.1) | - (0.042, z 4.2) | R (0.071, z 1.1) | - (n/a, z n/a) | - (0.020) | 10 |
| M18 slot constraint P1 (obs/null) | 1.034 | 0.005 | - (0.998, z 5.4) | - (1.002, z 5.0) | - (1.010, z 3.5) | - (1.000, z 4.3) | - (0.599, z 47.3) | - (1.003) | 0 |
| M19 slot constraint L1 (obs/null) | 1.011 | 0.007 | R (1.002, z 1.2) | R (1.001, z 1.2) | R (1.001, z 1.2) | R (1.001, z 1.3) | R (1.023, z -1.4) | R (1.000) | 20 |
| M20 paragraph-opener once-only share | 0.509 | 0.023 | - (0.177, z 9.8) | - (0.192, z 5.2) | R (0.568, z -1.9) | - (0.001, z 21.8) | - (0.010, z 21.1) | - (0.153) | 1 |
| M21 line-first distinctiveness (JS) | 0.141 | 0.008 | - (0.001, z 17.8) | - (0.002, z 17.8) | - (0.003, z 17.6) | - (0.002, z 17.7) | - (0.570, z -20.6) | - (0.003) | 0 |
| M22 line-last distinctiveness (JS) | 0.065 | 0.003 | - (0.001, z 22.0) | - (0.001, z 22.0) | - (0.001, z 21.7) | - (0.001, z 22.1) | - (0.005, z 19.1) | - (0.002) | 0 |
| M23 line-final word-end class ratio (-m analogue) | 27.811 | 6.999 | - (1.486, z 3.8) | - (1.571, z 3.7) | - (1.887, z 3.7) | - (1.550, z 3.7) | - (1.174, z 3.8) | - (1.697) | 0 |
| M24 15b distance | 0 | - | - (1.67) | - (2.07) | - (1.89) | - (1.90) | - (1.44) | R (0.28) | 0 |
| label-vs-text word shape | not measurable | | n/a | n/a | n/a | n/a | n/a | n/a | 0 |

## G3 confusion (held-out seeds 7-9, nearest setting centroid; rows true, columns predicted)

| true \ pred | F1 | F2 | F3 | F4 | F5 |
|---|---|---|---|---|---|
| F1 | 18 | 3 | 0 | 0 | 0 |
| F2 | 0 | 9 | 0 | 0 | 0 |
| F3 | 0 | 0 | 15 | 0 | 0 |
| F4 | 0 | 0 | 0 | 12 | 0 |
| F5 | 0 | 0 | 0 | 0 | 9 |

Family accuracy 0.955 (G3 pass: True); setting accuracy 0.742; leave-one-setting-out family accuracy 0.850; Voynich nearest centroid: log_nomoon (F5).

## Controls

| metric | latin_bede | italian_dante | italian_prose | encrypted_bede |
|---|---|---|---|---|
| M1 h1 unit entropy | 3.944 | 4.012 | 3.977 | 3.944 |
| M2 h2 conditional entropy | 3.475 | 3.383 | 3.333 | 3.475 |
| M3 type/token | 0.305 | 0.186 | 0.153 | 0.305 |
| M4 hapax share | 0.652 | 0.616 | 0.564 | 0.652 |
| M5 word length mean | 6.085 | 3.924 | 4.585 | 6.085 |
| M6 word length sd | 2.877 | 2.233 | 2.669 | 2.877 |
| M7 Zipf slope | -0.755 | -0.900 | -0.827 | -0.755 |
| M8 doubling ratio vs page shuffle | 0.017 | 0.058 | 0.065 | 0.017 |
| M9 one-glyph twin adjacency ratio | 0.453 | 0.570 | 0.457 | 0.453 |
| M10 line-final enriched words | 0.000 | 0.000 | 0.000 | 0.000 |
| M11 line-initial enriched words | 0.000 | 0.000 | 0.000 | 0.000 |
| M12 qo/o twin pair share | 0.000 | 0.000 | 0.000 | 0.000 |
| M13 ch/sh twin pair share | 0.000 | 0.000 | 0.000 | 0.000 |
| M14 qo/o twins on page (obs/null) | n/a | n/a | n/a | n/a |
| M15 ch/sh twins on page (obs/null) | n/a | n/a | n/a | n/a |
| M16 qo/o positional asymmetry | n/a | n/a | n/a | n/a |
| M17 ch/sh positional asymmetry | n/a | n/a | n/a | n/a |
| M18 slot constraint P1 (obs/null) | 0.997 | 1.005 | 0.998 | 0.997 |
| M19 slot constraint L1 (obs/null) | 1.002 | 0.996 | 0.999 | 1.002 |
| M20 paragraph-opener once-only share | 0.191 | 0.115 | 0.083 | 0.191 |
| M21 line-first distinctiveness (JS) | 0.001 | 0.001 | 0.001 | 0.001 |
| M22 line-last distinctiveness (JS) | 0.001 | 0.001 | 0.001 | 0.001 |
| M23 line-final word-end class ratio (-m analogue) | 1.417 | 2.111 | 1.193 | 1.417 |
| d15b | 1.808 | 1.753 | 1.712 | 1.808 |

Control checks: {'bede_h2_about_3.47': True, 'language_doubling_avoidance': True, 'language_near_ratio_below_1': True, 'encrypted_equals_bede_word_level': True}

Positive control: own family first 22/22, own setting reproduces >= 80% in 18/22, pass True
