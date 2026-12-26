## #66 strata

### Markov mixture: held-out gain over k=1 (nats per type), chosen k

| dataset | types | gain k=2 | k=3 | k=4 | k=5 | k=6 | k by held-out | k by BIC | order-2 null gain k=2 (mean ± sd) | z | excess | order-2 null best gain | z best |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| voynich_running | 7018 | 0.281 | 0.367 | 0.409 | 0.450 | 0.471 | 6 | 1 | 0.205 ± 0.015 | 5.0 | 0.076 | 0.351 | 8.5 |
| latin_bede | 10627 | 0.216 | 0.392 | 0.502 | 0.581 | 0.646 | 6 | 2 | 0.174 ± 0.015 | 2.8 | 0.041 | 0.411 | 11.2 |
| latin_caesar | 8305 | 0.348 | 0.549 | 0.689 | 0.749 | 0.827 | 6 | 2 | 0.205 ± 0.010 | 13.7 | 0.143 | 0.486 | 18.6 |
| italian_dante | 6491 | 0.119 | 0.177 | 0.217 | 0.237 | 0.269 | 6 | 1 | 0.087 ± 0.010 | 3.2 | 0.032 | 0.175 | 7.9 |
| italian_prose | 5322 | 0.130 | 0.219 | 0.279 | 0.319 | 0.366 | 6 | 1 | 0.104 ± 0.012 | 2.1 | 0.026 | 0.172 | 9.8 |
| voynich_A | 3215 | 0.272 | 0.303 | 0.317 | 0.248 | 0.267 | 4 | 1 | 0.181 ± 0.026 | 3.5 | 0.091 | 0.256 | 2.8 |
| voynich_B | 4785 | 0.252 | 0.328 | 0.377 | 0.399 | 0.419 | 6 | 1 | 0.184 ± 0.022 | 3.0 | 0.068 | 0.320 | 4.7 |

### Calibration: order-1 single-model null (a mixture should gain nothing)

| dataset | null gain k=2 mean ± sd | null best gain | k chosen by held-out in nulls (count for k=0..6) |
|---|---|---|---|
| voynich_running | 0.001 ± 0.008 | 0.004 | [0, 16, 14, 0, 0, 0, 0] |
| latin_bede | -0.016 ± 0.004 | 0.000 | [0, 30, 0, 0, 0, 0, 0] |

### Feature GMM (12 PCs): held-out gain over k=1 (nats per type)

| dataset | gain k=2 | best gain | k held-out | k BIC | order-2 null gain k=2 | z | null best gain | z |
|---|---|---|---|---|---|---|---|---|
| voynich_running | 1.957 | 4.935 | 6 | 6 | 2.603 ± 0.379 | -1.7 | 5.665 | -5.2 |
| latin_bede | 1.737 | 3.895 | 6 | 6 | 1.652 ± 0.093 | 0.9 | 3.495 | 2.7 |
| latin_caesar | 1.817 | 3.514 | 6 | 6 | 1.799 ± 0.102 | 0.2 | 3.684 | -1.8 |
| italian_dante | 1.165 | 2.803 | 6 | 6 | 1.076 ± 0.112 | 0.8 | 2.855 | -0.2 |
| italian_prose | 0.983 | 2.397 | 6 | 6 | 1.044 ± 0.079 | -0.8 | 2.745 | -3.2 |
| voynich_A | 2.052 | 5.309 | 6 | 6 | 2.485 ± 0.328 | -1.3 | 5.571 | -1.0 |
| voynich_B | 2.934 | 5.178 | 6 | 6 | 3.077 ± 0.309 | -0.5 | 5.615 | -2.8 |

### Positive controls

| control | types | minority share | ARI Markov k=2 | ARI Markov k(held-out) | supervised ceiling ARI | ARI GMM k=2 | ARI GMM k(BIC) | gain k=2 | k held-out | k BIC | order-2 null gain k=2 | z | excess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mix|latin_bede+italian_prose|p0.5 | 9966 | 0.34 | 0.22 | 0.08 | 0.53 | 0.08 | 0.05 | 0.239 | 6 | 2 | 0.139 ± 0.009 | 11.1 | 0.100 |
| mix|latin_caesar+italian_dante|p0.5 | 8997 | 0.45 | 0.33 | 0.17 | 0.59 | 0.19 | 0.07 | 0.239 | 6 | 2 | 0.124 ± 0.008 | 14.4 | 0.116 |
| mix|latin_bede+italian_prose|p0.7 | 10891 | 0.22 | -0.01 | 0.04 | 0.49 | -0.01 | 0.03 | 0.202 | 6 | 2 | 0.153 ± 0.009 | 5.7 | 0.049 |
| mix|latin_caesar+italian_dante|p0.7 | 9057 | 0.30 | -0.06 | 0.09 | 0.56 | -0.03 | 0.04 | 0.279 | 6 | 2 | 0.145 ± 0.010 | 12.9 | 0.134 |
| mix|latin_bede+italian_prose|p0.9 | 11036 | 0.10 | -0.00 | -0.00 | 0.45 | -0.03 | 0.00 | 0.188 | 6 | 2 | 0.164 ± 0.008 | 2.9 | 0.024 |
| mix|latin_caesar+italian_dante|p0.9 | 8905 | 0.13 | -0.07 | -0.01 | 0.49 | -0.01 | 0.01 | 0.340 | 6 | 2 | 0.173 ± 0.011 | 15.1 | 0.167 |
| borrowed|latin_bede|perm|f0.1 | 10627 | 0.10 | 0.98 | 0.09 | 0.99 | 0.07 | 0.09 | 0.688 | 6 | 2 | 0.234 ± 0.014 | 33.2 | 0.453 |
| borrowed|latin_bede|perm|f0.3 | 10626 | 0.30 | 0.99 | 0.26 | 0.99 | 0.95 | 0.26 | 1.399 | 6 | 2 | 0.425 ± 0.011 | 92.6 | 0.974 |
| borrowed|latin_bede|donor|f0.1 | 10619 | 0.10 | -0.05 | -0.00 | 0.47 | 0.00 | 0.01 | 0.183 | 6 | 2 | 0.166 ± 0.010 | 1.7 | 0.017 |
| borrowed|latin_bede|donor|f0.3 | 10610 | 0.30 | 0.27 | 0.08 | 0.51 | 0.00 | 0.04 | 0.221 | 6 | 2 | 0.147 ± 0.010 | 7.4 | 0.074 |
| borrowed|latin_bede|swap4|f0.1 | 10625 | 0.10 | 0.00 | 0.04 | 0.69 | -0.01 | -0.00 | 0.199 | 6 | 2 | 0.160 ± 0.013 | 2.9 | 0.039 |
| borrowed|latin_bede|swap4|f0.3 | 10623 | 0.30 | 0.72 | 0.18 | 0.74 | 0.02 | 0.03 | 0.489 | 6 | 2 | 0.162 ± 0.009 | 34.9 | 0.327 |

### Voynich strata against Currier language, hand, section (token level)

**k2**

| stratum | types | tokens | mean length | hapax share | commonest types |
|---|---|---|---|---|---|
| 0 | 5871 | 31543 | 5.49 | 0.67 | daiin ol chedy aiin shedy chol or chey ar s qokeedy qokeey |
| 1 | 1147 | 3330 | 5.13 | 0.74 | al chckhy dol cthy chcthy shckhy cthol cthey checkhy cthor sal ckhy |

- cu: Cramér's V 0.097; random type partitions 0.032 ± 0.017, z 3.9
  - share of each stratum's tokens by column: s0: A 0.31, B 0.69; s1: A 0.47, B 0.53
  - share of each column's tokens in stratum 0: A 0.86, B 0.92
- hd: Cramér's V 0.099; random type partitions 0.037 ± 0.018, z 3.5
  - share of each stratum's tokens by column: s0: 1 0.29, 2 0.32, 3 0.35, 4 0.02, 5 0.03; s1: 1 0.44, 2 0.25, 3 0.26, 4 0.02, 5 0.03
  - share of each column's tokens in stratum 0: 1 0.86, 2 0.92, 3 0.93, 4 0.90, 5 0.90
- se: Cramér's V 0.079; random type partitions 0.041 ± 0.019, z 2.0
  - share of each stratum's tokens by column: s0: astronomical 0.01, biological 0.18, cosmological 0.02, herbal 0.32, pharmaceutical 0.06, stars 0.34, text_only 0.07; s1: astronomical 0.01, biological 0.14, cosmological 0.02, herbal 0.42, pharmaceutical 0.09, stars 0.26, text_only 0.06
  - share of each column's tokens in stratum 0: astronomical 0.90, biological 0.92, cosmological 0.92, herbal 0.88, pharmaceutical 0.87, stars 0.93, text_only 0.91
- mean page share of stratum-1 tokens: {'A': 0.13943492336169355, 'B': 0.07536683606010958}

**k6**

| stratum | types | tokens | mean length | hapax share | commonest types |
|---|---|---|---|---|---|
| 0 | 2618 | 16189 | 5.61 | 0.64 | ol chedy shedy chol or chey qokain shey qokaiin chor okaiin qokal |
| 1 | 859 | 2503 | 5.43 | 0.72 | y ykeey ykaiin tar ytaiin chos cheos chees ykar ches ykeedy yteedy |
| 2 | 622 | 1863 | 5.20 | 0.75 | s cthy chcthy cthol cthey cthor sal sy shcthy checthy ctho shecthy |
| 3 | 462 | 1216 | 4.92 | 0.75 | chckhy shckhy checkhy ckhy sheckhy chckhey ckhey ckhol chockhy ty sh qockhy |
| 4 | 875 | 5028 | 5.49 | 0.67 | qokeedy qokeey qokedy okeey otedy lchedy okedy oteey qokey okeedy oteedy qotedy |
| 5 | 1582 | 8074 | 5.35 | 0.69 | daiin aiin ar dar dy al dal dain l r ain dol |

- cu: Cramér's V 0.224; random type partitions 0.063 ± 0.020, z 8.0
  - share of each stratum's tokens by column: s0: A 0.33, B 0.67; s1: A 0.42, B 0.58; s2: A 0.61, B 0.39; s3: A 0.41, B 0.59; s4: A 0.12, B 0.88; s5: A 0.35, B 0.65
  - share of each column's tokens in stratum 0: A 0.47, B 0.46
- hd: Cramér's V 0.115; random type partitions 0.038 ± 0.011, z 7.1
  - share of each stratum's tokens by column: s0: 1 0.31, 2 0.32, 3 0.34, 4 0.02, 5 0.02; s1: 1 0.38, 2 0.27, 3 0.28, 4 0.02, 5 0.04; s2: 1 0.58, 2 0.20, 3 0.17, 4 0.02, 5 0.02; s3: 1 0.38, 2 0.32, 3 0.26, 4 0.01, 5 0.03; s4: 1 0.11, 2 0.41, 3 0.44, 4 0.01, 5 0.02; s5: 1 0.32, 2 0.29, 3 0.35, 4 0.02, 5 0.03
  - share of each column's tokens in stratum 0: 1 0.47, 2 0.47, 3 0.46, 4 0.44, 5 0.42
