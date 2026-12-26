### Source sets vs Voynich (lambda 20; gain in bits; pooled null B = 1000; coherent = null scripts)

| set | family | date of forms | k | gain | null mean (sd) | z | ratio | p | Holm p | coherent rank | coherent max | scrambled mean | grammar (rules used) | beats null |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| goth_tex | primary | modern faces after 15th-c. models | 24 | 246.6 | 239.9 (2.0) | 3.36 | 1.028 | 0.001 | 0.011 | 2/35 | 247.1 | 133.4 | id|none x26 | no |
| goth_frak | primary | modern faces, later tradition | 24 | 233.7 | 242.1 (2.0) | -4.27 | 0.965 | 1.000 | 1.000 | 11/35 | 247.4 | 125.1 | id|none x25 | no |
| cappelli | primary | drawn 1901 after 14th-15th c. MSS | 24 | 208.0 | 240.7 (2.0) | -16.20 | 0.864 | 1.000 | 1.000 | 29/35 | 246.0 | 166.5 | rot180|drop_long x17, id|none x9 | no |
| alch_pre | primary | pre-1450 (Marc. gr. 299, 10th-11th c.) | 24 | 225.8 | 240.4 (2.3) | -6.37 | 0.939 | 1.000 | 1.000 | 18/35 | 251.4 | 146.2 | id|none x15, transpose|drop_long x12 | no |
| alch_later | primary | later (BnF gr. 2327, 1478) | 22 | 192.8 | 228.1 (11.9) | -2.96 | 0.845 | 0.994 | 1.000 | 27/37 | 246.4 | 135.0 | transpose|straighten x11, rot270|add_fork x8, id|none x6 | no |
| alch_uni | primary | post-period form (1620-1720 tables) | 24 | 196.5 | 225.1 (3.0) | -9.66 | 0.873 | 1.000 | 1.000 | 28/35 | 249.0 | 122.0 | antitranspose|add_tail x17, id|none x10 | no |
| planet_apoth | primary | modern renderings, undated | 24 | 221.2 | 222.5 (2.9) | -0.46 | 0.994 | 0.684 | 1.000 | 15/35 | 247.6 | 117.9 | mirLR|drop_long x21, id|none x6 | no |
| latin_min | primary | modern font | 24 | 238.1 | 235.6 (2.4) | 1.03 | 1.010 | 0.150 | 1.000 | 8/35 | 253.7 | 134.9 | id|none x27 | no |
| roman_num | primary | mixed | 24 | 238.1 | 242.8 (10.5) | -0.45 | 0.980 | 0.692 | 1.000 | 7/35 | 252.1 | 127.6 | id|none x26 | no |
| marks_pre | primary | pre-1450 (deed/seal year) | 24 | 61.4 | 166.0 (4.2) | -25.02 | 0.370 | 1.000 | 1.000 | 35/35 | 246.4 | 82.0 | merge_Y x9, rot180|drop_long x9, id|none x1 | no |
| marks_later | primary | later (deed/seal year >= 1450) | 24 | 68.1 | 187.3 (3.9) | -30.70 | 0.364 | 1.000 | 1.000 | 35/35 | 246.4 | 115.3 | merge_Y x14, id|none x7 | no |
| masons_pre | secondary | pre-1450 (Rziha style period) | 24 | 228.7 | 238.0 (2.6) | -3.61 | 0.961 | 1.000 | - | 14/35 | 252.9 | 145.8 | id|none x27 | - |
| masons_later | secondary | later (Renaissance) | 24 | 192.4 | 232.2 (2.7) | -14.88 | 0.829 | 1.000 | - | 30/35 | 251.1 | 98.5 | rot180|simplify x21, id|none x6 | - |
| runes | secondary | Unicode | 24 | 229.9 | 242.1 (2.0) | -6.04 | 0.949 | 1.000 | - | 15/35 | 253.0 | 120.2 | id|none x14, merge_Y x13 | - |
| latin_cap | secondary | modern font | 24 | 255.8 | 232.1 (2.6) | 9.23 | 1.102 | 0.001 | - | 1/35 | 250.8 | 128.6 | id|none x27 | - |
| greek_min | secondary | modern font | 24 | 226.4 | 239.9 (10.3) | -1.31 | 0.944 | 0.903 | - | 16/35 | 248.5 | 126.9 | merge_Y x14, id|none x13 | - |
| greek_cap | secondary | modern font | 24 | 228.2 | 223.8 (13.0) | 0.33 | 1.019 | 0.383 | - | 11/35 | 246.4 | 121.6 | mirLR|drop_long x19, id|none x8 | - |
| cipher_pre1450 | addendum | pre-1450 (1363-1379, Meister 1906) | 24 | 239.7 | 240.4 (2.2) | -0.34 | 0.997 | 0.643 | - | 6/35 | 249.7 | 137.9 | id|none x26 | - |
| lavinde_k03 | addendum | pre-1450 (1379) | 24 | 240.9 | 243.4 (2.1) | -1.19 | 0.990 | 0.885 | - | 5/35 | 246.1 | 134.3 | id|none x16, merge_Y x11 | - |
| bastarda_ljs174 | addendum |  | 24 | 234.2 | 238.0 (2.0) | -1.95 | 0.984 | 0.972 | - | 10/35 | 247.5 | 145.2 | id|none x27 | - |
| cappelli_verified | addendum |  | 24 | 198.5 | 239.7 (2.1) | -19.97 | 0.828 | 1.000 | - | 31/35 | 246.0 | 166.2 | rot180|drop_long x19, id|none x6 | - |

