## Bootstrap (80% pages, 60 replicates)

| Mixture + transform | D median [5, 95] | P(D<=tau) | parent A D / P(<=tau) | parent B D / P(<=tau) |
|---|---|---|---|---|
| chinese_classical+quechua_huallaga_ot|fused30|mark_edge | 0.96 [0.94, 0.99] | 1.00 | 1.06 / 1.00 | 1.60 / 0.00 |
| chinese_classical+nahuatl_huasteca_central_ot|fused30|mark_edge | 0.96 [0.94, 0.99] | 1.00 | 1.06 / 1.00 | 1.17 / 1.00 |
| chinese_classical+quechua_huallaga_ot|fused30|none | 0.99 [0.97, 1.01] | 1.00 | 1.61 / 0.00 | 1.68 / 0.00 |
| chinese_classical+nahuatl_huasteca_central_ot|fused30|none | 1.02 [1.01, 1.05] | 1.00 | 1.61 / 0.00 | 1.66 / 0.00 |
| chinese_classical+latin_caesar|fused30|mark_edge | 1.03 [1.01, 1.07] | 1.00 | 1.06 / 1.00 | 1.70 / 0.00 |
| latin_caesar+nahuatl_huasteca_central_ot|fused30|alpha | 1.07 [1.05, 1.09] | 1.00 | 1.02 / 1.00 | 1.66 / 0.00 |
| latin_caesar+nahuatl_axolotl|fused30|alpha | 1.08 [1.06, 1.11] | 1.00 | 1.02 / 1.00 | 1.57 / 0.00 |
| chinese_classical+greek_herodotus|fused30|mark_edge | 1.07 [1.05, 1.10] | 1.00 | 1.06 / 1.00 | 1.58 / 0.00 |
| chinese_classical+nahuatl_huasteca_central_ot|seg70|mark_edge | 1.12 [1.10, 1.14] | 1.00 | 1.06 / 1.00 | 1.17 / 1.00 |
| latin_caesar+nahuatl_huasteca_central_ot|word70|alpha | 1.07 [1.05, 1.08] | 1.00 | 1.02 / 1.00 | 1.66 / 0.00 |
| latin_caesar+quechua_wikipedia|matrix30|alpha | 1.22 [1.20, 1.24] | 0.18 | 1.02 / 1.00 | 2.07 / 0.00 |
| chinese_classical+quechua_huallaga_ot|word70|none | 1.16 [1.13, 1.17] | 1.00 | 1.61 / 0.00 | 1.68 / 0.00 |
| chinese_classical+quechua_huallaga_ot|fused100|none | 1.12 [1.10, 1.15] | 1.00 | 1.61 / 0.00 | 1.68 / 0.00 |

## Post-hoc single-language controls (D to Voynich)

| Parent | transform | parent | words shuffled globally | self-fused q=0.3 | self-fused q=0.5 |
|---|---|---|---|---|---|
| chinese_classical | none | 1.61 | 1.46 | 0.96 | 1.08 |
| chinese_classical | alpha | 1.66 | 1.52 | 1.26 | 1.38 |
| chinese_classical | mark_edge | 1.09 | 1.12 | 0.71 | 0.88 |
| latin_caesar | none | 1.75 | 1.70 | 1.90 | 2.08 |
| latin_caesar | alpha | 1.05 | 0.94 | 1.03 | 1.16 |
| latin_caesar | mark_edge | 1.69 | 1.71 | 2.04 | 2.24 |
| greek_herodotus | none | 1.70 | 1.66 |  |  |
| greek_herodotus | alpha | 1.22 | 1.15 |  |  |
| greek_herodotus | mark_edge | 1.57 | 1.60 |  |  |
| nahuatl_huasteca_central_ot | none | 1.68 | 1.33 |  |  |
| nahuatl_huasteca_central_ot | alpha | 1.67 | 1.32 |  |  |
| nahuatl_huasteca_central_ot | mark_edge | 1.18 | 1.18 |  |  |
| nahuatl_axolotl | none | 1.74 | 1.66 |  |  |
| nahuatl_axolotl | alpha | 1.58 | 1.47 |  |  |
| nahuatl_axolotl | mark_edge | 1.70 | 1.72 |  |  |
| quechua_huallaga_ot | none | 1.70 | 1.40 |  |  |
| quechua_huallaga_ot | alpha | 1.94 | 1.68 |  |  |
| quechua_huallaga_ot | mark_edge | 1.58 | 1.59 |  |  |