- se: Cramér's V 0.105; random type partitions 0.040 ± 0.008, z 8.6
  - share of each stratum's tokens by column: s0: astronomical 0.01, biological 0.19, cosmological 0.02, herbal 0.32, pharmaceutical 0.07, stars 0.33, text_only 0.07; s1: astronomical 0.02, biological 0.09, cosmological 0.03, herbal 0.45, pharmaceutical 0.07, stars 0.27, text_only 0.08; s2: astronomical 0.01, biological 0.11, cosmological 0.01, herbal 0.55, pharmaceutical 0.09, stars 0.17, text_only 0.06; s3: astronomical 0.01, biological 0.18, cosmological 0.02, herbal 0.38, pharmaceutical 0.11, stars 0.25, text_only 0.06; s4: astronomical 0.01, biological 0.28, cosmological 0.02, herbal 0.17, pharmaceutical 0.03, stars 0.44, text_only 0.06; s5: astronomical 0.01, biological 0.14, cosmological 0.02, herbal 0.35, pharmaceutical 0.06, stars 0.34, text_only 0.07
  - share of each column's tokens in stratum 0: astronomical 0.39, biological 0.49, cosmological 0.46, herbal 0.45, pharmaceutical 0.51, stars 0.46, text_only 0.46

## #66 test 1b: code-switching

### Held-out fit and chosen k (HMM), d_run by k

| text | HMM held-out LL/token k=1..4 | k chosen | d_run k=2 | k=3 | k=4 | learned self-transition (k=2) | start distribution |
|---|---|---|---|---|---|---|---|
| voynich_running | -8.77, -8.21, -8.15, -8.09 | 4 | 0.0311 | 0.0371 | 0.0485 | 0.77, 0.80 | 0.17, 0.83 |
| latin_bede | -16.87, -16.08, -15.88, -15.67 | 4 | 0.0369 | 0.0049 | 0.0250 | 0.54, 0.44 | 0.49, 0.51 |
| italian_prose | -12.58, -11.60, -11.39, -11.23 | 4 | 0.0141 | 0.0178 | 0.0358 | 0.36, 0.61 | 0.36, 0.64 |
| cs_phrase_2_12|bede+prose | -15.23, -14.56, -14.34, -14.21 | 4 | 0.0146 | 0.0489 | 0.0699 | 0.73, 0.73 | 0.45, 0.55 |
| cs_phrase_2_12|caesar+prose | -15.03, -14.27, -14.03, -13.88 | 4 | 0.0229 | 0.0599 | 0.0647 | 0.73, 0.70 | 0.53, 0.47 |
| cs_sentence|bede+prose | -14.63, -13.72, -13.58, -13.37 | 4 | 0.1977 | 0.1658 | 0.1998 | 0.95, 0.97 | 0.30, 0.70 |
| vocab_mix_no_runs|bede+prose | -15.22, -14.56, -14.38, -14.25 | 4 | 0.0270 | 0.0266 | 0.0168 | 0.50, 0.48 | 0.54, 0.46 |

### Against the within_page shuffle (30 seeds): real / null mean ± sd (z)

| text | d_run k=2 (pre-registered) | stickiness = mean self-transition - stationary | mean run length (words) |
|---|---|---|---|
| voynich_running | 0.0311 / 0.0179 ± 0.00152 (z 8.7) | 0.284 / 0.244 ± 0.0083 (z 4.8) | 5.01 / 4.22 ± 0.137 (z 5.8) |
| latin_bede | 0.0369 / 0.0364 ± 0.00007 (z 6.7) | -0.009 / -0.000 ± 0.0034 (z -2.7) | 1.97 / 2.01 ± 0.014 (z -2.5) |
| italian_prose | 0.0141 / 0.0119 ± 0.00008 (z 26.6) | -0.015 / -0.001 ± 0.0031 (z -4.8) | 1.89 / 2.09 ± 0.016 (z -12.0) |
| cs_phrase_2_12|bede+prose | 0.0146 / 0.0137 ± 0.00014 (z 6.6) | 0.233 / 0.001 ± 0.0029 (z 79.2) | 3.85 / 1.99 ± 0.010 (z 177.4) |
| cs_phrase_2_12|caesar+prose | 0.0229 / 0.0226 ± 0.00016 (z 1.8) | 0.214 / 0.001 ± 0.0033 (z 64.0) | 3.56 / 1.99 ± 0.014 (z 112.8) |
| cs_sentence|bede+prose | 0.1977 / 0.0018 ± 0.00024 (z 816.0) | 0.463 / 0.017 ± 0.0034 (z 129.4) | 27.85 / 2.06 ± 0.013 (z 1938.5) |
| vocab_mix_no_runs|bede+prose | 0.0270 / 0.0271 ± 0.00031 (z -0.4) | -0.007 / 0.002 ± 0.0042 (z -2.2) | 1.95 / 2.00 ± 0.020 (z -2.4) |

### Against the within_line shuffle (30 seeds): real / null mean ± sd (z)

| text | d_run k=2 (pre-registered) | stickiness = mean self-transition - stationary | mean run length (words) |
|---|---|---|---|
| voynich_running | 0.0311 / 0.0220 ± 0.00140 (z 6.5) | 0.284 / 0.265 ± 0.0079 (z 2.3) | 5.01 / 4.62 ± 0.173 (z 2.3) |
| latin_bede | 0.0369 / 0.0364 ± 0.00007 (z 7.0) | -0.009 / -0.000 ± 0.0034 (z -2.6) | 1.97 / 2.01 ± 0.016 (z -2.1) |
| italian_prose | 0.0141 / 0.0119 ± 0.00010 (z 22.7) | -0.015 / -0.008 ± 0.0035 (z -2.2) | 1.89 / 2.01 ± 0.067 (z -1.8) |
| cs_phrase_2_12|bede+prose | 0.0146 / 0.0137 ± 0.00017 (z 5.5) | 0.233 / 0.022 ± 0.0040 (z 52.2) | 3.85 / 2.09 ± 0.020 (z 90.0) |
| cs_phrase_2_12|caesar+prose | 0.0229 / 0.0226 ± 0.00012 (z 2.3) | 0.214 / 0.030 ± 0.0036 (z 50.6) | 3.56 / 2.17 ± 0.025 (z 56.4) |
| cs_sentence|bede+prose | 0.1977 / 0.1145 ± 0.00168 (z 49.6) | 0.463 / 0.405 ± 0.0211 (z 2.7) | 27.85 / 13.45 ± 2.152 (z 6.7) |
| vocab_mix_no_runs|bede+prose | 0.0270 / 0.0270 ± 0.00018 (z -0.2) | -0.007 / -0.001 ± 0.0033 (z -2.0) | 1.95 / 1.99 ± 0.020 (z -1.8) |

### Controls: switch-point recovery (k=2, posterior-argmax labels)

| control | token accuracy | F1 ±1 word (precision / recall) | F1 ±2 | F1 ±1 of the memoryless labels | true runs: mean, median | recovered runs: mean, median |
|---|---|---|---|---|---|---|
| cs_phrase_2_12|bede+prose | 0.84 | 0.63 (0.49 / 0.88) | 0.68 | 0.43 | 6.8, 7 | 3.9, 3 |
| cs_phrase_2_12|caesar+prose | 0.83 | 0.60 (0.46 / 0.88) | 0.65 | 0.43 | 6.7, 7 | 3.6, 3 |
| cs_sentence|bede+prose | 0.98 | 0.82 (0.76 / 0.88) | 0.87 | 0.10 | 31.5, 25 | 27.9, 23 |
| vocab_mix_no_runs|bede+prose | 0.71 | 0.79 (0.78 / 0.80) | 0.85 | 0.77 | 2.0, 1 | 1.9, 1 |

### Voynich regimes

Run lengths at k=2: {'mean': 5.012649130372287, 'median': 3.0, 'q25': 1.0, 'q75': 6.0, 'p90': 11.0, 'max': 85, 'hist_1_12plus': [1966, 1209, 892, 636, 431, 322, 256, 211, 169, 119, 105, 641]}

**k2**

- cu: Cramér's V 0.511; circular shifts 0.122 ± 0.077, z 5.0; share of each column in state 0: A 0.10, B 0.64
- hd: Cramér's V 0.517; circular shifts 0.231 ± 0.076, z 3.8; share of each column in state 0: 1 0.08, 2 0.65, 3 0.63, 4 0.20, 5 0.43
- se: Cramér's V 0.495; circular shifts 0.279 ± 0.091, z 2.4; share of each column in state 0: astronomical 0.18, biological 0.78, cosmological 0.34, herbal 0.18, pharmaceutical 0.14, stars 0.63, text_only 0.51
- li: Cramér's V 0.104; circular shifts 0.008 ± 0.006, z 17.1; share of each column in state 0: False 0.48, True 0.32
- lf: Cramér's V 0.045; circular shifts 0.008 ± 0.006, z 6.1; share of each column in state 0: False 0.47, True 0.40
- pi: Cramér's V 0.048; circular shifts 0.005 ± 0.004, z 10.8; share of each column in state 0: False 0.46, True 0.29
- switches at line breaks: {'share_of_switches': 0.12110035346549869, 'share_of_adjacent_pairs': 0.10989745228480957, 'switch_rate_at_line_break': 0.2083002907745176, 'switch_rate_inside_line': 0.18665143603133158}
- mean page share of state 1 by Currier language: {'A': 0.9202439167242636, 'B': 0.4180121725207648}

**k4**

- cu: Cramér's V 0.487; circular shifts 0.126 ± 0.074, z 4.9; share of each column in state 0: A 0.50, B 0.21
- hd: Cramér's V 0.284; circular shifts 0.133 ± 0.042, z 3.6; share of each column in state 0: 1 0.51, 2 0.21, 3 0.22, 4 0.45, 5 0.28
- se: Cramér's V 0.284; circular shifts 0.161 ± 0.050, z 2.5; share of each column in state 0: astronomical 0.48, biological 0.15, cosmological 0.35, herbal 0.45, pharmaceutical 0.51, stars 0.21, text_only 0.29
- li: Cramér's V 0.233; circular shifts 0.011 ± 0.005, z 45.9; share of each column in state 0: False 0.30, True 0.37
- lf: Cramér's V 0.085; circular shifts 0.011 ± 0.005, z 16.4; share of each column in state 0: False 0.29, True 0.41
- pi: Cramér's V 0.149; circular shifts 0.010 ± 0.004, z 31.7; share of each column in state 0: False 0.31, True 0.34
- switches at line breaks: {'share_of_switches': 0.1252302025782689, 'share_of_adjacent_pairs': 0.10989745228480957, 'switch_rate_at_line_break': 0.5752048638646576, 'switch_rate_inside_line': 0.4960835509138381}
- mean page share of state 1 by Currier language: {'A': 1.1485540798600307, 'B': 1.1605461801210868}

## #67 compounds

### Share of long types that split into attested shorter types (types of >= 6 units, parts >= 3 units)

| corpus | long types | real | all-glyph shuffle null | z | long-type glyph shuffle null | z | order-2 Markov pseudo-word null (mean ± sd) | z | real / Markov null |
|---|---|---|---|---|---|---|---|---|---|
| voynich_running | 3279 | 0.488 | 0.130 | 89 | 0.021 | 178 | 0.407 ± 0.008 | 10.0 | 1.20 |
| latin_bede | 9284 | 0.037 | 0.011 | 30 | 0.001 | 141 | 0.009 ± 0.001 | 26.3 | 4.00 |
| latin_caesar | 7287 | 0.044 | 0.010 | 58 | 0.000 | 230 | 0.010 ± 0.001 | 36.4 | 4.46 |
| italian_dante | 4299 | 0.072 | 0.029 | 21 | 0.002 | 96 | 0.046 ± 0.003 | 9.3 | 1.55 |
| italian_prose | 4177 | 0.062 | 0.012 | 42 | 0.001 | 150 | 0.023 ± 0.002 | 21.2 | 2.67 |

### Share of long types that split into attested shorter types (types of >= 7 units, parts >= 2 units)