### Sensitivity (lambda 10 / 40) and X / Y rule contributions (bits; exploratory)

| set | gain l10 | p l10 | gain l40 | p l40 | X contribution | p (X) | Y contribution | p (Y) |
|---|---|---|---|---|---|---|---|---|
| goth_tex | 120.2 | 0.005 | 551.4 | 0.001 | 0.00 | 0.767 | 5.49 | 0.023 |
| goth_frak | 116.1 | 0.903 | 527.4 | 1.000 | -0.17 | 0.901 | 0.92 | 0.995 |
| cappelli | 91.0 | 1.000 | 483.7 | 1.000 | 0.00 | 0.789 | 6.34 | 0.001 |
| alch_pre | 109.6 | 1.000 | 507.9 | 1.000 | 0.00 | 0.807 | 0.00 | 0.716 |
| alch_later | 76.5 | 1.000 | 426.4 | 0.999 | 0.00 | 0.985 | 9.43 | 0.009 |
| alch_uni | 93.4 | 1.000 | 451.8 | 1.000 | 0.00 | 0.804 | 0.00 | 0.770 |
| planet_apoth | 101.4 | 0.919 | 497.6 | 0.792 | 0.00 | 0.874 | 0.05 | 0.247 |
| latin_min | 119.0 | 0.016 | 527.0 | 0.721 | 0.00 | 0.735 | 0.00 | 0.695 |
| roman_num | 119.0 | 0.598 | 512.4 | 0.947 | 0.00 | 0.985 | 0.00 | 0.982 |
| marks_pre | 35.6 | 1.000 | 181.4 | 1.000 | 0.00 | 0.958 | -3.89 | 1.000 |
| marks_later | 35.0 | 1.000 | 169.9 | 1.000 | 0.00 | 0.937 | -3.55 | 1.000 |
| masons_pre | 108.4 | 1.000 | 514.8 | 1.000 | 0.00 | 0.823 | 0.38 | 0.208 |
| masons_later | 89.0 | 1.000 | 455.8 | 1.000 | 0.00 | 0.806 | 0.00 | 0.760 |
| runes | 109.8 | 1.000 | 515.2 | 1.000 | 0.00 | 0.800 | 5.93 | 0.001 |
| latin_cap | 127.9 | 0.001 | 550.2 | 0.001 | 0.00 | 0.761 | 0.00 | 0.770 |
| greek_min | 111.9 | 0.869 | 520.5 | 0.817 | 0.00 | 0.980 | -0.03 | 0.941 |
| greek_cap | 109.1 | 0.343 | 511.5 | 0.480 | 0.00 | 0.989 | 0.00 | 0.976 |
| cipher_pre1450 | 116.0 | 0.992 | 525.9 | 1.000 | 0.00 | 0.765 | 6.75 | 0.001 |
| lavinde_k03 | 117.6 | 0.999 | 546.7 | 0.015 | 0.00 | 0.809 | 5.42 | 0.001 |
| bastarda_ljs174 | 117.3 | 0.349 | 522.6 | 1.000 | 0.00 | 0.763 | 0.00 | 0.993 |
| cappelli_verified | 89.1 | 1.000 | 462.0 | 1.000 | 0.00 | 0.766 | 8.48 | 0.001 |

### Positive controls