## Post-hoc: mixing a language with itself (first half vs second half, no second language)

| Parent | variant | none | alpha | mark_edge |
|---|---|---|---|---|
| chinese_classical | word70 | 1.42 | 1.49 | 1.07 |
| chinese_classical | word50 | 1.40 | 1.47 | 1.07 |
| chinese_classical | seg70 | 1.55 | 1.61 | 1.08 |
| quechua_huallaga_ot | word70 | 1.45 | 1.73 | 1.59 |
| quechua_huallaga_ot | word50 | 1.40 | 1.67 | 1.57 |
| quechua_huallaga_ot | seg70 | 1.65 | 1.90 | 1.59 |

## Best mixtures against their parents and single-language controls

| Rank | Mixture | transform | D | D/tau | parent A | parent B | shuffled A | self-fused A (same q) | beyond control |
|---|---|---|---|---|---|---|---|---|---|
| 1 | chinese_classical+quechua_huallaga_ot|fused30 | mark_edge | 0.95 | 0.79 | 1.09 | 1.58 | 1.12 | 0.71 | False |
| 2 | chinese_classical+nahuatl_huasteca_central_ot|fused30 | mark_edge | 0.96 | 0.79 | 1.09 | 1.18 | 1.12 | 0.71 | False |
| 3 | chinese_classical+quechua_huallaga_ot|fused30 | none | 0.99 | 0.82 | 1.61 | 1.70 | 1.46 | 0.96 | False |
| 4 | chinese_classical+nahuatl_huasteca_central_ot|fused30 | none | 1.03 | 0.85 | 1.61 | 1.68 | 1.46 | 0.96 | False |
| 5 | chinese_classical+latin_caesar|fused30 | mark_edge | 1.03 | 0.85 | 1.09 | 1.69 | 1.12 | 0.71 | False |
| 6 | latin_caesar+nahuatl_huasteca_central_ot|fused30 | alpha | 1.05 | 0.87 | 1.05 | 1.67 | 0.94 | 1.03 | False |
| 7 | latin_caesar+nahuatl_axolotl|fused30 | alpha | 1.07 | 0.89 | 1.05 | 1.58 | 0.94 | 1.03 | False |
| 8 | chinese_classical+greek_herodotus|fused30 | mark_edge | 1.07 | 0.89 | 1.09 | 1.57 | 1.12 | 0.71 | False |
| 9 | chinese_classical+latin_caesar|fused30 | none | 1.08 | 0.89 | 1.61 | 1.75 | 1.46 | 0.96 | False |
| 10 | latin_caesar+nahuatl_huasteca_central_ot|word70 | alpha | 1.08 | 0.90 | 1.05 | 1.67 | 0.94 |  | False |
| 11 | latin_caesar+quechua_wikipedia|fused30 | alpha | 1.11 | 0.92 | 1.05 | 2.08 | 0.94 | 1.03 | False |
| 12 | chinese_classical+nahuatl_huasteca_central_ot|word70 | mark_edge | 1.12 | 0.93 | 1.09 | 1.18 | 1.12 |  | False |
| 13 | chinese_classical+greek_herodotus|fused30 | none | 1.12 | 0.93 | 1.61 | 1.70 | 1.46 | 0.96 | False |
| 14 | latin_caesar+nahuatl_huasteca_central_ot|word50 | alpha | 1.12 | 0.93 | 1.05 | 1.67 | 0.94 |  | False |
| 15 | latin_caesar+nahuatl_axolotl|word70 | alpha | 1.12 | 0.93 | 1.05 | 1.58 | 0.94 |  | False |
| 16 | chinese_classical+quechua_huallaga_ot|fused100 | none | 1.13 | 0.93 | 1.61 | 1.70 | 1.46 |  | True |
| 17 | chinese_classical+nahuatl_huasteca_central_ot|seg70 | mark_edge | 1.13 | 0.94 | 1.09 | 1.18 | 1.12 |  | False |
| 18 | latin_caesar+chinese_classical|word70 | alpha | 1.13 | 0.94 | 1.05 | 1.66 | 0.94 |  | False |
| 19 | chinese_classical+quechua_huallaga_ot|seg70 | mark_edge | 1.14 | 0.95 | 1.09 | 1.58 | 1.12 |  | False |
| 20 | chinese_classical+quechua_huallaga_ot|fused50 | none | 1.16 | 0.96 | 1.61 | 1.70 | 1.46 | 1.08 | False |
| 21 | chinese_classical+quechua_huallaga_ot|word70 | mark_edge | 1.16 | 0.96 | 1.09 | 1.58 | 1.12 |  | False |
| 22 | latin_caesar+quechua_wikipedia|word70 | alpha | 1.16 | 0.96 | 1.05 | 2.08 | 0.94 |  | False |
| 23 | chinese_classical+latin_caesar|seg70 | mark_edge | 1.16 | 0.96 | 1.09 | 1.69 | 1.12 |  | False |
| 24 | chinese_classical+quechua_huallaga_ot|word70 | none | 1.16 | 0.96 | 1.61 | 1.70 | 1.46 |  | True |
| 25 | latin_caesar+quechua_huallaga_ot|fused30 | alpha | 1.17 | 0.97 | 1.05 | 1.94 | 0.94 | 1.03 | False |
| 26 | latin_caesar+nahuatl_huasteca_central_ot|fused50 | alpha | 1.18 | 0.98 | 1.05 | 1.67 | 0.94 | 1.16 | False |
| 27 | chinese_classical+greek_herodotus|seg70 | mark_edge | 1.19 | 0.99 | 1.09 | 1.57 | 1.12 |  | False |
| 28 | chinese_classical+latin_caesar|word70 | mark_edge | 1.21 | 1.00 | 1.09 | 1.69 | 1.12 |  | False |
| 29 | chinese_classical+latin_caesar|word50 | alpha | 1.21 | 1.00 | 1.66 | 1.05 | 1.52 |  | False |
| 30 | latin_caesar+nahuatl_axolotl|seg70 | alpha | 1.21 | 1.00 | 1.05 | 1.58 | 0.94 |  | False |

