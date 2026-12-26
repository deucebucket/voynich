
### N = 1000: cell means (sd of 200 overlapping draws), bifolium cells; null reps 1000, permutations rejected for size 1190

| cell | tokens | hapax | heaps | zipf | top50 | h2 | wlen | f1 | prefix | mg |
|---|---|---|---|---|---|---|---|---|---|---|
| biological_B | 6820 | 0.671 (0.023) | 0.744 (0.028) | -0.793 (0.065) | 0.531 (0.030) | 2.093 (0.067) | 4.245 (0.138) | 0.870 (0.010) | 0.200 (0.058) | 0.085 (0.028) |
| herbal_A | 8244 | 0.753 (0.021) | 0.823 (0.039) | -0.713 (0.043) | 0.415 (0.044) | 2.614 (0.072) | 3.853 (0.146) | 0.856 (0.010) | 0.161 (0.047) | 0.122 (0.051) |
| herbal_B | 3275 | 0.742 (0.014) | 0.801 (0.035) | -0.704 (0.053) | 0.414 (0.023) | 2.422 (0.033) | 4.190 (0.090) | 0.860 (0.010) | 0.223 (0.037) | 0.239 (0.051) |
| pharmaceutical_A | 2339 | 0.743 (0.007) | 0.796 (0.020) | -0.726 (0.035) | 0.430 (0.014) | 2.413 (0.019) | 4.302 (0.071) | 0.856 (0.012) | 0.234 (0.031) | 0.159 (0.036) |
| stars_B | 10890 | 0.747 (0.021) | 0.803 (0.037) | -0.665 (0.076) | 0.399 (0.061) | 2.287 (0.113) | 4.569 (0.140) | 0.850 (0.023) | 0.246 (0.095) | 0.255 (0.052) |
| text_only_B | 2160 | 0.741 (0.021) | 0.810 (0.021) | -0.669 (0.041) | 0.396 (0.029) | 2.428 (0.058) | 4.382 (0.061) | 0.854 (0.012) | 0.207 (0.034) | 0.293 (0.035) |

Pairs, z against the block null (b=2); * = Holm-significant over 155 tests, no mark = not; unadjusted two-sided p_emp < 0.01 shown as +

| pair | class | hapax | heaps | zipf | top50 | h2 | wlen | f1 | prefix | mg | r_h2 | r_wlen |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| biological_B|herbal_A | none | -3.0+ | -2.2 | -1.5 | +2.2 | -3.3+ | +1.5 | +1.0 | +0.8 | -0.7 | -0.4 | -0.7 |
| biological_B|herbal_B | none | -2.3 | -1.4 | -1.4 | +2.0 | -1.9 | +0.2 | +0.5 | -0.5 | -2.4 | -2.1 | +1.3 |
| biological_B|pharmaceutical_A | none | -1.9 | -1.1 | -0.8 | +1.4 | -1.6 | -0.2 | +0.6 | -0.6 | -0.9 | n/a | n/a |
| biological_B|stars_B | none | -2.4 | -1.5 | -2.1 | +2.3 | -1.3 | -1.1 | +1.3 | -0.7 | -2.2 | -0.9 | -0.2 |
| biological_B|text_only_B | none | -2.1 | -1.6 | -1.5 | +2.0 | -2.5 | +0.0 | +0.6 | +0.1 | -2.3+ | -2.3 | +1.5 |
| herbal_A|herbal_B | none | +0.5 | +0.8 | -0.1 | -0.1 | +1.5 | -1.7 | -0.4 | -1.5 | -2.2 | -0.4 | -0.2 |
| herbal_A|pharmaceutical_A | none | +0.3 | +0.7 | +0.3 | -0.3 | +1.0 | -1.6 | -0.1 | -1.4 | -0.4 | +0.2 | -0.5 |
| herbal_A|stars_B | none | +0.2 | +0.6 | -1.0 | +0.4 | +2.0 | -3.0+ | +0.5 | -1.5 | -2.1 | +0.9 | -0.9 |
| herbal_A|text_only_B | none | -0.0 | +0.0 | -0.6 | +0.5 | +0.4 | -1.6 | -0.0 | -0.5 | -2.0 | n/a | n/a |
| herbal_B|pharmaceutical_A | none | -0.0 | +0.1 | +0.3 | -0.2 | -0.0 | -0.3 | +0.2 | -0.2 | +1.2 | n/a | n/a |
| herbal_B|stars_B | none | -0.2 | -0.2 | -0.8 | +0.4 | +0.6 | -1.4 | +0.8 | -0.2 | +0.0 | +1.3 | -1.1 |
| herbal_B|text_only_B | none | -0.3 | -0.5 | -0.5 | +0.5 | -0.8 | -0.2 | +0.2 | +0.5 | -0.5 | -0.0 | +0.1 |
| pharmaceutical_A|stars_B | none | -0.1 | -0.2 | -1.0 | +0.6 | +0.5 | -0.9 | +0.4 | +0.0 | -1.1 | n/a | n/a |
| pharmaceutical_A|text_only_B | none | -0.2 | -0.5 | -0.7 | +0.6 | -0.6 | +0.2 | +0.0 | +0.6 | -1.3 | n/a | n/a |
| stars_B|text_only_B | none | -0.2 | -0.4 | +0.1 | +0.2 | -1.3 | +1.1 | -0.3 | +0.7 | -0.5 | -1.3 | +0.8 |

### N = 2000: cell means (sd of 200 overlapping draws), bifolium cells; null reps 1000, permutations rejected for size 2194

| cell | tokens | hapax | heaps | zipf | top50 | h2 | wlen | f1 | prefix | mg |
|---|---|---|---|---|---|---|---|---|---|---|
| biological_B | 6820 | 0.669 (0.014) | 0.718 (0.031) | -0.769 (0.051) | 0.506 (0.018) | 2.137 (0.049) | 4.243 (0.096) | 0.867 (0.007) | 0.212 (0.030) | 0.080 (0.023) |
| herbal_A | 8244 | 0.735 (0.017) | 0.789 (0.033) | -0.721 (0.035) | 0.396 (0.035) | 2.670 (0.058) | 3.852 (0.110) | 0.859 (0.006) | 0.161 (0.038) | 0.128 (0.033) |
| herbal_B | 3275 | 0.720 (0.006) | 0.775 (0.027) | -0.706 (0.033) | 0.394 (0.013) | 2.469 (0.015) | 4.197 (0.042) | 0.859 (0.004) | 0.220 (0.018) | 0.238 (0.026) |
| pharmaceutical_A | 2339 | 0.730 (0.006) | 0.775 (0.018) | -0.733 (0.013) | 0.414 (0.005) | 2.454 (0.011) | 4.298 (0.028) | 0.860 (0.004) | 0.236 (0.012) | 0.162 (0.011) |
| stars_B | 10890 | 0.730 (0.015) | 0.781 (0.041) | -0.648 (0.067) | 0.367 (0.054) | 2.358 (0.087) | 4.554 (0.135) | 0.846 (0.020) | 0.231 (0.081) | 0.247 (0.031) |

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