| control | target | source | gain | null mean | z | p | coherent rank | grammar recovered | true rules | full recall | modification recall | pass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PC1 seed 101 | synthetic cipher (Noto Sans a-z edited) | Latin a-z (Liberation Serif) | 288.7 | 245.9 | 15.19 | 0.001 | 1/35 | id|none, rot90|curl | transpose|close_bowl, rot180|add_bar, id|simplify | 0.00 | 0.00 | yes |
| PC1 seed 102 | synthetic cipher (Noto Sans a-z edited) | Latin a-z (Liberation Serif) | 281.1 | 244.2 | 13.89 | 0.001 | 1/35 | id|none, rot90|add_tail | mirTB|add_fork, rot90|add_tail, rot180|drop_long | 0.33 | 0.33 | yes |
| PC1 seed 103 | synthetic cipher (Noto Sans a-z edited) | Latin a-z (Liberation Serif) | 278.2 | 249.3 | 11.10 | 0.001 | 1/35 | id|none, antitranspose|curl | rot90|drop_short, rot270|add_bar, mirTB|add_fork | 0.00 | 0.00 | yes |
| PC1 seed 104 | synthetic cipher (Noto Sans a-z edited) | Latin a-z (Liberation Serif) | 295.4 | 245.1 | 18.89 | 0.001 | 1/35 | id|none, transpose|drop_short | mirTB|straighten, mirTB|close_bowl, transpose|add_bar | 0.00 | 0.00 | yes |
| PC1 seed 105 | synthetic cipher (Noto Sans a-z edited) | Latin a-z (Liberation Serif) | 256.6 | 241.7 | 7.38 | 0.001 | 1/35 | id|none, rot90|none | antitranspose|add_loop, antitranspose|add_cross, antitranspose|simplify | 0.00 | 0.00 | yes |
| PC2 | Cherokee (40) | greek_cap | 428.6 | 389.0 | 1.79 | 0.033 | 3/34 | id|none | - | - | - | reported |
| PC2 | Cherokee (40) | latin_cap | 450.1 | 384.9 | 12.15 | 0.001 | 2/34 | id|none | - | - | - | no |

### Negative controls and calibration

| target | source | gain | null mean | z | p (B = 200) | coherent rank |
|---|---|---|---|---|---|---|
| armenian | Latin a-z (Noto Serif) | 353.4 | 354.4 | -0.19 | 0.562 | 14/34 |
| ethiopic | Latin a-z (Noto Serif) | 331.6 | 327.0 | 1.16 | 0.129 | 12/34 |
| georgian | Latin a-z (Noto Serif) | 361.1 | 315.1 | 10.14 | 0.005 | 5/34 |
| tamil | Latin a-z (Noto Serif) | 203.8 | 211.2 | -2.31 | 0.985 | 20/35 |
| thai | Latin a-z (Noto Serif) | 335.8 | 360.7 | -3.93 | 1.000 | 19/34 |

Calibration (each null script as source vs the Voynich targets, scored against the rest of the pool, B = 200): 6 of 36 scripts at p < 0.05; lowest p: ethiopic 0.005, sinhala 0.005, gujarati 0.005, meetei 0.005, cyrillic 0.015.

### Gallows / k family (addendum, exploratory)

| set | gallows mean D | null mean | p | gallows-minus-rest contrast | null mean (sd) | p |
|---|---|---|---|---|---|---|
| cipher_pre1450 | 0.333 | 0.312 | 1.000 | -0.031 | -0.029 (0.007) | 0.429 |
| lavinde_k03 | 0.326 | 0.311 | 0.995 | -0.040 | -0.027 (0.006) | 0.026 |
| goth_tex | 0.294 | 0.321 | 0.001 | -0.048 | -0.025 (0.007) | 0.002 |
| goth_frak | 0.294 | 0.326 | 0.001 | -0.054 | -0.015 (0.007) | 0.001 |
| cappelli | 0.317 | 0.316 | 0.545 | -0.089 | -0.023 (0.007) | 0.001 |
| alch_pre | 0.267 | 0.310 | 0.001 | -0.103 | -0.030 (0.007) | 0.001 |
| alch_later | 0.320 | 0.313 | 0.631 | -0.049 | -0.039 (0.030) | 0.371 |
| alch_uni | 0.311 | 0.317 | 0.193 | -0.056 | -0.036 (0.007) | 0.002 |
| planet_apoth | 0.328 | 0.313 | 0.997 | -0.043 | -0.054 (0.007) | 0.967 |
| latin_min | 0.274 | 0.307 | 0.001 | -0.097 | -0.035 (0.007) | 0.001 |
| roman_num | 0.336 | 0.317 | 0.764 | -0.035 | -0.016 (0.029) | 0.274 |
| marks_pre | 0.460 | 0.349 | 1.000 | -0.090 | -0.084 (0.009) | 0.267 |
| marks_later | 0.418 | 0.336 | 1.000 | -0.216 | -0.068 (0.008) | 0.001 |