| corpus | long types | real | all-glyph shuffle null | z | long-type glyph shuffle null | z | order-2 Markov pseudo-word null (mean ± sd) | z | real / Markov null |
|---|---|---|---|---|---|---|---|---|---|
| voynich_running | 1621 | 0.801 | 0.270 | 52 | 0.065 | 125 | 0.706 ± 0.010 | 9.3 | 1.14 |
| latin_bede | 8063 | 0.101 | 0.027 | 64 | 0.002 | 233 | 0.029 ± 0.001 | 48.6 | 3.53 |
| latin_caesar | 6351 | 0.102 | 0.020 | 82 | 0.001 | 285 | 0.026 ± 0.002 | 39.9 | 3.86 |
| italian_dante | 3045 | 0.259 | 0.091 | 43 | 0.008 | 158 | 0.155 ± 0.007 | 14.8 | 1.68 |
| italian_prose | 3442 | 0.239 | 0.053 | 71 | 0.003 | 225 | 0.105 ± 0.005 | 27.5 | 2.27 |

### Share of long types that split into attested shorter types (types of >= 8 units, parts >= 3 units)

| corpus | long types | real | all-glyph shuffle null | z | long-type glyph shuffle null | z | order-2 Markov pseudo-word null (mean ± sd) | z | real / Markov null |
|---|---|---|---|---|---|---|---|---|---|
| voynich_running | 660 | 0.683 | 0.076 | 66 | 0.005 | 226 | 0.480 ± 0.020 | 10.1 | 1.42 |
| latin_bede | 6413 | 0.045 | 0.003 | 67 | 0.000 | 279 | 0.007 ± 0.001 | 30.5 | 6.68 |
| latin_caesar | 5139 | 0.051 | 0.003 | 105 | 0.000 | 541 | 0.007 ± 0.001 | 42.8 | 7.04 |
| italian_dante | 1813 | 0.099 | 0.006 | 64 | 0.000 | 219 | 0.041 ± 0.004 | 13.8 | 2.40 |
| italian_prose | 2535 | 0.079 | 0.004 | 79 | 0.000 | 222 | 0.018 ± 0.002 | 27.8 | 4.31 |

### Share of long types that split into attested shorter types (all types of >= 4 units, parts >= 2 units)

| corpus | long types | real | all-glyph shuffle null | z | long-type glyph shuffle null | z | order-2 Markov pseudo-word null (mean ± sd) | z | real / Markov null |
|---|---|---|---|---|---|---|---|---|---|
| voynich_running | 6330 | 0.688 | 0.383 | 47 | 0.157 | 138 | 0.619 ± 0.005 | 13.8 | 1.11 |
| latin_bede | 10478 | 0.094 | 0.051 | 36 | 0.006 | 143 | 0.038 ± 0.001 | 39.2 | 2.50 |
| latin_caesar | 8180 | 0.095 | 0.038 | 64 | 0.003 | 203 | 0.035 ± 0.002 | 29.8 | 2.72 |
| italian_dante | 6243 | 0.245 | 0.166 | 21 | 0.030 | 91 | 0.185 ± 0.005 | 12.5 | 1.32 |
| italian_prose | 5151 | 0.237 | 0.120 | 45 | 0.015 | 125 | 0.140 ± 0.004 | 24.2 | 1.69 |

### Bigram-attested splits: long type = A+B where 'A B' also occurs as two adjacent words

| corpus | statistic | real / within-line shuffle (z) | real / within-page shuffle (z) |
|---|---|---|---|
| voynich_running | L6|m3|frac_types_bigram | 0.062 / 0.049 (z +5.2) | 0.062 / 0.044 (z +9.4) |
| voynich_running | L6|m3|tok_bigram | 387 / 286.2 (z +4.1) | 387 / 254.5 (z +6.1) |
| voynich_running | L4|m2|frac_types_bigram | 0.105 / 0.082 (z +11.3) | 0.105 / 0.076 (z +14.7) |
| voynich_running | L4|m2|tok_bigram | 2828 / 2224.1 (z +1.9) | 2828 / 2095.8 (z +2.9) |
| latin_bede | L6|m3|frac_types_bigram | 0.001 / 0.001 (z +0.3) | 0.001 / 0.001 (z +1.8) |
| latin_bede | L6|m3|tok_bigram | 23 / 20.9 (z +0.3) | 23 / 13.0 (z +1.7) |
| latin_bede | L4|m2|frac_types_bigram | 0.002 / 0.004 (z -4.1) | 0.002 / 0.004 (z -3.7) |
| latin_bede | L4|m2|tok_bigram | 218 / 237.7 (z -0.4) | 218 / 218.1 (z -0.0) |
| latin_caesar | L6|m3|frac_types_bigram | 0.002 / 0.001 (z +3.4) | 0.002 / 0.001 (z +5.7) |
| latin_caesar | L6|m3|tok_bigram | 42 / 22.9 (z +2.9) | 42 / 14.0 (z +4.5) |
| latin_caesar | L4|m2|frac_types_bigram | 0.003 / 0.004 (z -2.6) | 0.003 / 0.004 (z -2.2) |
| latin_caesar | L4|m2|tok_bigram | 167 / 241.2 (z -1.7) | 167 / 247.8 (z -1.5) |
| italian_dante | L6|m3|frac_types_bigram | 0.001 / 0.002 (z -1.1) | 0.001 / 0.002 (z -1.0) |
| italian_dante | L6|m3|tok_bigram | 67 / 76.7 (z -0.9) | 67 / 75.9 (z -0.8) |
| italian_dante | L4|m2|frac_types_bigram | 0.009 / 0.014 (z -5.6) | 0.009 / 0.014 (z -4.4) |
| italian_dante | L4|m2|tok_bigram | 204 / 470.6 (z -3.6) | 204 / 534.7 (z -3.5) |
| italian_prose | L6|m3|frac_types_bigram | 0.002 / 0.002 (z -0.8) | 0.002 / 0.002 (z -0.6) |
| italian_prose | L6|m3|tok_bigram | 59 / 43.1 (z +1.3) | 59 / 42.5 (z +1.3) |
| italian_prose | L4|m2|frac_types_bigram | 0.010 / 0.012 (z -1.9) | 0.010 / 0.012 (z -2.2) |
| italian_prose | L4|m2|tok_bigram | 221 / 686.0 (z -4.0) | 221 / 784.1 (z -4.4) |

### Positive control: random adjacent-word merges

| corpus | merge rate | merged tokens | recall (parts >= 2) | recall (parts >= 3, len >= 6) | tok_split L4 m2 | Markov null | excess tokens | est. rate = excess / pairs | frac split L6 m3 | Markov null | z |
|---|---|---|---|---|---|---|---|---|---|---|---|
| latin_bede | 0.0 | 0 | n/a | n/a | 2489 | 1391 ± 193 | 1098 | 0.0357 | 0.037 | 0.009 | 26.3 |
| latin_bede | 0.01 | 292 | 0.63 | 0.46 | 2607 | 1400 ± 179 | 1207 | 0.0396 | 0.049 | 0.009 | 39.4 |
| latin_bede | 0.02 | 603 | 0.67 | 0.48 | 2795 | 1371 ± 188 | 1424 | 0.0472 | 0.064 | 0.009 | 47.1 |
| latin_bede | 0.05 | 1472 | 0.68 | 0.50 | 3243 | 1323 ± 186 | 1920 | 0.0656 | 0.103 | 0.009 | 84.8 |
| latin_bede | 0.1 | 2827 | 0.65 | 0.45 | 3803 | 1253 ± 169 | 2550 | 0.0914 | 0.140 | 0.009 | 138.8 |
| latin_caesar | 0.0 | 0 | n/a | n/a | 2338 | 1256 ± 195 | 1082 | 0.0352 | 0.044 | 0.010 | 36.4 |
| latin_caesar | 0.01 | 292 | 0.78 | 0.57 | 2496 | 1279 ± 195 | 1217 | 0.0400 | 0.063 | 0.009 | 69.3 |
| latin_caesar | 0.02 | 603 | 0.75 | 0.53 | 2647 | 1255 ± 191 | 1392 | 0.0462 | 0.077 | 0.010 | 78.3 |
| latin_caesar | 0.05 | 1473 | 0.75 | 0.52 | 3218 | 1257 ± 167 | 1961 | 0.0670 | 0.129 | 0.010 | 91.5 |
| latin_caesar | 0.1 | 2830 | 0.72 | 0.52 | 3857 | 1146 ± 132 | 2711 | 0.0971 | 0.185 | 0.009 | 156.6 |
| italian_dante | 0.0 | 0 | n/a | n/a | 4641 | 3501 ± 225 | 1140 | 0.0371 | 0.072 | 0.046 | 9.3 |
| italian_dante | 0.01 | 292 | 0.67 | 0.33 | 4773 | 3523 ± 167 | 1250 | 0.0411 | 0.090 | 0.047 | 15.1 |
| italian_dante | 0.02 | 603 | 0.67 | 0.31 | 4878 | 3615 ± 246 | 1263 | 0.0419 | 0.103 | 0.048 | 16.5 |
| italian_dante | 0.05 | 1473 | 0.64 | 0.30 | 5236 | 3713 ± 193 | 1523 | 0.0520 | 0.141 | 0.052 | 29.2 |
| italian_dante | 0.1 | 2830 | 0.65 | 0.32 | 5762 | 3895 ± 230 | 1867 | 0.0669 | 0.192 | 0.054 | 47.5 |
| italian_prose | 0.0 | 0 | n/a | n/a | 6158 | 3590 ± 288 | 2568 | 0.0835 | 0.062 | 0.023 | 21.2 |
| italian_prose | 0.01 | 292 | 0.71 | 0.40 | 6263 | 3628 ± 263 | 2635 | 0.0865 | 0.085 | 0.024 | 28.4 |
| italian_prose | 0.02 | 603 | 0.71 | 0.39 | 6371 | 3662 ± 259 | 2710 | 0.0899 | 0.106 | 0.024 | 38.5 |
| italian_prose | 0.05 | 1472 | 0.71 | 0.40 | 6664 | 3722 ± 351 | 2942 | 0.1005 | 0.153 | 0.025 | 59.1 |
| italian_prose | 0.1 | 2830 | 0.71 | 0.40 | 7105 | 3846 ± 225 | 3259 | 0.1167 | 0.213 | 0.028 | 82.8 |
| voynich_running | 0.0 | 0 | n/a | n/a | 18005 | 14141 ± 707 | 3864 | 0.1261 | 0.488 | 0.407 | 10.0 |
| voynich_running | 0.01 | 289 | 0.86 | 0.65 | 17968 | 14076 ± 720 | 3892 | 0.1282 | 0.504 | 0.416 | 11.3 |
| voynich_running | 0.02 | 600 | 0.90 | 0.70 | 17918 | 13839 ± 566 | 4079 | 0.1358 | 0.528 | 0.427 | 12.8 |
| voynich_running | 0.05 | 1468 | 0.88 | 0.67 | 16669 | 14019 ± 743 | 2650 | 0.0908 | 0.545 | 0.440 | 19.1 |
| voynich_running | 0.1 | 2821 | 0.87 | 0.67 | 16515 | 13291 ± 533 | 3224 | 0.1159 | 0.590 | 0.475 | 22.3 |

### Voynich examples of bigram-attested splits (strings only)