## Mixtures at or under tau (1.209), count by transform and grain

```
{
 "mark_edge": {
  "fused": 4,
  "word": 3,
  "seg": 4
 },
 "none": {
  "fused": 6,
  "word": 1
 },
 "alpha": {
  "fused": 5,
  "word": 6
 }
}
```

## Round 13 detector (k=2 HMM stickiness, within-page null)

| Set | d_run | stickiness | mean run | null stickiness mean | z |
|---|---|---|---|---|---|
| voynich_10b | 0.0344 | 0.294 | 5.40 | 0.261 | 3.9 |
| chinese_classical+quechua_huallaga_ot|word70 | 0.0532 | 0.138 | 3.20 | 0.003 | 53.1 |
| chinese_classical+nahuatl_huasteca_central_ot|word70 | 0.0546 | 0.143 | 3.29 | 0.003 | 60.2 |
| chinese_classical+greek_herodotus|word70 | 0.0189 | 0.005 | 2.08 | 0.002 | 0.8 |
| chinese_classical+latin_caesar|word70 | 0.0381 | 0.129 | 3.10 | 0.002 | 45.0 |
| chinese_classical+quechua_huallaga_ot|word50 | 0.0020 | -0.001 | 1.98 | 0.000 | -0.7 |
| chinese_classical+nahuatl_huasteca_central_ot|word50 | 0.0011 | -0.004 | 1.98 | 0.000 | -1.5 |
| greek_herodotus+quechua_huallaga_ot|matrix50 | 0.0075 | -0.006 | 1.99 | 0.003 | -2.6 |
| chinese_classical+nahuatl_huasteca_central_ot|matrix30 | -0.0001 | 0.007 | 2.27 | 0.008 | -0.4 |
| chinese_classical+latin_caesar|seg70 | 0.4446 | 0.462 | 27.20 | 0.038 | 165.0 |
| chinese_classical+greek_herodotus|seg70 | 0.0067 | -0.002 | 2.06 | 0.003 | -1.7 |
| latin_caesar+nahuatl_axolotl|seg50 | 0.2578 | 0.419 | 12.74 | 0.026 | 145.8 |
| latin_caesar+nahuatl_axolotl|word50 | 0.0005 | 0.015 | 2.04 | 0.004 | 3.4 |