### Named Lavinde pairings (addendum, exploratory; shape derivation candidates, not readings)

| pair | identity D | rot180 D | mirTB D | best rule | best D | null letters mean (sd) | p | rank among 332 cipher signs | percentile among random pairs |
|---|---|---|---|---|---|---|---|---|---|
| lavinde_k03_y__owner_crop | 0.629 | 0.605 | 0.616 | rot180|add_loop | 0.481 | 0.909 (0.204) | 0.017 | 123 | 27.5 |
| lavinde_k04_n__at176 | 0.532 | 0.562 | 0.584 | mirLR|add_cross | 0.435 | 0.546 (0.132) | 0.218 | 149 | 20.0 |
| lavinde_k13_z__f1r_04 | 0.981 | 0.934 | 0.928 | mirTB|add_plume | 0.350 | 0.684 (0.203) | 0.008 | 4 | 9.5 |
| lavinde_k03_f__v3h3_x | 0.686 | 0.529 | 0.534 | mirTB|add_cross | 0.455 | 0.539 (0.196) | 0.347 | 66 | 24.0 |
| cappelli_pXXXI_04__sh | 1.458 | 1.527 | 1.466 | antitranspose|drop_long | 1.154 | 0.798 (0.180) | 0.974 | 38 | 90.0 |
| cappelli_pXXXI_04__ch | 2.279 | 2.204 | 2.177 | rot270|drop_long | 1.716 | 0.663 (0.184) | 1.000 | 39 | 99.5 |
| cappelli_pXXXI_04__ee | 2.056 | 1.994 | 1.999 | rot90|drop_long | 1.433 | 0.928 (0.187) | 0.991 | 39 | 97.5 |

### Date gradient (addendum 2, exploratory): excess gain over the pooled null (B = 200), 95% CI by target bootstrap (Voynich, Latin)

| target | a_greek_10_11c (n=40) | a2_greek_1478 (n=22) | b_astro_1350_1450 (n=12) | c_astro_1450_1550 (n=40) | b2_bastarda_letters_1401_1404 (n=38) | d_unicode_1620_1720 (n=40) |
|---|---|---|---|---|---|---|
| voy | -31.6 [-65.5, -7.9] (z -12.5) | -36.1 [-81.4, -19.1] (z -3.1) | -7.1 [-23.0, 4.2] (z -0.4) | -40.1 [-61.5, -12.5] (z -16.0) | -3.7 [-21.8, 18.5] (z -1.9) | -21.5 [-37.7, -6.4] (z -7.2) |
| lat | -78.2 [-99.3, -53.2] (z -21.0) | -65.2 [-104.8, -38.5] (z -4.0) | -30.8 [-42.6, -10.1] (z -1.4) | -68.4 [-84.6, -46.9] (z -18.2) | -11.5 [-36.0, 5.7] (z -3.1) | -26.7 [-36.2, -11.1] (z -6.7) |
| cherokee | -96.5 (z -18.7) | -161.1 (z -5.9) | -26.0 (z -1.2) | -52.0 (z -10.8) | 38.7 (z 7.1) | -46.4 (z -9.1) |
| tgt_ethiopic | -77.2 (z -20.5) | -153.9 (z -7.5) | 4.1 (z 0.2) | -39.5 (z -9.8) | 22.2 (z 5.7) | -32.3 (z -7.2) |
| tgt_thai | -165.5 (z -26.0) | -160.3 (z -5.8) | -35.2 (z -1.4) | -110.7 (z -17.6) | -45.0 (z -6.5) | -56.1 (z -10.0) |
| tgt_tamil | -29.3 (z -9.7) | -35.5 (z -2.7) | -19.1 (z -1.1) | -34.0 (z -10.5) | 18.6 (z 6.4) | -25.6 (z -9.8) |
| tgt_georgian | -86.0 (z -17.5) | -83.6 (z -3.3) | -19.4 (z -0.8) | -56.0 (z -10.8) | 13.0 (z 2.7) | -30.0 (z -5.8) |
| tgt_armenian | -136.5 (z -24.7) | -150.4 (z -5.4) | -36.7 (z -1.4) | -108.5 (z -18.2) | -55.8 (z -10.8) | -47.9 (z -8.2) |