chodaiin = chod + aiin (45; parts 9, 460), cheodaiin = cheo + daiin (13; parts 70, 816), chekain = chek + ain (8; parts 3, 111), cheodain = cheo + dain (8; parts 70, 211), soraiin = sor + aiin (8; parts 50, 460), cheodal = cheo + dal (7; parts 70, 214), solchedy = sol + chedy (6; parts 64, 493), dalchedy = dal + chedy (5; parts 214, 493), cholkaiin = chol + kaiin (5; parts 379, 77), shosaiin = shos + aiin (4; parts 10, 460), cholody = chol + ody (4; parts 379, 40), oteodaiin = oteo + daiin (4; parts 7, 816), dalchdy = dal + chdy (4; parts 214, 139), solshedy = sol + shedy (4; parts 64, 425), dalshdy = dal + shdy (4; parts 214, 43), cholkeedy = chol + keedy (4; parts 379, 62), raraiin = rar + aiin (4; parts 16, 460), cholaiin = chol + aiin (3; parts 379, 460), choraiin = chor + aiin (3; parts 208, 460), choldaiin = chol + daiin (3; parts 379, 816), daldaiin = dal + daiin (3; parts 214, 816), dalshedy = dal + shedy (3; parts 214, 425), cholkar = chol + kar (3; parts 379, 57), cheoraiin = cheor + aiin (3; parts 82, 460), dalaiin = dal + aiin (3; parts 214, 460)

## #68 phrases

### Tokens inside repeated 2-grams, real / within_page shuffle mean (z), 30 seeds

| normalization | voynich_running | latin_bede | latin_caesar | italian_dante | italian_prose |
|---|---|---|---|---|---|
| exact | 12396 / 10415.7 (z +20.9) x1.2 | 10709 / 4876.6 (z +71.0) x2.2 | 13786 / 5851.1 (z +86.4) x2.4 | 20121 / 14203.9 (z +64.3) x1.4 | 21743 / 14158.9 (z +74.1) x1.5 |
| trunc2 | 33055 / 33126.2 (z -1.6) x1.0 | 33766 / 33510.2 (z +6.6) x1.0 | 34004 / 33775.2 (z +6.1) x1.0 | 34073 / 33625.6 (z +15.5) x1.0 | 34194 / 33826.8 (z +12.0) x1.0 |
| trunc3 | 25183 / 24283.9 (z +13.0) x1.0 | 23199 / 19175.4 (z +42.1) x1.2 | 26337 / 21805.2 (z +39.8) x1.2 | 27260 / 22690.8 (z +42.5) x1.2 | 29268 / 24833.3 (z +42.6) x1.2 |
| trunc4 | 16593 / 14741.7 (z +22.1) x1.1 | 16660 / 10420.6 (z +61.7) x1.6 | 21049 / 13750.1 (z +62.6) x1.5 | 23228 / 17201.5 (z +59.9) x1.4 | 25796 / 18849.4 (z +62.6) x1.4 |
| suf5 | 16100 / 14787.7 (z +12.2) x1.1 | 11255 / 5465.8 (z +65.5) x2.1 | 14167 / 6281.7 (z +88.1) x2.3 | 20442 / 14888.8 (z +68.8) x1.4 | 22148 / 14766.9 (z +69.6) x1.5 |
| suf10 | 21683 / 20866.0 (z +11.0) x1.0 | 12523 / 6935.0 (z +60.9) x1.8 | 15859 / 8657.2 (z +88.2) x1.8 | 23101 / 19453.4 (z +46.2) x1.2 | 23841 / 18387.0 (z +56.0) x1.3 |
| both | 25167 / 24718.6 (z +5.3) x1.0 | 12685 / 7225.0 (z +61.5) x1.8 | 15986 / 8833.1 (z +87.6) x1.8 | 23731 / 20364.5 (z +39.2) x1.2 | 24067 / 18832.4 (z +51.6) x1.3 |
| stem | n/a | 14364 / 8910.3 (z +57.3) x1.6 | 17845 / 10838.1 (z +76.6) x1.6 | 21824 / 16234.8 (z +71.4) x1.3 | 23836 / 17177.4 (z +57.0) x1.4 |
| exact one-edit | 26440 / 25853.8 (z +7.3) x1.0 | 13773 / 8995.6 (z +54.1) x1.5 | 17076 / 10675.9 (z +82.6) x1.6 | 25878 / 22814.8 (z +34.7) x1.1 | 26173 / 21917.0 (z +50.1) x1.2 |

### Tokens inside repeated 3-grams, real / within_page shuffle mean (z), 30 seeds

| normalization | voynich_running | latin_bede | latin_caesar | italian_dante | italian_prose |
|---|---|---|---|---|---|
| exact | 988 / 250.3 (z +19.7) x3.9 | 2100 / 89.9 (z +62.9) x23.4 | 3215 / 68.1 (z +161.3) x47.2 | 6426 / 1255.8 (z +70.2) x5.1 | 7567 / 979.4 (z +116.3) x7.7 |
| trunc2 | 22151 / 20823.6 (z +9.7) x1.1 | 14033 / 11087.5 (z +20.1) x1.3 | 16660 / 11756.4 (z +28.3) x1.4 | 18658 / 12027.0 (z +47.8) x1.6 | 20403 / 13227.8 (z +59.5) x1.5 |
| trunc3 | 5823 / 3520.4 (z +21.8) x1.7 | 3877 / 731.6 (z +51.2) x5.3 | 6537 / 915.0 (z +81.1) x7.1 | 8778 / 2182.2 (z +55.7) x4.0 | 10945 / 2424.8 (z +81.2) x4.5 |
| trunc4 | 1760 / 610.3 (z +21.7) x2.9 | 2964 / 183.3 (z +63.0) x16.2 | 4859 / 239.6 (z +196.2) x20.3 | 7135 / 1452.4 (z +70.2) x4.9 | 9123 / 1327.4 (z +132.1) x6.9 |
| suf5 | 2035 / 852.5 (z +19.0) x2.4 | 2167 / 100.6 (z +64.2) x21.5 | 3340 / 74.7 (z +165.8) x44.7 | 6630 / 1613.8 (z +67.2) x4.1 | 7652 / 1051.1 (z +104.6) x7.3 |
| suf10 | 5491 / 3605.1 (z +18.0) x1.5 | 2338 / 193.6 (z +49.6) x12.1 | 3704 / 174.1 (z +149.0) x21.3 | 8691 / 4837.5 (z +36.9) x1.8 | 9142 / 2891.6 (z +66.0) x3.2 |
| both | 8417 / 6383.8 (z +14.6) x1.3 | 2356 / 210.2 (z +49.4) x11.2 | 3704 / 183.0 (z +148.0) x20.2 | 8952 / 5113.8 (z +38.2) x1.8 | 9260 / 2986.2 (z +64.7) x3.1 |
| stem | n/a | 2822 / 316.9 (z +52.6) x8.9 | 4251 / 260.7 (z +122.9) x16.3 | 6982 / 1417.8 (z +72.4) x4.9 | 8569 / 1281.7 (z +103.7) x6.7 |
| exact one-edit | 5938 / 3239.9 (z +22.3) x1.8 | 2688 / 355.2 (z +44.9) x7.6 | 4006 / 340.7 (z +78.0) x11.8 | 10855 / 6211.6 (z +44.2) x1.7 | 11079 / 4557.0 (z +53.5) x2.4 |

### Tokens inside repeated 4-grams, real / within_page shuffle mean (z), 30 seeds

| normalization | voynich_running | latin_bede | latin_caesar | italian_dante | italian_prose |
|---|---|---|---|---|---|
| exact | 8 / 1.2 (z +2.4) x6.5 | 561 / 0.5 (z +191.9) x1051.9 | 633 / 0.5 (z +311.6) x1186.9 | 1217 / 16.3 (z +95.7) x74.5 | 2025 / 11.8 (z +190.3) x172.1 |
| trunc2 | 7069 / 5237.2 (z +14.1) x1.3 | 1761 / 462.3 (z +18.7) x3.8 | 2391 / 508.2 (z +34.2) x4.7 | 3141 / 514.9 (z +41.1) x6.1 | 4186 / 630.9 (z +42.5) x6.6 |
| trunc3 | 431 / 109.3 (z +11.3) x3.9 | 856 / 6.1 (z +130.0) x139.6 | 1294 / 9.3 (z +169.1) x138.6 | 1497 / 35.1 (z +98.2) x42.7 | 2615 / 37.1 (z +144.3) x70.5 |
| trunc4 | 52 / 6.6 (z +5.7) x7.9 | 752 / 0.8 (z +233.2) x940.0 | 981 / 1.1 (z +354.3) x919.7 | 1291 / 19.8 (z +93.9) x65.2 | 2310 / 17.4 (z +180.0) x133.0 |
| suf5 | 32 / 10.7 (z +2.3) x3.0 | 604 / 0.5 (z +206.6) x1132.5 | 653 / 0.5 (z +321.5) x1224.4 | 1263 / 26.7 (z +77.5) x47.2 | 2059 / 14.2 (z +189.9) x145.3 |
| suf10 | 252 / 109.2 (z +4.5) x2.3 | 621 / 1.1 (z +178.5) x582.2 | 699 / 0.8 (z +286.0) x873.8 | 1674 / 316.9 (z +25.1) x5.3 | 2294 / 78.4 (z +82.0) x29.2 |
| both | 651 / 272.0 (z +7.0) x2.4 | 621 / 1.1 (z +178.5) x582.2 | 699 / 0.8 (z +286.0) x873.8 | 1720 / 333.8 (z +24.7) x5.2 | 2312 / 81.4 (z +78.1) x28.4 |
| stem | n/a | 710 / 1.6 (z +182.9) x443.8 | 806 / 3.7 (z +137.3) x215.9 | 1272 / 18.2 (z +95.8) x69.9 | 2197 / 16.3 (z +176.6) x134.8 |
| exact one-edit | 281 / 50.6 (z +10.1) x5.6 | 641 / 1.1 (z +184.2) x600.9 | 755 / 1.6 (z +231.5) x471.9 | 2215 / 296.7 (z +33.4) x7.5 | 2648 / 148.1 (z +74.0) x17.9 |

### Tokens inside repeated 5-grams, real / within_page shuffle mean (z), 30 seeds

| normalization | voynich_running | latin_bede | latin_caesar | italian_dante | italian_prose |
|---|---|---|---|---|---|
| exact | 0 / 0.0 (z n/a) | 218 / 0.0 (z n/a) | 119 / 0.0 (z n/a) | 239 / 0.0 (z n/a) | 562 / 0.0 (z n/a) |
| trunc2 | 1163 / 517.2 (z +10.7) x2.2 | 386 / 15.3 (z +26.8) x25.2 | 451 / 13.7 (z +41.0) x33.0 | 505 / 11.9 (z +41.8) x42.6 | 1026 / 20.5 (z +63.7) x50.0 |
| trunc3 | 45 / 3.0 (z +7.0) x15.0 | 325 / 0.0 (z n/a) | 272 / 0.0 (z n/a) | 319 / 0.3 (z +174.5) x957.0 | 736 / 0.3 (z +402.9) x2208.0 |
| trunc4 | 0 / 0.0 (z n/a) | 301 / 0.0 (z n/a) | 208 / 0.0 (z n/a) | 239 / 0.0 (z n/a) | 687 / 0.0 (z n/a) |
| suf5 | 0 / 0.3 (z -0.2) | 228 / 0.0 (z n/a) | 119 / 0.0 (z n/a) | 249 / 0.0 (z n/a) | 562 / 0.0 (z n/a) |
| suf10 | 10 / 2.7 (z +1.6) x3.8 | 257 / 0.0 (z n/a) | 159 / 0.0 (z n/a) | 324 / 6.7 (z +35.9) x48.6 | 614 / 1.0 (z +200.9) x614.0 |
| both | 30 / 7.9 (z +2.7) x3.8 | 257 / 0.0 (z n/a) | 159 / 0.0 (z n/a) | 324 / 7.3 (z +32.3) x44.2 | 624 / 1.0 (z +204.2) x624.0 |
| stem | n/a | 261 / 0.0 (z n/a) | 198 / 0.0 (z n/a) | 259 / 0.0 (z n/a) | 606 / 0.0 (z n/a) |
| exact one-edit | 10 / 0.0 (z n/a) | 238 / 0.0 (z n/a) | 144 / 0.0 (z n/a) | 452 / 3.3 (z +67.9) x135.6 | 705 / 2.0 (z +145.2) x352.5 |

### Tokens inside repeated 6-grams, real / within_page shuffle mean (z), 30 seeds

| normalization | voynich_running | latin_bede | latin_caesar | italian_dante | italian_prose |
|---|---|---|---|---|---|
| exact | 0 / 0.0 (z n/a) | 148 / 0.0 (z n/a) | 12 / 0.0 (z n/a) | 64 / 0.0 (z n/a) | 172 / 0.0 (z n/a) |
| trunc2 | 86 / 32.1 (z +2.4) x2.7 | 181 / 0.0 (z n/a) | 108 / 0.0 (z n/a) | 96 / 0.0 (z n/a) | 298 / 1.2 (z +81.1) x248.3 |
| trunc3 | 0 / 0.0 (z n/a) | 176 / 0.0 (z n/a) | 96 / 0.0 (z n/a) | 72 / 0.0 (z n/a) | 234 / 0.0 (z n/a) |
| trunc4 | 0 / 0.0 (z n/a) | 162 / 0.0 (z n/a) | 72 / 0.0 (z n/a) | 64 / 0.0 (z n/a) | 222 / 0.0 (z n/a) |
| suf5 | 0 / 0.0 (z n/a) | 148 / 0.0 (z n/a) | 12 / 0.0 (z n/a) | 64 / 0.0 (z n/a) | 172 / 0.0 (z n/a) |
| suf10 | 0 / 0.0 (z n/a) | 162 / 0.0 (z n/a) | 12 / 0.0 (z n/a) | 76 / 0.0 (z n/a) | 172 / 0.0 (z n/a) |
| both | 0 / 0.0 (z n/a) | 162 / 0.0 (z n/a) | 12 / 0.0 (z n/a) | 76 / 0.0 (z n/a) | 172 / 0.0 (z n/a) |
| stem | n/a | 162 / 0.0 (z n/a) | 36 / 0.0 (z n/a) | 64 / 0.0 (z n/a) | 196 / 0.0 (z n/a) |
| exact one-edit | 0 / 0.0 (z n/a) | 148 / 0.0 (z n/a) | 12 / 0.0 (z n/a) | 88 / 0.0 (z n/a) | 184 / 0.0 (z n/a) |

### Tokens inside repeated 2-grams, real / within_line shuffle mean (z), 30 seeds

| normalization | voynich_running | latin_bede | latin_caesar | italian_dante | italian_prose |
|---|---|---|---|---|---|
| exact | 12396 / 10854.2 (z +14.2) x1.1 | 10709 / 5407.5 (z +68.7) x2.0 | 13786 / 6602.7 (z +74.5) x2.1 | 20121 / 14678.3 (z +63.0) x1.4 | 21743 / 15013.1 (z +87.6) x1.4 |
| trunc2 | 33055 / 33060.6 (z -0.1) x1.0 | 33766 / 33570.3 (z +5.9) x1.0 | 34004 / 33825.0 (z +5.5) x1.0 | 34073 / 33657.8 (z +11.2) x1.0 | 34194 / 33871.8 (z +11.1) x1.0 |
| trunc3 | 25183 / 24347.7 (z +10.0) x1.0 | 23199 / 19856.2 (z +30.9) x1.2 | 26337 / 22441.3 (z +44.4) x1.2 | 27260 / 23237.1 (z +52.8) x1.2 | 29268 / 25418.4 (z +46.9) x1.2 |
| trunc4 | 16593 / 15137.7 (z +17.4) x1.1 | 16660 / 11324.7 (z +37.4) x1.5 | 21049 / 14787.0 (z +64.6) x1.4 | 23228 / 17798.5 (z +65.3) x1.3 | 25796 / 19744.4 (z +59.5) x1.3 |
| suf5 | 16100 / 15095.6 (z +11.0) x1.1 | 11255 / 6007.4 (z +64.5) x1.9 | 14167 / 7048.6 (z +69.0) x2.0 | 20442 / 15344.8 (z +58.9) x1.3 | 22148 / 15581.7 (z +81.8) x1.4 |
| suf10 | 21683 / 21001.0 (z +10.1) x1.0 | 12523 / 7502.5 (z +59.9) x1.7 | 15859 / 9404.5 (z +67.9) x1.7 | 23101 / 19861.3 (z +41.4) x1.2 | 23841 / 19061.6 (z +54.6) x1.3 |
| both | 25167 / 24715.5 (z +7.2) x1.0 | 12685 / 7794.1 (z +55.4) x1.6 | 15986 / 9563.5 (z +68.5) x1.7 | 23731 / 20799.9 (z +36.7) x1.1 | 24067 / 19500.5 (z +49.4) x1.2 |
| stem | n/a | 14364 / 9538.2 (z +44.5) x1.5 | 17845 / 11630.6 (z +62.2) x1.5 | 21824 / 16727.1 (z +66.8) x1.3 | 23836 / 17965.1 (z +78.0) x1.3 |
| exact one-edit | 26440 / 25843.0 (z +8.5) x1.0 | 13773 / 9491.7 (z +45.9) x1.5 | 17076 / 11373.7 (z +58.9) x1.5 | 25878 / 23296.8 (z +40.1) x1.1 | 26173 / 22538.5 (z +42.5) x1.2 |

### Tokens inside repeated 3-grams, real / within_line shuffle mean (z), 30 seeds

| normalization | voynich_running | latin_bede | latin_caesar | italian_dante | italian_prose |
|---|---|---|---|---|---|
| exact | 988 / 350.2 (z +12.0) x2.8 | 2100 / 90.8 (z +91.4) x23.1 | 3215 / 88.3 (z +139.3) x36.4 | 6426 / 1112.8 (z +90.4) x5.8 | 7567 / 974.8 (z +73.0) x7.8 |
| trunc2 | 22151 / 21016.4 (z +9.9) x1.1 | 14033 / 11178.4 (z +16.2) x1.3 | 16660 / 11972.9 (z +28.7) x1.4 | 18658 / 12258.4 (z +43.0) x1.5 | 20403 / 13523.7 (z +42.7) x1.5 |
| trunc3 | 5823 / 4051.3 (z +19.1) x1.4 | 3877 / 750.6 (z +66.1) x5.2 | 6537 / 1064.4 (z +79.2) x6.1 | 8778 / 2083.8 (z +75.4) x4.2 | 10945 / 2552.9 (z +80.9) x4.3 |
| trunc4 | 1760 / 792.9 (z +12.0) x2.2 | 2964 / 213.5 (z +86.8) x13.9 | 4859 / 316.2 (z +110.6) x15.4 | 7135 / 1324.5 (z +79.4) x5.4 | 9123 / 1369.8 (z +75.4) x6.7 |
| suf5 | 2035 / 1071.8 (z +12.0) x1.9 | 2167 / 99.6 (z +81.1) x21.8 | 3340 / 95.9 (z +140.2) x34.8 | 6630 / 1434.8 (z +75.7) x4.6 | 7652 / 1048.5 (z +73.4) x7.3 |
| suf10 | 5491 / 4105.5 (z +11.4) x1.3 | 2338 / 167.7 (z +89.0) x13.9 | 3704 / 206.2 (z +102.6) x18.0 | 8691 / 4467.9 (z +56.7) x1.9 | 9142 / 2708.0 (z +52.6) x3.4 |
| both | 8417 / 7096.3 (z +9.8) x1.2 | 2356 / 186.4 (z +85.7) x12.6 | 3704 / 214.9 (z +103.3) x17.2 | 8952 / 4738.0 (z +48.2) x1.9 | 9260 / 2793.8 (z +51.8) x3.3 |
| stem | n/a | 2822 / 287.6 (z +84.2) x9.8 | 4251 / 293.1 (z +118.4) x14.5 | 6982 / 1272.6 (z +77.4) x5.5 | 8569 / 1288.2 (z +83.1) x6.7 |
| exact one-edit | 5938 / 3875.2 (z +15.3) x1.5 | 2688 / 319.4 (z +62.7) x8.4 | 4006 / 326.9 (z +98.7) x12.3 | 10855 / 5927.0 (z +47.2) x1.8 | 11079 / 4365.2 (z +56.3) x2.5 |

### Tokens inside repeated 4-grams, real / within_line shuffle mean (z), 30 seeds

| normalization | voynich_running | latin_bede | latin_caesar | italian_dante | italian_prose |
|---|---|---|---|---|---|
| exact | 8 / 3.6 (z +0.9) x2.2 | 561 / 0.8 (z +229.5) x701.2 | 633 / 0.5 (z +311.6) x1186.9 | 1217 / 12.3 (z +117.7) x99.2 | 2025 / 9.9 (z +185.7) x205.2 |
| trunc2 | 7069 / 5880.8 (z +11.0) x1.2 | 1761 / 440.6 (z +24.4) x4.0 | 2391 / 517.0 (z +32.5) x4.6 | 3141 / 543.1 (z +35.8) x5.8 | 4186 / 684.5 (z +51.2) x6.1 |
| trunc3 | 431 / 215.9 (z +6.0) x2.0 | 856 / 4.5 (z +146.2) x188.8 | 1294 / 11.5 (z +159.3) x112.8 | 1497 / 27.3 (z +99.7) x54.8 | 2615 / 45.9 (z +145.0) x56.9 |
| trunc4 | 52 / 14.1 (z +3.1) x3.7 | 752 / 1.3 (z +247.5) x564.0 | 981 / 2.4 (z +205.3) x408.8 | 1291 / 15.5 (z +111.3) x83.1 | 2310 / 15.2 (z +192.0) x152.0 |
| suf5 | 32 / 18.2 (z +1.1) x1.8 | 604 / 0.8 (z +247.1) x755.0 | 653 / 0.8 (z +267.2) x816.2 | 1263 / 19.3 (z +103.0) x65.3 | 2059 / 10.4 (z +194.4) x198.0 |
| suf10 | 252 / 167.4 (z +2.5) x1.5 | 621 / 0.8 (z +254.1) x776.2 | 699 / 1.3 (z +230.1) x524.2 | 1674 / 183.5 (z +39.4) x9.1 | 2294 / 53.8 (z +88.8) x42.7 |
| both | 651 / 382.9 (z +5.0) x1.7 | 621 / 1.6 (z +159.9) x388.1 | 699 / 1.3 (z +230.1) x524.2 | 1720 / 192.8 (z +38.5) x8.9 | 2312 / 55.2 (z +88.6) x41.9 |
| stem | n/a | 710 / 2.7 (z +124.3) x266.2 | 806 / 3.2 (z +161.5) x251.9 | 1272 / 15.0 (z +108.3) x84.8 | 2197 / 14.9 (z +193.8) x147.1 |
| exact one-edit | 281 / 74.2 (z +8.2) x3.8 | 641 / 2.7 (z +112.2) x240.4 | 755 / 2.1 (z +147.1) x353.9 | 2215 / 195.7 (z +50.6) x11.3 | 2648 / 93.1 (z +102.2) x28.5 |

### Tokens inside repeated 5-grams, real / within_line shuffle mean (z), 30 seeds

| normalization | voynich_running | latin_bede | latin_caesar | italian_dante | italian_prose |
|---|---|---|---|---|---|
| exact | 0 / 0.0 (z n/a) | 218 / 0.0 (z n/a) | 119 / 0.0 (z n/a) | 239 / 0.0 (z n/a) | 562 / 0.0 (z n/a) |
| trunc2 | 1163 / 753.6 (z +7.1) x1.5 | 386 / 5.5 (z +45.9) x70.6 | 451 / 14.5 (z +35.7) x31.0 | 505 / 16.5 (z +35.5) x30.7 | 1026 / 18.3 (z +75.1) x56.0 |
| trunc3 | 45 / 11.7 (z +3.3) x3.9 | 325 / 0.0 (z n/a) | 272 / 0.0 (z n/a) | 319 / 0.7 (z +125.5) x478.5 | 736 / 0.0 (z n/a) |
| trunc4 | 0 / 0.3 (z -0.2) | 301 / 0.0 (z n/a) | 208 / 0.0 (z n/a) | 239 / 0.3 (z +130.7) x717.0 | 687 / 0.0 (z n/a) |
| suf5 | 0 / 0.0 (z n/a) | 228 / 0.0 (z n/a) | 119 / 0.0 (z n/a) | 249 / 0.0 (z n/a) | 562 / 0.0 (z n/a) |
| suf10 | 10 / 6.6 (z +0.5) x1.5 | 257 / 0.0 (z n/a) | 159 / 0.0 (z n/a) | 324 / 3.3 (z +66.9) x97.2 | 614 / 0.7 (z +241.7) x921.0 |
| both | 30 / 16.2 (z +1.2) x1.8 | 257 / 0.0 (z n/a) | 159 / 0.0 (z n/a) | 324 / 3.7 (z +65.4) x88.4 | 624 / 1.0 (z +204.2) x624.0 |
| stem | n/a | 261 / 0.0 (z n/a) | 198 / 0.0 (z n/a) | 259 / 0.3 (z +141.7) x777.0 | 606 / 0.0 (z n/a) |
| exact one-edit | 10 / 1.0 (z +2.9) x10.0 | 238 / 0.0 (z n/a) | 144 / 0.0 (z n/a) | 452 / 3.0 (z +96.3) x150.7 | 705 / 0.3 (z +386.0) x2115.0 |

### Tokens inside repeated 6-grams, real / within_line shuffle mean (z), 30 seeds

| normalization | voynich_running | latin_bede | latin_caesar | italian_dante | italian_prose |
|---|---|---|---|---|---|
| exact | 0 / 0.0 (z n/a) | 148 / 0.0 (z n/a) | 12 / 0.0 (z n/a) | 64 / 0.0 (z n/a) | 172 / 0.0 (z n/a) |
| trunc2 | 86 / 66.2 (z +0.7) x1.3 | 181 / 0.8 (z +59.2) x226.2 | 108 / 1.2 (z +29.2) x90.0 | 96 / 0.8 (z +31.3) x120.0 | 298 / 0.0 (z n/a) |
| trunc3 | 0 / 1.0 (z -0.4) | 176 / 0.0 (z n/a) | 96 / 0.0 (z n/a) | 72 / 0.0 (z n/a) | 234 / 0.0 (z n/a) |
| trunc4 | 0 / 0.0 (z n/a) | 162 / 0.0 (z n/a) | 72 / 0.0 (z n/a) | 64 / 0.0 (z n/a) | 222 / 0.0 (z n/a) |
| suf5 | 0 / 0.0 (z n/a) | 148 / 0.0 (z n/a) | 12 / 0.0 (z n/a) | 64 / 0.0 (z n/a) | 172 / 0.0 (z n/a) |
| suf10 | 0 / 0.4 (z -0.2) | 162 / 0.0 (z n/a) | 12 / 0.0 (z n/a) | 76 / 0.0 (z n/a) | 172 / 0.0 (z n/a) |
| both | 0 / 0.8 (z -0.3) | 162 / 0.0 (z n/a) | 12 / 0.0 (z n/a) | 76 / 0.0 (z n/a) | 172 / 0.0 (z n/a) |
| stem | n/a | 162 / 0.0 (z n/a) | 36 / 0.0 (z n/a) | 64 / 0.0 (z n/a) | 196 / 0.0 (z n/a) |
| exact one-edit | 0 / 0.0 (z n/a) | 148 / 0.0 (z n/a) | 12 / 0.0 (z n/a) | 88 / 0.0 (z n/a) | 184 / 0.0 (z n/a) |

### Formula candidates: distinct 3- and 4-grams occurring >= 4 times; largest count (real / within-page null mean)

| statistic | voynich_running | latin_bede | latin_caesar | italian_dante | italian_prose |
|---|---|---|---|---|---|
| exact|n3|ge4 | 6 / 0.3 (z +11.0) | 28 / 0.0 (z n/a) | 39 / 0.0 (z +213.4) | 136 / 7.7 (z +51.2) | 137 / 4.0 (z +64.6) |
| exact|n3|max | 5 / 3.0 (z +2.2) | 12 / 2.6 (z +19.1) | 9 / 2.4 (z +11.9) | 26 / 5.8 (z +17.6) | 61 / 5.0 (z +49.6) |
| exact|n4|ge4 | 0 / 0.0 (z n/a) | 5 / 0.0 (z n/a) | 1 / 0.0 (z n/a) | 11 / 0.0 (z n/a) | 19 / 0.0 (z n/a) |
| exact|n4|max | 2 / 1.2 (z +2.2) | 11 / 1.0 (z +54.6) | 4 / 1.1 (z +11.6) | 24 / 1.9 (z +54.9) | 19 / 1.9 (z +39.5) |
| trunc3|n3|ge4 | 99 / 25.2 (z +20.5) | 38 / 0.3 (z +68.9) | 86 / 0.4 (z +126.9) | 174 / 9.1 (z +53.8) | 187 / 6.4 (z +74.3) |
| trunc3|n3|max | 28 / 9.5 (z +10.1) | 14 / 3.3 (z +23.0) | 10 / 3.3 (z +12.2) | 26 / 5.8 (z +17.6) | 61 / 5.4 (z +52.2) |
| trunc3|n4|ge4 | 2 / 0.0 (z n/a) | 8 / 0.0 (z n/a) | 7 / 0.0 (z n/a) | 11 / 0.0 (z n/a) | 22 / 0.0 (z n/a) |
| trunc3|n4|max | 4 / 2.1 (z +7.6) | 13 / 1.5 (z +22.6) | 6 / 1.7 (z +9.5) | 24 / 2.0 (z +120.3) | 19 / 2.0 (z +92.9) |
| suf10|n3|ge4 | 91 / 28.8 (z +12.0) | 28 / 0.4 (z +44.9) | 43 / 0.2 (z +88.4) | 196 / 118.4 (z +10.5) | 188 / 37.8 (z +31.8) |
| suf10|n3|max | 10 / 9.1 (z +0.4) | 12 / 3.3 (z +12.2) | 9 / 2.9 (z +9.5) | 26 / 18.1 (z +2.5) | 63 / 8.0 (z +63.1) |
| suf10|n4|ge4 | 0 / 0.1 (z -0.3) | 5 / 0.0 (z n/a) | 1 / 0.0 (z n/a) | 15 / 0.3 (z +28.3) | 19 / 0.0 (z n/a) |
| suf10|n4|max | 3 / 2.3 (z +1.1) | 11 / 1.1 (z +32.4) | 4 / 1.1 (z +9.5) | 24 / 3.3 (z +32.4) | 19 / 2.1 (z +48.8) |
| stem|n3|ge4 | n/a | 39 / 1.0 (z +40.1) | 50 / 0.2 (z +131.5) | 146 / 7.7 (z +54.0) | 154 / 4.3 (z +74.6) |
| stem|n3|max | n/a | 13 / 4.0 (z +10.2) | 9 / 3.0 (z +8.4) | 26 / 5.8 (z +17.6) | 61 / 5.1 (z +52.6) |
| stem|n4|ge4 | n/a | 7 / 0.0 (z n/a) | 1 / 0.0 (z n/a) | 11 / 0.0 (z n/a) | 21 / 0.0 (z n/a) |
| stem|n4|max | n/a | 12 / 1.2 (z +28.6) | 4 / 1.4 (z +5.4) | 24 / 1.9 (z +54.9) | 19 / 1.9 (z +42.5) |

### Line-aligned repeats (real / null mean (z))

**null: within_line**

| statistic | voynich_running | latin_bede | latin_caesar | italian_dante | italian_prose |
|---|---|---|---|---|---|
| exact|any2 | 11649 / 9419.0 (z +18.8) | 9026 / 4580.5 (z +56.4) | 11912 / 5631.0 (z +64.6) | 17964 / 13038.3 (z +50.8) | 19289 / 13264.9 (z +79.7) |
| exact|alL2 | 4485 / 2352.7 (z +23.2) | 2971 / 1046.6 (z +47.7) | 3834 / 1189.9 (z +45.4) | 8933 / 5221.8 (z +42.4) | 8912 / 4806.5 (z +45.9) |
| exact|alR2 | 4238 / 2353.2 (z +20.0) | 2831 / 1068.0 (z +26.3) | 3900 / 1191.2 (z +36.8) | 9061 / 5210.7 (z +34.5) | 8901 / 4799.5 (z +36.8) |
| exact|any3 | 845 / 220.5 (z +14.6) | 1338 / 51.2 (z +67.0) | 2065 / 57.0 (z +114.1) | 4362 / 711.2 (z +63.2) | 5149 / 617.7 (z +62.5) |
| exact|alL3 | 118 / 21.8 (z +9.2) | 307 / 7.6 (z +42.6) | 360 / 6.2 (z +63.6) | 1116 / 98.6 (z +51.1) | 1141 / 80.8 (z +60.8) |
| exact|alR3 | 141 / 24.5 (z +9.8) | 215 / 7.4 (z +38.5) | 339 / 6.8 (z +53.2) | 1040 / 98.4 (z +42.7) | 1204 / 79.3 (z +52.6) |
| exact|tmpl3 | 108 / 43.1 (z +12.7) | 80 / 10.0 (z +25.2) | 87 / 10.7 (z +25.2) | 634 / 170.6 (z +35.7) | 616 / 132.7 (z +36.3) |
| trunc3|any2 | 23798 / 22354.6 (z +15.6) | 20482 / 17489.4 (z +31.7) | 23893 / 20046.5 (z +40.4) | 24874 / 21046.3 (z +47.9) | 26970 / 23203.1 (z +43.3) |
| trunc3|alL2 | 13165 / 9968.8 (z +31.3) | 6939 / 4847.0 (z +18.9) | 9195 / 5920.5 (z +30.4) | 12412 / 8131.1 (z +43.9) | 13736 / 9156.5 (z +49.2) |
| trunc3|alR2 | 12464 / 9955.7 (z +22.1) | 7117 / 4869.5 (z +19.5) | 9227 / 5930.8 (z +32.8) | 12676 / 8159.4 (z +40.1) | 13775 / 9121.3 (z +41.8) |
| trunc3|any3 | 5032 / 2780.9 (z +22.4) | 2476 / 444.1 (z +45.0) | 4325 / 662.6 (z +66.8) | 5984 / 1339.8 (z +57.1) | 7650 / 1625.9 (z +57.0) |
| trunc3|alL3 | 1326 / 480.1 (z +17.8) | 457 / 56.6 (z +20.0) | 695 / 79.9 (z +32.6) | 1481 / 176.5 (z +38.6) | 1650 / 220.1 (z +40.2) |
| trunc3|alR3 | 1200 / 495.6 (z +14.7) | 342 / 52.9 (z +15.3) | 762 / 81.3 (z +40.4) | 1462 / 181.9 (z +35.3) | 1666 / 216.1 (z +37.5) |
| trunc3|tmpl3 | 1907 / 985.9 (z +28.1) | 190 / 92.5 (z +10.9) | 299 / 127.3 (z +21.3) | 931 / 310.7 (z +31.6) | 1011 / 350.4 (z +29.7) |

**null: within_page**

| statistic | voynich_running | latin_bede | latin_caesar | italian_dante | italian_prose |
|---|---|---|---|---|---|
| exact|any2 | 11649 / 8933.8 (z +29.6) | 9026 / 4115.4 (z +52.2) | 11912 / 4913.1 (z +84.2) | 17964 / 12627.1 (z +57.6) | 19289 / 12435.2 (z +66.8) |
| exact|alL2 | 4485 / 2166.1 (z +29.1) | 2971 / 1070.6 (z +36.1) | 3834 / 1143.6 (z +39.9) | 8933 / 5262.1 (z +48.6) | 8912 / 4660.9 (z +43.7) |
| exact|alR2 | 4238 / 2150.0 (z +25.1) | 2831 / 1083.0 (z +36.4) | 3900 / 1161.9 (z +46.3) | 9061 / 5243.0 (z +38.2) | 8901 / 4632.7 (z +45.2) |
| exact|any3 | 845 / 142.2 (z +22.6) | 1338 / 51.3 (z +62.1) | 2065 / 43.4 (z +111.3) | 4362 / 811.7 (z +56.7) | 5149 / 617.3 (z +87.6) |
| exact|alL3 | 118 / 18.2 (z +8.0) | 307 / 7.8 (z +48.8) | 360 / 6.4 (z +56.2) | 1116 / 123.8 (z +36.8) | 1141 / 83.7 (z +50.3) |
| exact|alR3 | 141 / 19.7 (z +10.6) | 215 / 6.5 (z +32.5) | 339 / 5.5 (z +48.0) | 1040 / 116.9 (z +42.1) | 1204 / 77.9 (z +50.3) |
| exact|tmpl3 | 108 / 31.1 (z +10.3) | 80 / 12.1 (z +19.6) | 87 / 9.5 (z +20.1) | 634 / 214.5 (z +28.7) | 616 / 155.5 (z +38.3) |
| trunc3|any2 | 23798 / 22229.7 (z +21.3) | 20482 / 16812.6 (z +31.9) | 23893 / 19361.6 (z +41.7) | 24874 / 20513.2 (z +41.1) | 26970 / 22568.6 (z +43.0) |
| trunc3|alL2 | 13165 / 9622.6 (z +33.0) | 6939 / 4733.3 (z +21.6) | 9195 / 5679.6 (z +39.5) | 12412 / 7994.0 (z +46.4) | 13736 / 8849.0 (z +41.6) |
| trunc3|alR2 | 12464 / 9667.4 (z +28.1) | 7117 / 4712.3 (z +32.8) | 9227 / 5689.2 (z +34.5) | 12676 / 8011.9 (z +40.8) | 13775 / 8861.7 (z +37.1) |
| trunc3|any3 | 5032 / 2337.0 (z +26.4) | 2476 / 436.4 (z +34.8) | 4325 / 564.4 (z +75.7) | 5984 / 1405.6 (z +49.6) | 7650 / 1533.1 (z +66.8) |
| trunc3|alL3 | 1326 / 350.2 (z +23.5) | 457 / 51.7 (z +28.6) | 695 / 68.9 (z +22.5) | 1481 / 204.2 (z +33.7) | 1650 / 204.9 (z +40.9) |
| trunc3|alR3 | 1200 / 345.5 (z +25.5) | 342 / 53.2 (z +14.2) | 762 / 67.5 (z +42.1) | 1462 / 196.6 (z +38.2) | 1666 / 204.6 (z +46.1) |
| trunc3|tmpl3 | 1907 / 684.2 (z +38.5) | 190 / 91.5 (z +10.2) | 299 / 112.7 (z +17.9) | 931 / 343.5 (z +34.7) | 1011 / 357.3 (z +33.7) |

**null: rotate_lines**

| statistic | voynich_running | latin_bede | latin_caesar | italian_dante | italian_prose |
|---|---|---|---|---|---|
| exact|any2 | 11649 / 10637.0 (z +24.9) | 9026 / 8084.2 (z +18.6) | 11912 / 10593.3 (z +33.2) | 17964 / 16797.6 (z +26.5) | 19289 / 17942.2 (z +25.3) |
| exact|alL2 | 4485 / 3313.2 (z +18.7) | 2971 / 2359.5 (z +9.7) | 3834 / 3223.6 (z +9.7) | 8933 / 8008.5 (z +13.8) | 8912 / 7843.6 (z +10.6) |
| exact|alR2 | 4238 / 3285.2 (z +10.6) | 2831 / 2335.3 (z +5.6) | 3900 / 3235.6 (z +9.9) | 9061 / 8053.3 (z +10.2) | 8901 / 7850.5 (z +11.4) |
| exact|any3 | 845 / 564.3 (z +8.2) | 1338 / 905.5 (z +15.0) | 2065 / 1357.8 (z +14.4) | 4362 / 3235.4 (z +19.0) | 5149 / 3650.1 (z +27.8) |
| exact|alL3 | 118 / 72.9 (z +2.2) | 307 / 154.8 (z +5.1) | 360 / 209.3 (z +4.3) | 1116 / 700.8 (z +9.1) | 1141 / 760.9 (z +6.5) |
| exact|alR3 | 141 / 68.2 (z +4.1) | 215 / 144.6 (z +2.6) | 339 / 215.1 (z +3.6) | 1040 / 725.6 (z +6.5) | 1204 / 772.7 (z +8.3) |
| exact|tmpl3 | 108 / 64.4 (z +6.0) | 80 / 47.2 (z +4.8) | 87 / 61.2 (z +3.2) | 634 / 467.1 (z +6.9) | 616 / 439.8 (z +7.2) |
| trunc3|any2 | 23798 / 22994.4 (z +18.4) | 20482 / 19754.3 (z +14.9) | 23893 / 23085.3 (z +17.1) | 24874 / 23962.7 (z +21.6) | 26970 / 26054.8 (z +25.3) |
| trunc3|alL2 | 13165 / 11105.9 (z +22.0) | 6939 / 6457.1 (z +4.9) | 9195 / 8408.0 (z +9.5) | 12412 / 11389.4 (z +10.5) | 13736 / 12668.8 (z +7.2) |
| trunc3|alR2 | 12464 / 11100.3 (z +10.7) | 7117 / 6455.6 (z +6.6) | 9227 / 8440.0 (z +7.1) | 12676 / 11413.0 (z +12.5) | 13775 / 12631.6 (z +9.3) |
| trunc3|any3 | 5032 / 3927.6 (z +14.5) | 2476 / 1820.9 (z +11.4) | 4325 / 3112.0 (z +20.2) | 5984 / 4629.5 (z +18.5) | 7650 / 5816.0 (z +23.1) |
| trunc3|alL3 | 1326 / 778.7 (z +9.9) | 457 / 292.6 (z +4.1) | 695 / 495.7 (z +4.2) | 1481 / 986.9 (z +8.4) | 1650 / 1178.9 (z +6.2) |
| trunc3|alR3 | 1200 / 783.7 (z +6.8) | 342 / 278.6 (z +1.5) | 762 / 502.0 (z +5.1) | 1462 / 1032.0 (z +6.5) | 1666 / 1191.3 (z +7.9) |
| trunc3|tmpl3 | 1907 / 1112.7 (z +19.4) | 190 / 157.1 (z +2.6) | 299 / 260.9 (z +2.9) | 931 / 708.9 (z +6.5) | 1011 / 785.9 (z +7.1) |

### Positive control: endings scrambled (tokens in repeated n-grams, real / within-page null (z)); original text in brackets

| corpus | normalization | n=3 scrambled | [n=3 original] | n=4 scrambled | [n=4 original] |
|---|---|---|---|---|---|
| latin_bede | exact | 6 / 0.0 (z n/a) | 2100 | 0 / 0.0 (z n/a) | 561 |
| latin_bede | trunc2 | 13969 / 11092.1 (z +20.1) | 14033 | 1735 / 463.0 (z +17.9) | 1761 |
| latin_bede | trunc3 | 1264 / 153.9 (z +38.4) | 3877 | 238 / 0.8 (z +97.2) | 856 |
| latin_bede | trunc4 | 492 / 6.7 (z +75.8) | 2964 | 120 / 0.0 (z n/a) | 752 |
| latin_bede | suf5 | 42 / 3.6 (z +7.9) | 2167 | 0 / 0.0 (z n/a) | 604 |
| latin_bede | suf10 | 431 / 36.9 (z +17.9) | 2338 | 54 / 0.5 (z +26.3) | 621 |
| latin_bede | both | 447 / 48.2 (z +16.6) | 2356 | 54 / 0.5 (z +26.3) | 621 |
| latin_bede | stem | 2129 / 307.4 (z +45.7) | 2822 | 431 / 1.1 (z +155.4) | 710 |
| latin_caesar | exact | 12 / 0.0 (z n/a) | 3215 | 0 / 0.0 (z n/a) | 633 |
| latin_caesar | trunc2 | 16624 / 11784.9 (z +26.9) | 16660 | 2341 / 509.8 (z +33.0) | 2391 |
| latin_caesar | trunc3 | 2594 / 310.4 (z +55.1) | 6537 | 325 / 1.9 (z +93.9) | 1294 |
| latin_caesar | trunc4 | 1052 / 27.2 (z +83.1) | 4859 | 118 / 0.0 (z n/a) | 981 |
| latin_caesar | suf5 | 39 / 1.6 (z +13.9) | 3340 | 0 / 0.0 (z n/a) | 653 |
| latin_caesar | suf10 | 875 / 30.9 (z +57.9) | 3704 | 42 / 0.3 (z +28.6) | 699 |
| latin_caesar | both | 881 / 34.7 (z +52.1) | 3704 | 42 / 0.3 (z +28.6) | 699 |
| latin_caesar | stem | 3234 / 227.1 (z +92.8) | 4251 | 442 / 2.7 (z +83.1) | 806 |
| italian_dante | exact | 790 / 120.2 (z +29.7) | 6426 | 48 / 0.0 (z n/a) | 1217 |
| italian_dante | trunc2 | 15892 / 10095.7 (z +37.4) | 18658 | 2069 / 353.1 (z +28.2) | 3141 |
| italian_dante | trunc3 | 3994 / 693.1 (z +45.4) | 8778 | 327 / 4.6 (z +58.8) | 1497 |
| italian_dante | trunc4 | 1454 / 161.9 (z +43.6) | 7135 | 96 / 0.5 (z +47.0) | 1291 |
| italian_dante | suf5 | 871 / 181.5 (z +32.5) | 6630 | 48 / 0.3 (z +32.7) | 1263 |
| italian_dante | suf10 | 5069 / 2179.4 (z +42.5) | 8691 | 671 / 57.3 (z +31.9) | 1674 |
| italian_dante | both | 5247 / 2321.5 (z +42.8) | 8952 | 695 / 63.2 (z +29.1) | 1720 |
| italian_dante | stem | 2937 / 351.1 (z +57.7) | 6982 | 267 / 1.1 (z +96.1) | 1272 |
| italian_prose | exact | 358 / 28.9 (z +22.8) | 7567 | 32 / 0.0 (z n/a) | 2025 |
| italian_prose | trunc2 | 17759 / 11416.6 (z +44.9) | 20403 | 3203 / 470.6 (z +35.0) | 4186 |
| italian_prose | trunc3 | 5637 / 838.2 (z +72.1) | 10945 | 1165 / 7.7 (z +178.9) | 2615 |
| italian_prose | trunc4 | 1861 / 86.8 (z +76.5) | 9123 | 248 / 0.3 (z +169.6) | 2310 |
| italian_prose | suf5 | 488 / 37.9 (z +28.5) | 7652 | 48 / 0.0 (z n/a) | 2059 |
| italian_prose | suf10 | 3006 / 662.1 (z +47.0) | 9142 | 353 / 8.2 (z +40.8) | 2294 |
| italian_prose | both | 3127 / 738.6 (z +49.0) | 9260 | 361 / 9.0 (z +39.0) | 2312 |
| italian_prose | stem | 4152 / 296.4 (z +82.9) | 8569 | 860 / 1.9 (z +249.4) | 2197 |

### Positive control: formulas injected into a within-page shuffle (3 formulas of 4 words; tokens in repeated 4-grams, real / within-page null (z))

| base and variant | injected tokens | exact | trunc3 | trunc4 | suf5 | suf10 | both |
|---|---|---|---|---|---|---|---|
| voynich_running|exact|c2 | 24 | 32 / 1.6 (z +9.3) | 112 / 124.8 (z -0.4) | 40 / 7.5 (z +4.3) | 40 / 10.7 (z +2.9) | 204 / 111.8 (z +2.3) | 329 / 270.9 (z +1.0) |
| voynich_running|inflected|c2 | 24 | 8 / 1.6 (z +2.0) | 88 / 125.1 (z -1.1) | 16 / 7.5 (z +1.1) | 40 / 10.7 (z +2.9) | 204 / 111.5 (z +2.3) | 329 / 270.7 (z +1.0) |
| voynich_running|exact|c3 | 36 | 44 / 1.6 (z +13.0) | 124 / 125.6 (z -0.1) | 52 / 7.5 (z +5.9) | 52 / 10.7 (z +4.0) | 216 / 111.8 (z +2.6) | 341 / 270.4 (z +1.2) |
| voynich_running|inflected|c3 | 36 | 8 / 1.6 (z +2.0) | 96 / 124.8 (z -0.9) | 16 / 7.5 (z +1.1) | 52 / 10.7 (z +4.0) | 216 / 111.8 (z +2.6) | 341 / 270.7 (z +1.2) |
| voynich_running|exact|c5 | 60 | 68 / 1.6 (z +20.4) | 140 / 125.6 (z +0.4) | 76 / 7.5 (z +9.1) | 76 / 10.7 (z +6.4) | 240 / 110.7 (z +3.2) | 365 / 268.5 (z +1.7) |
| voynich_running|inflected|c5 | 60 | 8 / 1.6 (z +2.0) | 88 / 125.9 (z -1.2) | 16 / 7.5 (z +1.1) | 76 / 11.0 (z +6.0) | 240 / 111.3 (z +3.3) | 367 / 270.5 (z +1.7) |
| voynich_running|exact|c10 | 120 | 130 / 1.6 (z +39.5) | 203 / 123.3 (z +2.5) | 138 / 7.2 (z +18.5) | 140 / 10.7 (z +12.6) | 306 / 110.3 (z +5.0) | 435 / 267.6 (z +3.0) |
| voynich_running|inflected|c10 | 120 | 8 / 1.6 (z +2.0) | 126 / 124.2 (z +0.1) | 24 / 7.7 (z +2.2) | 138 / 10.7 (z +12.4) | 302 / 108.9 (z +4.9) | 431 / 267.7 (z +2.9) |
| voynich_running|aligned|c5 | 60 | 68 / 1.6 (z +20.4) | 148 / 124.8 (z +0.7) | 76 / 7.2 (z +9.7) | 76 / 11.0 (z +6.3) | 242 / 111.7 (z +3.3) | 367 / 269.3 (z +1.7) |
| voynich_running|none|c0 | 0 | 8 / 1.6 (z +2.0) | 88 / 125.1 (z -1.1) | 16 / 7.5 (z +1.1) | 16 / 11.0 (z +0.5) | 180 / 112.6 (z +1.7) | 305 / 271.7 (z +0.6) |
| latin_bede|exact|c2 | 24 | 24 / 0.0 (z n/a) | 24 / 5.8 (z +2.8) | 24 / 0.3 (z +16.2) | 24 / 0.0 (z n/a) | 24 / 1.6 (z +6.5) | 24 / 1.6 (z +6.5) |
| latin_bede|inflected|c2 | 24 | 0 / 0.0 (z n/a) | 0 / 5.8 (z -0.9) | 0 / 0.3 (z -0.2) | 24 / 0.0 (z n/a) | 24 / 1.6 (z +6.5) | 24 / 1.6 (z +6.5) |
| latin_bede|exact|c3 | 36 | 38 / 0.0 (z n/a) | 38 / 6.1 (z +5.1) | 38 / 0.3 (z +25.8) | 38 / 0.0 (z n/a) | 38 / 1.6 (z +10.5) | 38 / 1.6 (z +10.5) |
| latin_bede|inflected|c3 | 36 | 0 / 0.0 (z n/a) | 24 / 5.8 (z +3.0) | 8 / 0.3 (z +5.3) | 36 / 0.0 (z n/a) | 36 / 1.6 (z +10.0) | 36 / 1.6 (z +10.0) |
| latin_bede|exact|c5 | 60 | 60 / 0.0 (z n/a) | 60 / 6.1 (z +8.5) | 60 / 0.3 (z +40.9) | 60 / 0.0 (z n/a) | 60 / 1.6 (z +16.9) | 60 / 1.6 (z +16.9) |
| latin_bede|inflected|c5 | 60 | 0 / 0.0 (z n/a) | 36 / 6.1 (z +4.7) | 28 / 0.3 (z +19.0) | 60 / 0.0 (z n/a) | 60 / 1.6 (z +16.9) | 60 / 1.6 (z +16.9) |
| latin_bede|exact|c10 | 120 | 120 / 0.0 (z n/a) | 120 / 6.1 (z +19.2) | 120 / 0.3 (z +82.0) | 120 / 0.0 (z n/a) | 120 / 1.6 (z +34.3) | 120 / 1.6 (z +34.3) |
| latin_bede|inflected|c10 | 120 | 0 / 0.0 (z n/a) | 112 / 6.1 (z +17.8) | 104 / 0.3 (z +71.0) | 120 / 0.0 (z n/a) | 120 / 1.6 (z +34.3) | 120 / 1.6 (z +34.3) |
| latin_bede|aligned|c5 | 60 | 60 / 0.0 (z n/a) | 60 / 6.1 (z +8.5) | 60 / 0.3 (z +40.9) | 60 / 0.0 (z n/a) | 60 / 1.6 (z +16.9) | 60 / 1.6 (z +16.9) |
| latin_bede|none|c0 | 0 | 0 / 0.0 (z n/a) | 0 / 5.8 (z -0.9) | 0 / 0.3 (z -0.2) | 0 / 0.0 (z n/a) | 0 / 1.6 (z -0.5) | 0 / 1.6 (z -0.5) |

Aligned formula control (full statistics):

- voynich_running|aligned|c5: exact|alL3 90 / 19.4 (z +6.0); exact|any3 248 / 166.7 (z +2.5); exact|tmpl3 61 / 34.5 (z +4.7); exact|n4|cov 68 / 3.1 (z +13.8)
- voynich_running|none|c0: exact|alL3 30 / 19.2 (z +0.9); exact|any3 188 / 165.1 (z +0.7); exact|tmpl3 31 / 34.5 (z -0.6); exact|n4|cov 8 / 3.1 (z +1.0)
- latin_bede|aligned|c5: exact|alL3 60 / 6.2 (z +9.7); exact|any3 93 / 57.9 (z +2.1); exact|tmpl3 39 / 10.5 (z +8.1); exact|n4|cov 60 / 0.5 (z +29.3)
- latin_bede|none|c0: exact|alL3 0 / 6.2 (z -1.1); exact|any3 33 / 55.3 (z -1.4); exact|tmpl3 9 / 10.3 (z -0.4); exact|n4|cov 0 / 0.5 (z -0.3)

### Most repeated sequences in Voynich (key strings, count)

- exact|n3: `ol s aiin` x5; `ol shedy qokedy` x5; `or or aiin` x4; `or aiin ol` x4; `chey qol chedy` x4; `s aiin chey` x4
- exact|n4: `ol shedy qokedy qokeedy` x2
- trunc3|n4: `ol shed qoke qoke` x4; `qoke qoke qoke ched` x4; `qoke qoke qoke qoke` x3; `oke qoke qoke qoke` x3; `shed qoke oka ched` x3; `qoke ote shed qoke` x3
- trunc3|n5: `shed qoke qoke qoke ched` x3; `qoke qoke ote shed qoke` x2; `aii oka olk ota oka` x2; `chey qoke qoke ote lche` x2
- suf10|n4: `o ai o o` x3; `sh k she qok` x2; `ch s ai ok` x2; `o qot l chees` x2; `sh sh d dch` x2; `sh ke ch ch` x2
- both|n4: `kee kee ke ke` x3; `o ai o o` x3; `che ke kee ke` x3; `sh k she qok` x2; `ai d ch ch` x2; `che ch ai cth` x2
- latin_bede exact|n4: `anno ab incarnatione domini` x11; `apostolorum petri et pauli` x6; `beatorum apostolorum petri et` x5; `a mari ad mare` x4
- latin_caesar exact|n4: `qui arma ferre possent` x4; `legatos ad eum mittunt` x3; `proficiscitur eo cum venisset` x3; `qua re nuntiata caesar` x3
- italian_dante exact|n4: `ed elli a me` x24; `e io a lui` x11; `e l duca mio` x5; `di qua di la` x5
- italian_prose exact|n4: `per la qual cosa` x19; `ed oltre a questo` x7; `si come colui che` x7; `e per cio che` x5

Affix lists used (data-driven, by token count): 
- voynich_running: 2-unit endings ['dy', 'in', 'ey', 'ol', 'ar', 'or', 'al', 'ky', 'am', 'ir']; 1-unit endings ['y', 'n', 'l', 'r', 'o']; first units ['o', 'ch', 'qo', 'sh', 'd']
- latin_bede: 2-unit endings ['um', 'us', 'is', 'am', 'em', 'it', 'ae', 're', 'nt', 'ue']; 1-unit endings ['s', 'm', 'e', 't', 'i']; first units ['e', 'a', 'i', 's', 'p']
- latin_caesar: 2-unit endings ['um', 'is', 'us', 'nt', 'ue', 'es', 'em', 're', 'am', 'os']; 1-unit endings ['s', 'm', 'e', 't', 'i']; first units ['c', 'e', 'a', 'p', 'i']
- italian_dante: 2-unit endings ['he', 'to', 'on', 'ra', 'er', 'ia', 'te', 'ta', 'ro', 'se']; 1-unit endings ['e', 'a', 'o', 'i', 'n']; first units ['c', 's', 'p', 'd', 'l']
- italian_prose: 2-unit endings ['to', 're', 'he', 'te', 'no', 'er', 'li', 'se', 'ra', 'on']; 1-unit endings ['e', 'o', 'a', 'i', 'n']; first units ['c', 'd', 'a', 's', 'p']
